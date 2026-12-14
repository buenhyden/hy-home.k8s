# ESO가 실제로 참조하는 경로만 허용
path "secret/data/platform/argocd" {
  capabilities = ["read", "list"]
}

path "secret/metadata/platform/argocd" {
  capabilities = ["read", "list"]
}

path "secret/data/platform/notifications" {
  capabilities = ["read", "list"]
}

path "secret/metadata/platform/notifications" {
  capabilities = ["read", "list"]
}

# Prometheus HTTP API Basic Auth for Alloy, Kiali and Rollouts (PROD-ADR-0016)
path "secret/data/platform/prometheus-api" {
  capabilities = ["read", "list"]
}

path "secret/metadata/platform/prometheus-api" {
  capabilities = ["read", "list"]
}

# Grafana Viewer service account token for Kiali (PROD-ADR-0016)
path "secret/data/platform/grafana-api" {
  capabilities = ["read", "list"]
}

path "secret/metadata/platform/grafana-api" {
  capabilities = ["read", "list"]
}

# Bearer token for the in-cluster Alloy OTLP export to the HOME receiver (PROD-ADR-0023)
path "secret/data/platform/k8s-otlp" {
  capabilities = ["read", "list"]
}

path "secret/metadata/platform/k8s-otlp" {
  capabilities = ["read", "list"]
}
