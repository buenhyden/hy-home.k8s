#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

fail() {
  echo "[FAIL] $*" >&2
  exit 1
}

require_file() {
  local path="$1"
  [ -f "$path" ] || fail "required file not found: $path"
}

require_pattern() {
  local pattern="$1"
  local path="$2"
  grep -Pq -- "$pattern" "$path" || fail "pattern not found in ${path}: ${pattern}"
}

require_multiline_pattern() {
  local pattern="$1"
  local path="$2"
  grep -Pzoq -- "$pattern" "$path" || fail "multiline pattern not found in ${path}: ${pattern}"
}

echo "[INFO] static contract verification started"

ROOT_APP="$ROOT_DIR/gitops/clusters/local/root-application.yaml"
COREDNS_CUSTOM="$ROOT_DIR/infrastructure/coredns-custom.yaml"
K3D_CONFIG="$ROOT_DIR/infrastructure/k3d/k3d-cluster.yaml"
VAULT_STORE="$ROOT_DIR/gitops/platform/eso/vault-secret-store.yaml"
VAULT_TOKEN_REVIEWER="$ROOT_DIR/gitops/platform/eso/vault-token-reviewer-binding.yaml"
VALKEY_EXTERNAL="$ROOT_DIR/gitops/platform/external-services/valkey-external.yaml"
ARGOCD_VALUES="$ROOT_DIR/infrastructure/argocd/values-local.yaml"
INGRESS_APP="$ROOT_DIR/gitops/apps/root/platform-traefik-app.yaml"
VAULT_POLICY="$ROOT_DIR/infrastructure/vault/policies/eso-read.hcl"
APPPROJECT_APPS="$ROOT_DIR/gitops/clusters/local/appproject-apps.yaml"
APPPROJECT_PLATFORM="$ROOT_DIR/gitops/clusters/local/appproject-platform.yaml"
ROOT_KUSTOMIZATION="$ROOT_DIR/gitops/apps/root/kustomization.yaml"
NAMESPACES_KUSTOMIZATION="$ROOT_DIR/gitops/platform/namespaces/kustomization.yaml"
ROLLOUTS_APP="$ROOT_DIR/gitops/apps/root/platform-rollouts-app.yaml"
ROLLOUTS_NAMESPACE="$ROOT_DIR/gitops/platform/namespaces/namespace-argo-rollouts.yaml"
ARGOCD_NOTIFICATIONS_CM="$ROOT_DIR/gitops/platform/argocd/argocd-notifications-cm.yaml"
ARGOCD_NOTIFICATIONS_SECRET="$ROOT_DIR/gitops/platform/argocd/argocd-notifications-secret.yaml"
ARGOCD_KUSTOMIZATION="$ROOT_DIR/gitops/platform/argocd/kustomization.yaml"
CLUSTER_LOCAL_KUSTOMIZATION="$ROOT_DIR/gitops/clusters/local/kustomization.yaml"
PLATFORM_CLUSTER_CONFIG_APP="$ROOT_DIR/gitops/apps/root/platform-cluster-config-app.yaml"
ESO_EGRESS_NP="$ROOT_DIR/gitops/platform/network-policies/external-secrets-egress-to-vault.yaml"
SAMPLE_EXTERNAL_SECRET="$ROOT_DIR/examples/sample-app/external-secret.yaml"

for file in \
  "$ROOT_APP" \
  "$ROOT_KUSTOMIZATION" \
  "$VAULT_STORE" \
  "$VAULT_TOKEN_REVIEWER" \
  "$VALKEY_EXTERNAL" \
  "$ARGOCD_VALUES" \
  "$INGRESS_APP" \
  "$VAULT_POLICY" \
  "$APPPROJECT_APPS" \
  "$APPPROJECT_PLATFORM" \
  "$NAMESPACES_KUSTOMIZATION" \
  "$ROLLOUTS_APP" \
  "$ROLLOUTS_NAMESPACE" \
  "$ARGOCD_NOTIFICATIONS_CM" \
  "$ARGOCD_NOTIFICATIONS_SECRET" \
  "$ARGOCD_KUSTOMIZATION" \
  "$CLUSTER_LOCAL_KUSTOMIZATION" \
  "$PLATFORM_CLUSTER_CONFIG_APP" \
  "$ESO_EGRESS_NP" \
  "$SAMPLE_EXTERNAL_SECRET"; do
  require_file "$file"
done

echo "[INFO] verify root app source contract"
require_pattern 'path:\s*gitops/apps/root' "$ROOT_APP"
require_pattern 'targetRevision:\s*main' "$ROOT_APP"

echo "[INFO] verify external service contracts"
# External services are reached through host-published addresses (GITOPS-R002),
# never through k3d-hyhome container addresses.
if grep -rPn '(172\.18\.0\.([0-9]|1[0-9])|10\.250\.0\.[0-9]{1,3})(/32)?$' \
  "$ROOT_DIR/gitops/platform/external-services" \
  "$ROOT_DIR/gitops/platform/network-policies"; then
  fail 'external service endpoints and egress must use the host address, not k3d-hyhome container addresses (GITOPS-R002)'
fi
[ ! -e "$ROOT_DIR/gitops/platform/external-services/vault-external.yaml" ] ||
  fail 'vault-external is retired; ESO reaches OpenBao through https://openbao.hy.home.arpa (GITOPS-R005)'
if grep -rn 'name: vault-external' "$ROOT_DIR/gitops" "$ROOT_DIR/examples"; then
  fail 'no manifest may declare the retired vault-external route (GITOPS-R005)'
