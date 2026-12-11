"""The governance ownership register resolves every reference it names."""

from __future__ import annotations

import copy
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import governance_ownership as OWNERSHIP  # noqa: E402

SCHEMA = ROOT / OWNERSHIP.SCHEMA


def _entry(**changes: object) -> dict[str, object]:
    entry: dict[str, object] = {
        "rule_id": "DOC-EXAMPLE",
        "owner_role": "platform",
        "scope": "workspace",
        "status": "active",
        "normative_owner": {"path": "policy.md", "format": "markdown"},
        "value_owner": {"path": "values.json", "format": "json", "pointer": ""},
        "consumers": [{"path": "reader.py", "format": "native"}],
        "projections": [],
    }
    entry.update(changes)
    return entry


class GovernanceOwnershipTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        target = self.root / OWNERSHIP.SCHEMA
        target.parent.mkdir(parents=True)
        shutil.copyfile(SCHEMA, target)
        (self.root / "policy.md").write_text("# Policy\n\n## Rules\n")
        (self.root / "values.json").write_text('{"limits": {"questions": 5}}')
        (self.root / "reader.py").write_text("")

    def run_check(self, *entries: dict[str, object]) -> set[str]:
        register = {
            "contract_id": "WORKSPACE-GOVERNANCE-OWNERSHIP",
            "version": "1.0.1",
            "entries": list(entries),
        }
        (self.root / OWNERSHIP.REGISTER).write_text(json.dumps(register))
        with mock.patch.object(
            OWNERSHIP, "_heading_anchors", return_value=frozenset({"policy", "rules"})
        ):
            return {item.rule_id for item in OWNERSHIP.check(self.root)}

    def test_repository_register_passes(self) -> None:
        self.assertEqual(OWNERSHIP.check(ROOT), [])

    def test_valid_entry_with_empty_pointer_and_anchor_passes(self) -> None:
        owner = {"path": "policy.md", "format": "markdown", "anchor": "rules"}
        self.assertEqual(self.run_check(_entry(normative_owner=owner)), set())
        pointer = {"path": "values.json", "format": "json", "pointer": "/limits"}
        self.assertEqual(self.run_check(_entry(value_owner=pointer)), set())

    def test_duplicate_active_rule_fails(self) -> None:
        self.assertEqual(self.run_check(_entry(), _entry()), {"OWNERSHIP-DUPLICATE"})

    def test_missing_active_path_fails(self) -> None:
        consumer = [{"path": "missing.py", "format": "native"}]
        self.assertEqual(self.run_check(_entry(consumers=consumer)), {"OWNERSHIP-PATH"})

    def test_planned_entry_may_name_a_missing_consumer(self) -> None:
        consumer = [{"path": "missing.py", "format": "native"}]
        planned = _entry(status="planned", consumers=consumer)
        self.assertEqual(self.run_check(planned), set())

    def test_planned_entry_still_needs_its_normative_owner(self) -> None:
        owner = {"path": "absent.md", "format": "markdown"}
        planned = _entry(status="planned", normative_owner=owner)
        self.assertEqual(self.run_check(planned), {"OWNERSHIP-PATH"})

    def test_unknown_anchor_fails(self) -> None:
        owner = {"path": "policy.md", "format": "markdown", "anchor": "nowhere"}
        self.assertEqual(
            self.run_check(_entry(normative_owner=owner)), {"OWNERSHIP-ANCHOR"}
        )

    def test_unresolved_pointer_fails(self) -> None:
        pointer = {"path": "values.json", "format": "json", "pointer": "/limits/x"}
        self.assertEqual(
            self.run_check(_entry(value_owner=pointer)), {"OWNERSHIP-POINTER"}
        )

    def test_active_entry_without_consumer_fails(self) -> None:
        self.assertEqual(self.run_check(_entry(consumers=[])), {"OWNERSHIP-CONSUMER"})

    def test_every_path_field_refuses_paths_outside_the_root(self) -> None:
        for bad in (
            "/etc/passwd",
            "C:/policy.md",
            "C:policy.md",
            "\\\\server\\share\\policy.md",
            "https://example.invalid/policy.md",
            "../policy.md",
            "docs/../../policy.md",
            "policy.md\n",
            "policy\u0007.md",
        ):
            for field in ("normative_owner", "consumer", "projection", "generator"):
                with self.subTest(path=bad, field=field):
                    entry = _entry()
                    if field == "normative_owner":
                        entry["normative_owner"] = {"path": bad, "format": "markdown"}
                    elif field == "consumer":
                        entry["consumers"] = [{"path": bad, "format": "native"}]
                    else:
                        entry["projections"] = [
                            {
                                "path": bad if field == "projection" else "out.md",
                                "format": "markdown",
                                "generated_from": {
                                    "path": "policy.md",
                                    "format": "markdown",
                                },
                                "generator": bad
                                if field == "generator"
                                else "reader.py",
                            }
                        ]
                    self.assertEqual(self.run_check(entry), {"OWNERSHIP-SCHEMA"})

    def test_a_relative_name_with_spaces_and_hangul_passes(self) -> None:
        (self.root / "정책 문서.md").write_text("# 정책\n")
        owner = {"path": "정책 문서.md", "format": "markdown"}
        self.assertEqual(self.run_check(_entry(normative_owner=owner)), set())

    def test_a_symlink_that_leaves_the_root_is_refused(self) -> None:
        outside = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, outside)
        (outside / "policy.md").write_text("# outside\n")
        (self.root / "linked").symlink_to(outside)
        owner = {"path": "linked/policy.md", "format": "markdown"}
        self.assertEqual(
            self.run_check(_entry(normative_owner=owner)), {"OWNERSHIP-PATH"}
        )

    def test_a_1_0_0_register_must_migrate(self) -> None:
        register = {
            "contract_id": "WORKSPACE-GOVERNANCE-OWNERSHIP",
            "version": "1.0.0",
            "entries": [_entry()],
        }
        (self.root / OWNERSHIP.REGISTER).write_text(json.dumps(register))
        self.assertEqual(
            {item.rule_id for item in OWNERSHIP.check(self.root)}, {"OWNERSHIP-SCHEMA"}
        )

    def test_schema_violation_fails_closed(self) -> None:
        broken = copy.deepcopy(_entry())
        broken["status"] = "done"
        self.assertEqual(self.run_check(broken), {"OWNERSHIP-SCHEMA"})


if __name__ == "__main__":
    unittest.main()
