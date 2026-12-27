# Executable proof that every deployment-safety rule still fires. A policy that
# stops matching is a silent loss of coverage, so each rule has both a
# triggering and a non-triggering case.
package main

import rego.v1

test_plaintext_secret_is_denied if {
	count(deny) == 1 with input as {
		"apiVersion": "v1",
		"kind": "Secret",
		"metadata": {"name": "db-credentials"},
	}
}

test_external_secret_is_allowed if {
	count(deny) == 0 with input as {
		"apiVersion": "external-secrets.io/v1",
		"kind": "ExternalSecret",
		"metadata": {"name": "db-credentials"},
	}
}

test_application_create_namespace_is_denied if {
	count(deny) == 1 with input as {
		"kind": "Application",
		"metadata": {"name": "adminer"},
		"spec": {
			"revisionHistoryLimit": 3,
			"syncPolicy": {"syncOptions": ["CreateNamespace=true"]},
		},
	}
}

test_application_without_create_namespace_is_allowed if {
	count(deny) == 0 with input as {
		"kind": "Application",
		"metadata": {"name": "adminer"},
		"spec": {
			"revisionHistoryLimit": 3,
			"syncPolicy": {"syncOptions": ["ServerSideApply=true"]},
		},
	}
}

test_application_set_create_namespace_is_denied if {
	count(deny) == 1 with input as {
		"kind": "ApplicationSet",
		"metadata": {"name": "workloads"},
		"spec": {"template": {"spec": {
			"revisionHistoryLimit": 3,
			"syncPolicy": {"syncOptions": ["CreateNamespace=true"]},
		}}},
	}
}

test_app_project_wildcard_cluster_group_is_denied if {
	count(deny) == 1 with input as {
		"kind": "AppProject",
		"metadata": {"name": "platform"},
		"spec": {"clusterResourceWhitelist": [{"group": "*", "kind": "Namespace"}]},
	}
}

test_app_project_wildcard_namespace_kind_is_denied if {
	count(deny) == 1 with input as {
		"kind": "AppProject",
		"metadata": {"name": "platform"},
		"spec": {"namespaceResourceWhitelist": [{"group": "apps", "kind": "*"}]},
	}
}

test_app_project_explicit_surfaces_are_allowed if {
	count(deny) == 0 with input as {
		"kind": "AppProject",
		"metadata": {"name": "platform"},
		"spec": {"namespaceResourceWhitelist": [{"group": "apps", "kind": "Deployment"}]},
	}
}

test_latest_container_tag_is_denied if {
	count(deny) == 1 with input as {
		"kind": "Deployment",
		"metadata": {"name": "adminer"},
		"spec": {
			"revisionHistoryLimit": 3,
			"template": {"spec": {"containers": [{"image": "adminer:latest"}]}},
		},
	}
}

test_latest_init_container_tag_is_denied if {
	count(deny) == 1 with input as {
		"kind": "Deployment",
		"metadata": {"name": "adminer"},
		"spec": {
			"revisionHistoryLimit": 3,
			"template": {"spec": {"initContainers": [{"image": "busybox:latest"}]}},
		},
	}
}

# The Deployment shape is not assumed: a CronJob nests its pod template deeper,
# and a tag there is the same deployment risk.
test_latest_tag_is_denied_outside_the_deployment_shape if {
	count(deny) == 1 with input as {
		"kind": "CronJob",
		"metadata": {"name": "backup"},
		"spec": {"jobTemplate": {"spec": {"template": {"spec": {"containers": [{"image": "backup:latest"}]}}}}},
	}
}

test_latest_ephemeral_container_tag_is_denied if {
	count(deny) == 1 with input as {
		"kind": "Pod",
		"metadata": {"name": "debug"},
		"spec": {"ephemeralContainers": [{"image": "busybox:latest"}]},
	}
}

test_untagged_container_image_is_denied if {
	count(deny) == 1 with input as {
		"kind": "Deployment",
		"metadata": {"name": "adminer"},
		"spec": {
			"revisionHistoryLimit": 3,
			"template": {"spec": {"containers": [{"image": "registry.local:5000/adminer"}]}},
		},
	}
}