fi
require_pattern 'server:\s*"https://openbao\.hy\.home\.arpa"' "$VAULT_STORE"
require_pattern 'name:\s*openbao-ca' "$VAULT_STORE"
require_file "$COREDNS_CUSTOM"
require_pattern '192\.168\.0\.13 openbao\.hy\.home\.arpa' "$COREDNS_CUSTOM"
require_pattern 'hostIP:\s*192\.168\.0\.13' "$K3D_CONFIG"
# A mounted ExternalSecret must sync before its consumer; a later wave waits on
# a consumer that cannot become healthy without the Secret.
if grep -lP 'sync-wave:\s*"[1-9]' "$ROOT_DIR"/gitops/platform/{monitoring,kiali}/*externalsecret*.yaml; then
  fail 'ExternalSecrets for Alloy and Kiali must sync before their consumers (wave <= 0)'
fi
# The router Service keeps the MetalLB address the k8s router uses (GITOPS-R019).
require_pattern 'metallb\.io/loadBalancerIPs:\s*10\.250\.0\.240$' "$INGRESS_APP"
# istio-cni must install into the only CNI bin dir the k3s containerd reads.
# The chart's platform profile overrides cniBinDir, so the k3s profile is pinned.
require_pattern '^\s*platform:\s*k3s$' "$ROOT_DIR/gitops/apps/root/platform-istio-cni-app.yaml"
require_pattern 'cniBinDir:\s*[/]var[/]lib/rancher/k3s/data/cni$' "$ROOT_DIR/gitops/apps/root/platform-istio-cni-app.yaml"

echo "[INFO] Vault/ESO local-only, identity, RBAC, and policy contracts are owned by scripts/validate-vault-eso-contracts.py"

require_pattern 'name:\s*valkey-external' "$VALKEY_EXTERNAL"
require_pattern 'name:\s*valkey-external-1' "$VALKEY_EXTERNAL"
require_pattern 'port:\s*6379' "$VALKEY_EXTERNAL"
require_pattern 'port:\s*26379' "$VALKEY_EXTERNAL"
require_pattern '192\.168\.0\.13' "$VALKEY_EXTERNAL"

echo "[INFO] verify ArgoCD host/TLS/ingress contracts"
require_pattern 'domain:\s*argo\.hy-k8s\.home\.arpa' "$ARGOCD_VALUES"
require_pattern 'hosts:\s*$' "$ARGOCD_VALUES"
require_pattern 'argo\.hy-k8s\.home\.arpa' "$ARGOCD_VALUES"
require_pattern 'secretName:\s*argocd-local-tls' "$ARGOCD_VALUES"
# The chart default excludes EndpointSlice, so Git changes under
# platform/external-services never reconcile; the override must stay and keep
# EndpointSlice managed.
require_pattern '^\s*resource\.exclusions:\s*\|' "$ARGOCD_VALUES"
if grep -Pq '^\s*-\s*EndpointSlice\s*$' "$ARGOCD_VALUES"; then
  fail 'Argo CD resource.exclusions must not exclude EndpointSlice (platform/external-services)'
fi
# The API server stores an omitted endpoint condition as `conditions: {}`, so
# a managed EndpointSlice stays OutOfSync unless that field is ignored.
EXTERNAL_SERVICES_APP="$ROOT_DIR/gitops/apps/root/platform-external-services-app.yaml"
require_multiline_pattern 'ignoreDifferences:\n\s+- group: discovery\.k8s\.io\n\s+kind: EndpointSlice\n\s+jqPathExpressions:\n\s+- \.endpoints\[\]\?\.conditions' "$EXTERNAL_SERVICES_APP"

echo "[INFO] verify AppProject wildcard ban and allow-list"
if grep -Pq 'group:\s*"\*"|kind:\s*"\*"' "$APPPROJECT_APPS"; then
  fail 'appproject apps must not contain wildcard namespaceResourceWhitelist'
fi
if grep -Pq 'kind:\s*Namespace' "$APPPROJECT_APPS"; then
  fail 'appproject apps must not allow cluster-scoped Namespace resources'
fi

require_pattern 'kind:\s*Service' "$APPPROJECT_APPS"
require_pattern 'kind:\s*Ingress' "$APPPROJECT_APPS"
require_multiline_pattern 'group:\s*external-secrets\.io\n[[:space:]]+kind:\s*ExternalSecret' "$APPPROJECT_APPS"
for forbidden_apps_kind in \
  Deployment StatefulSet DaemonSet ConfigMap Secret HorizontalPodAutoscaler \
  PodDisruptionBudget ServiceAccount Role RoleBinding NetworkPolicy AnalysisRun; do
  if grep -Pq "kind:\\s*${forbidden_apps_kind}$" "$APPPROJECT_APPS"; then
    fail "appproject apps must not allow unused kind ${forbidden_apps_kind}"
  fi
done

echo "[INFO] verify platform AppProject app-of-apps permission"
require_pattern 'group:\s*argoproj\.io' "$APPPROJECT_PLATFORM"
require_pattern 'kind:\s*Application' "$APPPROJECT_PLATFORM"
require_pattern 'kind:\s*ApplicationSet' "$APPPROJECT_PLATFORM"
require_pattern 'kind:\s*AppProject' "$APPPROJECT_PLATFORM"

echo "[INFO] verify apps AppProject Rollout permission"
APPPROJECT_APPS="$ROOT_DIR/gitops/clusters/local/appproject-apps.yaml"
require_pattern 'kind:\s*Rollout' "$APPPROJECT_APPS"

echo "[INFO] verify platform AppProject apps namespace destination"
require_pattern 'namespace:\s*apps' "$APPPROJECT_PLATFORM"

echo "[INFO] verify cluster-local GitOps ownership contract"
CREATE_NAMESPACE_FINDINGS="$(find "$ROOT_DIR/gitops" -type f -name '*.yaml' -exec grep -H 'CreateNamespace=true' {} + || true)"
if [[ -n "$CREATE_NAMESPACE_FINDINGS" ]]; then
  fail 'GitOps YAML must not use CreateNamespace=true after namespace ownership hardening'
fi
require_pattern 'platform-cluster-config-app\.yaml' "$ROOT_KUSTOMIZATION"
require_pattern 'name:\s*platform-cluster-config' "$PLATFORM_CLUSTER_CONFIG_APP"
require_pattern 'path:\s*gitops/clusters/local' "$PLATFORM_CLUSTER_CONFIG_APP"
require_pattern 'root-application\.yaml' "$CLUSTER_LOCAL_KUSTOMIZATION"
require_pattern 'appproject-platform\.yaml' "$CLUSTER_LOCAL_KUSTOMIZATION"
require_pattern 'appproject-apps\.yaml' "$CLUSTER_LOCAL_KUSTOMIZATION"
require_pattern 'applicationset-apps\.yaml' "$CLUSTER_LOCAL_KUSTOMIZATION"

echo "[INFO] verify platform AppProject new component contracts"
require_pattern 'https://charts\.jetstack\.io' "$APPPROJECT_PLATFORM"
require_pattern 'https://kubernetes-sigs\.github\.io/headlamp/' "$APPPROJECT_PLATFORM"
require_pattern 'https://blob\.istio\.io/istio-release/charts' "$APPPROJECT_PLATFORM"
require_pattern 'https://kiali\.org/helm-charts' "$APPPROJECT_PLATFORM"
require_pattern 'https://argoproj\.github\.io/argo-helm' "$APPPROJECT_PLATFORM"
require_pattern 'namespace:\s*cert-manager' "$APPPROJECT_PLATFORM"
require_pattern 'namespace:\s*istio-system' "$APPPROJECT_PLATFORM"
require_pattern 'namespace:\s*argo-rollouts' "$APPPROJECT_PLATFORM"
require_pattern 'kind:\s*ClusterIssuer' "$APPPROJECT_PLATFORM"

echo "[INFO] verify Argo Rollouts platform contracts"
require_pattern 'platform-rollouts-app\.yaml' "$ROOT_KUSTOMIZATION"
require_pattern 'namespace-argo-rollouts\.yaml' "$NAMESPACES_KUSTOMIZATION"
require_pattern 'name:\s*argo-rollouts' "$ROLLOUTS_NAMESPACE"
require_pattern 'name:\s*platform-rollouts' "$ROLLOUTS_APP"
require_pattern 'repoURL:\s*https://argoproj\.github\.io/argo-helm' "$ROLLOUTS_APP"
require_pattern 'chart:\s*argo-rollouts' "$ROLLOUTS_APP"
require_pattern 'targetRevision:\s*2\.44\.2$' "$ROLLOUTS_APP"
require_pattern 'readOnlyRootFilesystem:\s*true$' "$ROLLOUTS_APP"
require_pattern 'namespace:\s*argo-rollouts' "$ROLLOUTS_APP"
require_pattern 'rollouts\.hy-k8s\.home\.arpa' "$ROLLOUTS_APP"
require_pattern 'secretName:\s*rollouts-dashboard-tls' "$ROLLOUTS_APP"
# Rollouts events go through the Rollouts controller's own notification
# engine (ROLLOUT-R007); ArgoCD Notifications evaluates Applications only.
ROLLOUTS_NOTIFICATION_SECRET="$ROOT_DIR/gitops/platform/eso/rollouts-notification-secret.yaml"
require_file "$ROLLOUTS_NOTIFICATION_SECRET"
require_multiline_pattern "notifiers:\\n[[:space:]]+service\\.slack:\\s*\\|\\n[[:space:]]+token:\\s*\\\$slack-token" "$ROLLOUTS_APP"
require_multiline_pattern 'subscriptions:\n([[:space:]].*\n)*[[:space:]]+-\s*slack:hy-home-alerts' "$ROLLOUTS_APP"
require_pattern '-\s*on-rollout-completed' "$ROLLOUTS_APP"
require_pattern '-\s*on-rollout-aborted' "$ROLLOUTS_APP"
# The controller ships no built-in triggers or templates; without these keys it sends nothing.
for key in trigger.on-rollout-completed trigger.on-rollout-aborted template.rollout-completed template.rollout-aborted; do
  require_pattern "^\\s*${key//./\\.}:\\s*\\|" "$ROLLOUTS_APP"
done
require_pattern 'rollouts-notification-secret\.yaml' "$ROOT_DIR/gitops/platform/eso/kustomization.yaml"
require_pattern 'kind:\s*ExternalSecret' "$ROLLOUTS_NOTIFICATION_SECRET"
require_pattern 'namespace:\s*argo-rollouts' "$ROLLOUTS_NOTIFICATION_SECRET"
require_pattern 'name:\s*vault-backend' "$ROLLOUTS_NOTIFICATION_SECRET"
require_pattern 'name:\s*argo-rollouts-notification-secret' "$ROLLOUTS_NOTIFICATION_SECRET"
require_pattern 'app\.kubernetes\.io/component:\s*rollouts-controller' "$ROLLOUTS_NOTIFICATION_SECRET"
require_pattern 'secretKey:\s*slack-token' "$ROLLOUTS_NOTIFICATION_SECRET"
require_pattern 'key:\s*platform/notifications' "$ROLLOUTS_NOTIFICATION_SECRET"
require_pattern 'property:\s*slack_token' "$ROLLOUTS_NOTIFICATION_SECRET"

# No workload reads postgres-app-secret and OpenBao has no platform/postgres-app
# entry (hy-home.docker RUN-0096 adds the KV only when an app uses it). Restore it with a consumer.
[ ! -e "$ROOT_DIR/gitops/platform/eso/postgres-app-secret.yaml" ] ||
  fail 'postgres-app-secret is not deployed until a workload consumes it'

echo "[INFO] verify ArgoCD Notifications Slack contracts"
require_multiline_pattern 'notifications:\n([[:space:]].*\n)*[[:space:]]+enabled:\s*true' "$ARGOCD_VALUES"
require_pattern 'argocd-notifications-cm\.yaml' "$ARGOCD_KUSTOMIZATION"
require_pattern 'argocd-notifications-secret\.yaml' "$ARGOCD_KUSTOMIZATION"
require_pattern 'name:\s*argocd-notifications-cm' "$ARGOCD_NOTIFICATIONS_CM"
require_pattern 'service\.slack:' "$ARGOCD_NOTIFICATIONS_CM"
require_pattern "token:\\s*\\\$slack-token" "$ARGOCD_NOTIFICATIONS_CM"
require_pattern 'template\.app-health-degraded:' "$ARGOCD_NOTIFICATIONS_CM"
require_pattern 'template\.app-sync-failed:' "$ARGOCD_NOTIFICATIONS_CM"
# The ArgoCD controller never evaluates Rollout objects, so rollout-* keys here are dead.
! grep -Pq '^\s*(template|trigger)\.(on-)?rollout-' "$ARGOCD_NOTIFICATIONS_CM" ||
  fail 'rollout-* notifications belong to the Rollouts notification engine, not argocd-notifications-cm'
require_pattern 'trigger\.on-health-degraded:' "$ARGOCD_NOTIFICATIONS_CM"
require_pattern 'trigger\.on-sync-failed:' "$ARGOCD_NOTIFICATIONS_CM"
require_pattern 'defaultTriggers:' "$ARGOCD_NOTIFICATIONS_CM"
# A trigger without a recipient sends nothing, so the subscription is part of the contract.
require_multiline_pattern 'subscriptions:\s*\|\n([[:space:]].*\n)*[[:space:]]+-\s*slack:hy-home-alerts' "$ARGOCD_NOTIFICATIONS_CM"
require_pattern 'kind:\s*ExternalSecret' "$ARGOCD_NOTIFICATIONS_SECRET"
require_pattern 'kind:\s*ClusterSecretStore' "$ARGOCD_NOTIFICATIONS_SECRET"
require_pattern 'name:\s*vault-backend' "$ARGOCD_NOTIFICATIONS_SECRET"
require_pattern 'name:\s*argocd-notifications-secret' "$ARGOCD_NOTIFICATIONS_SECRET"
require_pattern 'secretKey:\s*slack-token' "$ARGOCD_NOTIFICATIONS_SECRET"
require_pattern 'key:\s*platform/notifications' "$ARGOCD_NOTIFICATIONS_SECRET"
require_pattern 'property:\s*slack_token' "$ARGOCD_NOTIFICATIONS_SECRET"

echo "[INFO] verify observability external service contracts"
TEMPO_EXTERNAL="$ROOT_DIR/gitops/platform/external-services/tempo-external.yaml"
ALLOY_EXTERNAL="$ROOT_DIR/gitops/platform/external-services/alloy-external.yaml"

for file in \
  "$TEMPO_EXTERNAL" \
  "$ALLOY_EXTERNAL"; do
  require_file "$file"
done

require_pattern 'name:\s*tempo-external' "$TEMPO_EXTERNAL"
require_pattern 'port:\s*3200' "$TEMPO_EXTERNAL"
require_pattern '192\.168\.0\.13' "$TEMPO_EXTERNAL"

# Traces and logs leave the cluster only through the authenticated HOME
# receiver (OBSERV-R003); the anonymous OTLP ports and the Loki push are retired.
require_pattern 'name:\s*alloy-external' "$ALLOY_EXTERNAL"
require_pattern 'name:\s*http-otlp-auth' "$ALLOY_EXTERNAL"
require_pattern 'port:\s*4322' "$ALLOY_EXTERNAL"
require_pattern '192\.168\.0\.13' "$ALLOY_EXTERNAL"
if grep -Pq 'port:\s*(4317|4318)\b' "$ALLOY_EXTERNAL"; then
  fail 'alloy-external carries only the authenticated 4322 receiver (OBSERV-R003)'
fi
[ ! -e "$ROOT_DIR/gitops/platform/external-services/loki-external.yaml" ] ||
  fail 'loki-external is retired; logs go to the authenticated OTLP receiver (OBSERV-R003)'
if grep -rn 'loki-external' "$ROOT_DIR/gitops" "$ROOT_DIR/infrastructure" "$ROOT_DIR/examples"; then
  fail 'no consumer may name the retired loki-external route (OBSERV-R003)'
fi

# Prometheus API and Grafana are reached by name through the external Traefik
# (OBSERV-R002, MESH-R020, MESH-R021, ROLLOUT-R010): no in-cluster Service for them, and every client uses HTTPS.
for retired in prometheus-external grafana-external; do
  [ ! -e "$ROOT_DIR/gitops/platform/external-services/${retired}.yaml" ] ||
    fail "${retired} is retired; clients call the external Traefik by name (OBSERV-R002, MESH-R020, MESH-R021, ROLLOUT-R010)"
done
if grep -rn 'prometheus-external\|grafana-external' "$ROOT_DIR/gitops" "$ROOT_DIR/examples"; then
  fail 'Prometheus and Grafana clients must use https://prometheus.hy.home.arpa and https://grafana.hy.home.arpa (OBSERV-R002, MESH-R020, MESH-R021, ROLLOUT-R010)'
fi
for host in prometheus grafana; do
  require_pattern "192\\.168\\.0\\.13 ${host}\\.hy\\.home\\.arpa" "$COREDNS_CUSTOM"
done
# REQ-0004-IF-0002: text the Wiki reads must not present the retired PostgreSQL
# route (GITOPS-R002) as an endpoint.
if grep -rnE '192\.168\.0\.13:1543[23]' "$ROOT_DIR/README.md" "$ROOT_DIR/gitops" "$ROOT_DIR/infrastructure" \
  "$ROOT_DIR/examples" "$ROOT_DIR/docs/00.workspace" "$ROOT_DIR/docs/01.requirements" \
  "$ROOT_DIR/docs/05.operations" "$ROOT_DIR/docs/90.references"; then
  fail 'the retired PostgreSQL route must not be presented as an endpoint (GITOPS-R002)'
fi
# GITOPS-R022 pins the enforced pod-security version to the cluster's minor.
K8S_MINOR="$(grep -oP '^image: rancher/k3s:\Kv1\.[0-9]+' "$ROOT_DIR/infrastructure/k3d/k3d-cluster.yaml")"
if grep -rhoP 'enforce-version: \K\S+' "$ROOT_DIR/gitops/platform/namespaces" | grep -vxF "$K8S_MINOR"; then
  fail "pod-security enforce-version must match the cluster minor $K8S_MINOR (GITOPS-R022)"
fi
KIALI_APP="$ROOT_DIR/gitops/apps/root/platform-kiali-app.yaml"
require_pattern 'url:\s*"https://prometheus\.hy\.home\.arpa"' "$KIALI_APP"
require_pattern 'password:\s*secret:kiali-prometheus-auth:password' "$KIALI_APP"
require_pattern 'internal_url:\s*"https://grafana\.hy\.home\.arpa"' "$KIALI_APP"
# Upstream deprecated these names; the current ones are internal_url and external_url.
if grep -qE '^\s+in_cluster_url:' "$KIALI_APP"; then
  fail 'Kiali must use internal_url instead of the deprecated in_cluster_url'
fi
require_pattern 'token:\s*secret:kiali-grafana-auth:token' "$KIALI_APP"
# MESH-R022: Kiali trusts the gateway CA only through this ConfigMap.
require_multiline_pattern 'create configmap kiali-cabundle \\\n\s+--from-file=additional-ca-bundle\.pem=' "$ROOT_DIR/infrastructure/bootstrap-local.sh"
# The gateway serves Basic Auth only under /api/v1/; Kiali's default probe
# (/-/healthy) is sent to the login page and keeps its metrics disabled.
require_pattern 'health_check_url:\s*"https://prometheus\.hy\.home\.arpa/api/v1/' "$KIALI_APP"
# Server-side apply leaves ESO-defaulted fields in the live ExternalSecret;
# only a server-side diff treats them as in sync.
require_pattern 'compare-options:\s*ServerSideDiff=true' "$ROOT_DIR/gitops/apps/root/platform-monitoring-app.yaml"
require_pattern 'key:\s*platform/grafana-api' "$ROOT_DIR/gitops/platform/kiali/kiali-grafana-auth-externalsecret.yaml"
require_pattern 'name:\s*kiali-prometheus-auth' "$ROOT_DIR/gitops/platform/kiali/kiali-prometheus-auth-externalsecret.yaml"
require_pattern 'name:\s*prometheus-api-auth' "$ROOT_DIR/gitops/platform/monitoring/prometheus-api-auth-externalsecret.yaml"
require_pattern 'authorization:' "$ROOT_DIR/gitops/platform/eso/prometheus-api-auth-secret.yaml"
require_pattern 'value:\s*/etc/ssl/certs:/etc/hy-home-ca' "$ROLLOUTS_APP"
for template in "$ROOT_DIR/gitops/workloads/adminer/analysis-template.yaml" "$ROOT_DIR/examples/sample-app/analysis-template.yaml"; do
  require_pattern 'address:\s*https://prometheus\.hy\.home\.arpa' "$template"
  require_pattern 'name:\s*prometheus-api-auth' "$template"
