"""Shared seed repository and helpers for the split lifecycle history regressions."""

from __future__ import annotations

import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path, PurePosixPath

from tests.git_fixture import GitFixture, lifecycle_registry_fixture


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
SPEC = importlib.util.spec_from_file_location(
    "validate_document_lifecycle_cumulative_history_tested",
    SCRIPTS / "validate-document-lifecycle.py",
)
if SPEC is None or SPEC.loader is None:  # pragma: no cover - import boundary
    raise RuntimeError("cannot load document lifecycle validator")
VALIDATOR = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = VALIDATOR
SPEC.loader.exec_module(VALIDATOR)

from document_contracts import load_registry  # noqa: E402


class LifecycleHistoryTestCase(unittest.TestCase):
    """One seeded repository per class and one private clone per test."""

    path = ".agents/governance/cumulative-history.md"

    @classmethod
    def setUpClass(cls) -> None:
        cls.seed_temporary = tempfile.TemporaryDirectory(
            prefix="lifecycle-history-seed-"
        )
        cls.addClassCleanup(cls.seed_temporary.cleanup)
        cls.seed_root = Path(cls.seed_temporary.name) / "repository"
        cls.seed_root.mkdir()
        registry_path = Path("docs/99.templates/registry.json")
        raw_registry = lifecycle_registry_fixture(
            json.loads((ROOT / registry_path).read_text())
        )
        # These synthetic lifecycle documents exercise transitions, not the
        # production contract owner's closed path inventory.
        for profile in raw_registry["profiles"]:
            if profile["id"] == "governance/rule":
                profile["path_pattern"] = (
                    r"^\.agents/governance/(?:cumulative-history|"
                    r"cumulative-history-second|source|other|repeated)\.md$"
                )
        target_registry = cls.seed_root / registry_path
        target_registry.parent.mkdir(parents=True)
        target_registry.write_text(json.dumps(raw_registry))
        templates = {
            profile["template_source"]
            for profile in raw_registry["profiles"]
            if profile["template_source"] is not None
        }
        for relative in {
            "docs/99.templates/01.contracts/document-profile.schema.json",
            "docs/99.templates/01.contracts/common-document-contract.json",
            *templates,
        }:
            target = cls.seed_root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((ROOT / relative).read_bytes())
        seed_git = GitFixture(cls.seed_root)
        seed_git.run("add", "--", "docs/99.templates")
        seed_git.run("commit", "--quiet", "-m", "registry")

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="lifecycle-history-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / "repository"
        subprocess.run(
            ["git", "clone", "--quiet", str(self.seed_root), str(self.root)],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.git = GitFixture(self.root)
        self.base = self.oid("HEAD")
        self.primary_branch = (
            self.git.run("symbolic-ref", "--short", "HEAD").decode("ascii").strip()
        )
        self._registry = None

    @property
    def registry(self):
        if self._registry is None:
            self._registry = load_registry(self.root)
        return self._registry

    def oid(self, ref: str) -> str:
        return self.git.run("rev-parse", ref).decode("ascii").strip()

    def document(self, status: str, body: str | None = None) -> bytes:
        if body is None:
            body = "unique cumulative history content " + "z" * 4_096
        sections = "".join(
            f"## {heading}\n\n{body}\n\n"
            for heading in (
                "Overview",
                "Authority Boundary",
                "Governance Context",
                "Current Contract",
                "Validation and Refresh",
                "Related Documents",
            )
        )
        return (
            "---\n"
            'title: "Cumulative history"\n'
            'version: "0.1.0"\n'
            'type: "governance/rule"\n'
            f'status: "{status}"\n'
            'owner: "platform"\n'
            'updated: "2026-08-31"\n'
            "---\n\n# Cumulative history\n\n"
            f"{sections}"
        ).encode()

    def commit(self, status: str, body: str | None = None) -> str:
        self.git.commit(self.path, self.document(status, body))
        return self.oid("HEAD")

    def commit_path(
        self,
        path: str,
        status: str,
        body: str | None = None,
    ) -> str:
        self.git.commit(path, self.document(status, body))
        return self.oid("HEAD")

    def invoke(self, mode: str, **refs: str) -> tuple[int, str]:
        arguments = ["--root", str(self.root), "--mode", mode]
        for name, value in refs.items():
            arguments.extend(["--" + name.replace("_", "-"), value])
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            result = VALIDATOR.main(arguments)
        return result, output.getvalue()

    def commit_reviewed_activation(self, path: str | None = None) -> str:
        """Record the real current review edge for an intended legal activation."""
        target = self.path if path is None else path
        self.commit_path(target, "in-review")
        return self.commit_path(target, "active")

    def explicit(self, start: str, end: str) -> tuple[int, str]:
        return self.invoke("explicit-ref", from_ref=start, to_ref=end)

    def proved(self, start: str, end: str) -> bool:
        return VALIDATOR._history_proves_cumulative_create(
            self.root,
            self.registry,
            PurePosixPath(self.path),
            start,
            end,
        )

    def registered_task_document(self, status: str = "draft") -> bytes:
        """Render the actual registered form, retaining its real Git provenance."""
        template = next(
            profile.template
            for profile in self.registry.profiles
            if profile.profile_id == "sdlc/task"
        )
        text = (self.root / template).read_text()
        substitutions = {
            "{{TITLE}}": "Registered template history",
            "{{OWNER}}": "platform",
            "{{UPDATED}}": "2026-10-05",
            "{{ARTIFACT_ID}}": "SPEC-9999-TSK-0001",
            "{{PARENT_ID}}": "SPEC-9999-PLAN-0001",
            "{{SPEC_RELATIVE_PATH}}": "../spec.md",
        }
        for placeholder, value in substitutions.items():
            text = text.replace(placeholder, value)
        self.assertNotIn("{{", text)
        text = text.replace("WORK-001", "WORK-004")
        if status == "completed":
            text = (
                text.replace(
                    "| NOT_RUN | Pending named repository evidence |",
                    "| PASS | [Synthetic fixture result](#next-owner) |",
                )
                .replace(
                    "| NOT_RUN | none | true | none |",
                    "| NOT_RUN | none | true | none |\n"
                    "| EVD-002 | [AC-0001](../spec.md#criteria) "
                    "| WORK-004 | automated | Exact revision or fixture | none "
                    "| Named deterministic check | 0 "
                    "| PASS | [Synthetic fixture result](#next-owner) | true | EVD-001 |",
                )
                .replace(
                    "| undecided | pending | none | none | none |",
                    "| accept | accepted | EVD-002 | Synthetic fixture accepted "
                    "| operator |",
                )
            )
        return text.replace('status: "draft"', f'status: "{status}"', 1).encode()

    def registered_task_history(self) -> tuple[PurePosixPath, str]:
        """Create template-derived owner documents and every legal Task transition."""
        package = "docs/03.specs/9999-template-history"
        for name, profile_id, artifact_id in (
            ("spec.md", "sdlc/spec", "SPEC-9999"),
            ("plan.md", "sdlc/plan", "SPEC-9999-PLAN-0001"),
        ):
            template = next(
                profile.template
                for profile in self.registry.profiles
                if profile.profile_id == profile_id
            )
            text = (self.root / template).read_text()
            for placeholder, value in {
                "{{TITLE}}": "Registered template history",
                "{{OWNER}}": "platform",
                "{{UPDATED}}": "2026-10-05",
                "{{ARTIFACT_ID}}": artifact_id,
                "{{PARENT_ID}}": "SPEC-9999",
                "{{SPEC_RELATIVE_PATH}}": "spec.md",
                "{{TASK_RELATIVE_PATH}}": "01.tasks/tsk-0001-copy.md",
            }.items():
                text = text.replace(placeholder, value)
            text = text.replace(
                "| {{DURABLE_CONTRACT}} | [{{CURRENT_AUTHORITY_TITLE}}]"
                "({{CURRENT_AUTHORITY_PATH}}) | {{ACCEPTANCE_CONDITION}} "
                "| {{LOCATION_IN_OWNER}} |",
                "| none | none | none | No durable contract was introduced |",
            )
            self.assertNotIn("{{", text)
            self.git.commit(f"{package}/{name}", text.encode())
            self.git.commit(
                f"{package}/{name}",
                text.replace('status: "draft"', 'status: "approved"', 1).encode(),
            )
        self.base = self.oid("HEAD")
        target = PurePosixPath(f"{package}/01.tasks/tsk-0001-copy.md")
        for status in ("draft", "ready", "in-progress", "completed"):
            self.git.commit(target.as_posix(), self.registered_task_document(status))
        return target, self.oid("HEAD")
