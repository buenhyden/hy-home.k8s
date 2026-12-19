"""Task execution rows use one registry-owned table and evidence contract."""

from __future__ import annotations

import importlib.util
import contextlib
import dataclasses
from dataclasses import replace
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

from tests.form_headings import common_shell, form_body

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
from document_contracts import (  # noqa: E402
    TaskExecution,
    load_registry,
    task_contract_issues,
    task_execution_issues,
)
from tests.task_rows import core_row  # noqa: E402
from document_lifecycle import (  # noqa: E402
    LifecycleDocument,
    compare_lifecycle,
    document_from_text,
)


def load_script(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / filename)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


MARKDOWN = load_script("task_execution_markdown", "validate-markdown-profiles.py")
LINKS = load_script("task_execution_links", "validate-links-and-owners.py")
LIFECYCLE_CLI = load_script(
    "task_execution_lifecycle", "validate-document-lifecycle.py"
)
TASK = PurePosixPath(
    "docs/03.specs/0106-stage99-lifecycle-normalization/01.tasks/tsk-0001-example.md"
)
SPEC = TASK.parent.parent / "spec.md"
UPSTREAM = "[VAL-P02-001](../spec.md#criteria)"
RESULTS = ("NOT_RUN", "PASS", "FAIL", "DEFER", "NOT_APPLICABLE")


CORE_WORK_HEADER = "| Item | Work Unit | Owner | Status | Blocker |"
CORE_TRACE_HEADER = "| Item | Upstream criterion | Result | Evidence |"
CORE_CHECK_HEADER = (
    "| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | "
    "Command | Exit | Result | Location | Required | Resolves |"
)
CORE_DECISION_HEADER = (
    "| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | "
    "Current Owner | Reassigned To |"
)


def separator(header: str) -> str:
    return "|" + " --- |" * header.count(" | ") + " --- |"


def recorded(rows) -> list[dict[str, str]]:
    """Compact fixture rows renamed to the core names the rules read."""

    return [core_row("traceability", row) for row in rows]


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip("|").split(" | ")]


def task_text(status: str, rows: list[str]) -> str:
    """Render one Task whose checks and verdicts follow its compact rows.

    A compact row (`row()`) names the work item, criterion, work, owner, state,
    result and evidence. The default renders the core form: Work Items
    for more than one row, the local Lifecycle Traceability and the core evidence
    and decision tables.
    """

    checks, decisions, decided = [], [], set()
    work_rows, trace = [], []
    for number, line in enumerate(rows, 1):
        work, criterion, _, owner, state, result, evidence = _cells(line)
        outcome = result if result in RESULTS else "NOT_RUN"
        linked = re.findall(r"\[VAL-[^\]]+\]\([^)]*\)", criterion)
        located = outcome in ("PASS", "FAIL")
        checks.append(
            f"| EVD-{number:03d} | {', '.join(linked) or criterion} | {work} | "
            f"automated | Synthetic fixture | none | Focused test | "
            f"{'0' if outcome == 'PASS' else ('1' if outcome == 'FAIL' else 'none')} | "
            f"{outcome} | {'tests/fixture.py' if located else 'none'} | true | none |"
        )
        work_rows.append(f"| {work} | {work} | {owner} | {state} | none |")
        trace.append(f"| {work} | {criterion} | {result} | {evidence} |")
        for link in linked:
            if link not in decided:
                decided.add(link)
                accepted = "completed" in (status, state) and outcome == "PASS"
                evd = f"EVD-{number:03d}" if accepted else "none"
                decisions.append(
                    f"| {link} | {'accept' if accepted else 'undecided'} | "
                    f"{'accepted' if accepted else 'pending'} | {evd} | "
                    f"{'Fixture decision' if accepted else 'none'} | "
                    f"{'user' if accepted else 'none'} | platform | none |"
                )
    front = [
        "---",
        'title: "Example"',
        'version: "0.1.0"',
        'type: "sdlc/task"',
        f'status: "{status}"',
        'owner: "platform"',
        'updated: "2026-10-04"',
        'artifact_id: "SPEC-0106-TSK-0001"',
        'parent_ids: ["SPEC-0106-PLAN-0001"]',
        "---",
        "# Task: Example",
    ]
    work_table = (
        [CORE_WORK_HEADER, separator(CORE_WORK_HEADER), *work_rows, ""]
        if len(rows) > 1
        else []
    )
    return "\n".join(
        [
            *front,
            *common_shell(
                form_body(
                    "task",
                    {
                        "Objective and Parent": ["Example."],
                        "Inputs and Authority": [
                            "[Spec](../spec.md) and [Plan](../plan.md)."
                        ],
                        "Work Performed": [
                            "The rows below record the work.",
                            "",
                            *work_table,
                        ],
                        "Blockers and Decisions": [
                            "No blocker is recorded.",
                            "### Lifecycle Traceability",
                            CORE_TRACE_HEADER,
                            separator(CORE_TRACE_HEADER),
                            *trace,
                        ],
                        "Results": [
                            CORE_CHECK_HEADER,
                            separator(CORE_CHECK_HEADER),
                            *checks,
                        ],
                        "Resolution Links": [
                            "The Resolves column names the row each PASS row closes."
                        ],
                        "Criterion Decisions": [
                            CORE_DECISION_HEADER,
                            separator(CORE_DECISION_HEADER),
                            *decisions,
                        ],
                        "Remaining Conditions": ["No condition remains."],
                        "Promotion Receipt": ["No durable contract is promoted."],
                        "Next Owner": ["Example."],
                    },
                )
            ),
            "",
        ]
    )