done

echo "[INFO] verify ClusterIssuer source"
CLUSTER_ISSUER="$ROOT_DIR/gitops/platform/cert-manager/cluster-issuer-mkcert.yaml"
require_file "$CLUSTER_ISSUER"
require_pattern 'name:\s*mkcert-ca-issuer' "$CLUSTER_ISSUER"
require_pattern 'secretName:\s*mkcert-root-ca' "$CLUSTER_ISSUER"

echo "[INFO] verify Kiali egress NetworkPolicy"
KIALI_NP="$ROOT_DIR/gitops/platform/network-policies/kiali-egress-to-observability.yaml"
require_file "$KIALI_NP"
require_pattern '192\.168\.0\.13/32' "$KIALI_NP"
for port in 443 3200; do
  require_pattern "port:\\s*${port}" "$KIALI_NP"
done

echo "[INFO] verify adminer workload contracts"
ADMINER_ROLLOUT="$ROOT_DIR/gitops/workloads/adminer/rollout.yaml"
ADMINER_SERVICE="$ROOT_DIR/gitops/workloads/adminer/service.yaml"
ADMINER_INGRESS="$ROOT_DIR/gitops/workloads/adminer/ingress.yaml"
ADMINER_PA="$ROOT_DIR/gitops/workloads/adminer/peer-authentication.yaml"
ADMINER_AT="$ROOT_DIR/gitops/workloads/adminer/analysis-template.yaml"
ADMINER_VS="$ROOT_DIR/gitops/workloads/adminer/virtual-service.yaml"
ADMINER_DR="$ROOT_DIR/gitops/workloads/adminer/destination-rule.yaml"

