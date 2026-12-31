#!/usr/bin/env bash
set -euo pipefail
set +x

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CLUSTER_NAME="hyhome"
ARGOCD_HOST="${ARGOCD_HOST:-argo.hy-k8s.home.arpa}"
K8S_ROUTER_IP="${K8S_ROUTER_IP:-192.168.0.14}"
CERT_DIR="${CERT_DIR:-$ROOT_DIR/secrets/certs}"
CERT_FILE="${CERT_FILE:-$CERT_DIR/cert.pem}"
KEY_FILE="${KEY_FILE:-$CERT_DIR/key.pem}"
ROOT_CA_FILE="${ROOT_CA_FILE:-$CERT_DIR/rootCA.pem}"
ROOT_CA_KEY_FILE="${ROOT_CA_KEY_FILE:-$CERT_DIR/rootCA-key.pem}"
VAULT_ADDR="${VAULT_ADDR:-https://openbao.hy.home.arpa}"
VAULT_CA_FILE="${VAULT_CA_FILE:-$ROOT_CA_FILE}"
# ArgoCD needs the management Valkey LAN publish (GITOPS-R002). PostgreSQL
# management and development profiles publish only to the Docker host loopback.
EXTERNAL_HOST_IP="${EXTERNAL_HOST_IP:-192.168.0.13}"
POSTGRES_MNG_ADDR="${POSTGRES_MNG_ADDR:-127.0.0.1}"
POSTGRES_MNG_PORT="${POSTGRES_MNG_PORT:-25432}"
POSTGRES_DEV_ADDR="${POSTGRES_DEV_ADDR:-127.0.0.1}"
POSTGRES_DEV_PORT="${POSTGRES_DEV_PORT:-25433}"
VALKEY_ADDR="${VALKEY_ADDR:-$EXTERNAL_HOST_IP}"
VALKEY_PORT="${VALKEY_PORT:-26379}"

# GITOPS-R008: the k3d serverlb binds only K8S_ROUTER_IP. A listener on the same
# port bound to that address or to every address blocks it.
router_port_in_use() {
  local port="$1"
  ss -ltnH "( sport = :$port )" | awk '{print $4}' |
    grep -Eq "^(0\.0\.0\.0|\*|\[::\]|${K8S_ROUTER_IP//./\\.}):${port}$"
}

fail() {
  echo "[FAIL] $*" >&2
  exit 1
}

# The k3s datastore is a host folder that outlives the cluster. On old state a
# new cluster fails on its token or starts with the old objects.
require_empty_datastore() {
  local datastore entries
  # A failed list looks like "no cluster" to the caller.
  k3d cluster list >/dev/null || fail "cannot list the k3d clusters; check Docker first, do not rebuild"
  datastore="$(sed -n 's|^ *- volume: \(/[^:]*\):/var/lib/rancher/k3s/server/db$|\1|p' "$ROOT_DIR/infrastructure/k3d/k3d-cluster.yaml")"
  [ -n "$datastore" ] || fail "no k3s datastore mount found in infrastructure/k3d/k3d-cluster.yaml"
  entries="$(sudo ls -A "$datastore")" ||
    fail "cannot read $datastore; create the folder or fix sudo first (RUN-0011 cluster rebuild, step 1)"
  [ -z "$entries" ] ||
    fail "$datastore holds the datastore of an earlier cluster; follow the RUN-0011 cluster rebuild from step 1"
}

require_file() {
  local path="$1"
  if [[ ! -f "$path" || ! -r "$path" ]]; then
    fail "required readable file not found: $path"
  fi
}

for cmd in k3d kubectl helm docker curl jq openssl rg; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    fail "required command not found: $cmd"
  fi
done

case "$VAULT_ADDR" in
https://*) ;;
*) fail "VAULT_ADDR must use https:// for secret-bearing bootstrap" ;;
esac

require_file "$VAULT_CA_FILE"
if [[ ! -r /dev/tty ]]; then
  fail "interactive /dev/tty is required for Vault token input"
