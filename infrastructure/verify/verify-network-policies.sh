#!/usr/bin/env bash
set -euo pipefail

fail() {
  echo "[FAIL] $*" >&2
  exit 1
}

echo "[INFO] Checking network policy contracts"

kubectl version --request-timeout=5s >/dev/null 2>&1 ||
  fail "kubectl cannot reach cluster (check kubeconfig/context)"

# platform namespace policy
platform_np="$(kubectl -n platform get networkpolicy allow-egress-external-services -o name 2>/dev/null || true)"
[ -n "$platform_np" ] || fail "missing platform/allow-egress-external-services"

# argocd namespace policy for valkey
argocd_np="$(kubectl -n argocd get networkpolicy allow-argocd-egress-to-external-valkey -o name 2>/dev/null || true)"
[ -n "$argocd_np" ] || fail "missing argocd/allow-argocd-egress-to-external-valkey"

argocd_np_ip="$(kubectl -n argocd get networkpolicy allow-argocd-egress-to-external-valkey -o jsonpath='{.spec.egress[0].to[0].ipBlock.cidr}' 2>/dev/null || true)"
[ "$argocd_np_ip" = "192.168.0.13/32" ] || fail "argocd valkey egress cidr mismatch (actual=$argocd_np_ip)"

argocd_np_port="$(kubectl -n argocd get networkpolicy allow-argocd-egress-to-external-valkey -o jsonpath='{.spec.egress[0].ports[0].port}' 2>/dev/null || true)"
[ "$argocd_np_port" = "26379" ] || fail "argocd valkey egress port mismatch (actual=$argocd_np_port)"

# external-secrets namespace policy for OpenBao (external Traefik, PROD-ADR-0016)
eso_np="$(kubectl -n external-secrets get networkpolicy allow-external-secrets-egress-to-vault -o name 2>/dev/null || true)"
[ -n "$eso_np" ] || fail "missing external-secrets/allow-external-secrets-egress-to-vault"

eso_np_ip="$(kubectl -n external-secrets get networkpolicy allow-external-secrets-egress-to-vault -o jsonpath='{.spec.egress[0].to[0].ipBlock.cidr}' 2>/dev/null || true)"
[ "$eso_np_ip" = "192.168.0.13/32" ] || fail "external-secrets vault egress cidr mismatch (actual=$eso_np_ip)"

eso_np_port="$(kubectl -n external-secrets get networkpolicy allow-external-secrets-egress-to-vault -o jsonpath='{.spec.egress[0].ports[0].port}' 2>/dev/null || true)"
[ "$eso_np_port" = "443" ] || fail "external-secrets vault egress port mismatch (actual=$eso_np_port)"

# kiali, istiod, and kiali-operator networkpolicies (istio-system)
kiali_np="$(kubectl -n istio-system get networkpolicy allow-kiali-egress-to-observability -o name 2>/dev/null || true)"
[ -n "$kiali_np" ] || fail "missing istio-system/allow-kiali-egress-to-observability"

kiali_prom_cidr="$(kubectl -n istio-system get networkpolicy allow-kiali-egress-to-observability \
  -o jsonpath='{.spec.egress[0].to[0].ipBlock.cidr}' 2>/dev/null || true)"
[ "$kiali_prom_cidr" = "192.168.0.13/32" ] || fail "kiali prometheus egress cidr mismatch (actual=$kiali_prom_cidr)"

for istio_np in allow-istiod-traffic allow-kiali-operator-traffic; do
  found_istio_np="$(kubectl -n istio-system get networkpolicy "$istio_np" -o name 2>/dev/null || true)"
  [ -n "$found_istio_np" ] || fail "missing istio-system/${istio_np}"
done

# traefik, cert-manager, argo-rollouts, and headlamp egress networkpolicies
traefik_np="$(kubectl -n traefik get networkpolicy allow-egress-traefik -o name 2>/dev/null || true)"
[ -n "$traefik_np" ] || fail "missing traefik/allow-egress-traefik"

certmgr_np="$(kubectl -n cert-manager get networkpolicy allow-egress-cert-manager -o name 2>/dev/null || true)"
[ -n "$certmgr_np" ] || fail "missing cert-manager/allow-egress-cert-manager"

rollouts_np="$(kubectl -n argo-rollouts get networkpolicy allow-egress-argo-rollouts -o name 2>/dev/null || true)"
[ -n "$rollouts_np" ] || fail "missing argo-rollouts/allow-egress-argo-rollouts"

rollouts_prom_cidr="$(kubectl -n argo-rollouts get networkpolicy allow-egress-argo-rollouts \
  -o jsonpath='{.spec.egress[0].to[0].ipBlock.cidr}' 2>/dev/null || true)"
[ "$rollouts_prom_cidr" = "192.168.0.13/32" ] || fail "argo-rollouts prometheus egress cidr mismatch (actual=$rollouts_prom_cidr)"

headlamp_np="$(kubectl -n headlamp get networkpolicy allow-egress-headlamp -o name 2>/dev/null || true)"
[ -n "$headlamp_np" ] || fail "missing headlamp/allow-egress-headlamp"

# explicit ingress networkpolicies (8 namespaces; argocd uses 5 chart NPs, istio-system uses kiali NP)
for ingress_target in \
  "apps:allow-ingress-apps" \
  "argo-rollouts:allow-ingress-argo-rollouts" \
  "cert-manager:allow-ingress-cert-manager" \
  "external-secrets:allow-ingress-external-secrets" \
  "headlamp:allow-ingress-headlamp" \
  "monitoring:allow-ingress-monitoring" \
  "platform:deny-ingress-platform" \
  "traefik:allow-ingress-traefik"; do
  i_ns="${ingress_target%%:*}"
  i_name="${ingress_target#*:}"
  i_np="$(kubectl -n "$i_ns" get networkpolicy "$i_name" -o name 2>/dev/null || true)"
  [ -n "$i_np" ] || fail "missing ${i_ns}/${i_name}"
done

echo "[PASS] network policy contract checks passed"
