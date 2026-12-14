"""Cutover candidate record: exact match passes, every mismatch is refused."""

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

from tests.git_fixture import GitFixture, ident, lifecycle_registry_fixture

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
SPEC = importlib.util.spec_from_file_location(
    "validate_document_lifecycle_cutover_tested",
    SCRIPTS / "validate-document-lifecycle.py",
)
if SPEC is None or SPEC.loader is None:  # pragma: no cover - import boundary
    raise RuntimeError("cannot load document lifecycle validator")
VALIDATOR = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = VALIDATOR
SPEC.loader.exec_module(VALIDATOR)

from document_lifecycle import (  # noqa: E402
    LifecycleDocument,
    cutover_candidate_diagnostics,
    cutover_expected_text,
    parse_cutover_record,
)

BASE = "a" * 40
DECISIONS = "docs/02.architecture/02.decisions"


def record(**changes: object) -> dict[str, object]:
    value: dict[str, object] = {
        "snapshot": BASE,
        "deleted": ["docs/03.specs/0002-b/spec.md"],
        "renamed": {"docs/03.specs/0005-c/spec.md": "docs/03.specs/0002-c/spec.md"},
        "identities": {"SPEC-0005": "SPEC-0002"},
        "approved_by": "operator",
        "approval_ref": "approval-1",
    }
    value.update(changes)
    return value


def proposed(
    *items: tuple[str, str, str, str],
) -> dict[PurePosixPath, LifecycleDocument]:
    """Each item is (path, profile, status, artifact_id)."""

    return {
        PurePosixPath(path): LifecycleDocument(
            path=PurePosixPath(path),
            profile_id=profile,
            status=status,
            artifact_id=artifact_id,
        )
        for path, profile, status, artifact_id in items
    }


def tree(*extra: tuple[str, str, str, str]):
    return proposed(
        ("docs/03.specs/0001-a/spec.md", "sdlc/spec", "approved", "SPEC-0001"),
        ("docs/03.specs/0002-c/spec.md", "sdlc/spec", "approved", "SPEC-0002"),
        *extra,
    )


class CutoverRecordParseTest(unittest.TestCase):
    def test_a_complete_record_is_read(self) -> None:
        parsed, issue = parse_cutover_record(json.dumps(record()))
        self.assertEqual(issue, "")
        self.assertEqual(parsed.identities, {"SPEC-0005": "SPEC-0002"})

    def test_every_malformed_record_is_refused_with_a_reason(self) -> None:
        missing = record()
        del missing["approval_ref"]
        cases = {
            "not json": "{",
            "not an object": [],
            "missing key": missing,
            "extra key": {**record(), "note": "x"},
            "short snapshot": record(snapshot="abc"),
            "upper snapshot": record(snapshot="A" * 40),
            "deleted not a list": record(deleted="a.md"),
            "deleted duplicate": record(deleted=["a.md", "a.md"]),
            "deleted escaping": record(deleted=["../a.md"]),
            "renamed value": record(renamed={"a.md": 1}),
            "identities empty value": record(identities={"SPEC-0005": ""}),
            "blank approver": record(approved_by=" "),
            "deeply nested": "[" * 200_000,
            "renamed shared target": record(renamed={"a.md": "c.md", "b.md": "c.md"}),
            "identities shared target": record(
                identities={"SPEC-0005": "SPEC-0001", "SPEC-0006": "SPEC-0001"}
            ),
        }
        for name, value in cases.items():
            with self.subTest(name):
                text = value if isinstance(value, str) else json.dumps(value)
                parsed, issue = parse_cutover_record(text)
                self.assertIsNone(parsed)
                self.assertTrue(issue)

    def test_a_repeated_key_is_refused_at_any_level(self) -> None:
        good = json.dumps(record())
        other = "b" * 40
        cases = {
            "top level": good[:-1] + f', "snapshot": "{other}"}}',
            "inside identities": good.replace(
                '"identities": {"SPEC-0005": "SPEC-0002"}',
                '"identities": {"SPEC-0005": "SPEC-0002", "SPEC-0005": "SPEC-0003"}',
            ),
        }
        for name, text in cases.items():
            with self.subTest(name):
                parsed, issue = parse_cutover_record(text)
                self.assertIsNone(parsed)
                self.assertIn("repeated key", issue)


