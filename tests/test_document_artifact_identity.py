"""Focused path, uniqueness, and retired artifact identity regressions."""

from __future__ import annotations

import contextlib
import dataclasses
import datetime as dt
import importlib.util
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path, PurePosixPath

from tests.git_fixture import ident

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


def load_module(name: str, path: Path):
    scripts = str(SCRIPTS)
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    specification = importlib.util.spec_from_file_location(name, path)
    if specification is None or specification.loader is None:
        raise AssertionError(f"cannot load {path}")
    module = importlib.util.module_from_spec(specification)
    sys.modules[name] = module
    specification.loader.exec_module(module)
    return module


MARKDOWN = load_module(
    "artifact_identity_markdown", SCRIPTS / "validate-markdown-profiles.py"
)
LIFECYCLE = importlib.import_module("document_lifecycle")

from tests.git_fixture import GitFixture, lifecycle_registry_fixture  # noqa: E402


class PathArtifactIdentityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = MARKDOWN.load_registry(ROOT)
        cls.profiles = {
            profile.profile_id: profile for profile in cls.registry.profiles
        }
        cls.cases = {
            "sdlc/requirement": (
                "docs/01.requirements/0072-example.md",
                "REQ-0072",
            ),
            "sdlc/spec": (
                "docs/03.specs/0072-example/spec.md",
                "SPEC-0072",
            ),
            "sdlc/plan": (
                "docs/03.specs/0072-example/plan.md",
                "SPEC-0072-PLAN-0001",
            ),
            "sdlc/task": (
                "docs/03.specs/0072-example/01.tasks/tsk-0002-example.md",
                "SPEC-0072-TSK-0002",
            ),
            "operation/guide": (
                "docs/05.operations/01.guides/0072-example.md",
                "GDE-0072",
            ),
            "operation/policy": (
                "docs/05.operations/02.policies/0072-example.md",
                "POL-0072",
            ),
            "operation/runbook": (
                "docs/05.operations/03.runbooks/0072-example.md",
                "RUN-0072",
            ),
            "workspace/environment-spec": (
                "docs/00.workspace/05.environment/0072-example.md",
                "WS-ENV-0072",
            ),
            "workspace/maintenance-guide": (
                "docs/00.workspace/06.maintenance/0072-example.md",
                "WS-MNT-0072",
            ),
            "workspace/quality-standard": (
                "docs/00.workspace/04.quality/0072-example.md",
                "WS-QUA-0072",
            ),
            "workspace/process-policy": (
                "docs/00.workspace/03.process/0072-example.md",
                "WS-PRC-0072",
            ),
            "workspace/project": (
                "docs/00.workspace/01.project/0072-example.md",
                "WS-PRJ-0072",
            ),
            "workspace/glossary": (
                "docs/00.workspace/01.project/0072-glossary.md",
                "WS-PRJ-0072",
            ),
            "workspace/architecture-description": (
                "docs/00.workspace/02.architecture/01.descriptions/0072-example.md",
                "WS-AD-0072",
            ),
            "workspace/architecture-decision": (
                "docs/00.workspace/02.architecture/02.decisions/0072-example.md",
                "WS-ADR-0072",
            ),
            "product/architecture-description": (
                "docs/02.architecture/01.descriptions/0072-example.md",
                "PROD-AD-0072",
            ),
            "product/architecture-decision": (
                "docs/02.architecture/02.decisions/0072-example.md",
                "PROD-ADR-0072",
            ),
            "operation/incident": (
                "docs/05.operations/04.incidents/2026/inc-0072-example/incident.md",
                "inc-2026-0072",
            ),
            "operation/postmortem": (
                "docs/05.operations/04.incidents/2026/inc-0072-example/postmortem.md",
                "inc-2026-0072-PM",
            ),
            "reference/audit": (
                "docs/90.references/02.audits/0072-example/m0002-example.md",
                "AUD-0072-m0002",
            ),
            "reference/audit-pack": (
                "docs/90.references/02.audits/0072-example/README.md",
                "AUD-0072",
            ),
            "reference/research": (
                "docs/90.references/01.research/0072-example/m0002-example.md",
                "RES-0072-m0002",
            ),
            "reference/research-pack": (
                "docs/90.references/01.research/0072-example/README.md",
                "RES-0072",
            ),
            "reference/data": (
                "docs/90.references/03.data/0072-example/m0002-example.md",
                "DATA-0072-m0002",
            ),
            "reference/data-pack": (
                "docs/90.references/03.data/0072-example/README.md",
                "DATA-0072",
            ),
        }

    def test_registered_numbered_profiles_have_declared_identity_contracts(
        self,
    ) -> None:
        authored = {
            profile.profile_id
            for profile in self.registry.profiles
            if profile.mode == "authored" and profile.artifact_id_pattern is not None
        }
        self.assertEqual(set(self.cases), authored)
        for profile_id, (raw_path, expected) in self.cases.items():
            with self.subTest(profile=profile_id):
                profile = self.profiles[profile_id]
                path = PurePosixPath(raw_path)
                self.assertEqual(MARKDOWN.classify_path(self.registry, path), profile)
                self.assertEqual(MARKDOWN.expected_artifact_id(path, profile), expected)
                self.assertRegex(expected, profile.artifact_id_pattern)

    @staticmethod
    def _pattern_diagnostics(path, profile, artifact_id):
        text = (ROOT / profile.template).read_text(encoding="utf-8")
        for placeholder, value in {
            "ARTIFACT_ID": artifact_id,
            "OWNER": "platform",
            "UPDATED": "2026-10-05",
            "RETIRED_ROUTE": "docs/legacy.md",
        }.items():
            text = text.replace("{{" + placeholder + "}}", value)
        text = re.sub(r"\{\{[A-Z_]+\}\}", "Fixture", text)
        return [
            diagnostic
            for diagnostic in MARKDOWN.validate_document_text(
                text, path, profile, "strict"
            )
            if diagnostic.expected.startswith("artifact_id matches ")
        ]

    def test_wrong_but_pattern_valid_ids_fail_for_each_numbered_profile(self) -> None:
        for profile_id, (raw_path, expected) in self.cases.items():
            with self.subTest(profile=profile_id):
                profile = self.profiles[profile_id]
                wrong = expected.replace("0072", "0073", 1)
                diagnostics = MARKDOWN.artifact_identity_diagnostics(
                    PurePosixPath(raw_path), profile, {"artifact_id": wrong}
                )
                expected_rule = (
                    "REQUIREMENT-PACKAGE-IDENTITY"
                    if profile_id == "sdlc/requirement"
                    else "ARTIFACT-IDENTITY"
                )
                self.assertEqual(
                    [item.rule_id for item in diagnostics], [expected_rule]
                )
                self.assertIn(expected, diagnostics[0].expected)

    def test_pack_anchor_identity_follows_the_pack_folder_number(self) -> None:
        for profile_id in (
            "reference/audit-pack",
            "reference/research-pack",
            "reference/data-pack",
        ):
            with self.subTest(profile=profile_id):
                raw_path, expected = self.cases[profile_id]
                profile = self.profiles[profile_id]
                path = PurePosixPath(raw_path)
                self.assertEqual(
                    MARKDOWN.artifact_identity_diagnostics(
                        path, profile, {"artifact_id": expected}
                    ),
                    [],
                )
                # A pattern-valid identity of another pack no longer passes.
                other = expected.replace("0072", "0073", 1)
                self.assertEqual(
                    [
                        item.rule_id
                        for item in MARKDOWN.artifact_identity_diagnostics(
                            path, profile, {"artifact_id": other}
                        )
                    ],
                    ["ARTIFACT-IDENTITY"],
                )
                malformed = self._pattern_diagnostics(path, profile, "INVALID")
                self.assertEqual(
                    [item.rule_id for item in malformed], ["FM-VALUE-PATTERN"]
                )

    def test_template_placeholders_are_not_current_ids(self) -> None:
        template_profile = self.profiles["common/template-sdlc-spec"]
        template_path = template_profile.template
        self.assertIsNotNone(template_path)
        template_text = (ROOT / template_path).read_text(encoding="utf-8")
        identities = MARKDOWN.current_artifact_identities(
            (
                (template_path, template_profile, template_text),
                (template_path, template_profile, template_text),
            )
        )
        self.assertEqual(identities, ())

    def test_partial_include_still_detects_duplicate_current_id(self) -> None:
        with tempfile.TemporaryDirectory(prefix="artifact-identity-") as temporary:
            root = Path(temporary)
            shutil.copytree(ROOT / "docs/99.templates", root / "docs/99.templates")
            # TemplateDefinition consumer paths must exist for the registry.
            registry = json.loads(
                (ROOT / "docs/99.templates/registry.json").read_text(encoding="utf-8")
            )
            for profile in registry["profiles"]:
                for named in profile.get("template_definition", {}).get(
                    "consumer_paths", ()
                ):
                    target = root / named
                    if not target.exists():
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(ROOT / named, target)
            source = (
                ROOT / "docs/02.architecture/01.descriptions/"
                "0001-argo-rollouts-progressive-delivery.md"
            ).read_text(encoding="utf-8")
            paths = (
                "docs/02.architecture/01.descriptions/0004-alpha.md",
                "docs/02.architecture/01.descriptions/0004-beta.md",
            )
            for path in paths:
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(source, encoding="utf-8")
            subprocess.run(["git", "init", "--quiet"], cwd=root, check=True)
            subprocess.run(["git", "add", "--", *paths], cwd=root, check=True)
            stdout, stderr = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                result = MARKDOWN.main(
                    ["--root", str(root), "--include-path", paths[0]]
                )
            self.assertEqual(result, 1, stderr.getvalue() or stdout.getvalue())
            self.assertEqual(stdout.getvalue().count("ARTIFACT-IDENTITY-DUPLICATE"), 2)


