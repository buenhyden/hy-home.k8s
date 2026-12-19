"""Task execution contract and adopted parent governance tests."""

from __future__ import annotations

from pathlib import PurePosixPath
import json
import re
import unittest

from tests.task_execution_contract_support import (
    CORE_CHECK_HEADER,
    CORE_TRACE_HEADER,
    CORE_WORK_HEADER,
    LIFECYCLE_CLI,
    LINKS,
    LifecycleDocument,
    MARKDOWN,
    ROOT,
    SPEC,
    TASK,
    UPSTREAM,
    compare_lifecycle,
    dataclasses,
    document_from_text,
    form_body,
    hashlib,
    load_registry,
    replace,
    row,
    separator,
    task_contract_issues,
    task_text,
)


class TaskExecutionContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = load_registry(ROOT)
        cls.profile = next(
            profile
            for profile in cls.registry.profiles
            if profile.profile_id == "sdlc/task"
        )

    def rules(self, text: str) -> set[str]:
        """Profile findings plus the Task row, check and verdict contract."""

        found = {
            item.rule_id
            for item in MARKDOWN.validate_document_text(
                text, TASK, self.profile, "strict"
            )
        }
        binding = self.profile.body_contract.task_execution
        state = re.search(r'(?m)^status: "([^"]+)"$', text)
        work = LINKS._body_contract_rows(text, self.profile)
        checks = LINKS.task_evidence_rows(text, binding)
        decisions = LINKS.task_acceptance_rows(text, binding)
        if work and checks is not None and decisions is not None:
            found |= {
                rule
                for rule, _ in task_contract_issues(
                    work, checks, decisions, state.group(1) if state else "", binding
                )
            }
        return found

    def test_one_task_table_is_bound_for_all_six_states(self) -> None:
        contract = self.profile.body_contract
        self.assertIsNotNone(contract)
        self.assertEqual(contract.section, "Execution Log")
        self.assertEqual(contract.table_heading, "Lifecycle Traceability")
        self.assertEqual(
            contract.required_columns,
            ("Item", "Upstream criterion", "Result", "Evidence"),
        )
        self.assertEqual(
            set(contract.enforced_statuses),
            {"draft", "ready", "in-progress", "blocked"},
        )
        for status in (
            "draft",
            "ready",
            "in-progress",
            "blocked",
            "completed",
            "cancelled",
        ):
            self.assertTrue(
                MARKDOWN._body_contract_is_enforced(
                    TASK, self.profile, status, "registry", ()
                )
            )
        self.assertEqual(self.rules(task_text("draft", [row()])), set())

    def test_status_summary_and_result_are_checked_from_rows(self) -> None:
        self.assertIn(
            "TASK-EXECUTION-SUMMARY",
            self.rules(
                task_text(
                    "ready",
                    [
                        row(status="completed", result="PASS", evidence="test: PASS"),
                        row("WORK-002", status="ready"),
                    ],
                )
            ),
        )
        self.assertIn(
            "TASK-EXECUTION-RESULT",
            self.rules(task_text("completed", [row(result="NOT_RUN")])),
        )

    def test_scoped_execution_receipt_cannot_supply_acceptance_evidence(self) -> None:
        task = task_text("completed", [row(result="PASS", evidence="EVD-001")])
        self.assertNotIn("TASK-ACCEPTANCE-EVIDENCE", self.rules(task))
        self.assertIn(
            "TASK-ACCEPTANCE-EVIDENCE",
            self.rules(task.replace("Focused test", "Scoped execution approval", 1)),
        )

    def test_all_state_execution_remains_strict(self) -> None:
        for status in ("completed", "cancelled"):
            with self.subTest(status=status):
                self.assertIn(
                    "TASK-EXECUTION-RESULT",
                    self.rules(
                        task_text(
                            status,
                            [
                                row(
                                    result="INVENTED",
                                    evidence="Reason: factual check attempted",
                                )
                            ],
                        )
                    ),
                )
        self.assertIn(
            "TASK-EXECUTION-RESULT",
            self.rules(
                task_text(
                    "completed", [row(result="FAIL", evidence="Observed check FAIL")]
                )
            ),
        )
        self.assertNotIn(
            "TASK-EXECUTION-RESULT",
            self.rules(
                task_text(
                    "cancelled",
                    [
                        row(
                            result="FAIL",
                            evidence="Reason: cancelled after observed check FAIL",
                        )
                    ],
                )
            ),
        )

    def test_terminal_and_blocked_evidence_cannot_be_placeholders(self) -> None:
        self.assertIn(
            "TASK-EXECUTION-EVIDENCE",
            self.rules(task_text("completed", [row(result="PASS", evidence="TBD")])),
        )
        self.assertIn(
            "TASK-EXECUTION-EVIDENCE",
            self.rules(task_text("blocked", [row(result="DEFER", evidence="Waiting")])),
        )
        self.assertIn(
            "TASK-EXECUTION-EVIDENCE",
            self.rules(task_text("cancelled", [row(result="NOT_RUN", evidence="N/A")])),
        )

    def test_unknown_row_state_and_multi_criterion_cell_are_checked(self) -> None:
        self.assertIn(
            "TASK-EXECUTION-STATUS",
            self.rules(
                task_text(
                    "draft", [row(status="done"), row("WORK-002", status="draft")]
                )
            ),
        )
        two_links = UPSTREAM + ", [VAL-P02-002](../spec.md#criteria)"
        self.assertEqual(
            self.rules(task_text("draft", [row(criterion=two_links)])), set()
        )

    def test_lifecycle_adapter_reuses_bound_table_for_terminal_evidence(self) -> None:
        text = task_text("completed", [row(result="PASS", evidence="TBD")])
        view = LINKS.lifecycle_markdown_evidence(
            TASK, text, self.profile, {TASK: "sdlc/task", SPEC: "sdlc/spec"}
        )
        self.assertFalse(view.task_terminal_evidence_valid)
        self.assertTrue(view.body_rows)
        unbound = replace(
            self.profile,
            body_contract=replace(self.profile.body_contract, task_execution=None),
        )
        view = LINKS.lifecycle_markdown_evidence(
            TASK,
            task_text("completed", [row(result="PASS", evidence="focused test PASS")]),
            unbound,
            {TASK: "sdlc/task", SPEC: "sdlc/spec"},
        )
        self.assertFalse(view.task_terminal_evidence_valid)

    def test_failed_completed_row_is_not_terminal_evidence(self) -> None:
        text = task_text(
            "completed",
            [
                row(status="completed", result="PASS", evidence="unit test passed"),
                row(
                    "WORK-002",
                    status="completed",
                    result="FAIL",
                    evidence="unit test failed",
                ),
            ],
        )
        view = LINKS.lifecycle_markdown_evidence(
            TASK, text, self.profile, {TASK: "sdlc/task", SPEC: "sdlc/spec"}
        )
        self.assertFalse(view.task_terminal_evidence_valid)

    def test_direct_parent_cancellation_and_evidence_table_are_required(self) -> None:
        text = task_text("draft", [row()])
        # The unchanged fixture is the passing case of each refusal below.
        self.assertFalse(
            {"PARENT-IDENTITY", "TASK-EVIDENCE-COLUMNS", "FM-CANCELLATION"}
            & set(self.rules(text))
        )
        self.assertIn(
            "PARENT-IDENTITY",
            self.rules(text.replace("SPEC-0106-PLAN-0001", "SPEC-9999-PLAN-0001")),
        )
        self.assertIn(
            "TASK-EVIDENCE-COLUMNS",
            self.rules(
                text.replace(
                    "| Evidence ID | Criteria |", "| Evidence ID | Criterion |"
                )
            ),
        )
        cancelled = task_text(
            "cancelled", [row(evidence="Reason: optional work withdrawn")]
        )
        self.assertIn("FM-CANCELLATION", self.rules(cancelled))