class CutoverExpectedTextTest(unittest.TestCase):
    def test_a_shifted_chain_is_mapped_in_one_pass(self) -> None:
        text = "SPEC-0002 SPEC-0003-PLAN-0001 SPEC-00030 xSPEC-0003"
        mapped = cutover_expected_text(
            text, {"SPEC-0002": "SPEC-0001", "SPEC-0003": "SPEC-0002"}, {}
        )
        self.assertEqual(mapped, "SPEC-0001 SPEC-0002-PLAN-0001 SPEC-00030 xSPEC-0003")

    def test_an_identifier_of_the_other_repository_is_not_mapped(self) -> None:
        mapped = cutover_expected_text(
            "hy-home.docker SPEC-0002, hy-home.docker\nSPEC-0003 and SPEC-0002",
            {"SPEC-0002": "SPEC-0001", "SPEC-0003": "SPEC-0002"},
            {},
        )
        self.assertEqual(
            mapped, "hy-home.docker SPEC-0002, hy-home.docker\nSPEC-0003 and SPEC-0001"
        )

    def test_paths_map_in_full_and_by_differing_tails(self) -> None:
        mapped = cutover_expected_text(
            "docs/a/0005-c/spec.md ../0005-c/spec.md ../0005-c/ 0005-cc/x",
            {},
            {"docs/a/0005-c/spec.md": "docs/a/0002-c/spec.md"},
        )
        self.assertEqual(
            mapped, "docs/a/0002-c/spec.md ../0002-c/spec.md ../0002-c/ 0005-cc/x"
        )