class CreationStatesTest(unittest.TestCase):
    """The public creation-state derivation that the lifecycle rule and the generator share."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = MARKDOWN.load_registry(ROOT)
        cls.domains = {
            profile.profile_id: profile.lifecycle_domain
            for profile in cls.registry.profiles
            if profile.lifecycle_domain is not None
        }

    def test_declared_initial_states_win(self) -> None:
        self.assertEqual(
            LIFECYCLE.creation_states(self.domains["sdlc/spec"]), ("draft",)
        )
        self.assertEqual(
            LIFECYCLE.creation_states(self.domains["sdlc/task"]),
            ("draft", "ready", "in-progress", "blocked"),
        )

    def test_undeclared_initial_states_are_the_states_without_an_inbound_edge(
        self,
    ) -> None:
        self.assertEqual(
            LIFECYCLE.creation_states(self.domains["operation/guide"]), ("draft",)
        )
        self.assertEqual(
            LIFECYCLE.creation_states(self.domains["product/architecture-decision"]),
            ("proposed",),
        )

    def test_the_requirement_domain_declares_draft_as_its_creation_state(self) -> None:
        self.assertEqual(
            LIFECYCLE.creation_states(self.domains["sdlc/requirement"]), ("draft",)
        )

    def test_a_domain_whose_every_state_has_an_inbound_edge_yields_none(self) -> None:
        # No registry domain keeps this shape, so the value is synthetic: the
        # Requirement domain without its declared creation state.
        synthetic = dataclasses.replace(
            self.domains["sdlc/requirement"], initial_states=None
        )
        self.assertEqual(LIFECYCLE.creation_states(synthetic), ())


class CurrentNamespaceIdentityTest(unittest.TestCase):
    """A new top-level identity must pass its kind's base maximum."""

    @staticmethod
    def document(path: str, artifact_id: str | None, profile: str = "sdlc/spec"):
        return LIFECYCLE.LifecycleDocument(
            path=PurePosixPath(path),
            profile_id=profile,
            status="approved",
            artifact_id=artifact_id,
        )

    def check(self, base, proposed, **kwargs):
        return LIFECYCLE.artifact_identity_reuse_diagnostics(
            {item.path: item for item in base},
            {item.path: item for item in proposed},
            base_mode="staged",
            **kwargs,
        )

    def codes(self, base, proposed, **kwargs):
        return [item.rule_id for item in self.check(base, proposed, **kwargs)]

    def test_unrelated_new_path_cannot_reuse_base_identity(self) -> None:
        old = self.document("docs/x/0072-old.md", "ADR-0072")
        new = self.document("docs/x/0072-new.md", "ADR-0072")
        found = self.check([old], [new])
        self.assertEqual([item.rule_id for item in found], ["LIFECYCLE-IDENTITY-REUSE"])
        self.assertIn("reserved at another", found[0].observed_transition)

    def test_new_identity_must_exceed_the_base_maximum_of_its_kind(self) -> None:
        base = [
            self.document("docs/s/0003-a/spec.md", "SPEC-0003"),
            self.document("docs/s/0007-b/spec.md", "SPEC-0007"),
        ]
        for number, refused in ((2, True), (5, True), (7, True), (8, False)):
            with self.subTest(number=number):
                new = self.document(
                    f"docs/s/{number:04d}-n/spec.md", f"SPEC-{number:04d}"
                )
                found = self.check(base, [new])
                self.assertEqual(bool(found), refused)
                if refused and number != 7:
                    self.assertEqual(found[0].rule_id, "LIFECYCLE-IDENTITY-REUSE")
                    self.assertIn("0007", found[0].observed_transition)

    def test_other_kinds_do_not_raise_the_maximum(self) -> None:
        base = [self.document("docs/r/0009-a.md", "REQ-0009", "sdlc/requirement")]
        self.assertEqual(
            self.codes(base, [self.document("docs/s/0001-n/spec.md", "SPEC-0001")]),
            [],
        )

    def test_an_empty_namespace_admits_the_first_number(self) -> None:
        new = self.document("docs/s/0001-n/spec.md", "SPEC-0001")
        self.assertEqual(self.codes([], [new]), [])
        self.assertEqual(
            self.codes([], [self.document("docs/s/0002-n/spec.md", "SPEC-0002")]), []
        )

    def test_each_architecture_family_numbers_its_own_sequence(self) -> None:
        # A02B: a description family and a decision family never share numbers.
        base = [self.document("docs/a/0005-a.md", ident("PROD-AD", 5))]
        for artifact_id, refused in (
            (ident("PROD-AD", 4), True),
            (ident("PROD-AD", 6), False),
            (ident("PROD-ADR", 4), False),
        ):
            with self.subTest(artifact_id=artifact_id):
                new = self.document("docs/d/0099-n.md", artifact_id)
                self.assertEqual(bool(self.check(base, [new])), refused)

    def test_children_follow_their_parent_and_are_not_numbered_alone(self) -> None:
        base = [
            self.document("docs/s/0009-a/spec.md", "SPEC-0009"),
            self.document("docs/s/0009-a/plan.md", "SPEC-0009-PLAN-0003"),
        ]
        child = self.document("docs/s/0010-n/plan.md", "SPEC-0010-PLAN-0001")
        self.assertEqual(self.codes(base, [child]), [])
        self.assertEqual(LIFECYCLE.top_level_identity("SPEC-0010-PLAN-0001"), None)
        self.assertEqual(LIFECYCLE.top_level_identity("RES-0002-m0001"), None)
        self.assertEqual(LIFECYCLE.top_level_identity("inc-2026-0003-PM"), None)
        self.assertEqual(LIFECYCLE.top_level_identity("inc-2026-0003"), ("inc-2026", 3))

    def test_unchanged_edited_and_exited_documents_pass(self) -> None:
        spec = self.document("docs/s/0165-x/spec.md", "SPEC-0165")
        edited = dataclasses.replace(spec, status="completed")
        self.assertEqual(self.codes([spec], [spec]), [])
        self.assertEqual(self.codes([spec], [edited]), [])
        self.assertEqual(self.codes([spec], []), [])

    def test_cutover_identities_admit_exactly_the_renumbered_values(self) -> None:
        base = [
            self.document("docs/s/0001-a/spec.md", "SPEC-0001"),
            self.document("docs/s/0005-b/spec.md", "SPEC-0005"),
        ]
        moved = self.document("docs/s/0002-b/spec.md", "SPEC-0002")
        other = self.document("docs/s/0003-c/spec.md", "SPEC-0003")
        mapping = {"SPEC-0005": "SPEC-0002"}
        self.assertEqual(self.codes(base, [moved], cutover_identities=mapping), [])
        self.assertEqual(self.codes(base, [moved]), ["LIFECYCLE-IDENTITY-REUSE"])
        self.assertEqual(
            self.codes(base, [other], cutover_identities=mapping),
            ["LIFECYCLE-IDENTITY-REUSE"],
        )