def row(
    work_id: str = "WORK-001",
    *,
    criterion: str = UPSTREAM,
    status: str = "frontmatter",
    result: str = "NOT_RUN",
    evidence: str = "Execution pending",
) -> str:
    return (
        f"| {work_id} | {criterion} | Verify the change | platform | "
        f"{status} | {result} | {evidence} |"
    )


def _frontmatter(kind: str, artifact: str, extra: str = "") -> list[str]:
    return [
        "---",
        f'title: "{kind.title()}"',
        'version: "0.1.0"',
        f'type: "sdlc/{kind}"',
        'status: "approved"',
        'owner: "platform"',
        'updated: "2026-10-04"',
        f'artifact_id: "{artifact}"',
        *([extra] if extra else []),
        "---",
    ]


def form_spec_text() -> str:
    """A Spec in the COMMON-DOC-FORM-1 shape."""

    return "\n".join(
        [
            *_frontmatter("spec", "SPEC-0106"),
            "# Spec",
            *common_shell(
                form_body(
                    "spec",
                    {
                        "Criteria": [
                            "| Criterion ID | Expected Result |",
                            "| --- | --- |",
                            "| VAL-P02-001 | Focused test PASS |",
                        ],
                        "Verification Strategy": [
                            "Concrete fixture text.",
                            "",
                            # The always core checks table, header-only.
                            "| Check ID | Guarantee | Input | Trust Boundary "
                            "| Required When | Evidence |",
                            "| --- | --- | --- | --- | --- | --- |",
                            "### Lifecycle Traceability",
                            "| Requirement ID | Spec criterion | Architecture "
                            "| Verification method |",
                            "| --- | --- | --- | --- |",
                            "| N/A — approved direct package | VAL-P02-001 "
                            "| None apply: fixture | Focused test |",
                            "",
                        ],
                    },
                )
            ),
        ]
    )


def form_plan_text() -> str:
    """A Plan in the COMMON-DOC-FORM-1 shape."""

    return "\n".join(
        [
            *_frontmatter("plan", "SPEC-0106-PLAN-0001", 'parent_ids: ["SPEC-0106"]'),
            "# Plan",
            *common_shell(
                form_body(
                    "plan",
                    {
                        "Outcome": ["Concrete fixture goal."],
                        "Constraints": [
                            "Concrete fixture text.",
                            "#### Global Constraints",
                            "Keep the approved [Spec](spec.md#scope) parent contract.",
                        ],
                        "Work Units": [
                            "| Work Unit | Criteria | Work | Dependencies | Task "
                            "| Verification |",
                            "| --- | --- | --- | --- | --- | --- |",
                            "| WORK-001 | [VAL-P02-001](spec.md#criteria) | Verify | none | "
                            "[SPEC-0106-TSK-0001](01.tasks/tsk-0001-example.md) | Focused test |",
                            "",
                            # The always core work units table, header-only.
                            "| Work Unit | Outcome | Depends On | Owner | Write Scope "
                            "| Acceptance | Checks |",
                            "| --- | --- | --- | --- | --- | --- | --- |",
                        ],
                        "Selected Checks": [
                            "Concrete fixture text.",
                            "",
                            # The always core checks table, header-only.
                            "| Check ID | Guarantee | Input | Trust Boundary "
                            "| Required When | Evidence |",
                            "| --- | --- | --- | --- | --- | --- |",
                        ],
                        "Durable Owners": [
                            "| Promotion ID | Target Owner | Acceptance | Evidence |",
                            "| --- | --- | --- | --- |",
                            "| none | none | none | No durable contract was introduced |",
                        ],
                    },
                )
            ),
            "",
        ]
    )