for file in "$ADMINER_ROLLOUT" "$ADMINER_SERVICE" "$ADMINER_INGRESS" "$ADMINER_PA" "$ADMINER_AT" "$ADMINER_VS" "$ADMINER_DR"; do
  require_file "$file"
done

require_pattern 'kind:\s*Rollout' "$ADMINER_ROLLOUT"
require_pattern 'image:\s*adminer:' "$ADMINER_ROLLOUT"
require_pattern 'templateName:\s*adminer-stability' "$ADMINER_ROLLOUT"
require_pattern 'stableService:\s*adminer-stable' "$ADMINER_ROLLOUT"
require_pattern 'canaryService:\s*adminer-canary' "$ADMINER_ROLLOUT"
require_pattern 'host:\s*adminer\.hy-k8s\.home\.arpa' "$ADMINER_INGRESS"
require_pattern 'mode:\s*STRICT' "$ADMINER_PA"
require_pattern 'name:\s*adminer-stability' "$ADMINER_AT"
require_pattern 'kind:\s*VirtualService' "$ADMINER_VS"
require_pattern 'host:\s*adminer-stable' "$ADMINER_VS"
require_pattern 'kind:\s*DestinationRule' "$ADMINER_DR"

echo "[INFO] verify apps namespace NetworkPolicy"
APPS_NP="$ROOT_DIR/gitops/platform/network-policies/apps-egress.yaml"
require_file "$APPS_NP"
# Sidecar traces go to the in-cluster Alloy, never to the host address.
require_multiline_pattern 'kubernetes\.io/metadata\.name:\s*monitoring\n\s+podSelector:\n\s+matchLabels:\n\s+app\.kubernetes\.io/name:\s*alloy-k8s-logs\n\s+ports:\n\s+- protocol: TCP\n\s+port:\s*4317' "$APPS_NP"
if grep -Pq '192\.168\.0\.13' "$APPS_NP"; then
  fail 'apps egress must not reach the host address; traces go through the in-cluster Alloy (OBSERV-R003)'
fi