class CutoverDiagnosticsTest(unittest.TestCase):
    def check(self, **overrides: object) -> list[str]:
        arguments: dict[str, object] = {
            "base_commit": BASE,
            "base_documents": {},
            "proposed_documents": tree(),
            "actual_deleted": frozenset({"docs/03.specs/0002-b/spec.md"}),
            "actual_renames": {
                "docs/03.specs/0005-c/spec.md": "docs/03.specs/0002-c/spec.md"
            },
            "actual_identities": {"SPEC-0005": "SPEC-0002"},
            "ledger_text": '{"entries": []}',
            "base_mode": "explicit-ref",
        }
        record_value = overrides.pop("record", record())
        arguments.update(overrides)
        parsed, issue = parse_cutover_record(json.dumps(record_value))
        found = cutover_candidate_diagnostics(parsed, issue, **arguments)
        return [item.rule_id for item in found]

    def test_the_exact_candidate_passes(self) -> None:
        self.assertEqual(self.check(), [])
        self.assertEqual(self.check(ledger_text=None), [])

    def test_a_malformed_record_is_never_a_silent_pass(self) -> None:
        self.assertEqual(self.check(record={"snapshot": BASE}), ["CUTOVER-RECORD"])
        found = cutover_candidate_diagnostics(
            None,
            "unreadable",
            base_commit=BASE,
            base_documents={},
            proposed_documents=tree(),
            actual_deleted=frozenset(),
            actual_renames={},
            actual_identities={},
            ledger_text=None,
            base_mode="staged",
        )
        self.assertEqual([item.rule_id for item in found], ["CUTOVER-RECORD"])

    def test_each_mismatch_has_its_own_code(self) -> None:
        cases = {
            "CUTOVER-SNAPSHOT": {"base_commit": "b" * 40},
            "CUTOVER-DELETION": {
                "actual_deleted": frozenset(
                    {"docs/03.specs/0002-b/spec.md", "docs/03.specs/0009-z/spec.md"}
                )
            },
            "CUTOVER-RENAME": {"actual_renames": {}},
            "CUTOVER-IDENTITY": {"actual_identities": {"SPEC-0005": "SPEC-0003"}},
            "CUTOVER-CONTINUITY": {
                "proposed_documents": tree(
                    (
                        "docs/03.specs/0004-d/spec.md",
                        "sdlc/spec",
                        "approved",
                        "SPEC-0004",
                    )
                )
            },
            "CUTOVER-LEFTOVER": {
                "proposed_documents": tree(
                    ("docs/03.specs/0009-z/spec.md", "sdlc/spec", "draft", "SPEC-0005")
                )
            },
            "CUTOVER-ACTIVE-WORK": {
                "proposed_documents": tree(
                    (
                        "docs/03.specs/0002-c/01.tasks/tsk-0001-x.md",
                        "sdlc/task",
                        "in-progress",
                        "SPEC-0002-TSK-0001",
                    )
                )
            },
            "CUTOVER-LEDGER": {"ledger_text": '{"entries": [{"id": "X"}]}'},
        }
        cases["CUTOVER-LEDGER nested"] = {"ledger_text": "[" * 200_000}
        for code, overrides in cases.items():
            with self.subTest(code):
                found = self.check(**overrides)
                self.assertEqual(found.count(code.split()[0]), 1, found)

    def test_a_deleted_open_base_task_is_active_work(self) -> None:
        path = "docs/03.specs/0002-b/01.tasks/tsk-0001-x.md"
        for status, expected in (("in-progress", 1), ("completed", 0)):
            with self.subTest(status):
                base = proposed((path, "sdlc/task", status, "SPEC-0002-TSK-0001"))
                found = self.check(base_documents=base)
                self.assertEqual(found.count("CUTOVER-ACTIVE-WORK"), expected, found)
        # A Task that stays is judged once, by the remaining-Task rule.
        kept = proposed((path, "sdlc/task", "in-progress", "SPEC-0002-TSK-0001"))
        found = self.check(base_documents=kept, proposed_documents={**tree(), **kept})
        self.assertEqual(found.count("CUTOVER-ACTIVE-WORK"), 1, found)

    def test_terminal_tasks_and_children_do_not_trip_the_checks(self) -> None:
        documents = tree(
            (
                "docs/03.specs/0002-c/01.tasks/tsk-0001-x.md",
                "sdlc/task",
                "completed",
                "SPEC-0002-TSK-0001",
            ),
            (
                "docs/03.specs/0002-c/plan.md",
                "sdlc/plan",
                "approved",
                "SPEC-0002-PLAN-0001",
            ),
        )
        self.assertEqual(self.check(proposed_documents=documents), [])

    def test_a_shifted_chain_may_hold_an_old_identity_at_the_renamed_path(
        self,
    ) -> None:
        # 3 -> 2 and 2 -> 1: SPEC-0002 is an old identity held by its successor.
        value = record(
            deleted=["docs/03.specs/0001-a/spec.md"],
            renamed={
                "docs/03.specs/0002-b/spec.md": "docs/03.specs/0001-b/spec.md",
                "docs/03.specs/0003-c/spec.md": "docs/03.specs/0002-c/spec.md",
            },
            identities={"SPEC-0002": "SPEC-0001", "SPEC-0003": "SPEC-0002"},
        )
        documents = proposed(
            ("docs/03.specs/0001-b/spec.md", "sdlc/spec", "approved", "SPEC-0001"),
            ("docs/03.specs/0002-c/spec.md", "sdlc/spec", "approved", "SPEC-0002"),
        )
        self.assertEqual(
            self.check(
                record=value,
                proposed_documents=documents,
                actual_deleted=frozenset({"docs/03.specs/0001-a/spec.md"}),
                actual_renames=value["renamed"],
                actual_identities=value["identities"],
            ),
            [],
        )

    def test_an_empty_proposed_namespace_is_continuous(self) -> None:
        self.assertEqual(
            self.check(
                record=record(identities={}, renamed={}),
                proposed_documents={},
                actual_renames={},
                actual_identities={},
            ),
            [],
        )


