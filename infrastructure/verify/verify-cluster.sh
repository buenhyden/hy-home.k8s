#!/usr/bin/env bash
set -euo pipefail

fail() {
  echo "[FAIL] $*" >&2
  exit 1
}

echo "[INFO] Checking cluster node topology (1 master + 3 workers baseline)"

kubectl_version_output="$(kubectl version --request-timeout=5s 2>&1 >/dev/null)" || {
  if [[ "$kubectl_version_output" == *"x509: certificate signed by unknown authority"* ]]; then
    fail "kubectl cannot reach cluster: kubeconfig TLS trust failed (x509: certificate signed by unknown authority)"
  fi
  kubectl_version_first_line="${kubectl_version_output%%$'\n'*}"
  fail "kubectl cannot reach cluster (check kubeconfig/context): ${kubectl_version_first_line:-no kubectl error output}"
}

node_count="$(kubectl get nodes --no-headers | wc -l | tr -d ' ')"
[ -n "$node_count" ] || fail "failed to get node count"

if [ "$node_count" -lt 4 ]; then
  fail "expected at least 4 nodes, got $node_count"
fi

ready_count="$(kubectl get nodes --no-headers 2>/dev/null | awk '$2 ~ /^Ready(,|$)/ {c++} END {print c+0}')"
if [ "$ready_count" -lt 4 ]; then
  fail "expected at least 4 Ready nodes, got $ready_count"
fi

echo "[PASS] cluster topology check passed (nodes=$node_count, ready=$ready_count)"

echo "[INFO] Checking MetalLB readiness"
metallb_ready="$(kubectl -n metallb-system get deploy metallb-controller \
  -o jsonpath='{.status.readyReplicas}' 2>/dev/null || true)"
if [ "${metallb_ready:-0}" -lt 1 ]; then
  metallb_ready="$(kubectl -n metallb-system get deploy controller \
    -o jsonpath='{.status.readyReplicas}' 2>/dev/null || true)"
fi
[ "${metallb_ready:-0}" -ge 1 ] ||
  fail "metallb controller is not ready (readyReplicas=${metallb_ready:-0})"

ip_pool="$(kubectl get ipaddresspool -n metallb-system local-services \
  -o jsonpath='{.spec.addresses[0]}' 2>/dev/null || true)"
[ -n "$ip_pool" ] || fail "MetalLB IPAddressPool 'local-services' not found"

echo "[PASS] MetalLB ready (pool=$ip_pool)"

if [ "${CHECK_CONTROL_PLANE_ISOLATION:-false}" = "true" ]; then
  echo "[INFO] Checking control-plane NoSchedule taint and L2-only MetalLB contract"
  cp_taints="$(kubectl get nodes -l node-role.kubernetes.io/control-plane \
    -o jsonpath='{range .items[*]}{.metadata.name}={.spec.taints[*].key}:{.spec.taints[*].effect}{"\n"}{end}' 2>/dev/null || true)"
  printf '%s\n' "$cp_taints" | grep -q 'node-role\.kubernetes\.io/control-plane.*:NoSchedule' ||
    fail "control-plane node lacks node-role.kubernetes.io/control-plane:NoSchedule taint (got: ${cp_taints:-none})"

  if kubectl -n metallb-system get daemonset metallb-frr-k8s >/dev/null 2>&1; then
    fail "unexpected metallb-frr-k8s DaemonSet present; local cluster expects L2-only MetalLB"
  fi
  echo "[PASS] control-plane isolation and L2-only MetalLB checks passed"
fi

