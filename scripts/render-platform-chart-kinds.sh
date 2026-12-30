#!/usr/bin/env bash
# render-platform-chart-kinds.sh — render platform Helm Applications, compare kinds with the
# AppProject allow-lists and check each kind that has a vendored schema
# Usage: bash scripts/render-platform-chart-kinds.sh [repo-root]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEFAULT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

usage() {
  printf 'Usage: bash scripts/render-platform-chart-kinds.sh [repo-root]\n'
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

if [[ "$#" -gt 1 ]]; then
  echo "ERR unexpected argument(s): $*" >&2
  usage >&2
  exit 2
fi

ROOT_INPUT="${1:-$DEFAULT_ROOT}"
if [[ ! -d "$ROOT_INPUT" ]]; then
  echo "ERR repo root does not exist: $ROOT_INPUT" >&2
  exit 1
fi
ROOT_DIR="$(cd "$ROOT_INPUT" && pwd)"

for required_path in \
  "$ROOT_DIR/gitops/apps/root" \
  "$ROOT_DIR/gitops/clusters/local/appproject-platform.yaml"; do
  if [[ ! -e "$required_path" ]]; then
    echo "ERR expected repo root at $ROOT_INPUT; missing ${required_path#"$ROOT_DIR"/}" >&2
    usage >&2
    exit 1
  fi
done

if ! command -v python3 >/dev/null 2>&1; then
  echo "ERR python3 is required for Helm render review" >&2
  exit 1
fi

if ! python3 -c 'import yaml' >/dev/null 2>&1; then
  echo "ERR python3 PyYAML package is required for Helm render review" >&2
  exit 1
fi

if ! command -v helm >/dev/null 2>&1; then
  echo "ERR helm is required to render platform chart Applications" >&2
  exit 1
fi

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

python3 - "$ROOT_DIR" "$TMP_DIR" "$SCRIPT_DIR" <<'PY'
import json
import pathlib
import os
import subprocess
import sys

import yaml

sys.path.insert(0, sys.argv[3])
from validation.platform import assurance  # noqa: E402

root = pathlib.Path(sys.argv[1]).resolve()
tmp_dir = pathlib.Path(sys.argv[2]).resolve()
platform_project_path = root / "gitops/clusters/local/appproject-platform.yaml"
helm_env = os.environ.copy()
helm_env["HELM_CACHE_HOME"] = str(tmp_dir / "helm-cache")
helm_env["HELM_CONFIG_HOME"] = str(tmp_dir / "helm-config")
helm_env["HELM_DATA_HOME"] = str(tmp_dir / "helm-data")
(tmp_dir / "helm-cache").mkdir(parents=True, exist_ok=True)
(tmp_dir / "helm-config").mkdir(parents=True, exist_ok=True)
(tmp_dir / "helm-data").mkdir(parents=True, exist_ok=True)

cluster_scoped_kinds = {
    "APIService",
    "ClusterAnalysisTemplate",
    "ClusterIssuer",
    "ClusterRole",
    "ClusterRoleBinding",
    "CustomResourceDefinition",
    "IngressClass",
    "IPAddressPool",
    "L2Advertisement",
    "MutatingWebhookConfiguration",
    "Namespace",
    "PriorityClass",
    "StorageClass",
    "ValidatingWebhookConfiguration",
}


def load_yaml(path: pathlib.Path):
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def api_group(api_version: str) -> str:
    return "" if "/" not in api_version else api_version.split("/", 1)[0]


platform_project = load_yaml(platform_project_path)
spec = platform_project.get("spec") or {}
cluster_allowed = {
    (item.get("group") or "", item.get("kind") or "")
    for item in spec.get("clusterResourceWhitelist", [])
    if isinstance(item, dict)
}
namespace_allowed = {
    (item.get("group") or "", item.get("kind") or "")
    for item in spec.get("namespaceResourceWhitelist", [])
    if isinstance(item, dict)
}

chart_apps = []
try:
    applications = assurance.chart_applications(root)
except ValueError as error:
    raise SystemExit(f"[FAIL] {error}")
for path, document in applications:
    source = document["spec"]["source"]
    chart = source["chart"]
    metadata = document.get("metadata") or {}
    helm = source.get("helm") or {}
    unread = sorted(set(helm) - {"releaseName", "values", "skipCrds"})
    if unread:
        raise SystemExit(f"[FAIL] {path.name}: helm keys this check does not read: {', '.join(unread)}")
    destination = (document.get("spec") or {}).get("destination") or {}
    chart_apps.append(
        {
            "name": metadata.get("name"),
            "repo": source.get("repoURL"),
            "chart": chart,
            "version": source.get("targetRevision"),
            "release": helm.get("releaseName") or metadata.get("name"),
            "namespace": destination.get("namespace") or "default",
            "values": helm.get("values") or "",
        }
    )

if not chart_apps:
    raise SystemExit("no Helm chart Applications found under gitops/apps/root")

rows = []
violations = []
unchecked = set()
schemas = {
    **{gvk: assurance.load_schema(assurance.SCHEMA_DIR, gvk) for gvk in assurance._schema_manifest(assurance.SCHEMA_DIR)},
    **{gvk: assurance.load_crd_schema(assurance.CRD_SCHEMA_DIR, gvk) for gvk in assurance._crd_schema_manifest(assurance.CRD_SCHEMA_DIR)},
}
# Render for the Kubernetes version the vendored schemas describe.
kube_version = json.loads((assurance.SCHEMA_DIR / "manifest.json").read_text(encoding="utf-8"))["kubernetesVersion"]
for app in chart_apps:
    values_path = None
    if app["values"]:
        values_path = tmp_dir / f"{app['name']}-values.yaml"
        values_path.write_text(app["values"], encoding="utf-8")

    command = [
        "helm",
        "template",
        str(app["release"]),
        str(app["chart"]),
        "--repo",
        str(app["repo"]),
        "--version",
        str(app["version"]),
        "--namespace",
        str(app["namespace"]),
        "--kube-version",
        kube_version,
        "--include-crds",
    ]
    if values_path is not None:
        command.extend(["-f", str(values_path)])

    # One retry: a chart repository that fails twice fails the check.
    for attempt in (1, 2):
        try:
            result = subprocess.run(command, cwd=root, text=True, capture_output=True, check=False, env=helm_env, timeout=60)
        except subprocess.TimeoutExpired:
            error = "helm template timed out after 60 s"
        else:
            if result.returncode == 0:
                break
            error = result.stderr[-4000:]
    else:
        print(f"[FAIL] {app['name']}: chart render failed twice: {error}", file=sys.stderr)
        raise SystemExit(1)

    rendered = []
    try:
        documents = list(yaml.safe_load_all(result.stdout))
    except yaml.YAMLError:
        violations.append(f"{app['name']}: chart rendered invalid YAML")
        documents = []
    for document in documents:
        if document is None:
            continue
        kind = document.get("kind") if isinstance(document, dict) else None
        api_version = document.get("apiVersion") if isinstance(document, dict) else None
        if not isinstance(kind, str) or not isinstance(api_version, str):
            violations.append(f"{app['name']}: chart rendered an object without apiVersion or kind")
            continue
        group = api_group(api_version)
        rendered.append((group, kind))
        allowed = cluster_allowed if kind in cluster_scoped_kinds else namespace_allowed
        if (group, kind) not in allowed:
            violations.append(f"{app['name']}: {group or 'core'}/{kind} is missing from the platform AppProject")
        gvk = f"{api_version}:{kind}"
        if gvk not in schemas:
            unchecked.add(gvk)
        elif assurance.schema_findings(schemas[gvk], document):
            name = (document.get("metadata") or {}).get("name")
            violations.append(f"{app['name']}: {kind}/{name} does not match its schema")

    if not rendered:
        violations.append(f"{app['name']}: chart rendered no object")

    rendered_kinds = ", ".join(
        f"{group + '/' if group else ''}{kind}" for group, kind in sorted(set(rendered))
    )
    rows.append(
        [
            str(app["name"]),
            str(app["chart"]),
            str(app["version"]),
            str(app["namespace"]),
            rendered_kinds,
        ]
    )

print("| Application | Chart | Target revision | Namespace | Rendered apiVersion/kinds |")
print("| --- | --- | --- | --- | --- |")
for row in rows:
    print("| " + " | ".join(row) + " |")

if violations:
    print()
    print("[FAIL] rendered platform charts:")
    for violation in violations:
        print(f"- {violation}")
    raise SystemExit(1)

print()
print("[INFO] kinds without a vendored schema, not checked: " + (", ".join(sorted(unchecked)) or "none"))
print("[PASS] rendered platform chart kinds are covered by the AppProject and match their vendored schemas")
PY