class CutoverRepositoryCase(unittest.TestCase):
    """A synthetic registry seed and a clone of it for each test."""

    @classmethod
    def setUpClass(cls) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="cutover-seed-")
        cls.addClassCleanup(temporary.cleanup)
        cls.seed = Path(temporary.name) / "repository"
        cls.seed.mkdir()
        registry_path = Path("docs/99.templates/registry.json")
        raw = lifecycle_registry_fixture(json.loads((ROOT / registry_path).read_text()))
        target = cls.seed / registry_path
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
            copy = cls.seed / relative
            copy.parent.mkdir(parents=True, exist_ok=True)
            copy.write_bytes((ROOT / relative).read_bytes())
        seed_git = GitFixture(cls.seed)
        seed_git.run("add", "--", "docs/99.templates")
        seed_git.run("commit", "--quiet", "-m", "registry")

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="cutover-")
        self.addCleanup(temporary.cleanup)
        self.scratch = Path(temporary.name)
        self.root = self.scratch / "repository"
        subprocess.run(
            ["git", "clone", "--quiet", str(self.seed), str(self.root)],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.git = GitFixture(self.root)

    def oid(self, ref: str) -> str:
        return self.git.run("rev-parse", ref).decode("ascii").strip()

    def template(self, relative: str, **fields: str) -> str:
        text = (self.root / "docs/99.templates/02.templates" / relative).read_text()
        for key, value in {
            "TITLE": "Synthetic",
            "OWNER": "platform",
            "UPDATED": "2026-11-11",
            "PREDECESSOR_ADR_ID": "N/A",
            "AFFECTED_SPEC_LINK": "N/A",
            "SUBJECT": "hy-home.k8s",
            "CREATED": "2026-11-11",
            **fields,
        }.items():
            text = text.replace("{{" + key + "}}", value)
        return text

    def run_check(self, value: object, *, flag: bool = True) -> tuple[int, str]:
        arguments = [
            "--root",
            str(self.root),
            "--mode",
            "explicit-ref",
            "--from-ref",
            self.base,
            "--to-ref",
            self.candidate,
        ]
        if flag:
            candidate = self.scratch / "candidate.json"
            candidate.write_text(value if isinstance(value, str) else json.dumps(value))
            arguments += ["--cutover-candidate", str(candidate)]
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            result = VALIDATOR.main(arguments)
        return result, output.getvalue()


class CutoverCommandTest(CutoverRepositoryCase):
    """The flag on the command, over synthetic Git history."""

    def setUp(self) -> None:
        super().setUp()
        self.paths = {
            1: f"{DECISIONS}/0001-first.md",
            2: f"{DECISIONS}/0002-second.md",
            5: f"{DECISIONS}/0005-fifth.md",
        }
        self.git.commit_many(
            {path: self.adr(number) for number, path in self.paths.items()}
        )
        self.base = self.oid("HEAD")
        # The candidate: the second ADR leaves and the fifth closes the gap as the second.
        self.new_path = f"{DECISIONS}/0002-fifth.md"
        self.git.run("rm", "--quiet", "--", self.paths[2], self.paths[5])
        self.git.commit_many({self.new_path: self.adr(5, identity=2)})
        self.candidate = self.oid("HEAD")

    def adr(self, number: int, *, identity: int | None = None) -> bytes:
        template = (
            self.root
            / "docs/99.templates/02.templates/02.architecture/product-architecture-decision.template.md"
        )
        text = (
            template.read_text()
            .replace("{{TITLE}}", f"Synthetic decision {number}")
            .replace("{{OWNER}}", "platform")
            .replace("{{UPDATED}}", "2026-11-11")
            .replace("{{ARTIFACT_ID}}", f"PROD-ADR-{identity or number:04d}")
            .replace("{{PREDECESSOR_ADR_ID}}", "N/A")
            .replace("{{SUBJECT}}", "hy-home.k8s")
            .replace("{{CREATED}}", "2026-11-11")
            .replace("{{AFFECTED_SPEC_LINK}}", "N/A")
        )
        return (text + f"\nUnique body {number} " + "z" * 2_000 + "\n").encode()

    def good(self, **changes: object) -> dict[str, object]:
        value: dict[str, object] = {
            "snapshot": self.base,
            "deleted": [self.paths[2]],
            "renamed": {self.paths[5]: self.new_path},
            "identities": {ident("PROD-ADR", 5): ident("PROD-ADR", 2)},
            "approved_by": "operator",
            "approval_ref": "approval-1",
        }
        value.update(changes)
        return value

    def test_the_exact_candidate_passes(self) -> None:
        result, output = self.run_check(self.good())
        self.assertEqual(result, 0, output)
        self.assertNotIn("CUTOVER-", output)

    def test_without_the_flag_the_renumbered_identity_is_refused(self) -> None:
        result, output = self.run_check(None, flag=False)
        self.assertEqual(result, 1, output)
        self.assertIn("LIFECYCLE-IDENTITY-REUSE", output)
        self.assertNotIn("CUTOVER-", output)

    def test_each_record_mismatch_is_refused(self) -> None:
        cases = {
            "CUTOVER-SNAPSHOT": self.good(snapshot="c" * 40),
            "CUTOVER-DELETION": self.good(deleted=[self.paths[2], self.paths[1]]),
            "CUTOVER-RENAME": self.good(renamed={}),
            "CUTOVER-IDENTITY": self.good(
                identities={ident("PROD-ADR", 5): ident("PROD-ADR", 3)}
            ),
            "CUTOVER-RECORD": "{not json",
        }
        for code, value in cases.items():
            with self.subTest(code):
                result, output = self.run_check(value)
                self.assertEqual(result, 1, output)
                self.assertIn(code, output)

    def test_a_wrong_identity_is_not_admitted_by_the_record(self) -> None:
        # The record names a different renumbering, so the second ADR is no longer
        # admitted for this document and the ordinary reuse rule refuses it.
        result, output = self.run_check(
            self.good(identities={ident("PROD-ADR", 5): ident("PROD-ADR", 3)})
        )
        self.assertEqual(result, 1, output)
        self.assertIn("LIFECYCLE-IDENTITY-REUSE", output)

    def test_a_remaining_ledger_entry_is_refused(self) -> None:
        ledger = "docs/03.specs/work-residue-ledger.json"
        self.git.commit_many({ledger: b'{"entries": [{"id": "X"}]}'})
        self.candidate = self.oid("HEAD")
        result, output = self.run_check(self.good())
        self.assertEqual(result, 1, output)
        self.assertIn("CUTOVER-LEDGER", output)

    def test_the_flag_is_refused_outside_comparison_modes(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            result = VALIDATOR.main(
                [
                    "--root",
                    str(self.root),
                    "--mode",
                    "snapshot",
                    "--cutover-candidate",
                    str(self.scratch / "none.json"),
                ]
            )
        self.assertEqual(result, 2, output.getvalue())

    def test_a_missing_record_file_is_refused_not_passed(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            result = VALIDATOR.main(
                [
                    "--root",
                    str(self.root),
                    "--mode",
                    "explicit-ref",
                    "--from-ref",
                    self.base,
                    "--to-ref",
                    self.candidate,
                    "--cutover-candidate",
                    str(self.scratch / "missing.json"),
                ]
            )
        self.assertEqual(result, 1, output.getvalue())
        self.assertIn("CUTOVER-RECORD", output.getvalue())


class CutoverDeletedTaskTest(CutoverRepositoryCase):
    """A non-terminal base Task must not leave through the record."""

    TASK = "docs/03.specs/0001-x/01.tasks/tsk-0001-x.md"

    def commit_task(self, status: str) -> None:
        text = f'---\ntype: "sdlc/task"\nstatus: "{status}"\n---\n\n# Body\n'
        self.git.commit_many({self.TASK: text.encode()})
        self.base = self.oid("HEAD")
        self.git.run("rm", "--quiet", "--", self.TASK)
        self.git.commit_many({"notes.txt": b"x\n"})
        self.candidate = self.oid("HEAD")

    def record(self) -> dict[str, object]:
        return {
            "snapshot": self.base,
            "deleted": [self.TASK],
            "renamed": {},
            "identities": {},
            "approved_by": "operator",
            "approval_ref": "approval-1",
        }

    def test_a_deleted_open_task_is_refused(self) -> None:
        self.commit_task("in-progress")
        result, output = self.run_check(self.record())
        self.assertEqual(result, 1, output)
        self.assertIn("CUTOVER-ACTIVE-WORK", output)

    def test_a_deleted_terminal_task_is_not_active_work(self) -> None:
        self.commit_task("completed")
        result, output = self.run_check(self.record())
        self.assertNotIn("CUTOVER-ACTIVE-WORK", output)


class CutoverRenumberedStateTest(CutoverRepositoryCase):
    """A renumbered document keeps its state: accepted, approved."""

    REQUIREMENTS = "docs/01.requirements"

    def render(self, kind: str, number: int, identity: int, note: str = "") -> bytes:
        if kind == "ADR":
            text = self.template(
                "02.architecture/product-architecture-decision.template.md",
                ARTIFACT_ID=f"PROD-ADR-{identity:04d}",
            ).replace('status: "proposed"', 'status: "accepted"', 1)
        else:
            text = self.template(
                "01.requirements/requirement-package.template.md",
                ARTIFACT_ID=f"REQ-{identity:04d}",
            ).replace('status: "draft"', 'status: "approved"', 1)
        body = f"\nUnique {kind} body {number} " + "z" * 2_000 + "\n" + note
        return (text + body).encode()

    def setUp(self) -> None:
        super().setUp()
        self.gone = {
            "ADR": f"{DECISIONS}/0001-gone.md",
            "REQ": f"{self.REQUIREMENTS}/0001-gone.md",
        }
        self.kept = {
            "ADR": f"{DECISIONS}/0002-kept.md",
            "REQ": f"{self.REQUIREMENTS}/0002-kept.md",
        }
        self.moved = {
            "ADR": f"{DECISIONS}/0001-kept.md",
            "REQ": f"{self.REQUIREMENTS}/0001-kept.md",
        }
        files = {}
        for kind in ("ADR", "REQ"):
            files[self.gone[kind]] = self.render(kind, 1, 1)
            files[self.kept[kind]] = self.render(kind, 2, 2)
        self.git.commit_many(files)
        self.base = self.oid("HEAD")
        for kind in ("ADR", "REQ"):
            self.git.run("rm", "--quiet", "--", self.gone[kind], self.kept[kind])
        self.git.commit_many(
            {self.moved[kind]: self.render(kind, 2, 1) for kind in ("ADR", "REQ")}
        )
        self.candidate = self.oid("HEAD")

    def good(self, **changes: object) -> dict[str, object]:
        value: dict[str, object] = {
            "snapshot": self.base,
            "deleted": sorted(self.gone.values()),
            "renamed": {self.kept[kind]: self.moved[kind] for kind in self.kept},
            "identities": {
                ident("PROD-ADR", 2): ident("PROD-ADR", 1),
                ident("REQ", 2): ident("REQ", 1),
            },
            "approved_by": "operator",
            "approval_ref": "approval-1",
        }
        value.update(changes)
        return value

    def test_an_exact_record_admits_the_renumbered_documents(self) -> None:
        result, output = self.run_check(self.good())
        self.assertEqual(result, 0, output)

    def test_the_same_renumbering_without_a_record_is_refused(self) -> None:
        result, output = self.run_check(None, flag=False)
        self.assertEqual(result, 1, output)
        self.assertIn("LIFECYCLE-CREATE", output)

    def rebuild(self, old_note: str, new_note: str, *, new_body: int = 2) -> None:
        """Replay the base and candidate with notes on the kept documents."""

        self.git.run("reset", "--quiet", "--hard", self.base + "^")
        files = {}
        for kind in ("ADR", "REQ"):
            files[self.gone[kind]] = self.render(kind, 1, 1)
            files[self.kept[kind]] = self.render(kind, 2, 2, old_note)
        self.git.commit_many(files)
        self.base = self.oid("HEAD")
        for kind in ("ADR", "REQ"):
            self.git.run("rm", "--quiet", "--", self.gone[kind], self.kept[kind])
        self.git.commit_many(
            {
                self.moved[kind]: self.render(kind, new_body, 1, new_note)
                for kind in ("ADR", "REQ")
            }
        )
        self.candidate = self.oid("HEAD")

    def test_a_replaced_body_under_a_renumbered_identity_is_refused(self) -> None:
        # The exact record names the right paths and identities, but the new
        # document is a different body, not the renumbered old one.
        self.rebuild("", "", new_body=9)
        result, output = self.run_check(self.good())
        self.assertEqual(result, 1, output)
        self.assertIn("CUTOVER-PAIR-CONTENT", output)

    def test_only_identity_and_path_tokens_may_differ_in_a_pair(self) -> None:
        old = f"\nSee {self.kept['ADR']}, ./0002-kept.md and {ident('PROD-ADR', 2)}.\n"
        new = f"\nSee {self.moved['ADR']}, ./0001-kept.md and {ident('PROD-ADR', 1)}.\n"
        self.rebuild(old, new)
        result, output = self.run_check(self.good())
        self.assertEqual(result, 0, output)
        self.rebuild(old, new + "An added sentence.\n")
        result, output = self.run_check(self.good())
        self.assertEqual(result, 1, output)
        self.assertIn("CUTOVER-PAIR-CONTENT", output)

    def test_a_wrong_identity_is_refused(self) -> None:
        result, output = self.run_check(
            self.good(
                identities={
                    ident("PROD-ADR", 2): ident("PROD-ADR", 1),
                    ident("REQ", 2): ident("REQ", 3),
                }
            )
        )
        self.assertEqual(result, 1, output)
        self.assertIn("CUTOVER-IDENTITY", output)

    def test_an_unlisted_move_is_refused(self) -> None:
        renamed = {self.kept["ADR"]: self.moved["ADR"]}
        result, output = self.run_check(self.good(renamed=renamed))
        self.assertEqual(result, 1, output)
        self.assertIn("CUTOVER-RENAME", output)


if __name__ == "__main__":
    unittest.main()