if [ "${CHECK_PLATFORM_GUARDRAILS:-false}" = "true" ]; then
  echo "[INFO] Checking platform guardrails (PSA, quotas, PriorityClasses, sidecar limits, probes)"
  for ns in apps traefik monitoring platform argo-rollouts cert-manager external-secrets headlamp; do
    psa_enforce="$(kubectl get ns "$ns" \
      -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}' 2>/dev/null || true)"
    [ "$psa_enforce" = "restricted" ] ||
      fail "namespace ${ns} expected PSA enforce=restricted, got '${psa_enforce:-none}'"
  done

  for q_ns in apps monitoring headlamp argo-rollouts traefik cert-manager external-secrets; do
    kubectl -n "$q_ns" get limitrange "${q_ns}-default-limits" >/dev/null 2>&1 ||
      fail "${q_ns} namespace missing LimitRange/${q_ns}-default-limits"
    kubectl -n "$q_ns" get resourcequota "${q_ns}-resource-quota" >/dev/null 2>&1 ||
      fail "${q_ns} namespace missing ResourceQuota/${q_ns}-resource-quota"
  done

  for pc in platform-critical platform-standard apps-default; do
    kubectl get priorityclass "$pc" >/dev/null 2>&1 ||
      fail "cluster missing PriorityClass/${pc}"
  done

  for crit_dep in "argocd:argocd-server" "argocd:argocd-repo-server" "metallb-system:metallb-controller"; do
    c_ns="${crit_dep%%:*}"
    c_name="${crit_dep#*:}"
    c_pc="$(kubectl -n "$c_ns" get deployment "$c_name" \
      -o jsonpath='{.spec.template.spec.priorityClassName}' 2>/dev/null || true)"
    [ "$c_pc" = "platform-critical" ] ||
      fail "${c_ns}/${c_name} expected priorityClassName=platform-critical, got '${c_pc:-none}'"
  done

  for dep in alloy-k8s-logs kube-state-metrics; do
    dep_state="$(kubectl -n monitoring get deployment "$dep" \
      -o jsonpath='{.spec.revisionHistoryLimit}:{.spec.template.spec.containers[0].startupProbe.httpGet.path}' 2>/dev/null || true)"
    case "$dep_state" in
    3:/*) ;;
    *) fail "monitoring/${dep} expected revisionHistoryLimit=3 and startupProbe path, got '${dep_state:-none}'" ;;
    esac
  done

  alloy_bounds="$(kubectl -n monitoring get deployment alloy-k8s-logs \
    -o jsonpath='{.spec.template.spec.containers[0].env[?(@.name=="GOMEMLIMIT")].value}:{.spec.template.spec.volumes[?(@.name=="storage")].emptyDir.sizeLimit}' 2>/dev/null || true)"
  case "$alloy_bounds" in
  ?*MiB:?*Gi | ?*MiB:?*Mi) ;;
  *) fail "monitoring/alloy-k8s-logs expected GOMEMLIMIT and storage emptyDir.sizeLimit, got '${alloy_bounds:-none}'" ;;
  esac

  adminer_spec="$(kubectl -n apps get rollout adminer \
    -o jsonpath='{.spec.revisionHistoryLimit}:{.spec.template.spec.automountServiceAccountToken}:{.spec.template.spec.containers[0].securityContext.readOnlyRootFilesystem}' 2>/dev/null || true)"
  [ "$adminer_spec" = "3:false:true" ] ||
    fail "apps/adminer expected revisionHistoryLimit=3, automountServiceAccountToken=false, readOnlyRootFilesystem=true, got '${adminer_spec:-none}'"

  for authz_name in deny-all adminer-allow-traefik; do
    kubectl -n apps get authorizationpolicy "$authz_name" >/dev/null 2>&1 ||
      fail "apps namespace missing AuthorizationPolicy/${authz_name}"
  done
  for sc_ns in apps traefik; do
    kubectl -n "$sc_ns" get sidecar default >/dev/null 2>&1 ||
      fail "${sc_ns} namespace missing Sidecar/default"
  done

  for ro_dep in "headlamp:headlamp" "argo-rollouts:argo-rollouts-dashboard"; do
    ro_ns="${ro_dep%%:*}"
    ro_name="${ro_dep#*:}"
    ro_val="$(kubectl -n "$ro_ns" get deployment "$ro_name" \
      -o jsonpath='{.spec.template.spec.containers[0].securityContext.readOnlyRootFilesystem}' 2>/dev/null || true)"
    [ "$ro_val" = "true" ] ||
      fail "${ro_ns}/${ro_name} expected readOnlyRootFilesystem=true, got '${ro_val:-none}'"
  done

  traefik_fp="$(kubectl -n traefik get configmap traefik-file-provider \
    -o jsonpath='{.data.config\.yml}' 2>/dev/null || true)"
  case "$traefik_fp" in
  *VersionTLS12*security-headers* | *security-headers*VersionTLS12*) ;;
  *) fail "traefik/traefik-file-provider missing VersionTLS12 or security-headers" ;;
  esac

  for eso_crd in externalsecrets.external-secrets.io clustersecretstores.external-secrets.io; do
    eso_stored="$(kubectl get crd "$eso_crd" \
      -o jsonpath='{.status.storedVersions}' 2>/dev/null || true)"
    [ "$eso_stored" = '["v1"]' ] ||
      fail "CRD/${eso_crd} expected storedVersions=[\"v1\"], got '${eso_stored:-none}'"
  done

  for target in "traefik:app.kubernetes.io/name=traefik" "apps:app.kubernetes.io/name=adminer"; do
    ns="${target%%:*}"
    sel="${target#*:}"
    proxy_limits="$(kubectl -n "$ns" get pods -l "$sel" --field-selector=status.phase=Running \
      -o jsonpath='{.items[0].spec.initContainers[?(@.name=="istio-proxy")].resources.limits.cpu}:{.items[0].spec.initContainers[?(@.name=="istio-proxy")].resources.limits.memory}' 2>/dev/null || true)"
    [ "$proxy_limits" = "500m:256Mi" ] ||
      fail "${ns} (${sel}) expected istio-proxy limits 500m:256Mi, got '${proxy_limits:-none}'"
  done

  echo "[PASS] platform guardrail checks passed"
fi