class StagedMergeIdentityTest(unittest.TestCase):
    """A merge in progress treats the merged parent's identities as existing."""

    DECISIONS = "docs/02.architecture/02.decisions"

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="identity-merge-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "repository"
        self.root.mkdir()
        registry_path = Path("docs/99.templates/registry.json")
        raw = lifecycle_registry_fixture(json.loads((ROOT / registry_path).read_text()))
        target = self.root / registry_path
        target.parent.mkdir(parents=True)
        target.write_text(json.dumps(raw))
        for relative in {
            "docs/99.templates/01.contracts/document-profile.schema.json",
            "docs/99.templates/01.contracts/common-document-contract.json",
            *(
                item["template_source"]
                for item in raw["profiles"]
                if item["template_source"] is not None
            ),
        }:
            copy = self.root / relative
            copy.parent.mkdir(parents=True, exist_ok=True)
            copy.write_bytes((ROOT / relative).read_bytes())
        self.git = GitFixture(self.root)
        self.git.run("add", "--", "docs/99.templates")
        self.git.run("commit", "--quiet", "-m", "registry")
        self.git.run("branch", "-M", "main")
        self.git.commit_many({self.path(1): self.adr(1)})

    def path(self, number: int) -> str:
        return f"{self.DECISIONS}/{number:04d}-decision.md"

    def adr(self, number: int) -> bytes:
        template = (
            self.root
            / "docs/99.templates/02.templates/02.architecture/product-architecture-decision.template.md"
        )
        text = (
            template.read_text()
            .replace("{{TITLE}}", f"Synthetic decision {number}")
            .replace("{{OWNER}}", "platform")
            .replace("{{UPDATED}}", "2026-11-11")
            .replace("{{ARTIFACT_ID}}", f"PROD-ADR-{number:04d}")
            .replace("{{PREDECESSOR_ADR_ID}}", "N/A")
            .replace("{{SUBJECT}}", "hy-home.k8s")
            .replace("{{CREATED}}", "2026-11-11")
            .replace("{{AFFECTED_SPEC_LINK}}", "N/A")
        )
        return (text + f"\nUnique body {number} " + "z" * 2_000 + "\n").encode()

    def staged(self) -> tuple[int, str]:
        spec = importlib.util.spec_from_file_location(
            "validate_document_lifecycle_identity_merge",
            SCRIPTS / "validate-document-lifecycle.py",
        )
        validator = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = validator
        spec.loader.exec_module(validator)
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            result = validator.main(["--root", str(self.root), "--mode", "staged"])
        return result, output.getvalue()

    def merge_side_with_lower_identity(self) -> None:
        self.git.run("checkout", "--quiet", "-b", "side", "HEAD")
        self.git.commit_many({self.path(3): self.adr(3)})
        self.git.run("checkout", "--quiet", "main")
        self.git.commit_many({self.path(5): self.adr(5)})
        self.git.run("merge", "--no-commit", "--no-ff", "side")

    def test_an_identity_from_the_merged_parent_is_not_new(self) -> None:
        self.merge_side_with_lower_identity()
        result, output = self.staged()
        self.assertNotIn("LIFECYCLE-IDENTITY-REUSE", output)
        self.assertEqual(result, 0, output)

    def test_a_new_identity_below_the_maximum_is_still_refused_in_a_merge(
        self,
    ) -> None:
        self.merge_side_with_lower_identity()
        (self.root / self.path(4)).write_bytes(self.adr(4))
        self.git.run("add", "--", self.path(4))
        result, output = self.staged()
        self.assertEqual(result, 1, output)
        self.assertIn("LIFECYCLE-IDENTITY-REUSE", output)
        self.assertIn(self.path(4), output)

    def test_a_merged_identity_held_at_another_base_path_is_refused(self) -> None:
        other = f"{self.DECISIONS}/0003-other.md"
        self.git.run("checkout", "--quiet", "-b", "side", "HEAD")
        self.git.commit_many({other: self.adr(3)})
        self.git.run("checkout", "--quiet", "main")
        self.git.commit_many({self.path(3): self.adr(3)})
        self.git.run("merge", "--no-commit", "--no-ff", "side")
        result, output = self.staged()
        self.assertEqual(result, 1, output)
        self.assertIn("reserved at another document path", output)
        self.assertIn(other, output)