class AdoptedExecutionParentTests(unittest.TestCase):
    """Current Plan/Task authority is checked on actual changed snapshots."""

    package = PurePosixPath("docs/03.specs/0900-approved-parent-fixture")
    spec = package / "spec.md"
    plan = package / "plan.md"
    task = package / "01.tasks/tsk-0001-fixture.md"
    CONSTRAINTS = "Keep the approved [Spec](spec.md#scope) parent contract.\n"
    NONE_ROW = "| none | none | none | No durable contract was introduced |"

    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = load_registry(ROOT)

    def spec_text(self, status: str = "approved") -> str:
        return (
            "---\n"
            'title: "Fixture Spec"\nversion: "0.1.0"\n'
            f'type: "sdlc/spec"\nstatus: "{status}"\n'
            'owner: "platform"\nupdated: "2026-10-16"\n'
            'artifact_id: "SPEC-0900"\n'
            "---\n# Spec\n"
        )

    def plan_text(
        self, status: str = "approved", work_units: list[str] | None = None
    ) -> str:
        return (
            "---\n"
            'title: "Fixture Plan"\nversion: "0.1.0"\n'
            f'type: "sdlc/plan"\nstatus: "{status}"\n'
            'owner: "platform"\nupdated: "2026-10-16"\n'
            'artifact_id: "SPEC-0900-PLAN-0001"\n'
            'parent_ids: ["SPEC-0900"]\n'
            "---\n# Plan\n"
            # A partial Plan: the lifecycle authority reads only these sections.
            + "\n".join(
                form_body(
                    "plan",
                    {
                        "Outcome": ["The fixture goal and its boundary."],
                        "Constraints": [
                            "The fixture assumptions.",
                            "#### Global Constraints",
                            self.CONSTRAINTS.rstrip("\n"),
                        ],
                        **({"Work Units": work_units} if work_units else {}),
                        "Durable Owners": [
                            "Each row of the table below names one durable contract.",
                            "| Promotion ID | Target Owner | Acceptance | Evidence |",
                            "| --- | --- | --- | --- |",
                            self.NONE_ROW,
                        ],
                    },
                    partial=True,
                )
            )
            + "\n"
        )

    def task_text(
        self,
        status: str = "ready",
        parent_id: str = "SPEC-0900-PLAN-0001",
        row_status: str = "frontmatter",
        *,
        owner: str = "platform",
        extra_work: bool = False,
    ) -> str:
        """A partial core Task: one item takes the frontmatter status; a named
        item status or a second item adds the Work Items table."""

        result = "PASS" if status == "completed" else "NOT_RUN"
        items = [("WORK-001", "[VAL-P02-001](../spec.md)", row_status, result)]
        if extra_work:
            items.append(("WORK-002", "[VAL-P02-002](../spec.md)", "ready", "NOT_RUN"))
        work = ""
        if row_status != "frontmatter" or extra_work:
            work = (
                f"\n### Work Performed\n{CORE_WORK_HEADER}\n"
                f"{separator(CORE_WORK_HEADER)}\n"
                + "".join(
                    f"| {item} | {item} | {owner} | "
                    f"{status if state == 'frontmatter' else state} | none |\n"
                    for item, _, state, _ in items
                )
            )
        return (
            "---\n"
            'title: "Fixture Task"\nversion: "0.1.0"\n'
            f'type: "sdlc/task"\nstatus: "{status}"\n'
            'owner: "platform"\nupdated: "2026-10-16"\n'
            'artifact_id: "SPEC-0900-TSK-0001"\n'
            f'parent_ids: ["{parent_id}"]\n'
            "---\n# Task\n"
            # A partial Task: only the Execution Log carries the traced rows.
            + form_body("task", {"Execution Log": []}, partial=True)[0]
            + work
            + "\n### Lifecycle Traceability\n"
            f"{CORE_TRACE_HEADER}\n{separator(CORE_TRACE_HEADER)}\n"
            + "".join(
                f"| {item} | {criterion} | {outcome} | Fixture |\n"
                for item, criterion, _, outcome in items
            )
        )

    def rules(
        self,
        *,
        base: dict[PurePosixPath, str] | None = None,
        proposed: dict[PurePosixPath, str],
        classified: dict[PurePosixPath, LifecycleDocument] | None = None,
        completion_plan: PurePosixPath | None = None,
    ) -> set[str]:
        before = base or {}
        fixed = classified or {}
        base_docs = {
            path: fixed.get(path) or document_from_text(self.registry, path, text)
            for path, text in before.items()
        }
        proposed_docs = {
            path: fixed.get(path) or document_from_text(self.registry, path, text)
            for path, text in proposed.items()
        }
        context = LIFECYCLE_CLI._evidence_context(
            self.registry,
            base_docs,
            proposed_docs,
            before,
            proposed,
            completion_plan=completion_plan,
        )
        return {
            finding.rule_id
            for finding in compare_lifecycle(
                self.registry,
                base_docs,
                proposed_docs,
                base_mode="staged",
                evidence_context=context,
                enforce_task_execution=True,
            )
        }

    def test_changed_plan_requires_constraints_and_promotion_owner(self) -> None:
        plan = self.plan_text()
        base = {self.spec: self.spec_text(), self.plan: plan}
        bad = (
            (
                plan.replace(
                    "#### Global Constraints\n" + self.CONSTRAINTS,
                    "",
                ),
                "PLAN-GLOBAL-CONSTRAINTS",
            ),
            (
                plan.replace("### Durable Owners\n", "### Other\n"),
                "PLAN-PROMOTION",
            ),
            (
                plan.replace(self.NONE_ROW, "| | | | |"),
                "PLAN-PROMOTION",
            ),
            (
                plan.replace(
                    self.NONE_ROW,
                    "| Shared lifecycle | [old Task](01.tasks/tsk-0001-fixture.md) | done | done |",
                ),
                "PLAN-PROMOTION",
            ),
            (
                plan.replace(self.NONE_ROW, "| none | none | none | none |"),
                "PLAN-PROMOTION",
            ),
            (
                plan.replace(
                    "| Promotion ID | Target Owner | Acceptance | Evidence |\n"
                    "| --- | --- | --- | --- |\n" + self.NONE_ROW,
                    "| Durable contract | Promoted to | Where |\n"
                    "| --- | --- | --- |\n"
                    "| none | none | No durable contract was introduced |",
                ),
                "PLAN-PROMOTION",
            ),
            (
                plan.replace(
                    "No durable contract was introduced",
                    "No durable contract introduced",
                ),
                "PLAN-PROMOTION",
            ),
            (
                plan.replace("[Spec](spec.md#scope)", "Spec"),
                "PLAN-GLOBAL-CONSTRAINTS",
            ),
        )
        for changed, rule in bad:
            with self.subTest(rule=rule):
                proposed = {**base, self.plan: changed}
                self.assertIn(rule, self.rules(base=base, proposed=proposed))
        completed_without_receipt = self.plan_text("completed").replace(
            "### Durable Owners\n", "### Other\n"
        )
        self.assertIn(
            "PLAN-PROMOTION",
            self.rules(
                base=base, proposed={**base, self.plan: completed_without_receipt}
            ),
        )
        self.assertNotIn("PLAN-PROMOTION", self.rules(base=base, proposed=base))
        with_prompt = plan.replace(
            "#### Global Constraints\n",
            "#### Global Constraints\n<!-- Author prompt: link the Spec -->\n",
        )
        self.assertNotIn(
            "PLAN-GLOBAL-CONSTRAINTS",
            self.rules(base=base, proposed={**base, self.plan: with_prompt}),
        )

    def test_changed_plan_work_unit_dependencies_form_a_known_acyclic_graph(
        self,
    ) -> None:
        # D26 section 6: an unknown unit, a self-dependency or a cycle fails.
        def plan(rows: list[tuple[str, str]], extra: str = "") -> str:
            lines = [
                "| Work Unit | Criteria | Work | Dependencies | Task | Verification |",
                "| --- | --- | --- | --- | --- | --- |",
            ] + [
                f"| {unit} | [VAL-P02-001](spec.md) | Work | {deps} "
                "| [Task](01.tasks/tsk-0001-fixture.md) | Check |"
                for unit, deps in rows
            ]
            if extra:
                lines += ["", extra]
            return self.plan_text(work_units=lines)

        base = {self.spec: self.spec_text(), self.plan: self.plan_text()}
        good = (
            [("WORK-001", "Approval"), ("WORK-002", "WORK-001")],
            [
                ("WORK-001", "none"),
                ("WORK-002", "WORK-001"),
                ("WORK-003", "WORK-001"),
                ("WORK-004", "WORK-002 to WORK-003"),
            ],
            [("`WORK-001`", "Approval"), ("`WORK-002`", "`WORK-001` review")],
            # WORK-0030 is no unit ID, so it never reads as an unknown WORK-003.
            [("WORK-001", "none"), ("WORK-002", "Ticket WORK-0030")],
        )
        for rows in good:
            with self.subTest(good=rows):
                proposed = {**base, self.plan: plan(rows)}
                self.assertNotIn(
                    "PLAN-WORK-DEPENDENCY", self.rules(base=base, proposed=proposed)
                )
        bad = (
            [("WORK-001", "WORK-009")],
            [("WORK-001", "WORK-001")],
            [("WORK-001", "WORK-002"), ("WORK-002", "WORK-001")],
            [
                ("WORK-001", "WORK-003"),
                ("WORK-002", "WORK-001"),
                ("WORK-003", "WORK-001 to WORK-002"),
            ],
            [("WORK-001", "none"), ("WORK-001", "none")],
            [("WORK-001", "none"), ("WORK-003", "WORK-002 to WORK-001")],
            [("WORK-001 (rework)", "none")],
        )
        for rows in bad:
            with self.subTest(bad=rows):
                proposed = {**base, self.plan: plan(rows)}
                self.assertIn(
                    "PLAN-WORK-DEPENDENCY", self.rules(base=base, proposed=proposed)
                )
        # A unit table without a dependency column still registers its units.
        registered = "| Work Unit | Outcome |\n| --- | --- |\n| WORK-003 | Out |"
        proposed = {
            **base,
            self.plan: plan([("WORK-001", "WORK-003")], registered),
        }
        self.assertNotIn(
            "PLAN-WORK-DEPENDENCY", self.rules(base=base, proposed=proposed)
        )
        # A second unit table with a Depends On column is read as well.
        second = (
            "| Work Unit | Outcome | Depends On | Owner |\n"
            "| --- | --- | --- | --- |\n"
            "| WORK-001 | Out | WORK-002 | platform |\n"
            "| WORK-002 | Out | WORK-001 | platform |"
        )
        proposed = {
            **base,
            self.plan: plan([("WORK-001", "none"), ("WORK-002", "WORK-001")], second),
        }
        self.assertIn("PLAN-WORK-DEPENDENCY", self.rules(base=base, proposed=proposed))

    def test_completed_task_receipt_names_each_promotion_and_anchor(self) -> None:
        # SDLC-ROWS: each Plan promotion row reaches its anchor and the Task receipt.
        owner_path = PurePosixPath(
            "docs/00.workspace/03.process/0003-document-lifecycle.md"
        )
        owner_text = re.sub(
            r'^status: "[^"]+"$',
            'status: "active"',
            (ROOT / owner_path).read_text(encoding="utf-8"),
            count=1,
            flags=re.MULTILINE,
        )
        target = "../../00.workspace/03.process/0003-document-lifecycle.md"
        none_plan = self.plan_text()
        plan = none_plan.replace(
            self.NONE_ROW,
            f"| Lifecycle contract | [owner]({target}#rules) | In force | Rules |",
        )
        receipt = "## Handoff\n### Promotion Receipt\nLifecycle contract is in force.\n"
        base = {
            self.spec: self.spec_text(),
            self.plan: plan,
            owner_path: owner_text,
            self.task: self.task_text("in-progress", row_status="in-progress"),
        }
        completed = self.task_text("completed", row_status="completed")
        rule = "TASK-PROMOTION-RECEIPT"
        self.assertNotIn(
            rule,
            self.rules(base=base, proposed={**base, self.task: completed + receipt}),
        )
        missing_anchor = plan.replace("#rules", "#no-such-anchor")
        for proposed in (
            {**base, self.task: completed},
            {**base, self.task: completed + receipt.replace("Lifecycle", "Other")},
            {**base, self.plan: missing_anchor, self.task: completed + receipt},
        ):
            with self.subTest(task=proposed[self.task][-40:]):
                self.assertIn(rule, self.rules(base=base, proposed=proposed))
        none_base = {**base, self.plan: none_plan}
        self.assertNotIn(
            rule,
            self.rules(base=none_base, proposed={**none_base, self.task: completed}),
        )

    def test_promotion_requires_current_owner_and_sole_none_decision(self) -> None:
        owner_path = PurePosixPath(
            "docs/00.workspace/03.process/0003-document-lifecycle.md"
        )
        owner_text = re.sub(
            r'^status: "[^"]+"$',
            'status: "active"',
            (ROOT / owner_path).read_text(encoding="utf-8"),
            count=1,
            flags=re.MULTILINE,
        )
        plan = self.plan_text()
        valid_row = (
            "| Lifecycle contract | "
            "[current owner](../../00.workspace/03.process/0003-document-lifecycle.md) "
            "| The sentence is in force | `Current Contract` |"
        )
        current = plan.replace(self.NONE_ROW, valid_row)
        base = {self.spec: self.spec_text(), self.plan: plan, owner_path: owner_text}
        self.assertNotIn(
            "PLAN-PROMOTION",
            self.rules(base=base, proposed={**base, self.plan: current}),
        )
        member_location = current.replace(
            "`Current Contract` |",
            "Registry member delegated by Current Contract |",
        )
        self.assertNotIn(
            "PLAN-PROMOTION",
            self.rules(base=base, proposed={**base, self.plan: member_location}),
        )
        for bad in (
            current + self.NONE_ROW + "\n",
            current.replace("`Current Contract` |", " |"),
            current.replace("| The sentence is in force |", "| |"),
            current.replace("| The sentence is in force |", "| pending |"),
            current
            + "\n| Promotion ID | Target Owner | Acceptance | Evidence |\n"
            + "| --- | --- | --- | --- |\n"
            + "| Other | [current owner](../../00.workspace/03.process/0003-document-lifecycle.md) | Done | `Current Contract` |\n",
            current.replace(
                "../../00.workspace/03.process/0003-document-lifecycle.md",
                "01.tasks/tsk-0001-fixture.md",
            ),
        ):
            with self.subTest(bad=bad[-90:]):
                self.assertIn(
                    "PLAN-PROMOTION",
                    self.rules(base=base, proposed={**base, self.plan: bad}),
                )

    def test_promotion_refuses_retired_stage_00_owner(self) -> None:
        # No profile covers docs/00.agent-governance, so classify the owner by hand
        # as an approved document and show the owner path alone is refused.
        owner_path = PurePosixPath("docs/00.agent-governance/policies/quality.md")
        owner = LifecycleDocument(
            path=owner_path,
            profile_id="governance/rule",
            status="active",
        )
        plan = self.plan_text()
        retired = plan.replace(
            self.NONE_ROW,
            "| Lifecycle contract | "
            "[retired owner](../../../docs/00.agent-governance/policies/quality.md) "
            "| The sentence is in force | `Current Contract` |",
        )
        base = {self.spec: self.spec_text(), self.plan: plan, owner_path: "# owner\n"}
        self.assertIn(
            "PLAN-PROMOTION",
            self.rules(
                base=base,
                proposed={**base, self.plan: retired},
                classified={owner_path: owner},
            ),
        )

    def test_active_task_needs_approved_typed_parents(self) -> None:
        spec = self.spec_text()
        plan = self.plan_text()
        base = {self.spec: spec, self.plan: plan}
        valid = {**base, self.task: self.task_text()}
        self.assertNotIn("TASK-PARENT-APPROVAL", self.rules(base=base, proposed=valid))
        self.assertIn("TASK-PARENT-APPROVAL", self.rules(proposed=valid))
        for change in (
            {self.plan: self.plan_text("in-review")},
            {self.spec: self.spec_text("in-review")},
            {self.plan: self.plan_text("in-progress")},
            {self.spec: self.spec_text("in-progress")},
            {self.task: self.task_text(parent_id="SPEC-9999-PLAN-0001")},
        ):
            with self.subTest(change=change):
                self.assertIn(
                    "TASK-PARENT-APPROVAL", self.rules(proposed={**valid, **change})
                )
        blocked = {
            **valid,
            self.plan: self.plan_text("in-review"),
            self.task: self.task_text("blocked"),
        }
        self.assertNotIn("TASK-PARENT-APPROVAL", self.rules(proposed=blocked))
        working_blocked = {
            **blocked,
            # A one-item Task takes its frontmatter status, so the working item
            # is one of two.
            self.task: self.task_text(
                "blocked", row_status="in-progress", extra_work=True
            ),
        }
        self.assertIn("TASK-PARENT-APPROVAL", self.rules(proposed=working_blocked))
        evidence_blocked = {
            **blocked,
            self.task: self.task_text("blocked")
            + "## Verification Evidence\n### Results\n"
            + "| Evidence ID | Result |\n| --- | --- |\n| EVD-001 | PASS |\n",
        }
        self.assertNotIn("TASK-PARENT-APPROVAL", self.rules(proposed=evidence_blocked))
        self.assertNotIn(
            "TASK-PARENT-APPROVAL",
            self.rules(
                base=valid, proposed={**valid, self.plan: self.plan_text("in-review")}
            ),
        )

    def test_draft_authoring_pass_does_not_activate_a_task(self) -> None:
        parents = {
            self.spec: self.spec_text("draft"),
            self.plan: self.plan_text("draft"),
        }
        task = self.task_text("draft") + (
            "## Verification Evidence\n### Results\n"
            f"{CORE_CHECK_HEADER}\n{separator(CORE_CHECK_HEADER)}\n"
            "| EVD-001 | [VAL-P02-001](../spec.md) | WORK-001 | review | Exact draft fixture | none | Check draft links | none | PASS | Fixture | false | none |\n"
        )
        self.assertEqual(
            len(
                LINKS.task_evidence_rows(
                    task, LIFECYCLE_CLI._task_execution_binding(self.registry)
                )
            ),
            1,
        )
        self.assertNotIn(
            "TASK-PARENT-APPROVAL",
            self.rules(base=parents, proposed={**parents, self.task: task}),
        )

    def test_scoped_approval_is_bound_to_current_parents_and_execution_request(
        self,
    ) -> None:
        spec = self.spec_text("draft")
        plan = self.plan_text("draft")
        task = self.task_text().replace(
            "## Execution Log",
            "## Scope\n### Inputs and Authority\nRead fixtures only.\n## Execution Log",
            1,
        )
        base = {self.spec: spec, self.plan: plan}
        # A one-item core Task carries no Work Items row, so it names no Owner.
        work = (("WORK-001", "[VAL-P02-001](../spec.md)", ""),)
        receipt = {
            "actor": "user",
            "approval_ref": "fixture-user-request",
            "scope": ["SPEC-0900", "SPEC-0900-PLAN-0001", "SPEC-0900-TSK-0001"],
            "reviewed_spec_sha256": hashlib.sha256(spec.encode()).hexdigest(),
            "reviewed_plan_sha256": hashlib.sha256(plan.encode()).hexdigest(),
            "request_revision": hashlib.sha256(
                json.dumps(
                    (LINKS._exact_heading_section(task, "## Scope"), work, [])
                ).encode()
            ).hexdigest(),
            "validity": "confirmed",
            "revocation": "none",
        }
        header = (
            "## Verification Evidence\n### Results\n"
            f"{CORE_CHECK_HEADER}\n{separator(CORE_CHECK_HEADER)}\n"
        )

        def evidence(number, facts):
            return f"| EVD-{number:03d} | VAL-P02-001 | WORK-001 | observation | {json.dumps(facts)} | none | Scoped execution approval | none | PASS | Fixture | true | none |\n"

        for command in ("python3 scripts/qa.py quick", "Independent semantic review"):
            with self.subTest(command=command):
                observed = (
                    f"| EVD-001 | VAL-P02-001 | WORK-001 | review | "
                    f"{json.dumps({'spec_sha256': receipt['reviewed_spec_sha256'], 'plan_sha256': receipt['reviewed_plan_sha256']})} "
                    f"| code-reviewer | {command} | 0 | PASS | Fixture | true | none |\n"
                )
                self.assertIn(
                    "TASK-PARENT-APPROVAL",
                    self.rules(
                        base=base,
                        proposed={**base, self.task: task + header + observed},
                    ),
                )

        authorized = task + header + evidence(1, receipt)
        approved = {**base, self.task: authorized}
        self.assertNotIn(
            "TASK-PARENT-APPROVAL", self.rules(base=base, proposed=approved)
        )
        interaction_ref = "user-message:sha256:" + "a" * 64
        self.assertNotIn(
            "TASK-PARENT-APPROVAL",
            self.rules(
                base=base,
                proposed={
                    **base,
                    self.task: task
                    + header
                    + evidence(1, {**receipt, "approval_ref": interaction_ref}),
                },
            ),
        )
        for update in (
            {self.spec: spec + "A different request scope.\n"},
            {
                self.task: authorized.replace(
                    "| WORK-001 | [VAL-P02-001](../spec.md) |",
                    "| WORK-001 | [VAL-P02-002](../spec.md) |",
                    1,
                )
            },
            {
                self.task: authorized.replace(
                    "Read fixtures only.", "Publish artifacts."
                )
            },
            {self.task: authorized + evidence(2, {**receipt, "scope": ["SPEC-0901"]})},
            {self.task: authorized + evidence(2, {**receipt, "validity": "expired"})},
            {self.task: authorized + evidence(2, {**receipt, "revocation": "revoked"})},
            {self.task: authorized + evidence(2, {**receipt, "actor": "agent"})},
            *(
                {self.task: authorized + evidence(2, {**receipt, "approval_ref": ref})}
                for ref in (
                    "a" * 40,
                    "sha1:" + "a" * 40,
                    "sha256:" + "a" * 64,
                    "HEAD",
                    "HEAD~1",
                    "HEAD^",
                    "PASS",
                    "[x]",
                    "QA PASS",
                    "reviewer verdict PASS",
                    "code-reviewer",
                    "architect",
                    "supervisor",
                )
            ),
        ):
            with self.subTest(update=update):
                self.assertIn(
                    "TASK-PARENT-APPROVAL",
                    self.rules(base=base, proposed={**approved, **update}),
                )
        resumed = (
            authorized
            + evidence(2, {**receipt, "revocation": "revoked"})
            + evidence(3, {**receipt, "approval_ref": "fixture-renewed-request"})
        )
        self.assertNotIn(
            "TASK-PARENT-APPROVAL",
            self.rules(base=base, proposed={**base, self.task: resumed}),
        )
        withdrawn = authorized + evidence(2, {**receipt, "revocation": "revoked"})
        self.assertNotIn(
            "TASK-PARENT-APPROVAL",
            self.rules(base=approved, proposed={**approved, self.task: withdrawn}),
        )
        restarted = withdrawn.replace('status: "ready"', 'status: "in-progress"')
        self.assertIn(
            "TASK-PARENT-APPROVAL",
            self.rules(
                base={**base, self.task: withdrawn},
                proposed={**base, self.task: restarted},
            ),
        )
        reordered = (
            task
            + header
            + evidence(2, {**receipt, "revocation": "revoked"})
            + evidence(1, receipt)
        )
        self.assertIn(
            "TASK-EVIDENCE-RETENTION",
            self.rules(
                base={**base, self.task: withdrawn},
                proposed={**base, self.task: reordered},
            ),
        )

    def test_stale_approved_parents_do_not_authorize_a_changed_executable_task(
        self,
    ) -> None:
        base = {self.spec: self.spec_text(), self.plan: self.plan_text()}
        for parent in (self.spec, self.plan):
            with self.subTest(parent=parent):
                proposed = {
                    **base,
                    parent: base[parent] + "Revised scope.\n",
                    self.task: self.task_text(),
                }
                self.assertIn(
                    "TASK-PARENT-APPROVAL", self.rules(base=base, proposed=proposed)
                )
                self.assertIn(
                    "LIFECYCLE-APPROVAL-STALE",
                    self.rules(base=base, proposed={**base, parent: proposed[parent]}),
                )

    def test_only_the_normative_column_carries_a_draft_requirement_basis(self) -> None:
        requirement = PurePosixPath("docs/01.requirements/0900-fixture.md")
        text = self.spec_text().replace('type: "sdlc/spec"', 'type: "sdlc/requirement"')
        text = text.replace('status: "approved"', 'status: "draft"')
        text = text.replace('artifact_id: "SPEC-0900"', 'artifact_id: "REQ-0900"')
        link = "[REQ-0900-FR-0001](../../01.requirements/0900-fixture.md)"
        spec = self.spec_text() + f"\nBackground: {link}\n"
        base = {self.spec: spec, self.plan: self.plan_text(), requirement: text}
        proposed = {**base, self.task: self.task_text()}
        self.assertNotIn(
            "TASK-PARENT-APPROVAL", self.rules(base=base, proposed=proposed)
        )
        spec += (
            "\n## Acceptance Criteria\n### Lifecycle Traceability\n"
            "| Requirement ID | Spec criterion | Architecture | Verification method |\n"
            "| --- | --- | --- | --- |\n"
            f"| {link} | VAL-P02-001 | Fixture | Check |\n"
        )
        revised = {**base, self.spec: spec}
        self.assertIn(
            "TASK-PARENT-APPROVAL",
            self.rules(base=revised, proposed={**revised, self.task: self.task_text()}),
        )
        self.assertNotIn(
            "TASK-PARENT-APPROVAL",
            self.rules(
                base=revised,
                proposed={
                    **revised,
                    self.task: self.task_text().replace("VAL-P02-001", "VAL-P02-002"),
                },
            ),
        )

    def test_completion_checks_current_promotion_owner_even_when_plan_is_unchanged(
        self,
    ) -> None:
        owner = PurePosixPath(
            "docs/00.workspace/04.quality/0004-ci-cd-qa-reference-guide.md"
        )
        # The owner is current here whatever the checkout's own state.
        owner_text = re.sub(
            r'^status: "[^"]+"$',
            'status: "active"',
            (ROOT / owner).read_text(encoding="utf-8"),
            count=1,
            flags=re.MULTILINE,
        )
        plan = self.plan_text().replace(
            self.NONE_ROW,
            "| Lifecycle | [Guide](../../00.workspace/04.quality/0004-ci-cd-qa-reference-guide.md) | Own current guidance | Existing receipt |",
        )
        base = {self.spec: self.spec_text(), self.plan: plan, owner: owner_text}
        self.assertNotIn(
            "PLAN-PROMOTION",
            self.rules(base=base, proposed=base, completion_plan=self.plan),
        )
        proposed = {
            **base,
            owner: owner_text.replace('status: "active"', 'status: "deprecated"'),
        }
        self.assertIn(
            "PLAN-PROMOTION",
            self.rules(base=base, proposed=proposed, completion_plan=self.plan),
        )

    def test_exact_completed_parent_extension_keeps_historical_authority(self) -> None:
        domain = next(
            domain
            for domain in self.registry.lifecycle_domains
            if domain.family == "spec-plan"
        )
        historical_domain = replace(
            domain,
            states=(*domain.states, ("completed", "terminal")),
        )
        self.registry = replace(
            self.registry,
            schema_version="20.0.0",
            profiles=tuple(
                replace(profile, lifecycle_domain=historical_domain)
                if profile.lifecycle_domain == domain
                else profile
                for profile in self.registry.profiles
            ),
            lifecycle_domains=tuple(
                historical_domain if item == domain else item
                for item in self.registry.lifecycle_domains
            ),
        )
        base = {
            self.spec: self.spec_text("completed"),
            self.plan: self.plan_text("completed"),
        }
        proposed = {**base, self.task: self.task_text()}
        self.assertIn("TASK-PARENT-APPROVAL", self.rules(base=base, proposed=proposed))
        planted = {
            **base,
            self.task: self.task_text("blocked", row_status="blocked"),
        }
        self.assertEqual(self.rules(base=base, proposed=planted), set())
        resumed = {
            **planted,
            self.task: self.task_text("in-progress", row_status="in-progress"),
        }
        self.assertIn(
            "TASK-PARENT-APPROVAL", self.rules(base=planted, proposed=resumed)
        )
        old_task = self.task_text("completed", row_status="completed")
        prior_execution = {**base, self.task: old_task}
        self.assertNotIn(
            "TASK-PARENT-APPROVAL",
            self.rules(
                base=prior_execution,
                proposed={
                    **prior_execution,
                    self.task: old_task + "\n## Note\nSame work.",
                },
            ),
        )
        added_work = self.task_text(
            "completed", row_status="completed", extra_work=True
        )
        self.assertIn(
            "TASK-PARENT-APPROVAL",
            self.rules(
                base=prior_execution,
                proposed={**prior_execution, self.task: added_work},
            ),
        )
        changed_work = old_task.replace(
            "| WORK-001 | [VAL-P02-001](../spec.md) |",
            "| WORK-001 | [VAL-P02-002](../spec.md) |",
            1,
        )
        self.assertIn(
            "TASK-PARENT-APPROVAL",
            self.rules(
                base=prior_execution,
                proposed={**prior_execution, self.task: changed_work},
            ),
        )
        self.assertIn(
            "TASK-PARENT-APPROVAL",
            self.rules(
                base=base,
                proposed={
                    **proposed,
                    self.plan: self.plan_text("completed") + "\nchanged",
                },
            ),
        )

    # The Plan and Task rules read the registry shape.
    OLD_CONSTRAINTS = "Keep the approved [Spec](spec.md#scope) parent contract.\n"
    OLD_ROW = "| none | none | No durable contract was introduced |"

    def registry_with(self, *, drop_sections: tuple[str, ...] = ()):
        """The repository registry whose Plan form lacks the named sections."""

        def prune(sections):
            return tuple(
                dataclasses.replace(item, children=prune(item.children))
                for item in sections
                if item.section_id not in drop_sections
            )

        forms = tuple(
            dataclasses.replace(form, sections=prune(form.sections))
            if form.form_id == "plan"
            else form
            for form in self.registry.common_forms
        )
        return dataclasses.replace(self.registry, common_forms=forms)

    def rules_under(self, registry, base, proposed) -> set[str]:
        saved = self.registry
        type(self).registry = registry
        try:
            return self.rules(base=base, proposed=proposed)
        finally:
            type(self).registry = saved

    def test_three_rules_stay_active_with_the_forms_bound(self) -> None:
        plan = self.plan_text()
        base = {self.spec: self.spec_text(), self.plan: plan}
        self.assertTrue(
            any(form.form_id == "plan" for form in self.registry.common_forms)
        )
        self.assertIn(
            "PLAN-PROMOTION",
            self.rules(
                base=base,
                proposed={
                    **base,
                    self.plan: plan.replace("### Durable Owners\n", "### Other\n"),
                },
            ),
        )
        self.assertIn(
            "PLAN-GLOBAL-CONSTRAINTS",
            self.rules(
                base=base,
                proposed={
                    **base,
                    self.plan: plan.replace(
                        "#### Global Constraints\n" + self.CONSTRAINTS, ""
                    ),
                },
            ),
        )
        draft_parent = {
            self.spec: self.spec_text("in-review"),
            self.plan: plan,
            self.task: self.task_text(),
        }
        self.assertIn("TASK-PARENT-APPROVAL", self.rules(proposed=draft_parent))

    def test_constraints_heading_first_does_not_read_other_text_as_constraints(
        self,
    ) -> None:
        plan = self.plan_text()
        base = {self.spec: self.spec_text(), self.plan: plan}
        first = plan.replace(
            "The fixture assumptions.\n#### Global Constraints\n" + self.CONSTRAINTS,
            "#### Global Constraints\n"
            "The fixture constraints link the [Spec](spec.md#scope).\n",
        )
        self.assertNotEqual(first, plan)
        self.assertIn(
            "PLAN-GLOBAL-CONSTRAINTS",
            self.rules(base=base, proposed={**base, self.plan: first}),
        )
        after = plan.replace(
            "#### Global Constraints\n" + self.CONSTRAINTS,
            "#### Global Constraints\n",
        ).replace(
            "The fixture assumptions.\n",
            "The assumptions link the [Spec](spec.md#scope).\n",
        )
        self.assertIn(
            "PLAN-GLOBAL-CONSTRAINTS",
            self.rules(base=base, proposed={**base, self.plan: after}),
        )
        self.assertNotIn(
            "PLAN-GLOBAL-CONSTRAINTS",
            self.rules(base=base, proposed={**base, self.plan: plan + "\nTail.\n"}),
        )

    def test_a_plan_form_without_a_needed_section_fails_closed(self) -> None:
        plan = self.plan_text()
        base = {self.spec: self.spec_text(), self.plan: plan}
        changed = {**base, self.plan: plan + "\nA changed line.\n"}
        for dropped, rule in (
            ("plan.promotion.1", "PLAN-PROMOTION"),
            ("plan.intent.2", "PLAN-GLOBAL-CONSTRAINTS"),
        ):
            with self.subTest(dropped=dropped):
                registry = self.registry_with(drop_sections=(dropped,))
                self.assertIn(rule, self.rules_under(registry, base, changed))

    def test_text_read_after_the_move_equals_the_old_constraints_body(self) -> None:
        text = self.plan_text()
        read = LINKS._exact_heading_section(text, "#### Global Constraints")
        self.assertEqual((read or "").strip(), self.OLD_CONSTRAINTS.strip())


if __name__ == "__main__":
    unittest.main()