echo "[INFO] verify monitoring namespace NetworkPolicy"
MONITORING_NP="$ROOT_DIR/gitops/platform/network-policies/monitoring-egress.yaml"
require_file "$MONITORING_NP"
require_pattern '192\.168\.0\.13/32' "$MONITORING_NP"
require_pattern 'port:\s*4322' "$MONITORING_NP"
require_pattern 'port:\s*443' "$MONITORING_NP"
if grep -Pq 'port:\s*3100\b' "$MONITORING_NP"; then
  fail 'monitoring egress to the Loki push port is retired (OBSERV-R003)'
fi

# In-cluster telemetry collection (OBSERV-R002): the in-cluster Alloy remote-writes
# k8s metrics to the external Prometheus instead of relying on NodePort scrapes.
ALLOY_K8S="$ROOT_DIR/gitops/platform/monitoring/alloy-k8s-logs.yaml"
require_pattern 'prometheus\.remote_write "external_prometheus"' "$ALLOY_K8S"
require_pattern 'url = "https://prometheus\.hy\.home\.arpa/api/v1/write"' "$ALLOY_K8S"
require_pattern 'password_file = "/etc/prometheus-api/password"' "$ALLOY_K8S"
require_pattern 'ca_file = "/etc/hy-home-ca/ca.crt"' "$ALLOY_K8S"
require_pattern 'cluster = "k3d-hyhome"' "$ALLOY_K8S"
for job in kubernetes-pods kubelet cadvisor; do
  require_pattern "job_name\s*=\s*\"${job}\"" "$ALLOY_K8S"
done
# Alloy does not reload its mounted config, so the pod template carries the
# config checksum: a config change must change it, which rolls the pod.
python3 - "$ALLOY_K8S" <<'PY' || fail 'alloy-k8s-logs checksum/config must equal the sha256 of config.alloy'
import hashlib, sys, yaml
docs = [d for d in yaml.safe_load_all(open(sys.argv[1], encoding="utf-8")) if d]
config = next(d for d in docs if d["kind"] == "ConfigMap")["data"]["config.alloy"]
pod = next(d for d in docs if d["kind"] == "Deployment")["spec"]["template"]["metadata"]
sys.exit(pod.get("annotations", {}).get("checksum/config") != hashlib.sha256(config.encode()).hexdigest())
PY
# Traces and logs: the in-cluster Alloy exports both over OTLP/HTTP with a
# bearer token read from the ESO-managed Secret (OBSERV-R003).
require_pattern 'otelcol\.receiver\.otlp "istio"' "$ALLOY_K8S"
require_pattern 'endpoint = "0\.0\.0\.0:4317"' "$ALLOY_K8S"
require_pattern 'endpoint = "http://alloy-external\.platform\.svc\.cluster\.local:4322"' "$ALLOY_K8S"
require_pattern 'auth\s*= otelcol\.auth\.bearer\.home\.handler' "$ALLOY_K8S"
require_multiline_pattern 'filename\s*= "/etc/k8s-otlp/token"\n\s+is_secret\s*= true' "$ALLOY_K8S"
require_pattern 'secretName:\s*k8s-otlp-token' "$ALLOY_K8S"
require_pattern 'mountPath:\s*/etc/k8s-otlp' "$ALLOY_K8S"
require_pattern 'name:\s*alloy-k8s-otlp' "$ALLOY_K8S"
for receiver in pods events; do
  require_pattern "otelcol\\.receiver\\.loki \"${receiver}\"" "$ALLOY_K8S"
done
if grep -Pq 'loki\.write\s' "$ALLOY_K8S"; then
  fail 'logs leave through the authenticated OTLP exporter, not a Loki push (OBSERV-R003)'
fi
K8S_OTLP_SECRET="$ROOT_DIR/gitops/platform/monitoring/k8s-otlp-token-externalsecret.yaml"
require_file "$K8S_OTLP_SECRET"
require_pattern 'k8s-otlp-token-externalsecret\.yaml' "$ROOT_DIR/gitops/platform/monitoring/kustomization.yaml"
require_pattern 'name:\s*vault-backend' "$K8S_OTLP_SECRET"
require_pattern 'key:\s*platform/k8s-otlp' "$K8S_OTLP_SECRET"
require_pattern 'property:\s*token' "$K8S_OTLP_SECRET"
# Istio sidecars send traces over OTLP gRPC to the in-cluster Alloy Service
# (OBSERV-R003); the injected namespaces must reach it.
ISTIOD_APP="$ROOT_DIR/gitops/apps/root/platform-istiod-app.yaml"
require_pattern 'service:\s*alloy-k8s-otlp\.monitoring\.svc\.cluster\.local' "$ISTIOD_APP"
# Setting defaultProviders replaces the chart's {metrics: [prometheus]};
# without it istiod builds no stats filter and istio_requests_total vanishes.
require_multiline_pattern 'defaultProviders:\n\s+metrics:\n\s+- prometheus\n\s+tracing:\n\s+- otel-tracing' "$ISTIOD_APP"
# kube-state-metrics labels name the object it describes; without
# honor_labels the target's namespace wins and namespace="apps" matches nothing.
require_multiline_pattern 'prometheus\.scrape "kube_state_metrics" \{[^}]*honor_labels\s*=\s*true' "$ALLOY_K8S"
# The metrics NodePorts for the retired static scrape stay removed; only
# the ingress controller keeps fixed NodePorts (router, GITOPS-R008).
if grep -rlP '^\s*type:\s*NodePort\b' "$ROOT_DIR/gitops/platform"; then
  fail 'metrics NodePort Services are retired; the in-cluster Alloy scrapes pods directly (OBSERV-R002)'
fi

echo "[INFO] verify external-secrets egress NetworkPolicy"
require_pattern '192\.168\.0\.13/32' "$ESO_EGRESS_NP"
require_pattern 'port:\s*443' "$ESO_EGRESS_NP"
require_multiline_pattern 'kubernetes\.io/metadata\.name:\s*kube-system\n([[:space:]].*\n)*[[:space:]]+k8s-app:\s*kube-dns' "$ESO_EGRESS_NP"
require_pattern 'port:\s*53' "$ESO_EGRESS_NP"
require_pattern '10\.250\.0\.0/24' "$ESO_EGRESS_NP"
require_pattern 'port:\s*6443' "$ESO_EGRESS_NP"

echo "[INFO] verify sample app ExternalSecret contract"
require_pattern 'kind:\s*ExternalSecret' "$SAMPLE_EXTERNAL_SECRET"
require_pattern 'key:\s*apps/<appname>/config' "$SAMPLE_EXTERNAL_SECRET"
if grep -Pq 'key:\s*secret/apps/<appname>/config' "$SAMPLE_EXTERNAL_SECRET"; then
  fail 'sample ExternalSecret remoteRef.key must omit ClusterSecretStore mount prefix'
fi

# k8s router contract (GITOPS-R008): the k3d serverlb binds only the dedicated
# host address and forwards to the ingress controller's fixed NodePorts, which
# with the apex routes and Service shape are checked by
# scripts/validation/platform/ingress.py; k8s hosts live under hy-k8s.home.arpa.
K3D_CONFIG="$ROOT_DIR/infrastructure/k3d/k3d-cluster.yaml"
require_pattern "port:\s*'?192\.168\.0\.14:80:30080'?" "$K3D_CONFIG"
require_pattern "port:\s*'?192\.168\.0\.14:443:30443'?" "$K3D_CONFIG"
if grep -Pq "port:\s*'?(80|443):(80|443)'?\s*$" "$K3D_CONFIG"; then
  fail 'k3d serverlb must not bind host 80/443 on every address (GITOPS-R008)'
