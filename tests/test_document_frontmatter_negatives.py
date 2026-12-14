"""Each front-matter rule of the Markdown profile validator fires on its own fault."""

from __future__ import annotations

import datetime as dt
import importlib.util
import re
import sys
import unittest
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
SPEC = importlib.util.spec_from_file_location(
    "frontmatter_negatives_markdown_profiles",
    SCRIPTS / "validate-markdown-profiles.py",
)
if SPEC is None or SPEC.loader is None:  # pragma: no cover - import boundary
    raise RuntimeError("cannot load markdown profile validator")
PROFILES = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = PROFILES
SPEC.loader.exec_module(PROFILES)

from document_contracts import classify_path, load_registry  # noqa: E402
from common_document_contract import payload_markdown  # noqa: E402

RULE = PurePosixPath("docs/00.workspace/03.process/0003-document-lifecycle.md")
FOLDER_AGENTS = PurePosixPath("docs/AGENTS.md")
AUDIT_FORM = ROOT / "docs/99.templates/02.templates/90.references/audit.template.md"
AUDIT_COLUMNS = [
    "ID",
    "Finding or gap",
    "Requirement",
    "Fact or hypothesis",
    "Severity",
    "Evidence",
    "Action",
    "Acceptance",
]


class FrontmatterNegativeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = load_registry(ROOT)
        cls.source = (ROOT / RULE).read_text(encoding="utf-8")
        # The control is judged on its own `updated` day, so editing the live
        # rule never turns the valid control into a future-dated document.
        match = re.search(r'^updated: "(\d{4}-\d{2}-\d{2})"$', cls.source, re.M)
        assert match, "control has no updated date"
        cls.today = dt.date.fromisoformat(match.group(1))

    def rules(self, text: str, path: PurePosixPath = RULE) -> set[str]:
        profile = next(
            item
            for item in self.registry.profiles
            if item.profile_id == classify_path(self.registry, path).profile_id
        )
        found = PROFILES.validate_document_text(
            text, path, profile, "strict", today=self.today, include_body=False
        )
        return {item.rule_id for item in found if item.rule_id.startswith("FM-")}

    def mutate(self, pattern: str, replacement) -> str:
        text, count = re.subn(pattern, replacement, self.source, count=1, flags=re.M)
        self.assertEqual(count, 1, pattern)
        return text

    def test_valid_control_has_no_frontmatter_finding(self) -> None:
        self.assertEqual(self.rules(self.source), set())

    def test_duplicate_key(self) -> None:
        text = self.mutate(r'^(owner: "platform")$', r'\1\nowner: "platform"')
        self.assertEqual(self.rules(text), {"FM-DUPLICATE-KEY"})

    def test_invalid_date(self) -> None:
        text = self.mutate(r'^updated: ".*"$', 'updated: "2026-13-40"')
        self.assertEqual(self.rules(text), {"FM-DATE"})

    def test_future_date(self) -> None:
        text = self.mutate(r'^updated: ".*"$', 'updated: "2999-01-01"')
        self.assertEqual(self.rules(text), {"FM-FUTURE-DATE"})

    def test_unregistered_key(self) -> None:
        text = self.mutate(r'^(owner: "platform")$', r'\1\nreviewer: "someone"')
        self.assertEqual(self.rules(text), {"FM-KEYSET"})

    def test_key_order(self) -> None:
        text = self.mutate(
            r'^(version: ".*")\n(type: ".*")$', lambda m: f"{m[2]}\n{m[1]}"
        )
        self.assertEqual(self.rules(text), {"FM-KEY-ORDER"})

    def test_forbidden_frontmatter(self) -> None:
        source = (ROOT / FOLDER_AGENTS).read_text(encoding="utf-8")
        self.assertEqual(self.rules(source, FOLDER_AGENTS), set())
        text = '---\ntitle: "x"\n---\n' + source
        self.assertEqual(self.rules(text, FOLDER_AGENTS), {"FM-FORBIDDEN"})


class AuditFormColumnsTest(unittest.TestCase):
    def test_findings_table_has_the_finding_columns(self) -> None:
        text = payload_markdown(
            AUDIT_FORM.read_text(encoding="utf-8"), profile_id="reference/audit"
        )
        # SPEC-0222: the local findings table sits under Conflicts and Gaps after
        # the core audit.findings table.
        section = text.split("### Conflicts and Gaps", 1)[1].split("\n## ", 1)[0]
        lines = section.splitlines()
        headers = [
            (i, [cell.strip() for cell in line.strip("|").split("|")])
            for i, line in enumerate(lines)
            if line.startswith("|")
            and not line.startswith("| ---")
            and (i == 0 or not lines[i - 1].startswith("|"))
        ]
        self.assertEqual(headers[0][1][0], "Finding ID")
        index, columns = next(h for h in headers if h[1][0] == "ID")
        self.assertEqual(columns, AUDIT_COLUMNS)
        self.assertEqual(lines[index + 2].count("작성 규칙"), len(AUDIT_COLUMNS))


if __name__ == "__main__":
    unittest.main()
