#!/usr/bin/env python3
"""Compare the pinned platform versions with their upstream releases.

Reads the pins of the chart Applications, the bootstrap charts and k3s, reads
the public release indexes, and prints a Markdown report. It changes nothing.
`upstream-versions.yml` puts the report in one issue; a version change stays a
reviewed pull request. A release that cannot be read is reported as unknown,
never as current.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

import yaml

from validation.dependency_release_age import UnknownAge, load_policy, not_before
from validation.platform.assurance import chart_applications

LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
MAX_BYTES = 32 * 1024 * 1024
STABLE = re.compile(r"v?([0-9]{1,9})\.([0-9]{1,9})\.([0-9]{1,9})(?:\+k3s([0-9]{1,9}))?")
BOOTSTRAP = Path("infrastructure/bootstrap-local.sh")
K3D = Path("infrastructure/k3d/k3d-cluster.yaml")
BOOTSTRAP_REPOSITORIES = {
    "argo/argo-cd": "https://argoproj.github.io/argo-helm",
    "metallb/metallb": "https://metallb.github.io/metallb",
}
K3S_RELEASES = "https://api.github.com/repos/k3s-io/k3s/releases?per_page=100"


def version_key(version: str) -> tuple[int, ...] | None:
    """A sortable key for a stable release; None for a prerelease or other text."""
    match = STABLE.fullmatch(version)
    return tuple(int(part or 0) for part in match.groups()) if match else None


def bump(old: tuple[int, ...], new: tuple[int, ...]) -> str:
    return "major" if old[0] != new[0] else "minor" if old[1] != new[1] else "patch"


def pins(root: Path) -> list[tuple[str, str, str, str]]:
    """Each component as (label, chart, its repository or K3S_RELEASES, pin)."""
    found = []
    for _, document in chart_applications(root):
        source = document["spec"]["source"]
        found.append(
            (
                document["metadata"]["name"],
                source["chart"],
                source["repoURL"],
                str(source["targetRevision"]),
            )
        )
    bootstrap = (root / BOOTSTRAP).read_text(encoding="utf-8")
    for chart, repository in BOOTSTRAP_REPOSITORIES.items():
        match = re.search(
            rf"^helm upgrade --install \S+ {re.escape(chart)} \\\n\s+--version (\S+)",
            bootstrap,
            re.M,
        )
        if match is None:
            raise ValueError(f"no pin for {chart} in {BOOTSTRAP}")
        name = chart.split("/")[1]
        found.append((name, name, repository, match.group(1)))
    image = yaml.load((root / K3D).read_text(encoding="utf-8"), LOADER)["image"]
    found.append(
        ("k3s", "k3s", K3S_RELEASES, image.rsplit(":", 1)[1].replace("-k3s", "+k3s"))
    )
    return found


def request_for(url: str) -> urllib.request.Request:
    request = urllib.request.Request(url, headers={"User-Agent": "chart-version-check"})
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        # A redirect to another host must not carry the token.
        request.add_unredirected_header("Authorization", f"Bearer {token}")
    return request


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(request_for(url), timeout=30) as response:
        body = response.read(MAX_BYTES + 1)
        # A sized read does not raise when the connection ends early.
        if response.length and len(body) <= MAX_BYTES:
            raise ValueError("release index is incomplete")
    if len(body) > MAX_BYTES:
        raise ValueError("release index is too large")
    return body


def _time(value: object) -> dt.datetime | None:
    if isinstance(value, str):
        try:
            value = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    if not isinstance(value, dt.datetime):
        return None
    return value if value.tzinfo else value.replace(tzinfo=dt.UTC)


def releases(name: str, source: str, read) -> dict[str, dt.datetime | None]:
    """Every published version of a component with its release time."""
    if source == K3S_RELEASES:
        rows = [
            (row["tag_name"], row["published_at"])
            for row in json.loads(read(source))
            if not row["prerelease"] and not row["draft"]
        ]
    else:
        index = yaml.load(read(source.rstrip("/") + "/index.yaml"), LOADER)
        rows = [
            (str(row["version"]), row.get("created")) for row in index["entries"][name]
        ]
    return {version: _time(created) for version, created in rows}


def compare(name, pinned, published, policy, now, advisories=None) -> dict | None:
    """The newest release and the newest one past its waiting period, or None."""
    current = version_key(pinned)
    if current is None:
        raise ValueError("the pinned version is not a stable release")
    if pinned not in published:
        raise ValueError("the pinned version is not in the release index")
    newer = sorted(
        (key, version)
        for version in published
        if (key := version_key(version)) is not None and key > current
    )
    if not newer:
        return None
    ready = "없음"
    for key, version in newer:
        advisory = (advisories or {}).get((name, version))
        try:
            earliest = not_before(
                policy,
                ecosystem="helm",
                name=name,
                bump=bump(current, key),
                released_at=published[version],
                security_fix=bool(advisory),
                security_severity=advisory.get("severity") if advisory else None,
                cvss=advisory.get("cvss") if advisory else None,
                kev=bool(advisory.get("kev")) if advisory else False,
                now=now,
            )
        except UnknownAge:
            continue
        if earliest <= now:
            ready = version
    key, version = newer[-1]
    released = published[version]
    return {
        "newest": version,
        "bump": bump(current, key),
        "released": released.date().isoformat() if released else "알 수 없음",
        "ready": ready,
    }


def _load_advisories(path: Path | None) -> dict[tuple[str, str], dict]:
    if path is None:
        return {}
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("advisories file must be a JSON list")
    found: dict[tuple[str, str], dict] = {}
    for item in raw:
        if not isinstance(item, dict):
            raise ValueError("each advisory entry must be a JSON object")
        chart = item.get("name")
        version = item.get("version")
        if not isinstance(chart, str) or not isinstance(version, str):
            raise ValueError("each advisory entry needs string name and version")
        found[(chart, version)] = item
    return found


def report(root: Path, read, now: dt.datetime, advisories=None) -> tuple[str, bool]:
    """The Markdown report, and whether it holds anything to look at."""
    policy = load_policy(root)
    rows, unknown, current = [], [], []
    cache: dict[str, bytes] = {}

    def cached(url: str) -> bytes:
        if url not in cache:
            cache[url] = read(url)
        return cache[url]

    for name, chart, source, pinned in pins(root):
        try:
            found = compare(
                chart,
                pinned,
                releases(chart, source, cached),
                policy,
                now,
                advisories=advisories,
            )
        except Exception as error:  # noqa: BLE001 - one bad index hides no other
            print(f"[WARN] {name}: {type(error).__name__}", file=sys.stderr)
            unknown.append(f"`{name}` ({pinned})")
            continue
        if found is None:
            current.append(f"`{name}` {pinned}")
        else:
            rows.append(
                f"| `{name}` | {pinned} | {found['newest']} | {found['bump']} "
                f"| {found['released']} | {found['ready']} |"
            )
    lines = [f"확인 시각: {now:%Y-%m-%d %H:%M} UTC", ""]
    if rows:
        lines += [
            "| 구성 요소 | 고정 버전 | 최신 버전 | 종류 | 출시일 | 대기 기간이 지난 최신 |",
            "| --- | --- | --- | --- | --- | --- |",
            *rows,
            "",
        ]
    if unknown:
        lines += [f"**확인하지 못함(최신이라는 뜻이 아님):** {', '.join(unknown)}", ""]
    if current:
        lines += [f"최신: {', '.join(current)}", ""]
    lines.append(
        "출시일은 릴리스 색인에 적힌 시각이고, 대기 기간은 "
        "`.github/dependency-policy.json`을 따릅니다. "
        "High/Critical(CVSS >= 7.0 또는 KEV) 보안 수정만 대기 없이 즉시 적용하며 "
        "Low/Moderate는 일반 대기 기간을 유지합니다. "
        "버전은 검토한 PR로만 바꾸며, k3s는 클러스터 재구축이 필요합니다."
    )
    return "\n".join(lines) + "\n", bool(rows or unknown)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--advisories-file",
        type=Path,
        default=None,
        help="optional JSON list of {name, version, severity, cvss, kev} security advisories",
    )
    arguments = parser.parse_args()
    text, attention = report(
        arguments.root,
        fetch,
        dt.datetime.now(dt.UTC),
        advisories=_load_advisories(arguments.advisories_file),
    )
    print(text, end="")
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as stream:
            stream.write(f"attention={'true' if attention else 'false'}\n")
            stream.write(f"report<<REPORT_END\n{text}REPORT_END\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