fi
require_pattern '^\s*-\s*platform-ingress-routes-app\.yaml' "$ROOT_KUSTOMIZATION"
if grep -rPq '(argo|argocd|kiali|headlamp|rollouts|adminer)\.hy\.home\.arpa' \
  "$ROOT_DIR/gitops" "$ROOT_DIR/infrastructure" "$ROOT_DIR/examples"; then
  fail 'k8s hosts must use hy-k8s.home.arpa, not hy.home.arpa (GITOPS-R008)'
fi

# Argo CD does not wait for Application health, so an injected
# Deployment can start before istiod; the bootstrap restarts it once istiod
# is available.
require_pattern '^ensure_injected_sidecars\(\)' "$ROOT_DIR/infrastructure/bootstrap-local.sh"
require_pattern '^echo "\[10\.5/11\] ' "$ROOT_DIR/infrastructure/bootstrap-local.sh"

echo "[INFO] verify k3s control-plane isolation and platform resource contracts"
require_pattern 'arg:\s*--node-taint=node-role\.kubernetes\.io/control-plane=true:NoSchedule$' "$K3D_CONFIG"
require_pattern 'arg:\s*--disable=local-storage$' "$K3D_CONFIG"
require_pattern 'arg:\s*--kubelet-arg=image-gc-high-threshold=70$' "$K3D_CONFIG"
require_pattern 'arg:\s*--kubelet-arg=image-gc-low-threshold=60$' "$K3D_CONFIG"
require_pattern '^\s*timeout\.reconciliation:\s*180s$' "$ROOT_DIR/infrastructure/argocd/values-local.yaml"
for component in server notifications controller repoServer applicationSet; do
  require_multiline_pattern "(?:^|\n)${component}:\n(?:  .*\n)*?  resources:\n    requests:\n" "$ROOT_DIR/infrastructure/argocd/values-local.yaml"
done
# Host stalls restarted working Argo CD and MetalLB pods (inc-2026-0002).
for component in server repoServer; do
  require_multiline_pattern "(?:^|\n)${component}:\n(?:  .*\n)*?  livenessProbe:\n    timeoutSeconds: 5\n    failureThreshold: 12\n  \w" "$ROOT_DIR/infrastructure/argocd/values-local.yaml"
done
for metallb_component in controller speaker; do
  for metallb_doc in infrastructure/bootstrap-local.sh docs/05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md; do
    require_pattern "--set ${metallb_component}\\.livenessProbe\\.timeoutSeconds=5 " "$ROOT_DIR/${metallb_doc}"
    require_pattern "--set ${metallb_component}\\.livenessProbe\\.failureThreshold=12 " "$ROOT_DIR/${metallb_doc}"
  done
done
# The runbook repeats the chart pin that bootstrap-local.sh owns.
argocd_chart="$(grep -Po '^  --version \K10\.[0-9.]+(?= \\$)' "$ROOT_DIR/infrastructure/bootstrap-local.sh")" || fail "Argo CD chart pin not found in bootstrap-local.sh"
argocd_runbook_charts="$(grep -Po 'argo/argo-cd --version \K[0-9.]+' "$ROOT_DIR/docs/05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md" | sort -u || true)"
[ "$argocd_runbook_charts" = "$argocd_chart" ] || fail "RUN-0001 Argo CD chart (${argocd_runbook_charts}) differs from bootstrap-local.sh (${argocd_chart})"
require_pattern '--set frrk8s\.enabled=false' "$ROOT_DIR/infrastructure/bootstrap-local.sh"
require_pattern '--set speaker\.frr\.enabled=false' "$ROOT_DIR/infrastructure/bootstrap-local.sh"
for app_file in \
  "$ROOT_DIR/gitops/apps/root/platform-cert-manager-app.yaml" \
  "$ROOT_DIR/gitops/apps/root/platform-external-secrets-operator-app.yaml" \
  "$ROOT_DIR/gitops/apps/root/platform-traefik-app.yaml" \
  "$ROOT_DIR/gitops/apps/root/platform-istio-cni-app.yaml" \
  "$ROOT_DIR/gitops/apps/root/platform-kiali-app.yaml"; do
  require_pattern '^\s+resources:$' "$app_file"
  require_pattern '^\s+limits:$' "$app_file"
done

echo "[INFO] verify PSA enforce, expanded NetworkPolicies, apps guardrails, and PriorityClasses"
for ns_file in \
  "$ROOT_DIR/gitops/platform/namespaces/namespace-apps.yaml" \
  "$ROOT_DIR/gitops/platform/namespaces/namespace-traefik.yaml" \
  "$ROOT_DIR/gitops/platform/namespaces/namespace-argo-rollouts.yaml" \
  "$ROOT_DIR/gitops/platform/namespaces/namespace-cert-manager.yaml" \
  "$ROOT_DIR/gitops/platform/namespaces/namespace-external-secrets.yaml" \
  "$ROOT_DIR/gitops/platform/namespaces/namespace-headlamp.yaml"; do
  require_pattern 'pod-security\.kubernetes\.io/enforce:\s*restricted$' "$ns_file"
  require_pattern "pod-security\\.kubernetes\\.io/enforce-version:\\s*${K8S_MINOR}$" "$ns_file"
done
if grep -Pq 'pod-security\.kubernetes\.io/enforce:' "$ROOT_DIR/gitops/platform/namespaces/namespace-argocd.yaml"; then
  fail 'argocd namespace must not enforce PSA to avoid self-lockout (POL-0001 GITOPS-R022)'
fi

TRAEFIK_NP="$ROOT_DIR/gitops/platform/network-policies/traefik-egress.yaml"
CERTMGR_NP="$ROOT_DIR/gitops/platform/network-policies/cert-manager-egress.yaml"
ROLLOUTS_NP="$ROOT_DIR/gitops/platform/network-policies/argo-rollouts-egress.yaml"
HEADLAMP_NP="$ROOT_DIR/gitops/platform/network-policies/headlamp-egress.yaml"
for np_file in "$TRAEFIK_NP" "$CERTMGR_NP" "$ROLLOUTS_NP" "$HEADLAMP_NP"; do
  require_file "$np_file"
  require_pattern '10\.250\.0\.0/24' "$np_file"
  require_pattern 'port:\s*6443' "$np_file"
  require_pattern 'port:\s*53' "$np_file"
done
require_pattern 'port:\s*4317' "$TRAEFIK_NP"
require_pattern 'port:\s*15012' "$TRAEFIK_NP"
if grep -Pq '0\.0\.0\.0/0' "$CERTMGR_NP"; then
  fail 'cert-manager egress must not allow public internet ACME egress (uses local mkcert-root-ca)'
fi
require_pattern '192\.168\.0\.13/32' "$ROLLOUTS_NP"
require_pattern 'port:\s*443' "$ROLLOUTS_NP"

require_file "$ROOT_DIR/gitops/platform/namespaces/apps-limit-range.yaml"
require_file "$ROOT_DIR/gitops/platform/namespaces/apps-resource-quota.yaml"
require_file "$ROOT_DIR/gitops/platform/namespaces/priority-classes.yaml"
for pc_name in platform-critical platform-standard apps-default; do
  require_pattern "name:\\s*${pc_name}$" "$ROOT_DIR/gitops/platform/namespaces/priority-classes.yaml"
done
for wl_kind in PriorityClass LimitRange ResourceQuota; do
  require_pattern "kind:\\s*${wl_kind}$" "$APPPROJECT_PLATFORM"
done
require_multiline_pattern 'limits:\n\s+cpu:\s*500m\n\s+memory:\s*512Mi' "$KIALI_APP"

