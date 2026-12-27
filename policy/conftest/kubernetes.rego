# Deployment-safety rules for tracked Kubernetes and Argo CD manifests.
#
# This package is the single owner of these rules. Conftest is required by the
# policy gate rather than optional, so a manifest is never reported as policy
# clean by an engine that silently did not run.
package main

import rego.v1

resource_name := object.get(object.get(input, "metadata", {}), "name", "<unknown>")

sync_options contains option if {
	input.kind == "Application"
	some option in input.spec.syncPolicy.syncOptions
}

sync_options contains option if {
	input.kind == "ApplicationSet"
	some option in input.spec.template.spec.syncPolicy.syncOptions
}

# Containers are located by walking the document rather than by assuming the
# Deployment shape, so a CronJob, a Rollout template, or any other nesting is
# covered by the same rule.
container_specs contains item if {
	walk(input, [path, value])
	path[count(path) - 1] in {"containers", "initContainers", "ephemeralContainers"}
	is_array(value)
	some item in value
	is_object(item)
}

container_images contains image if {
	some item in container_specs
	image := item.image
	is_string(image)
	image != ""
}

image_last_segment(image) := segments[count(segments) - 1] if {
	segments := split(image, "/")
}

image_uses_latest(image) if {
	tag_segment := split(image_last_segment(image), "@")[0]
	endswith(tag_segment, ":latest")
}

image_has_explicit_version(image) if {
	contains(image, "@sha256:")
}

image_has_explicit_version(image) if {
	last := image_last_segment(image)
	contains(last, ":")
	not endswith(last, ":")
}

wildcard_surfaces contains surface if {
	input.kind == "AppProject"
	some surface in {"clusterResourceWhitelist", "namespaceResourceWhitelist"}
	some entry in input.spec[surface]
	entry.group == "*"
}

wildcard_surfaces contains surface if {
	input.kind == "AppProject"
	some surface in {"clusterResourceWhitelist", "namespaceResourceWhitelist"}
	some entry in input.spec[surface]
	entry.kind == "*"
}

deny contains msg if {
	input.apiVersion == "v1"
	input.kind == "Secret"
	msg := sprintf("plaintext Kubernetes Secret manifest is not allowed: %s", [resource_name])
}

deny contains msg if {
	"CreateNamespace=true" in sync_options
	msg := sprintf("%s must not use CreateNamespace=true: %s", [input.kind, resource_name])
}

deny contains msg if {
	some surface in wildcard_surfaces
	msg := sprintf("AppProject wildcard %s is not allowed: %s", [surface, resource_name])
}

deny contains msg if {
	some item in container_specs
	object.get(item, "image", "") == ""
	msg := sprintf("container image must be a nonempty string: %s", [resource_name])
}

deny contains msg if {
	some item in container_specs
	"image" in object.keys(item)
	not is_string(item.image)
	msg := sprintf("container image must be a nonempty string: %s", [resource_name])
}

deny contains msg if {
	some image in container_images
	image_uses_latest(image)
	msg := sprintf("container image must not use latest tag: %s uses %s", [resource_name, image])
}

deny contains msg if {
	some image in container_images
	not image_has_explicit_version(image)
	msg := sprintf("container image must use an explicit tag or sha256 digest: %s uses %s", [resource_name, image])
}

# PROD-ADR-0017 retired the postgres-ha/pg-router write/read route on 15432/15433, so
# no NetworkPolicy may open egress to it again: not by its port, not inside an
# endPort range, and not by an all-ports rule to an address outside the
# cluster's pod and service networks.
retired_pg_ports := {15432, 15433}

cluster_cidrs := ["10.42.0.0/16", "10.43.0.0/16"]

deny contains msg if {
	input.kind == "NetworkPolicy"
	some rule in input.spec.egress
	some port in rule.ports
	some retired in retired_pg_ports
	is_number(port.port)
	port.port <= retired
	retired <= object.get(port, "endPort", port.port)
	msg := sprintf("NetworkPolicy must not allow the retired PG HA port %v (PROD-ADR-0017): %s", [retired, resource_name])
}