fi
IFS= read -r -s -p "Vault token: " vault_token </dev/tty
printf '\n' >/dev/tty
[[ -n "$vault_token" ]] || fail "Vault token input is empty"

cleanup_sensitive() {
  unset vault_token VALKEY_PASSWORD
}
trap cleanup_sensitive EXIT HUP INT TERM

vault_curl() {
  printf 'X-Vault-Token: %s\n' "$vault_token" |
    curl --disable --fail-with-body --silent --show-error \
      --cacert "$VAULT_CA_FILE" --header @- "$@"
}

# Bootstrap-only exception:
# this script may use kubectl apply before ArgoCD owns the cluster because it creates
# the initial namespaces, secrets, MetalLB primitives, and root GitOps applications.
# Steady-state infrastructure changes must remain repo-backed and reconciled by ArgoCD.

INOTIFY_INSTANCES="$(cat /proc/sys/fs/inotify/max_user_instances 2>/dev/null || echo 0)"
if [ "${INOTIFY_INSTANCES}" -lt 512 ]; then
  fail "fs.inotify.max_user_instances=${INOTIFY_INSTANCES} is too low for k3d (need >=512). Run: sudo sysctl -w fs.inotify.max_user_instances=1024 && echo 'fs.inotify.max_user_instances=1024' | sudo tee /etc/sysctl.d/99-k3d.conf"
fi

check_tcp_dependency() {
  local name="$1"
  local host="$2"
  local port="$3"
  if timeout 3 bash -c ":</dev/tcp/${host}/${port}" >/dev/null 2>&1; then
    echo "  - ${name}: ${host}:${port} reachable"
  else
    echo "[FAIL] ${name} is not reachable at ${host}:${port}" >&2
    return 1
  fi
}

warn_tcp_dependency() {
  local name="$1"
  local host="$2"
  local port="$3"
  if timeout 3 bash -c ":</dev/tcp/${host}/${port}" >/dev/null 2>&1; then
    echo "  - ${name}: ${host}:${port} reachable"
  else
    echo "[WARN] ${name} is not reachable at ${host}:${port} (optional, non-critical)" >&2
  fi
}

wait_for_vault_ready() {
  local vault_status_code="000"
  for _ in $(seq 1 30); do
    vault_status_code="$(vault_curl -o /dev/null -w '%{http_code}' \
      "$VAULT_ADDR/v1/sys/health" || true)"
    if [ "$vault_status_code" = "200" ] || [ "$vault_status_code" = "429" ] || [ "$vault_status_code" = "472" ] || [ "$vault_status_code" = "473" ]; then
      return 0
    fi
    sleep 1
  done

  if [ "$vault_status_code" = "503" ]; then
    echo "[FAIL] vault is sealed (status=503). unseal Vault first." >&2
  else
    echo "[FAIL] vault is not ready after 30s (status=${vault_status_code:-000})" >&2
  fi
  return 1
}

validate_cert_for_host() {
  local cert_file="$1"
  local host="$2"
  local sans
  sans="$(openssl x509 -in "$cert_file" -noout -ext subjectAltName 2>/dev/null || true)"
  if [ -z "$sans" ]; then
    echo "[FAIL] failed to read certificate SAN from: $cert_file" >&2
    return 1
  fi

  if printf '%s' "$sans" | rg -q "DNS:${host}(,|$)"; then
    return 0
  fi

  if printf '%s' "$host" | rg -q '^.+\.hy-k8s\.home\.arpa$' &&
    printf '%s' "$sans" | rg -q 'DNS:\*\.hy-k8s\.home\.arpa(,|$)'; then
    return 0
  fi

  echo "[FAIL] certificate SAN does not include host=${host}. reissue cert in $CERT_DIR" >&2
  return 1
}