echo "[INFO] verify Istio sidecar right-sizing, PriorityClass assignments, and Traefik telemetry"
require_pattern 'priorityClassName:\s*platform-critical$' "$ISTIOD_APP"
require_multiline_pattern 'proxy:\n\s+resources:\n\s+requests:\n\s+cpu:\s*25m\n\s+memory:\s*64Mi\n\s+limits:\n\s+cpu:\s*500m\n\s+memory:\s*256Mi' "$ISTIOD_APP"
TRAEFIK_APP="$ROOT_DIR/gitops/apps/root/platform-traefik-app.yaml"
require_pattern 'checkNewVersion:\s*false$' "$TRAEFIK_APP"
require_pattern 'sendAnonymousUsage:\s*false$' "$TRAEFIK_APP"
for crit_file in \
  "$TRAEFIK_APP" \
  "$ROOT_DIR/gitops/apps/root/platform-cert-manager-app.yaml" \
  "$ROOT_DIR/gitops/apps/root/platform-external-secrets-operator-app.yaml"; do
  require_pattern 'priorityClassName:\s*platform-critical$' "$crit_file"
done
for std_file in \
  "$ROLLOUTS_APP" \
  "$ROOT_DIR/gitops/apps/root/platform-headlamp-app.yaml" \
  "$KIALI_APP" \
  "$ALLOY_K8S" \
  "$ROOT_DIR/gitops/platform/monitoring/kube-state-metrics.yaml"; do
  require_pattern 'priorityClassName:\s*platform-standard$' "$std_file"
done
require_pattern 'priority_class_name:\s*platform-standard$' "$KIALI_APP"
for app_rollout in \
  "$ADMINER_ROLLOUT" \
  "$ROOT_DIR/examples/sample-app/rollout.yaml"; do
  require_pattern 'priorityClassName:\s*apps-default$' "$app_rollout"
done
require_pattern 'priorityClassName:\s*platform-critical$' "$ROOT_DIR/infrastructure/argocd/values-local.yaml"
require_pattern 'priority-classes\.yaml' "$ROOT_DIR/infrastructure/bootstrap-local.sh"
require_pattern '--set controller\.priorityClassName=platform-critical' "$ROOT_DIR/infrastructure/bootstrap-local.sh"
require_pattern '--set speaker\.priorityClassName=platform-critical' "$ROOT_DIR/infrastructure/bootstrap-local.sh"
require_pattern 'mesh\.hy-home/sidecar-config:\s*"otlp-tracing-proxy-500m"$' "$ADMINER_ROLLOUT"
require_pattern 'mesh\.hy-home/sidecar-config:\s*"otlp-tracing-proxy-500m"$' "$TRAEFIK_APP"
require_pattern 'readOnlyRootFilesystem:\s*true$' "$ADMINER_ROLLOUT"
require_pattern 'name:\s*init-webroot$' "$ADMINER_ROLLOUT"
require_pattern 'mountPath:\s*/tmp$' "$ADMINER_ROLLOUT"
require_multiline_pattern 'seccompProfile:\n\s+type:\s*RuntimeDefault' "$ROOT_DIR/examples/sample-app/rollout.yaml"
require_pattern 'startupProbe:' "$ALLOY_K8S"
require_pattern 'startupProbe:' "$ROOT_DIR/gitops/platform/monitoring/kube-state-metrics.yaml"

echo "[INFO] verify workload zero-trust, Kine revisionHistoryLimit, Alloy v1.23.0, and live guardrail verifier"
for app_rollout in \
  "$ADMINER_ROLLOUT" \
  "$ROOT_DIR/examples/sample-app/rollout.yaml"; do
  require_pattern 'automountServiceAccountToken:\s*false$' "$app_rollout"
  require_pattern 'revisionHistoryLimit:\s*3$' "$app_rollout"
done
require_pattern 'image:\s*grafana/alloy:v1\.23\.0$' "$ALLOY_K8S"
require_pattern 'revisionHistoryLimit:\s*3$' "$ALLOY_K8S"
require_pattern 'revisionHistoryLimit:\s*3$' "$ROOT_DIR/gitops/platform/monitoring/kube-state-metrics.yaml"
require_pattern 'revisionHistoryLimit:\s*3$' "$ROOT_DIR/gitops/clusters/local/root-application.yaml"
require_pattern 'revisionHistoryLimit:\s*3$' "$ROOT_DIR/gitops/clusters/local/applicationset-apps.yaml"
# Canary weights belong to Argo Rollouts; self-heal must not reset them.
require_multiline_pattern '\n      ignoreDifferences:\n        - group: networking\.istio\.io\n          kind: VirtualService\n          jqPathExpressions:\n            - \.spec\.http\[\]\?\.route\[\]\?\.weight\n' "$ROOT_DIR/gitops/clusters/local/applicationset-apps.yaml"
require_multiline_pattern '\n        syncOptions:\n          - ApplyOutOfSyncOnly=true\n' "$ROOT_DIR/gitops/clusters/local/applicationset-apps.yaml"
if grep -Pq '^\s+- .?RespectIgnoreDifferences=true' "$ROOT_DIR/gitops/clusters/local/applicationset-apps.yaml"; then
  fail "applicationset-apps.yaml must not set RespectIgnoreDifferences: it freezes the live VirtualService http list"
fi
for platform_app in "$ROOT_DIR"/gitops/apps/root/platform-*-app.yaml; do
  require_pattern 'revisionHistoryLimit:\s*3$' "$platform_app"
done
for helm_rev_app in \
  "$TRAEFIK_APP" \
  "$ROOT_DIR/gitops/apps/root/platform-cert-manager-app.yaml" \
  "$ROOT_DIR/gitops/apps/root/platform-external-secrets-operator-app.yaml" \
  "$ROLLOUTS_APP"; do
  [ "$(grep -cE '^\s{8,}revisionHistoryLimit:\s*3$' "$helm_rev_app")" -ge 1 ] ||
    fail "${helm_rev_app} must set Helm values revisionHistoryLimit: 3"
done
require_multiline_pattern 'webhook:\n\s+priorityClassName:\s*platform-critical\n\s+revisionHistoryLimit:\s*3\n\s+resources:\n\s+requests:\n\s+cpu:\s*25m\n\s+memory:\s*64Mi\n\s+limits:\n\s+cpu:\s*200m\n\s+memory:\s*256Mi' "$ROOT_DIR/gitops/apps/root/platform-external-secrets-operator-app.yaml"
require_pattern 'timeout:\s*30s$' "$ADMINER_VS"
require_pattern 'attempts:\s*2$' "$ADMINER_VS"
require_pattern 'CHECK_PLATFORM_GUARDRAILS' "$ROOT_DIR/infrastructure/verify/verify-cluster.sh"

echo "[INFO] verify Ingress NetworkPolicies and Istio L7 AuthorizationPolicy / Sidecar / GA v1 contracts"
for ingress_np in \
  "$ROOT_DIR/gitops/platform/network-policies/apps-ingress.yaml" \
  "$ROOT_DIR/gitops/platform/network-policies/argo-rollouts-ingress.yaml" \
  "$ROOT_DIR/gitops/platform/network-policies/cert-manager-ingress.yaml" \
  "$ROOT_DIR/gitops/platform/network-policies/external-secrets-ingress.yaml" \
  "$ROOT_DIR/gitops/platform/network-policies/headlamp-ingress.yaml" \
  "$ROOT_DIR/gitops/platform/network-policies/monitoring-ingress.yaml" \
  "$ROOT_DIR/gitops/platform/network-policies/platform-ingress.yaml" \
  "$ROOT_DIR/gitops/platform/network-policies/traefik-ingress.yaml"; do
  require_file "$ingress_np"
  require_pattern '^\s+-\s+Ingress$' "$ingress_np"