test_empty_container_image_is_denied if {
	count(deny) == 1 with input as {
		"kind": "Deployment",
		"metadata": {"name": "adminer"},
		"spec": {
			"revisionHistoryLimit": 3,
			"template": {"spec": {"containers": [{"image": ""}]}},
		},
	}
}

test_digest_pinned_container_image_is_allowed if {
	count(deny) == 0 with input as {
		"kind": "Deployment",
		"metadata": {"name": "adminer"},
		"spec": {
			"revisionHistoryLimit": 3,
			"template": {"spec": {"containers": [{"image": "adminer@sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"}]}},
		},
	}
}

test_pinned_container_tag_is_allowed if {
	count(deny) == 0 with input as {
		"kind": "Deployment",
		"metadata": {"name": "adminer"},
		"spec": {
			"revisionHistoryLimit": 3,
			"template": {"spec": {"containers": [{"image": "adminer:5.4.1"}]}},
		},
	}
}

test_analysis_metric_without_count_is_denied if {
	count(deny) == 1 with input as {
		"kind": "AnalysisTemplate",
		"metadata": {"name": "adminer-stability"},
		"spec": {"metrics": [{"name": "container-restarts", "interval": "30s"}]},
	}
}

test_analysis_metric_with_count_is_allowed if {
	count(deny) == 0 with input as {
		"kind": "AnalysisTemplate",
		"metadata": {"name": "adminer-stability"},
		"spec": {"metrics": [{"name": "container-restarts", "interval": "30s", "count": 4}]},
	}
}

test_analysis_condition_with_string_literal_is_denied if {
	count(deny) == 2 with input as {
		"kind": "AnalysisTemplate",
		"metadata": {"name": "adminer-stability"},
		"spec": {"metrics": [{
			"name": "container-restarts",
			"count": 4,
			"successCondition": "result[0] == \"0\"",
			"failureCondition": "result[0] != \"0\"",
		}]},
	}
}

test_network_policy_retired_pg_port_is_denied if {
	count(deny) == 1 with input as {
		"kind": "NetworkPolicy",
		"metadata": {"name": "apps-to-pg-router"},
		"spec": {"egress": [{
			"to": [{"ipBlock": {"cidr": "192.168.0.13/32"}}],
			"ports": [{"protocol": "TCP", "port": 15433}],
		}]},
	}
}

test_network_policy_retired_pg_port_inside_a_range_is_denied if {
	# The range covers both retired ports, so each is refused.
	count(deny) == 2 with input as {
		"kind": "NetworkPolicy",
		"metadata": {"name": "range-over-pg"},
		"spec": {"egress": [{
			"to": [{"ipBlock": {"cidr": "192.168.0.13/32"}}],
			"ports": [{"protocol": "TCP", "port": 15000, "endPort": 16000}],
		}]},
	}
}

test_network_policy_all_ports_to_an_external_address_is_denied if {
	count(deny) == 1 with input as {
		"kind": "NetworkPolicy",
		"metadata": {"name": "all-ports-to-host"},
		"spec": {"egress": [{"to": [{"ipBlock": {"cidr": "192.168.0.13/32"}}]}]},
	}
}

test_network_policy_protocol_only_port_to_an_external_address_is_denied if {
	count(deny) == 1 with input as {
		"kind": "NetworkPolicy",
		"metadata": {"name": "tcp-to-host"},
		"spec": {"egress": [{
			"to": [{"ipBlock": {"cidr": "192.168.0.13/32"}}],
			"ports": [{"protocol": "TCP"}],
		}]},
	}
}

test_network_policy_protocol_only_port_without_peer_is_denied if {
	count(deny) == 1 with input as {
		"kind": "NetworkPolicy",
		"metadata": {"name": "tcp-anywhere"},
		"spec": {"egress": [{"ports": [{"protocol": "TCP"}]}]},
	}
}