if ! k3d cluster list 2>/dev/null | awk 'NR>1 {print $1}' | grep -qx "$CLUSTER_NAME"; then
  ip -4 -o addr show | awk '{print $4}' | cut -d/ -f1 | grep -qx "$K8S_ROUTER_IP" ||
    fail "k8s router address $K8S_ROUTER_IP is not assigned to this host (operator-owned, GITOPS-R020)"
  for port in 80 443; do
    if router_port_in_use "$port"; then
      fail "port $port is already bound on $K8S_ROUTER_IP or on every address; bind the external Traefik to its own address first"
    fi
  done

  require_empty_datastore

  K3D_CONFIG_TMP="$(mktemp)"
  trap 'cleanup_sensitive; rm -f "$K3D_CONFIG_TMP"' EXIT
  sed \
    -e "s/192\.168\.0\.14:/${K8S_ROUTER_IP}:/" \
    "$ROOT_DIR/infrastructure/k3d/k3d-cluster.yaml" >"$K3D_CONFIG_TMP"

  echo "[1/11] Create k3d cluster"
  k3d cluster create --config "$K3D_CONFIG_TMP"
else
  # The NetworkPolicies, the MetalLB pool and Traefik's address depend on the
  # pinned k3d subnet; a cluster created before the pin keeps its old network.
  expected_subnet="$(awk -F'"' '/^subnet:/ {print $2}' "$ROOT_DIR/infrastructure/k3d/k3d-cluster.yaml")"
  actual_subnet="$(docker network inspect "k3d-$CLUSTER_NAME" --format '{{range .IPAM.Config}}{{.Subnet}}{{end}}' 2>/dev/null || true)"
  [ "$actual_subnet" = "$expected_subnet" ] ||
    fail "existing k3d network subnet ${actual_subnet:-unknown} differs from $expected_subnet; follow the RUN-0011 cluster rebuild, steps 1 to 10; deleting the cluster and running bootstrap directly skips the new CA registration"
  echo "[1/11] Reuse existing k3d cluster: $CLUSTER_NAME"
fi

echo "[2/11] Validate external dependencies"
wait_for_vault_ready
check_tcp_dependency "valkey" "$VALKEY_ADDR" "$VALKEY_PORT"
# These host-local profiles are optional and are not K8s Service endpoints.
warn_tcp_dependency "postgres-management" "$POSTGRES_MNG_ADDR" "$POSTGRES_MNG_PORT"
warn_tcp_dependency "postgres-development" "$POSTGRES_DEV_ADDR" "$POSTGRES_DEV_PORT"

VALKEY_PASSWORD="$(vault_curl \
  "$VAULT_ADDR/v1/secret/data/platform/argocd" |
  jq -er '.data.data.valkey_password')"

echo "[3/11] Validate TLS certificate inputs"
require_file "$CERT_FILE"
require_file "$KEY_FILE"
require_file "$ROOT_CA_FILE"
require_file "$ROOT_CA_KEY_FILE"
validate_cert_for_host "$CERT_FILE" "$ARGOCD_HOST"

echo "[4/11] Pre-check observability endpoints (warn-only)"
warn_tcp_dependency "tempo" "$EXTERNAL_HOST_IP" "3200"
# Authenticated OTLP receiver for k8s traces and logs (OBSERV-R003).
warn_tcp_dependency "alloy" "$EXTERNAL_HOST_IP" "4322"
# Prometheus API and Grafana are reached through the external Traefik on 443.

echo "[5/11] Install PriorityClasses, MetalLB and configure IP pool"
# Apply PriorityClass tiers before MetalLB and Argo CD so pods referencing
# platform-critical pass admission during initial bootstrap; platform-namespaces
# adopts these objects declaratively once Argo CD reconciles.
kubectl apply -f "$ROOT_DIR/gitops/platform/namespaces/priority-classes.yaml"
helm repo add metallb https://metallb.github.io/metallb
helm repo update metallb
# 이 --version 값이 bootstrap용 MetalLB chart pin의 직접 소유자다.
# 핀이 없으면 부트스트랩마다 다른 버전이 설치되어 재현이 불가능하다.
# 로컬 클러스터는 L2Advertisement만 사용하므로 BGP용 frr-k8s를 비활성화한다.
helm upgrade --install metallb metallb/metallb \
  --version 0.16.2 \
  -n metallb-system --create-namespace \
  --set frrk8s.enabled=false \
  --set speaker.frr.enabled=false \
  --set controller.priorityClassName=platform-critical \
  --set speaker.priorityClassName=platform-critical \
  --set controller.resources.requests.cpu=25m \
  --set controller.resources.requests.memory=64Mi \
  --set controller.resources.limits.cpu=200m \
  --set controller.resources.limits.memory=256Mi \
  --set speaker.resources.requests.cpu=25m \
  --set speaker.resources.requests.memory=64Mi \
  --set speaker.resources.limits.cpu=200m \
  --set speaker.resources.limits.memory=128Mi \
  --set controller.livenessProbe.timeoutSeconds=5 \
  --set controller.livenessProbe.failureThreshold=12 \
  --set speaker.livenessProbe.timeoutSeconds=5 \
  --set speaker.livenessProbe.failureThreshold=12 \
  --wait --timeout=300s