class ScopedDocumentMetadataTests(unittest.TestCase):
    def test_scoped_cli_keeps_global_duplicate_identity_and_pending_census(self):
        # SPEC-0225 (Q07-H01): two current requirement documents, found by the
        # route rather than by number; the unrelated one borrows the other's ID.
        found = sorted(
            (ROOT / "docs/01.requirements").glob("[0-9][0-9][0-9][0-9]-*.md")
        )
        selected_path, unrelated_path = found[0], found[1]
        unrelated = PurePosixPath(unrelated_path.relative_to(ROOT).as_posix())
        selected = selected_path.relative_to(ROOT).as_posix()

        def artifact_id(path: Path) -> str:
            line = next(
                item
                for item in path.read_text(encoding="utf-8").splitlines()
                if item.startswith("artifact_id: ")
            )
            return line.split('"')[1]

        borrowed, own = artifact_id(selected_path), artifact_id(unrelated_path)
        source_registry = MARKDOWN.load_registry(ROOT)
        language = dataclasses.replace(
            source_registry.document_language,
            pending_paths=frozenset({unrelated}),
        )
        registry = dataclasses.replace(source_registry, document_language=language)
        original_read = MARKDOWN.read_repository_text

        def duplicate_identity(root, path):
            text = original_read(root, path)
            if path == unrelated:
                return text.replace(
                    f'artifact_id: "{own}"', f'artifact_id: "{borrowed}"', 1
                )
            return text

        output = io.StringIO()
        with (
            mock.patch.object(MARKDOWN, "load_registry", return_value=registry),
            mock.patch.object(
                MARKDOWN, "read_repository_text", side_effect=duplicate_identity
            ),
            contextlib.redirect_stdout(output),
        ):
            code = MARKDOWN.main(
                (
                    "--root",
                    str(ROOT),
                    "--format",
                    "json",
                    "--change-scope",
                    f"--changed-path={selected}",
                )
            )
        self.assertEqual(code, 1)
        self.assertIn("ARTIFACT-IDENTITY-DUPLICATE", output.getvalue())
        self.assertIn("LANG-PENDING", output.getvalue())

    def test_change_scope_cli_rejects_zero_malformed_and_explicit_audit(self):
        for options in (
            ("--change-scope",),
            ("--changed-path=docs/README.md",),
            ("--change-scope", "--changed-path=docs//README.md"),
            (
                "--change-scope",
                "--changed-path=docs/README.md",
                "--body-contracts=audit",
            ),
        ):
            with (
                self.subTest(options=options),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                self.assertEqual(MARKDOWN.main(options), 2)

    def test_unselected_body_is_skipped_but_malformed_frontmatter_still_fails(self):
        # SPEC-0225: a current requirement document found by route, not number.
        path = PurePosixPath(
            sorted((ROOT / "docs/01.requirements").glob("[0-9][0-9][0-9][0-9]-*.md"))[0]
            .relative_to(ROOT)
            .as_posix()
        )
        registry = MARKDOWN.load_registry(ROOT)
        profile = MARKDOWN.classify_path(registry, path)
        source = (ROOT / path).read_text(encoding="utf-8")
        self.assertIn("## Traceability", source)
        broken = source.replace("## Traceability", "## Missing Traceability", 1)
        broken = broken.replace('owner: "platform"', "owner: 3", 1)
        full = MARKDOWN.validate_document_text(
            broken, path, profile, "strict", today=dt.date(2026, 10, 9)
        )
        metadata_only = MARKDOWN.validate_document_text(
            broken,
            path,
            profile,
            "strict",
            today=dt.date(2026, 10, 9),
            include_body=False,
        )
        self.assertIn("BODY-HEADING-REQUIRED", {item.rule_id for item in full})
        self.assertIn("FM-OWNER", {item.rule_id for item in metadata_only})
        self.assertNotIn(
            "BODY-HEADING-REQUIRED", {item.rule_id for item in metadata_only}
        )


if __name__ == "__main__":
    unittest.main()
