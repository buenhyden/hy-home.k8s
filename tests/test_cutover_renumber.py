"""The P17 renumbering tool builds a candidate the cutover reader accepts."""

from __future__ import annotations

import io
import json
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout

from tests.test_cutover_candidate import ROOT, CutoverRepositoryCase

SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import cutover_renumber  # noqa: E402

DECISIONS = "docs/02.architecture/02.decisions"
DESCRIPTIONS = "docs/02.architecture/01.descriptions"
LEDGER = "docs/03.specs/work-residue-ledger.json"
README = "docs/03.specs/README.md"
SPEC = "docs/03.specs/0001-gone/spec.md"
DECISION_TEMPLATE = "02.architecture/decision.template.md"
DESCRIPTION_TEMPLATE = "02.architecture/description.template.md"
OPEN_LEDGER = b'{"schema_version": 1, "entries": [{"id": "OPEN-1"}]}\n'


class RenumberCase(CutoverRepositoryCase, unittest.TestCase):
    """A synthetic repository: ADR 2 and 5, AD 3 and 6, one finished Spec."""

    def render(self, template: str, artifact_id: str, body: str = "") -> bytes:
        text = self.template(template, ARTIFACT_ID=artifact_id)
        return (text + f"\nUnique {artifact_id} " + "z" * 2_000 + "\n" + body).encode()

    def setUp(self) -> None:
        super().setUp()
        spec = self.render("03.specs/spec.template.md", "SPEC-0001").replace(
            b'status: "draft"', b'status: "approved"', 1
        )
        self.git.commit_many(
            {
                f"{DECISIONS}/0002-a.md": self.render(DECISION_TEMPLATE, "ADR-0002"),
                f"{DECISIONS}/0005-b.md": self.render(
                    DECISION_TEMPLATE,
                    "ADR-0005",
                    "See [a](./0002-a.md), [d](../01.descriptions/0006-d.md),"
                    " ADR-0002, ADR-0002-DEC-0001 and AD-0006.\n",
                ),
                f"{DESCRIPTIONS}/0003-c.md": self.render(
                    DESCRIPTION_TEMPLATE, "AD-0003"
                ),
                f"{DESCRIPTIONS}/0006-d.md": self.render(
                    DESCRIPTION_TEMPLATE, "AD-0006", "Decided in ADR-0005.\n"
                ),
                SPEC: spec,
                LEDGER: b'{"schema_version": 1, "entries": []}\n',
            }
        )
        self.base = self.oid("HEAD")
        self.record = self.scratch / "record.json"

    def commit_readme(self) -> None:
        self.git.commit_many(
            {
                README: (
                    "# Specs\n\n```text\n03.specs/\n├── 0001-gone/\n"
                    "└── README.md\n```\n\n| Path | Purpose |\n| --- | --- |\n"
                    "| [SPEC-0001 Gone](./0001-gone/) | A finished package. |\n"
                    "| [README](./README.md) | Index. |\n"
                ).encode()
            }
        )

    def run_tool(self, *extra: str, approved_by: str = "operator") -> tuple[int, str]:
        arguments = [
            "--root",
            str(self.root),
            "--record",
            str(self.record),
            "--approved-by",
            approved_by,
            "--approval-ref",
            "approval-1",
            *extra,
        ]
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            result = cutover_renumber.main(arguments)
        return result, output.getvalue()

    def read(self, relative: str) -> str:
        return (self.root / relative).read_text()


