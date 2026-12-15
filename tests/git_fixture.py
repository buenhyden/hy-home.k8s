#!/usr/bin/env python3
"""Shared Git object fixture for archive and lifecycle regressions.

Two suites carried their own copy of this helper and three more imported one
of them from a test module, so importing a fixture re-ran that module's own
tests. The helper lives beside the other shared case data instead.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any


def ident(kind: str, number: int) -> str:
    """An identifier built from its parts.

    A literal such as `ADR-0001` in a test names whatever document holds that
    number after the P17 renumbering; the tool rewrites it or refuses it. A
    fixture whose meaning depends on a small number builds it here instead.
    """

    return f"{kind}-{number:04d}"


def lifecycle_registry_fixture(raw: dict[str, Any]) -> dict[str, Any]:
    """Keep the document profiles and form predicates used by lifecycle fixtures."""

    selected = {
        "governance/rule",
        "product/architecture-description",
        "product/architecture-decision",
        "sdlc/spec",
        "sdlc/plan",
        "common/program-non-target",
        *(domain["profile_ids"][0] for domain in raw["lifecycle_domains"]),
    }
    profiles = [{**profile} for profile in raw["profiles"] if profile["id"] in selected]
    for profile in profiles:
        # A kept body contract names only kept profiles.
        contract = (profile.get("relationships") or {}).get("body_contract")
        if contract:
            profile["relationships"] = {
                **profile["relationships"],
                "body_contract": {
                    **contract,
                    **{
                        key: [item for item in contract[key] if item in selected]
                        for key in (
                            "allowed_source_profile_ids",
                            "allowed_target_profile_ids",
                        )
                        if key in contract
                    },
                },
            }
    roles = {profile.get("document_role") for profile in profiles}

    def sections(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        result = []
        for item in items:
            scoped = {**item, "children": sections(item["children"])}
            if applicability := item.get("applicability"):
                sources = [
                    source
                    for source in applicability["source_profile_ids"]
                    if source in selected
                ]
                if not sources:
                    continue
                scoped["applicability"] = {
                    **applicability,
                    "source_profile_ids": sources,
                }
            result.append(scoped)
        return result

    # Navigation and language keep only the selected profiles' entries.
    navigation = raw["readme_navigation"]
    language = raw["document_language"]
    registry = {
        **raw,
        "readme_navigation": {
            **navigation,
            "profiles": {
                key: value
                for key, value in navigation["profiles"].items()
                if key in selected
            },
        },
        "document_language": {
            **language,
            "korean_first_profiles": [
                item for item in language["korean_first_profiles"] if item in selected
            ],
        },
    }
    common_document = raw["common_document_contract"]
    profile_kinds = {
        profile_id: kind
        for profile_id, kind in common_document["profile_kinds"].items()
        if profile_id in selected
    }
    declared_kinds = set(common_document["profile_kinds"].values()) | set(
        common_document["unused_kinds"]
    )
    return {
        **registry,
        "profiles": profiles,
        "common_document_contract": {
            **common_document,
            "profile_kinds": profile_kinds,
            "unused_kinds": sorted(declared_kinds - set(profile_kinds.values())),
        },
        "lifecycle_domains": [
            {
                **domain,
                "profile_ids": [
                    item for item in domain["profile_ids"] if item in selected
                ],
            }
            for domain in raw["lifecycle_domains"]
        ],
        "common_forms": {
            **raw["common_forms"],
            "forms": [
                {**form, "sections": sections(form["sections"])}
                for form in raw["common_forms"]["forms"]
                if form["form_id"] in roles
            ],
        },
    }


class GitFixture:
    """Create exact Git objects without consulting the repository worktree."""

    def __init__(self, root: Path, *, initialize: bool = True) -> None:
        self.root = root
        if initialize:
            self.run("init", "--quiet")
        self.run("config", "user.email", "archive-fixture@example.invalid")
        self.run("config", "user.name", "Archive Fixture")

    def run(self, *args: str, input_bytes: bytes | None = None) -> bytes:
        completed = subprocess.run(
            ["git", *args],
            cwd=self.root,
            input=input_bytes,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        if completed.returncode != 0:
            raise AssertionError(
                f"fixture git command failed: git {' '.join(args)}: "
                f"{completed.stderr.decode('utf-8', errors='replace')}"
            )
        return completed.stdout

    def commit(self, relative_path: str, payload: bytes) -> tuple[str, str]:
        commit, blobs = self.commit_many({relative_path: payload})
        return commit, blobs[relative_path]

    def commit_many(self, files: dict[str, bytes]) -> tuple[str, dict[str, str]]:
        for relative_path, payload in files.items():
            path = self.root / relative_path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
        self.run("--literal-pathspecs", "add", "--", *files)
        self.run("commit", "--quiet", "-m", "fixture")
        commit = self.run("rev-parse", "HEAD").decode("ascii").strip()
        blobs = {
            relative_path: self.run("rev-parse", f"HEAD:{relative_path}")
            .decode("ascii")
            .strip()
            for relative_path in files
        }
        return commit, blobs