def core_task_text(
    status: str | None = "in-progress",
    *,
    items: tuple[tuple[str, str, str], ...] = (
        ("WORK-001", "completed", "PASS"),
        ("WORK-002", "in-progress", "NOT_RUN"),
    ),
    required: str = "true",
    method: str = "automated",
    decision: str = (
        f"| {UPSTREAM} | undecided | pending | none | none | none | platform | none |"
    ),
) -> str:
    """A Task under the core header: Work Items under Work Performed
    for more than one item, the local Lifecycle Traceability, the core evidence and
    criterion tables."""

    work = (
        [CORE_WORK_HEADER, separator(CORE_WORK_HEADER)]
        + [
            f"| {item} | {item} | platform | {state} | none |"
            for item, state, _ in items
        ]
        if len(items) > 1
        else []
    )
    trace = [
        f"| {item} | {UPSTREAM} | {result} | "
        f"{'focused test PASS' if result == 'PASS' else 'Execution pending'} |"
        for item, _, result in items
    ]
    checks = [
        f"| EVD-{number:03d} | {UPSTREAM} | {item} | {method} | Synthetic fixture | "
        f"none | Focused test | {'0' if result == 'PASS' else 'none'} | {result} | "
        f"{'tests/fixture.py' if result == 'PASS' else 'none'} | {required} | none |"
        for number, (item, _, result) in enumerate(items, 1)
    ]
    evidence = [CORE_CHECK_HEADER, separator(CORE_CHECK_HEADER), *checks]
    front = [
        "---",
        'title: "Example"',
        'version: "0.1.0"',
        'type: "sdlc/task"',
        *([f'status: "{status}"'] if status else []),
        'owner: "platform"',
        'updated: "2026-10-04"',
        'artifact_id: "SPEC-0106-TSK-0001"',
        'parent_ids: ["SPEC-0106-PLAN-0001"]',
        "---",
        "# Task: Example",
    ]
    return "\n".join(
        [
            *front,
            *common_shell(
                form_body(
                    "task",
                    {
                        "Objective and Parent": ["Example."],
                        "Inputs and Authority": [
                            "[Spec](../spec.md) and [Plan](../plan.md)."
                        ],
                        "Work Performed": [
                            "The rows below record the work.",
                            "",
                            *work,
                            "",
                        ],
                        "Blockers and Decisions": [
                            "No blocker is recorded.",
                            "### Lifecycle Traceability",
                            CORE_TRACE_HEADER,
                            separator(CORE_TRACE_HEADER),
                            *trace,
                        ],
                        "Results": evidence,
                        "Resolution Links": [
                            "The Resolves column names the row each PASS row closes."
                        ],
                        "Criterion Decisions": [
                            CORE_DECISION_HEADER,
                            separator(CORE_DECISION_HEADER),
                            decision,
                        ],
                        "Remaining Conditions": ["No condition remains."],
                        "Promotion Receipt": ["No durable contract is promoted."],
                        "Next Owner": ["Example."],
                    },
                )
            ),
            "",
        ]
    )


OLD_TASK_H2 = (
    "Overview",
    "Inputs",
    "Task Table",
    "Task Evidence",
    "Criterion Acceptance",
    "Approval and Safety Boundaries",
    "Verification Summary",
)

__all__ = [
    "CORE_CHECK_HEADER",
    "CORE_DECISION_HEADER",
    "CORE_TRACE_HEADER",
    "CORE_WORK_HEADER",
    "LIFECYCLE_CLI",
    "LINKS",
    "LifecycleDocument",
    "MARKDOWN",
    "OLD_TASK_H2",
    "Path",
    "PurePosixPath",
    "RESULTS",
    "ROOT",
    "SCRIPTS",
    "SPEC",
    "TASK",
    "TaskExecution",
    "UPSTREAM",
    "_cells",
    "_frontmatter",
    "annotations",
    "common_shell",
    "compare_lifecycle",
    "contextlib",
    "core_row",
    "core_task_text",
    "dataclasses",
    "document_from_text",
    "form_body",
    "form_plan_text",
    "form_spec_text",
    "hashlib",
    "importlib",
    "io",
    "json",
    "load_registry",
    "load_script",
    "re",
    "recorded",
    "replace",
    "row",
    "separator",
    "shutil",
    "subprocess",
    "sys",
    "task_contract_issues",
    "task_execution_issues",
    "task_text",
    "tempfile",
]