done
ADMINER_AUTHZ="$ROOT_DIR/gitops/workloads/adminer/authorization-policy.yaml"
ADMINER_SIDECAR="$ROOT_DIR/gitops/workloads/adminer/sidecar.yaml"
ADMINER_DR="$ROOT_DIR/gitops/workloads/adminer/destination-rule.yaml"
ADMINER_PA="$ROOT_DIR/gitops/workloads/adminer/peer-authentication.yaml"
require_file "$ADMINER_AUTHZ"
require_file "$ADMINER_SIDECAR"
require_file "$ROOT_DIR/examples/sample-app/authorization-policy.yaml"
require_pattern 'kind:\s*AuthorizationPolicy$' "$ADMINER_AUTHZ"
require_pattern 'cluster\.local/ns/traefik/sa/traefik$' "$ADMINER_AUTHZ"
require_pattern 'kind:\s*Sidecar$' "$ADMINER_SIDECAR"
require_pattern '^apiVersion:\s*networking\.istio\.io/v1$' "$ADMINER_VS"
require_pattern '^apiVersion:\s*networking\.istio\.io/v1$' "$ADMINER_DR"
require_pattern '^apiVersion:\s*security\.istio\.io/v1$' "$ADMINER_PA"
require_pattern 'kind:\s*Sidecar$' "$TRAEFIK_APP"
require_pattern 'kind:\s*Sidecar$' "$APPPROJECT_PLATFORM"
require_pattern 'readOnlyRootFilesystem:\s*true$' "$ROOT_DIR/gitops/apps/root/platform-headlamp-app.yaml"
require_pattern 'mountPath:\s*/tmp$' "$ROOT_DIR/gitops/apps/root/platform-headlamp-app.yaml"
require_pattern 'sizeLimit:\s*256Mi$' "$ROOT_DIR/gitops/apps/root/platform-headlamp-app.yaml"
require_multiline_pattern 'livenessProbe:\n\s+timeoutSeconds:\s*5\n\s+failureThreshold:\s*12\n' "$ROOT_DIR/gitops/apps/root/platform-headlamp-app.yaml"
# Host stalls restarted working pods (inc-2026-0002): liveness waits about two
# minutes and leader election tolerates longer renewal delays.
require_multiline_pattern 'livenessProbe:\n\s+timeoutSeconds:\s*5\n\s+failureThreshold:\s*12\n' "$TRAEFIK_APP"
require_multiline_pattern 'livenessProbe:\n\s+failureThreshold:\s*6\n' "$ROLLOUTS_APP"
require_multiline_pattern '--leader-election-lease-duration=120s\n\s+- --leader-election-renew-deadline=90s\n\s+- --leader-election-retry-period=30s\n' "$ROLLOUTS_APP"
require_multiline_pattern 'leaseDuration:\s*120s\n\s+renewDeadline:\s*90s\n\s+retryPeriod:\s*30s\n' "$ROOT_DIR/gitops/apps/root/platform-cert-manager-app.yaml"
require_multiline_pattern 'livenessProbe:\n\s+failureThreshold:\s*12\n' "$ROOT_DIR/gitops/apps/root/platform-cert-manager-app.yaml"
require_multiline_pattern 'webhook:\n\s+livenessProbe:\n\s+timeoutSeconds:\s*5\n\s+failureThreshold:\s*12\n' "$ROOT_DIR/gitops/apps/root/platform-cert-manager-app.yaml"
require_multiline_pattern 'livenessProbe:\n(?:(?!\s*\w+Probe:).*\n)*?\s+periodSeconds:\s*20\n\s+timeoutSeconds:\s*5\n\s+failureThreshold:\s*6\n' "$ROOT_DIR/gitops/platform/monitoring/alloy-k8s-logs.yaml"
require_multiline_pattern 'livenessProbe:\n(?:(?!\s*\w+Probe:).*\n)*?\s+failureThreshold:\s*12\n' "$ROOT_DIR/gitops/platform/monitoring/kube-state-metrics.yaml"
require_multiline_pattern 'livenessProbe:\n(?:(?!\s*\w+Probe:).*\n)*?\s+periodSeconds:\s*20\n\s+timeoutSeconds:\s*5\n\s+failureThreshold:\s*6\n' "$ADMINER_ROLLOUT"
for apps_wl_kind in AuthorizationPolicy Sidecar; do
  require_pattern "kind:\\s*${apps_wl_kind}$" "$ROOT_DIR/gitops/clusters/local/appproject-apps.yaml"
done

echo "[INFO] verify strict kube-linter, Traefik TLS/security headers, apps L7 deny-all, and 6 platform namespace quotas"
for legacy_excl in no-read-only-root-fs run-as-non-root unset-cpu-requirements unset-memory-requirements latest-tag; do
  if grep -Pq -- "-\s*\"?${legacy_excl}\"?" "$ROOT_DIR/.kube-linter.yaml"; then
    fail ".kube-linter.yaml must not exclude ${legacy_excl}"
  fi
done
require_pattern 'minVersion:\s*VersionTLS12$' "$TRAEFIK_APP"
require_pattern 'contentTypeNosniff:\s*true$' "$TRAEFIK_APP"
require_pattern 'customFrameOptionsValue:\s*SAMEORIGIN$' "$TRAEFIK_APP"
require_pattern 'referrerPolicy:\s*strict-origin-when-cross-origin$' "$TRAEFIK_APP"
require_pattern '-\s*security-headers@file$' "$TRAEFIK_APP"
ADMINER_DENY_ALL="$ROOT_DIR/gitops/workloads/adminer/authorization-policy-deny-all.yaml"
require_file "$ADMINER_DENY_ALL"
require_pattern 'name:\s*deny-all$' "$ADMINER_DENY_ALL"
require_pattern '^spec:\s*\{\}$' "$ADMINER_DENY_ALL"
PLATFORM_QUOTAS="$ROOT_DIR/gitops/platform/namespaces/platform-resource-guardrails.yaml"
require_file "$PLATFORM_QUOTAS"
for q_ns in monitoring headlamp argo-rollouts traefik cert-manager external-secrets; do
  require_pattern "name:\\s*${q_ns}-resource-quota$" "$PLATFORM_QUOTAS"
  require_pattern "name:\\s*${q_ns}-default-limits$" "$PLATFORM_QUOTAS"
done

echo "[INFO] verify istio-system control-plane/operator NetworkPolicies, Alloy GOMEMLIMIT/storage cap, and k3s image alignment"
for istio_np_file in \
  "$ROOT_DIR/gitops/platform/network-policies/istiod-network-policy.yaml" \
  "$ROOT_DIR/gitops/platform/network-policies/kiali-operator-network-policy.yaml"; do
  require_file "$istio_np_file"
  require_pattern '^\s+-\s+Ingress$' "$istio_np_file"
  require_pattern '^\s+-\s+Egress$' "$istio_np_file"
  require_pattern '10\.250\.0\.0/24' "$istio_np_file"
  require_pattern 'port:\s*6443' "$istio_np_file"
  require_pattern 'port:\s*53' "$istio_np_file"
done
require_pattern 'port:\s*15012' "$ROOT_DIR/gitops/platform/network-policies/istiod-network-policy.yaml"
require_pattern 'port:\s*15017' "$ROOT_DIR/gitops/platform/network-policies/istiod-network-policy.yaml"
require_multiline_pattern 'name:\s*GOMEMLIMIT\n\s+value:\s*768MiB' "$ALLOY_K8S"
require_multiline_pattern 'name:\s*storage\n\s+emptyDir:\n\s+sizeLimit:\s*1Gi' "$ALLOY_K8S"
require_pattern '^image:\s*rancher/k3s:v1\.36\.8-k3s1$' "$K3D_CONFIG"

echo "[PASS] static contract verification passed"