kubectl apply -f "$ROOT_DIR/infrastructure/ipaddresspool.yaml"
kubectl apply -f "$ROOT_DIR/infrastructure/l2advertisement.yaml"

echo "[6/11] Bootstrap argocd namespace and secrets"
kubectl create namespace argocd --dry-run=client -o yaml | kubectl apply -f -
printf '%s' "$VALKEY_PASSWORD" |
  kubectl -n argocd create secret generic argocd-external-valkey \
    --from-file=redis-password=/dev/stdin \
    --dry-run=client -o yaml |
  kubectl apply -f -
unset VALKEY_PASSWORD
kubectl -n argocd create secret tls argocd-local-tls \
  --cert="$CERT_FILE" \
  --key="$KEY_FILE" \
  --dry-run=client -o yaml | kubectl apply -f -

echo "[7/11] Bootstrap cert-manager prerequisites"
kubectl create namespace cert-manager --dry-run=client -o yaml | kubectl apply -f -
kubectl -n cert-manager create secret tls mkcert-root-ca \
  --cert="$ROOT_CA_FILE" \
  --key="$ROOT_CA_KEY_FILE" \
  --dry-run=client -o yaml | kubectl apply -f -

echo "[7.3/11] Resolve and trust the external Traefik names (GITOPS-R005)"
kubectl apply -f "$ROOT_DIR/infrastructure/coredns-custom.yaml"
kubectl -n kube-system rollout restart deployment/coredns
kubectl -n kube-system rollout status deployment/coredns --timeout=120s
kubectl create namespace external-secrets --dry-run=client -o yaml | kubectl apply -f -
kubectl -n external-secrets create configmap openbao-ca \
  --from-file=ca.crt="$ROOT_CA_FILE" \
  --dry-run=client -o yaml | kubectl apply -f -
# The same CA for the Prometheus API clients: Alloy, Rollouts, and Kiali, whose
# operator reads the fixed kiali-cabundle name.
for ns in monitoring argo-rollouts istio-system; do
  kubectl create namespace "$ns" --dry-run=client -o yaml | kubectl apply -f -
done
for ns in monitoring argo-rollouts; do
  kubectl -n "$ns" create configmap hy-home-root-ca \
    --from-file=ca.crt="$ROOT_CA_FILE" \
    --dry-run=client -o yaml | kubectl apply -f -
done
kubectl -n istio-system create configmap kiali-cabundle \
  --from-file=additional-ca-bundle.pem="$ROOT_CA_FILE" \
  --dry-run=client -o yaml | kubectl apply -f -

echo "[7.5/11] Pre-create platform namespace and external service endpoints"
kubectl create namespace platform --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -k "$ROOT_DIR/gitops/platform/external-services"

echo "[8/11] Install ArgoCD via Helm"
helm repo add argo https://argoproj.github.io/argo-helm
helm repo update argo
# 이 --version 값이 bootstrap용 Argo CD chart pin의 직접 소유자다.
helm upgrade --install argocd argo/argo-cd \
  --version 10.20.13 \
  -n argocd \
  -f "$ROOT_DIR/infrastructure/argocd/values-local.yaml"