class RenumberTest(RenumberCase):
    def test_numbers_are_continuous_with_ad_and_adr_sharing_one_sequence(self) -> None:
        result, output = self.run_tool()
        self.assertEqual(result, 0, output)
        record = json.loads(self.record.read_text())
        self.assertEqual(
            record["identities"],
            {
                "ADR-0002": "ADR-0001",
                "AD-0003": "AD-0002",
                "ADR-0005": "ADR-0003",
                "AD-0006": "AD-0004",
            },
        )
        self.assertEqual(
            record["renamed"],
            {
                f"{DECISIONS}/0002-a.md": f"{DECISIONS}/0001-a.md",
                f"{DECISIONS}/0005-b.md": f"{DECISIONS}/0003-b.md",
                f"{DESCRIPTIONS}/0003-c.md": f"{DESCRIPTIONS}/0002-c.md",
                f"{DESCRIPTIONS}/0006-d.md": f"{DESCRIPTIONS}/0004-d.md",
            },
        )
        self.assertEqual(record["deleted"], [SPEC])
        self.assertEqual(record["snapshot"], self.base)
        self.assertEqual(record["approved_by"], "operator")
        self.assertEqual(record["approval_ref"], "approval-1")
        self.assertFalse((self.root / "docs/03.specs/0001-gone").exists())
        self.assertTrue((self.root / f"{DECISIONS}/0003-b.md").exists())
        self.assertFalse((self.root / f"{DECISIONS}/0005-b.md").exists())

    def test_ids_links_and_registry_phase_are_rewritten(self) -> None:
        self.commit_readme()
        result, output = self.run_tool()
        self.assertEqual(result, 0, output)
        text = self.read(f"{DECISIONS}/0003-b.md")
        self.assertIn('artifact_id: "ADR-0003"', text)
        self.assertIn(
            "See [a](./0001-a.md), [d](../01.descriptions/0004-d.md),"
            " ADR-0001, ADR-0001-DEC-0001 and AD-0004.",
            text,
        )
        self.assertIn("Decided in ADR-0003.", self.read(f"{DESCRIPTIONS}/0004-d.md"))
        readme = self.read(README)
        self.assertNotIn("0001-gone", readme)
        self.assertNotIn("SPEC-0001", readme)
        self.assertIn("[README](./README.md)", readme)
        contract = json.loads(self.read("docs/99.templates/registry.json"))[
            "reference_contract"
        ]
        self.assertEqual(contract["phase"], "current")
        self.assertEqual(contract["pending_disposition"], [])

    def test_the_cutover_reader_accepts_the_record(self) -> None:
        result, output = self.run_tool()
        self.assertEqual(result, 0, output)
        self.git.run("add", "-A")
        self.git.run("commit", "--quiet", "-m", "candidate")
        self.candidate = self.oid("HEAD")
        record = self.record.read_text()
        accepted, output = self.run_check(record)
        self.assertEqual(accepted, 0, output)
        self.assertNotIn("CUTOVER-", output)
        # The same candidate is refused when the record is altered.
        altered = json.loads(record)
        altered["identities"]["AD-0006"] = "AD-0005"
        refused, output = self.run_check(altered)
        self.assertEqual(refused, 1, output)
        self.assertIn("CUTOVER-IDENTITY", output)


class RenumberRefusalTest(RenumberCase):
    def test_an_open_ledger_entry_blocks_the_record(self) -> None:
        self.git.commit_many({LEDGER: OPEN_LEDGER})
        result, output = self.run_tool()
        self.assertEqual(result, 1, output)
        self.assertIn("OPEN-1", output)
        self.assertFalse(self.record.exists())
        self.assertTrue((self.root / SPEC).exists())

    def test_the_rehearsal_flag_empties_the_copy_and_says_so(self) -> None:
        self.git.commit_many({LEDGER: OPEN_LEDGER})
        result, output = self.run_tool("--simulate-empty-ledger")
        self.assertEqual(result, 0, output)
        self.assertIn("SIMULATED", output)
        self.assertEqual(json.loads(self.read(LEDGER))["entries"], [])
        self.assertTrue(self.record.exists())

    def test_an_ambiguous_tail_is_refused_and_nothing_is_written(self) -> None:
        # AD-0007 and ADR-0007 both end in 0007-same.md but renumber apart.
        self.git.commit_many(
            {
                f"{DECISIONS}/0007-same.md": self.render(DECISION_TEMPLATE, "ADR-0007"),
                f"{DESCRIPTIONS}/0007-same.md": self.render(
                    DESCRIPTION_TEMPLATE, "AD-0007"
                ),
            }
        )
        result, output = self.run_tool()
        self.assertEqual(result, 1, output)
        self.assertIn("ambiguous", output)
        self.assertFalse(self.record.exists())
        self.assertTrue((self.root / SPEC).exists())

    def test_an_orphan_reference_that_now_names_another_document_is_reported(
        self,
    ) -> None:
        self.git.commit_many({"notes.txt": b"Gone ADR-0001 and SPEC-0001.\n"})
        result, output = self.run_tool()
        self.assertEqual(result, 0, output)
        self.assertIn("orphan reference ADR-0001", output)
        self.assertIn("names another document", output)
        self.assertIn("removed Spec reference SPEC-0001", output)

    def test_a_lowercase_old_identifier_is_refused(self) -> None:
        self.git.commit_many(
            {
                f"{DECISIONS}/0002-a.md": self.render(
                    DECISION_TEMPLATE, "ADR-0002", "See #adr-0005.\n"
                )
            }
        )
        result, output = self.run_tool()
        self.assertEqual(result, 1, output)
        self.assertIn("adr-0005", output)
        self.assertFalse(self.record.exists())

    def test_a_dirty_worktree_and_a_record_inside_it_are_refused(self) -> None:
        (self.root / "stray.txt").write_text("x\n")
        result, output = self.run_tool()
        self.assertEqual(result, 1, output)
        self.assertIn("clean", output)
        (self.root / "stray.txt").unlink()
        self.record = self.root / "record.json"
        result, output = self.run_tool()
        self.assertEqual(result, 1, output)
        self.assertIn("outside", output)

    def test_an_approval_must_be_nonempty(self) -> None:
        result, output = self.run_tool(approved_by=" ")
        self.assertEqual(result, 1, output)
        self.assertFalse(self.record.exists())


if __name__ == "__main__":
    unittest.main()