test_network_policy_protocol_only_port_inside_the_pod_network_is_allowed if {
	count(deny) == 0 with input as {
		"kind": "NetworkPolicy",
		"metadata": {"name": "tcp-pods"},
		"spec": {"egress": [{
			"to": [{"ipBlock": {"cidr": "10.42.0.0/16"}}],
			"ports": [{"protocol": "TCP"}],
		}]},
	}
}

test_network_policy_all_ports_inside_the_pod_network_is_allowed if {
	count(deny) == 0 with input as {
		"kind": "NetworkPolicy",
		"metadata": {"name": "pods"},
		"spec": {"egress": [{"to": [{"ipBlock": {"cidr": "10.42.0.0/16"}}]}]},
	}
}

test_network_policy_range_without_retired_ports_is_allowed if {
	count(deny) == 0 with input as {
		"kind": "NetworkPolicy",
		"metadata": {"name": "range-clear"},
		"spec": {"egress": [{
			"to": [{"ipBlock": {"cidr": "192.168.0.13/32"}}],
			"ports": [{"protocol": "TCP", "port": 26379, "endPort": 26380}],
		}]},
	}
}

test_network_policy_current_port_is_allowed if {
	count(deny) == 0 with input as {
		"kind": "NetworkPolicy",
		"metadata": {"name": "argocd-to-valkey"},
		"spec": {"egress": [{
			"to": [{"ipBlock": {"cidr": "192.168.0.13/32"}}],
			"ports": [{"protocol": "TCP", "port": 26379}],
		}]},
	}
}

test_analysis_condition_with_number_is_allowed if {
	count(deny) == 0 with input as {
		"kind": "AnalysisTemplate",
		"metadata": {"name": "adminer-stability"},
		"spec": {"metrics": [{
			"name": "container-restarts",
			"count": 4,
			"successCondition": "result[0] == 0",
			"failureCondition": "result[0] != 0",
		}]},
	}
}

test_eso_v1beta1_is_denied if {
	count(deny) == 1 with input as {
		"apiVersion": "external-secrets.io/v1beta1",
		"kind": "ExternalSecret",
		"metadata": {"name": "legacy-secret"},
	}
}

test_legacy_istio_api_is_denied if {
	count(deny) == 1 with input as {
		"apiVersion": "networking.istio.io/v1beta1",
		"kind": "VirtualService",
		"metadata": {"name": "legacy-vs"},
	}
}

test_ga_istio_v1_api_is_allowed if {
	count(deny) == 0 with input as {
		"apiVersion": "security.istio.io/v1",
		"kind": "AuthorizationPolicy",
		"metadata": {"name": "deny-all"},
		"spec": {},
	}
}

test_deployment_missing_revision_history_limit_is_denied if {
	count(deny) == 1 with input as {
		"kind": "Deployment",
		"metadata": {"name": "unbounded"},
		"spec": {"template": {"spec": {"containers": [{"image": "nginx:1.27"}]}}},
	}
}

test_rollout_excessive_revision_history_limit_is_denied if {
	count(deny) == 1 with input as {
		"kind": "Rollout",
		"metadata": {"name": "unbounded-rollout"},
		"spec": {
			"revisionHistoryLimit": 10,
			"template": {"spec": {"containers": [{"image": "adminer:6.3.2"}]}},
		},
	}
}

test_application_set_missing_revision_history_limit_is_denied if {
	count(deny) == 1 with input as {
		"kind": "ApplicationSet",
		"metadata": {"name": "workloads"},
		"spec": {"template": {"spec": {"syncPolicy": {"syncOptions": ["ServerSideApply=true"]}}}},
	}
}

test_application_set_with_valid_revision_history_limit_is_allowed if {
	count(deny) == 0 with input as {
		"kind": "ApplicationSet",
		"metadata": {"name": "workloads"},
		"spec": {"template": {"spec": {
			"revisionHistoryLimit": 3,
			"syncPolicy": {"syncOptions": ["ServerSideApply=true"]},
		}}},
	}
}
