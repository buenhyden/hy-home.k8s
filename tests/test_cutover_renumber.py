"""The P17 renumbering tool builds a candidate the cutover reader accepts."""

from __future__ import annotations

import io
import json
import re
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout

from tests.git_fixture import ident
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


def adr(number: int) -> str:
    return ident("ADR", number)


def ad(number: int) -> str:
    return ident("AD", number)


OPEN_LEDGER = b'{"schema_version": 1, "entries": [{"id": "OPEN-1"}]}\n'


class RenumberCase(CutoverRepositoryCase, unittest.TestCase):
    """A synthetic repository: ADR 2 and 5, AD 3 and 6, one finished Spec."""

    def render(self, template: str, artifact_id: str, body: str = "") -> bytes:
        text = self.template(template, ARTIFACT_ID=artifact_id)
        return (text + f"\nUnique {artifact_id} " + "z" * 2_000 + "\n" + body).encode()

    def neutralise_seed(self) -> None:
        """Lift the seed's own identifiers out of the synthetic number range.

        The registry and templates copied from the real tree name real
        documents; after the P17 renumbering those numbers are small and would
        read as orphans of this four-document repository.
        """

        token = re.compile(
            rb"(?<![A-Za-z0-9])((?:REQ|ADR|AD|GDE|POL|RUN|AUD|RES)-)0([0-9]{3})(?![0-9])"
        )
        changed = {}
        for path in self.git.run("ls-files", "-z").decode().split("\0"):
            if path:
                data = (self.root / path).read_bytes()
                lifted = token.sub(rb"\g<1>9\2", data)
                if lifted != data:
                    changed[path] = lifted
        if changed:
            self.git.commit_many(changed)

    def setUp(self) -> None:
        super().setUp()
        self.neutralise_seed()
        spec = self.render("03.specs/spec.template.md", "SPEC-0001").replace(
            b'status: "draft"', b'status: "approved"', 1
        )
        self.git.commit_many(
            {
                f"{DECISIONS}/0002-a.md": self.render(DECISION_TEMPLATE, adr(2)),
                f"{DECISIONS}/0005-b.md": self.render(
                    DECISION_TEMPLATE,
                    adr(5),
                    "See [a](./0002-a.md), [d](../01.descriptions/0006-d.md),"
                    f" {adr(2)}, {adr(2)}-DEC-0001 and {ad(6)}.\n",
                ),
                f"{DESCRIPTIONS}/0003-c.md": self.render(DESCRIPTION_TEMPLATE, ad(3)),
                f"{DESCRIPTIONS}/0006-d.md": self.render(
                    DESCRIPTION_TEMPLATE, ad(6), f"Decided in {adr(5)}.\n"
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
                adr(2): adr(1),
                ad(3): ad(2),
                adr(5): adr(3),
                ad(6): ad(4),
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
        self.assertIn(f'artifact_id: "{adr(3)}"', text)
        self.assertIn(
            "See [a](./0001-a.md), [d](../01.descriptions/0004-d.md),"
            f" {adr(1)}, {adr(1)}-DEC-0001 and {ad(4)}.",
            text,
        )
        self.assertIn(f"Decided in {adr(3)}.", self.read(f"{DESCRIPTIONS}/0004-d.md"))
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
        altered["identities"][ad(6)] = ad(5)
        refused, output = self.run_check(altered)
        self.assertEqual(refused, 1, output)
        self.assertIn("CUTOVER-IDENTITY", output)


class RenumberUntouchedTest(RenumberCase):
    def test_an_identifier_of_the_other_repository_is_kept_and_not_an_orphan(
        self,
    ) -> None:
        text = (
            f"hy-home.docker {adr(1)}, hy-home.docker {adr(2)}, hy-home.docker\n"
            f"{adr(5)} and {adr(2)}.\n"
        )
        self.git.commit_many({"notes.txt": text.encode()})
        result, output = self.run_tool()
        self.assertEqual(result, 0, output)
        self.assertNotIn(f"orphan reference {adr(1)}", output)
        self.assertEqual(
            self.read("notes.txt"),
            f"hy-home.docker {adr(1)}, hy-home.docker {adr(2)}, hy-home.docker\n"
            f"{adr(5)} and {adr(1)}.\n",
        )

    def test_the_changelog_and_published_references_are_never_rewritten(self) -> None:
        published = f'---\ntitle: "x"\nstatus: "published"\n---\n\nSee {adr(2)}.\n'
        draft = published.replace("published", "draft")
        files = {
            "CHANGELOG.md": f"# Changelog\n\n- Accept {adr(2)}\n".encode(),
            "docs/90.references/01.research/0001-x/m0001-x.md": published.encode(),
            "docs/90.references/01.research/0001-x/m0002-y.md": draft.encode(),
        }
        self.git.commit_many(files)
        result, output = self.run_tool()
        self.assertEqual(result, 0, output)
        for path in list(files)[:2]:
            self.assertEqual(self.read(path), files[path].decode(), path)
        self.assertIn(f"See {adr(1)}.", self.read(list(files)[2]))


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
        # The AD and the ADR numbered seven both end in 0007-same.md but renumber apart.
        self.git.commit_many(
            {
                f"{DECISIONS}/0007-same.md": self.render(DECISION_TEMPLATE, adr(7)),
                f"{DESCRIPTIONS}/0007-same.md": self.render(
                    DESCRIPTION_TEMPLATE, ad(7)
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
        # Only an Archived Lineage table may keep it; the tool warns and keeps it.
        self.git.commit_many(
            {
                "notes.md": (
                    "# Notes\n\n##### Archived Lineage\n\n| ID | Fate |\n"
                    f"| --- | --- |\n| {adr(1)} | gone |\n\nSPEC-0001 is gone.\n"
                ).encode()
            }
        )
        result, output = self.run_tool()
        self.assertEqual(result, 0, output)
        self.assertIn(f"orphan reference {adr(1)}", output)
        self.assertIn("names another document", output)
        self.assertIn("removed Spec reference SPEC-0001", output)
        self.assertIn(f"| {adr(1)} | gone |", self.read("notes.md"))

    def test_an_orphan_inside_the_new_range_outside_lineage_is_refused(self) -> None:
        # ADR and AD are one sequence of four: the first number is held by no document.
        self.git.commit_many(
            {
                "notes.txt": f"Gone {adr(1)} and {ad(4)}.\n".encode(),
                "more.md": f"# More\n\nSee {ad(1)} again.\n".encode(),
            }
        )
        result, output = self.run_tool()
        self.assertEqual(result, 1, output)
        for expected in ("notes.txt", "more.md", adr(1), ad(4), ad(1)):
            self.assertIn(expected, output)
        self.assertFalse(self.record.exists())
        self.assertTrue((self.root / SPEC).exists())
        self.assertTrue((self.root / f"{DECISIONS}/0005-b.md").exists())

    def test_an_orphan_after_the_lineage_section_is_still_refused(self) -> None:
        self.git.commit_many(
            {
                "notes.md": (
                    "# Notes\n\n## Part\n\n##### Archived Lineage\n\n"
                    f"| {adr(1)} | gone |\n\n## Next\n\nSee {adr(1)}.\n"
                ).encode()
            }
        )
        result, output = self.run_tool()
        self.assertEqual(result, 1, output)
        self.assertIn("notes.md", output)

    def test_orphans_beyond_the_range_or_under_the_specs_folder_are_kept(self) -> None:
        self.git.commit_many(
            {
                "notes.txt": b"Gone ADR-0072 and ADR-9001.\n",
                README: f"# Specs\n\nOnce {adr(1)}.\n".encode(),
            }
        )
        result, output = self.run_tool()
        self.assertEqual(result, 0, output)
        self.assertIn("orphan reference ADR-0072", output)

    def test_the_released_changelog_is_exempt_from_the_orphan_refusal(self) -> None:
        # Its released sections are checked against their tags and cannot be reworded.
        self.git.commit_many(
            {"CHANGELOG.md": f"# Changelog\n\n- Accept {adr(1)}\n".encode()}
        )
        result, output = self.run_tool()
        self.assertEqual(result, 0, output)
        self.assertIn(f"orphan reference {adr(1)}", output)

    def test_a_published_reference_is_exempt_from_the_orphan_refusal(self) -> None:
        # A published reference member may change only its status, version,
        # updated and link destinations, so it cannot be reworded either.
        self.git.commit_many(
            {
                "docs/90.references/01.research/0001-x/m0001-x.md": (
                    f'---\ntitle: "x"\nstatus: "published"\n---\n\nSee {adr(1)}.\n'
                ).encode(),
                "docs/90.references/01.research/0001-x/m0002-y.md": (
                    f'---\ntitle: "y"\nstatus: "draft"\n---\n\nSee {adr(1)}.\n'
                ).encode(),
            }
        )
        result, output = self.run_tool()
        self.assertEqual(result, 1, output)
        self.assertIn("m0002-y.md", output)
        self.assertNotIn("m0001-x.md", output)

    def test_a_lowercase_old_identifier_is_refused(self) -> None:
        self.git.commit_many(
            {
                f"{DECISIONS}/0002-a.md": self.render(
                    DECISION_TEMPLATE, adr(2), f"See #{adr(5).lower()}.\n"
                )
            }
        )
        result, output = self.run_tool()
        self.assertEqual(result, 1, output)
        self.assertIn(adr(5).lower(), output)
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