deny contains msg if {
	input.kind == "NetworkPolicy"
	some rule in input.spec.egress
	count(object.get(rule, "ports", [])) == 0
	reaches_outside_cluster(rule)
	msg := sprintf("NetworkPolicy must not allow all ports outside the cluster, which includes the retired PG HA ports (PROD-ADR-0017): %s", [resource_name])
}

# A port entry without a port opens every port of its protocol (R62-18).
deny contains msg if {
	input.kind == "NetworkPolicy"
	some rule in input.spec.egress
	some port in object.get(rule, "ports", [])
	not port.port
	reaches_outside_cluster(rule)
	msg := sprintf("NetworkPolicy must not allow every %v port outside the cluster, which includes the retired PG HA ports (PROD-ADR-0017): %s", [object.get(port, "protocol", "TCP"), resource_name])
}

reaches_outside_cluster(rule) if count(object.get(rule, "to", [])) == 0

reaches_outside_cluster(rule) if {
	some peer in rule.to
	cidr := peer.ipBlock.cidr
	not inside_cluster(cidr)
}

inside_cluster(cidr) if {
	some network in cluster_cidrs
	net.cidr_contains(network, cidr)
}

# Argo Rollouts rejects a Rollout whose canary analysis step references a
# metric that runs indefinitely, so every template metric sets a count.
deny contains msg if {
	input.kind == "AnalysisTemplate"
	some metric in input.spec.metrics
	not metric.count
	msg := sprintf("AnalysisTemplate metric must set count: %s/%s", [resource_name, metric.name])
}

# A Prometheus result is a number; comparing it with a quoted literal errors on
# every measurement and aborts the Rollout.
deny contains msg if {
	input.kind == "AnalysisTemplate"
	some metric in input.spec.metrics
	some field in ["successCondition", "failureCondition"]
	regex.match(`(==|!=|<|>)\s*"`, metric[field])
	msg := sprintf("AnalysisTemplate %s must compare with a number: %s/%s", [field, resource_name, metric.name])
}

# External Secrets Operator v3.0.0 removed external-secrets.io/v1beta1 CRDs.
deny contains msg if {
	startswith(object.get(input, "apiVersion", ""), "external-secrets.io/v1beta1")
	msg := sprintf("external-secrets.io/v1beta1 was removed in ESO v3.0.0; use external-secrets.io/v1: %s", [resource_name])
}

# Tracked Istio workload policies must use GA v1 APIs.
legacy_istio_apis := {
	"networking.istio.io/v1alpha3",
	"networking.istio.io/v1beta1",
	"security.istio.io/v1beta1",
}

deny contains msg if {
	object.get(input, "apiVersion", "") in legacy_istio_apis
	msg := sprintf("deprecated Istio API %s is not allowed; use GA v1: %s", [input.apiVersion, resource_name])
}

# Cap ReplicaSet/Application history to 1..3 to avoid Kine/SQLite object bloat (POL-0001).
revision_capped_kinds := {"Deployment", "Rollout", "Application"}

valid_revision_limit(limit) if {
	is_number(limit)
	limit >= 1
	limit <= 3
}

deny contains msg if {
	input.kind in revision_capped_kinds
	limit := object.get(object.get(input, "spec", {}), "revisionHistoryLimit", -1)
	not valid_revision_limit(limit)
	msg := sprintf("%s must set spec.revisionHistoryLimit between 1 and 3: %s", [input.kind, resource_name])
}

deny contains msg if {
	input.kind == "ApplicationSet"
	limit := object.get(object.get(object.get(object.get(input, "spec", {}), "template", {}), "spec", {}), "revisionHistoryLimit", -1)
	not valid_revision_limit(limit)
	msg := sprintf("ApplicationSet must set spec.template.spec.revisionHistoryLimit between 1 and 3: %s", [resource_name])
}
