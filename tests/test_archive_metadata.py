#!/usr/bin/env python3
"""An archived record must state its deprecation, date, reason and successor."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validation.archive_metadata import archive_metadata_diagnostics  # noqa: E402

COMPLETE = (
    '---\ntitle: "Old guide"\nstatus: "deprecated"\narchived_at: "2026-12-13"\n'
    'archive_reason: "Replaced by the current environment guide"\n'
    'superseded_by: "WS-ENV-0001"\n---\n\n# Old guide\n'
)


class ArchiveMetadataTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="archive-metadata-")
        self.root = Path(self.temporary.name)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def check(self, name: str, text: str) -> list[str]:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return archive_metadata_diagnostics(self.root, [name])

    def test_a_complete_record_passes(self) -> None:
        self.assertEqual(self.check("docs/98.archive/superseded/a.md", COMPLETE), [])

    def test_a_record_missing_a_field_fails(self) -> None:
        for field in ("archived_at", "archive_reason", "superseded_by"):
            with self.subTest(field=field):
                text = "\n".join(
                    line for line in COMPLETE.split("\n") if not line.startswith(field)
                )
                found = self.check("docs/98.archive/superseded/a.md", text)
                self.assertEqual(len(found), 1)
                self.assertIn(field, found[0])

    def test_a_record_that_is_not_deprecated_fails(self) -> None:
        text = COMPLETE.replace('"deprecated"', '"active"')
        found = self.check("docs/98.archive/superseded/a.md", text)
        self.assertIn("status: deprecated", found[0])

    def test_a_record_without_frontmatter_fails_and_routers_pass(self) -> None:
        self.assertEqual(len(self.check("docs/98.archive/x/b.md", "# B\n")), 1)
        self.assertEqual(self.check("docs/98.archive/README.md", "# Archive\n"), [])
        self.assertEqual(self.check("docs/05.operations/c.md", "# C\n"), [])


if __name__ == "__main__":
    unittest.main()