echo "[9/11] Apply GitOps bootstrap resources"
kubectl apply -f "$ROOT_DIR/gitops/clusters/local/appproject-platform.yaml"
kubectl apply -f "$ROOT_DIR/gitops/clusters/local/appproject-apps.yaml"
kubectl apply -f "$ROOT_DIR/gitops/clusters/local/applicationset-apps.yaml"
kubectl apply -f "$ROOT_DIR/gitops/clusters/local/root-application.yaml"

echo "[10/11] Wait for ArgoCD control-plane readiness"
if ! kubectl -n argocd wait --for=condition=available deployment --all --timeout=300s; then
  echo "[WARN] some ArgoCD deployments not ready within 300s — current state:" >&2
  kubectl -n argocd get deployment -o wide >&2
  kubectl -n argocd get pods --field-selector=status.phase!=Running >&2
  fail "ArgoCD control-plane did not become fully available"
fi

# Argo CD does not wait for Application health between waves, so a
# Deployment in an injected namespace (Traefik) can start before istiod and
# run without istio-proxy; STRICT mTLS then rejects its traffic. Once istiod is
# available, restart the Deployments whose pods lack the sidecar.
ensure_injected_sidecars() {
  local deadline=$((SECONDS + 900)) namespaces ns pods rs owners owner deploy restarted=0
  # istiod Available alone does not prove injection: wait for the webhook too.
  until kubectl -n istio-system get deployment istiod >/dev/null 2>&1 &&
    kubectl get mutatingwebhookconfiguration istio-sidecar-injector >/dev/null 2>&1; do
    [ "$SECONDS" -lt "$deadline" ] || return 1
    sleep 10
  done
  kubectl -n istio-system wait --for=condition=available deployment/istiod --timeout=600s || return 1
  # Called under `if !`, so set -e is off here: every call checks its exit.
  namespaces="$(kubectl get namespace -l istio-injection=enabled -o jsonpath='{.items[*].metadata.name}')" || return 1
  for ns in $namespaces; do
    # One line per pod: owner ReplicaSet, opt-out label and container names.
    pods="$(kubectl -n "$ns" get pods -o jsonpath='{range .items[?(@.metadata.ownerReferences[0].kind=="ReplicaSet")]}{.metadata.ownerReferences[0].name}{" "}{.metadata.labels.sidecar\.istio\.io/inject}{" "}{.spec.initContainers[*].name}{" "}{.spec.containers[*].name}{"\n"}{end}')" || return 1
    owners=""
    for rs in $(printf '%s\n' "$pods" | awk 'NF && $2 != "false" && !/istio-proxy/ {print $1}' | sort -u); do
      owner="$(kubectl -n "$ns" get replicaset "$rs" -o jsonpath='{.metadata.ownerReferences[0].kind}/{.metadata.ownerReferences[0].name}')" || return 1
      owners="${owners}${owner}"$'\n'
    done
    # A Deployment mid-rollout has two ReplicaSets; restart it once.
    for owner in $(printf '%s' "$owners" | sort -u); do
      case "$owner" in
      Deployment/?*)
        deploy="${owner#Deployment/}"
        echo "  - restart $ns/$deploy: started before istiod, no istio-proxy"
        kubectl -n "$ns" rollout restart "deployment/$deploy" || return 1
        kubectl -n "$ns" rollout status "deployment/$deploy" --timeout=300s || return 1
        restarted=$((restarted + 1))
        ;;
      *) echo "[WARN] $ns $owner has pods without istio-proxy and is not a Deployment; restart it by hand" >&2 ;;
      esac
    done
  done
  echo "  - injected workloads restarted: $restarted"
}

echo "[10.5/11] Restart injected workloads that started before istiod"
if ! ensure_injected_sidecars; then
  echo "[WARN] istiod or a restart did not finish in time; check istio-proxy in the injected namespaces (RUN-0001 step 4)" >&2
fi

echo "[11/11] Done"
echo "ArgoCD URL: https://$ARGOCD_HOST (k8s router $K8S_ROUTER_IP:443)"

if [ -f "$ROOT_CA_FILE" ]; then
  echo "Root CA hint: import $ROOT_CA_FILE into local trust store when browser trust is required"
fi
