"""Task core header, row width, completion index, and execution brief CLI tests."""

from __future__ import annotations

from pathlib import Path
from pathlib import PurePosixPath
import json
import subprocess
import sys
import tempfile
import unittest

from tests.task_execution_contract_support import (
    CORE_TRACE_HEADER,
    CORE_WORK_HEADER,
    LIFECYCLE_CLI,
    LINKS,
    MARKDOWN,
    ROOT,
    SCRIPTS,
    SPEC,
    TASK,
    TaskExecution,
    UPSTREAM,
    compare_lifecycle,
    contextlib,
    core_task_text,
    document_from_text,
    form_plan_text,
    form_spec_text,
    hashlib,
    io,
    load_registry,
    recorded,
    row,
    shutil,
    task_execution_issues,
    task_text,
)


class TaskCoreHeaderTests(unittest.TestCase):
    """The core-bound Task form."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = load_registry(ROOT)
        cls.profile = next(
            p for p in cls.registry.profiles if p.profile_id == "sdlc/task"
        )
        cls.raw = json.loads(
            (ROOT / "docs/99.templates/registry.json").read_text(encoding="utf-8")
        )

    def test_a_task_table_under_the_retired_recorded_header_is_not_read(
        self,
    ) -> None:
        """With the recorded Tasks gone, only the core header
        of a Task table is read."""

        from document_contracts import task_table_rows

        recorded = (
            "ID",
            "Upstream criterion",
            "Work item",
            "Owner",
            "Status",
            "Result",
            "Evidence",
        )
        row = ("WORK-001", "VAL-X-001", "Item", "platform", "ready", "NOT_RUN", "none")
        self.assertIsNone(
            task_table_rows(
                "traceability",
                (recorded, [row]),
                self.profile.body_contract.required_columns,
            )
        )

    def rules(self, text: str) -> set[str]:
        found = {
            item.rule_id
            for item in MARKDOWN.validate_document_text(
                text, TASK, self.profile, "strict"
            )
        }
        view = LINKS.lifecycle_markdown_evidence(
            TASK, text, self.profile, {TASK: "sdlc/task", SPEC: "sdlc/spec"}
        )
        if not view.body_contract_valid:
            found.add("LIFECYCLE-BODY-INVALID")
        return found

    def test_the_task_form_binds_the_core_role_and_its_tables(self) -> None:
        form = next(
            f for f in self.raw["common_forms"]["forms"] if f["form_id"] == "task"
        )
        self.assertEqual(form["core_role"], "task")
        self.assertEqual(
            [s["section_id"] for s in form["sections"]],
            [
                "task.scope",
                "task.work",
                "task.evidence",
                "task.acceptance",
                "task.handoff",
            ],
        )
        self.assertEqual(
            [t["table_id"] for t in form["core"]["tables"]],
            ["task.work_items", "task.evidence", "task.acceptance"],
        )
        self.assertNotIn(
            "task-evidence-local-columns", {e["id"] for e in form["extensions"]}
        )
        labels = {
            t["table_id"]: tuple(c["label"] for c in t["columns"])
            for t in form["core"]["tables"]
        }
        binding = self.profile.body_contract.task_execution
        self.assertEqual(binding.evidence_columns, labels["task.evidence"])
        self.assertEqual(
            binding.criterion_acceptance_columns, labels["task.acceptance"]
        )
        self.assertEqual(binding.work_item_columns, labels["task.work_items"])
        profiles = {profile["id"]: profile for profile in self.raw["profiles"]}
        import document_contracts

        self.assertEqual(
            {
                item.rule_id
                for item in document_contracts._form_registry_diagnostics(
                    ROOT, self.raw, profiles
                )
            },
            set(),
        )

    def test_a_core_header_task_passes(self) -> None:
        self.assertEqual(self.rules(core_task_text()), set())
        single = core_task_text("draft", items=(("WORK-001", "draft", "NOT_RUN"),))
        self.assertEqual(self.rules(single), set())

    def test_a_recorded_header_task_passes(self) -> None:
        self.assertEqual(self.rules(task_text("draft", [row()])), set())
        recorded = task_text(
            "ready", [row(status="ready"), row("WORK-002", status="draft")]
        )
        self.assertEqual(self.rules(recorded), set())

    def test_core_required_takes_true_or_false_only(self) -> None:
        self.assertEqual(self.rules(core_task_text(required="false")), set())
        for value in ("yes", "no"):
            with self.subTest(value=value):
                found = self.rules(core_task_text(required=value))
                self.assertIn("TASK-CORE-CELL", found)
                self.assertIn("TASK-EVIDENCE-REQUIRED", found)

    def test_a_core_enum_outside_its_values_is_refused(self) -> None:
        self.assertIn("TASK-CORE-CELL", self.rules(core_task_text(method="manual")))
        bad_status = core_task_text().replace(
            "| platform | in-progress |", "| platform | started |"
        )
        self.assertIn("TASK-CORE-CELL", self.rules(bad_status))

    def test_every_core_evidence_result_is_admitted(self) -> None:
        base = core_task_text()
        row = "| Focused test | none | NOT_RUN |"
        self.assertIn(row, base)
        for result in ("ERROR", "CANCELLED", "FAIL", "DEFER"):
            with self.subTest(result=result):
                found = self.rules(
                    base.replace(row, f"| Focused test | none | {result} |")
                )
                self.assertNotIn("TASK-EVIDENCE-RESULT", found)
                self.assertNotIn("TASK-CORE-CELL", found)
        self.assertIn(
            "TASK-CORE-CELL",
            self.rules(base.replace(row, "| Focused test | none | BROKEN |")),
        )

    def test_a_required_error_or_cancelled_check_stays_open(self) -> None:
        for result in ("ERROR", "CANCELLED"):
            with self.subTest(result=result):
                from document_contracts import UNRESOLVED_EVIDENCE_RESULTS

                self.assertIn(result, UNRESOLVED_EVIDENCE_RESULTS)

    def test_an_agent_never_writes_an_acceptance_without_a_decision(self) -> None:
        for decision in (
            f"| {UPSTREAM} | accept | pending | none | none | none | platform | none |",
            f"| {UPSTREAM} | undecided | pending | none | none | agent | platform | none |",
            f"| {UPSTREAM} | undecided | rejected | none | none | none | platform | none |",
        ):
            with self.subTest(decision=decision):
                self.assertIn(
                    "TASK-ACCEPTANCE-DECISION",
                    self.rules(core_task_text(decision=decision)),
                )

    def test_the_status_of_a_core_task_comes_from_its_work_items(self) -> None:
        from document_contracts import task_status

        text = core_task_text(None)
        self.assertEqual(task_status({}, text, self.profile), "in-progress")
        done = core_task_text(
            None,
            items=(
                ("WORK-001", "completed", "PASS"),
                ("WORK-002", "completed", "PASS"),
            ),
        )
        self.assertEqual(task_status({}, done, self.profile), "completed")
        # The Lifecycle Traceability table holds no status in a core Task.
        self.assertNotIn("Status", CORE_TRACE_HEADER)
        missing = core_task_text(None).replace(CORE_WORK_HEADER, "| Item | Unit |")
        self.assertEqual(task_status({}, missing, self.profile), "")
        self.assertIn("TASK-WORK-ITEMS", self.rules(missing))


class V4TaskRowTests(unittest.TestCase):
    """The current seven-column Task row; verdicts live in Acceptance Decision."""

    binding = TaskExecution(
        single_status_marker="frontmatter",
        result_states={
            "draft": ("NOT_RUN",),
            "ready": ("NOT_RUN",),
            "in-progress": ("NOT_RUN", "PASS", "FAIL", "DEFER"),
            "blocked": ("FAIL", "DEFER"),
            "completed": ("PASS", "NOT_APPLICABLE"),
            "cancelled": ("NOT_RUN", "PASS", "FAIL", "DEFER", "NOT_APPLICABLE"),
        },
        summary_rule="task-items-v2",
        criterion_acceptance_section="Acceptance Decision",
        acceptance_states=("pending", "accepted", "rejected", "not-required"),
    )

    @staticmethod
    def work(**changes: str) -> dict[str, str]:
        return {
            "ID": "WORK-001",
            "Upstream criterion": UPSTREAM,
            "Work item": "Verify the change",
            "Owner": "platform",
            "Status": "frontmatter",
            "Result": "NOT_RUN",
            "Evidence": "Execution pending",
        } | changes

    def rules(self, status: str, *rows: dict[str, str]) -> set[str]:
        return {
            rule
            for rule, _ in task_execution_issues(recorded(rows), status, self.binding)
        }

    def test_draft_is_valid_and_completed_linked_row_requires_pass(self) -> None:
        self.assertEqual(self.rules("draft", self.work()), set())
        self.assertEqual(
            self.rules(
                "completed", self.work(Result="PASS", Evidence="focused test PASS")
            ),
            set(),
        )

    def test_not_applicable_cannot_waive_linked_required_criterion(self) -> None:
        self.assertIn(
            "TASK-EXECUTION-RESULT",
            self.rules(
                "completed",
                self.work(
                    Result="NOT_APPLICABLE", Evidence="Criterion omitted by Task"
                ),
            ),
        )

    def test_cancellation_preserves_all_observed_results(self) -> None:
        for result in ("NOT_RUN", "PASS", "FAIL", "DEFER", "NOT_APPLICABLE"):
            with self.subTest(result=result):
                self.assertEqual(
                    self.rules(
                        "cancelled",
                        self.work(
                            **{
                                "Upstream criterion": "N/A — optional experiment",
                                "Result": result,
                                "Evidence": "Reason: optional experiment withdrawn",
                            }
                        ),
                    ),
                    set(),
                )

    def test_mixed_and_remaining_states_derive_header(self) -> None:
        for states, expected in (
            (["completed", "draft"], "in-progress"),
            (["ready", "draft"], "ready"),
            (["completed", "cancelled"], "cancelled"),
            (["blocked", "in-progress"], "blocked"),
        ):
            with self.subTest(states=states):
                rows = [
                    self.work(**{"ID": f"WORK-{index:03d}", "Status": state})
                    for index, state in enumerate(states, 1)
                ]
                summary = {
                    rule
                    for rule, _ in task_execution_issues(
                        recorded(rows), expected, self.binding
                    )
                }
                self.assertNotIn("TASK-EXECUTION-SUMMARY", summary)


class CompletionIndexTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="task-completion-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        shutil.copytree(
            ROOT / "docs/99.templates",
            self.root / "docs/99.templates",
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        # A TemplateDefinition names consumer paths outside Stage 99 and the
        # registry check requires them to exist.
        registry = json.loads(
            (ROOT / "docs/99.templates/registry.json").read_text(encoding="utf-8")
        )
        for profile in registry["profiles"]:
            for named in profile.get("template_definition", {}).get(
                "consumer_paths", ()
            ):
                target = self.root / named
                if not target.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(ROOT / named, target)
        self.spec = SPEC
        self.plan = SPEC.parent / "plan.md"
        self.task = TASK
        self.write(self.spec, form_spec_text())
        self.write(self.plan, form_plan_text())
        self.write(self.task, task_text("ready", [row()]))
        subprocess.run(["git", "init", "--quiet"], cwd=self.root, check=True)
        self.stage()

    def write(self, path: PurePosixPath, text: str) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def stage(self) -> None:
        subprocess.run(
            ["git", "add", "--", "docs/99.templates", "docs/03.specs"],
            cwd=self.root,
            check=True,
        )

    def completion(self) -> tuple[int, str]:
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            result = LIFECYCLE_CLI.main(
                [
                    "--root",
                    str(self.root),
                    "--mode",
                    "completion",
                    "--include-path",
                    str(self.spec),
                ]
            )
        return result, output.getvalue()

    def commit(self) -> str:
        subprocess.run(
            [
                "git",
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "--quiet",
                "-m",
                "fixture",
            ],
            cwd=self.root,
            check=True,
        )
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=self.root, text=True
        ).strip()

    def test_completion_reads_index_not_worktree_and_reports_identity(self) -> None:
        self.commit()  # The reviewed parent editions precede Task completion.
        passed = task_text(
            "completed", [row(result="PASS", evidence="focused unit test PASS")]
        )
        self.write(self.task, passed)
        result, output = self.completion()
        self.assertEqual(result, 1, output)
        self.assertIn("COMPLETION-RESULT", output)
        self.assertIn("INDEX-SNAPSHOT sha256=", output)
        self.stage()
        self.write(self.task, task_text("ready", [row()]))
        result, output = self.completion()
        self.assertEqual(result, 0, output)
        self.assertIn("PASS lifecycle validation mode=completion", output)

    def test_defined_criterion_cannot_disappear_from_spec_traceability(self) -> None:
        text = (self.root / self.spec).read_text(encoding="utf-8")
        text = text.replace(
            "| VAL-P02-001 | Focused test PASS |",
            "| VAL-P02-001 | Focused test PASS |\n| VAL-P02-002 | Another required test |",
        )
        self.write(self.spec, text)
        self.stage()
        result, output = self.completion()
        self.assertEqual(result, 1, output)
        self.assertIn("COMPLETION-TRACE", output)

    def test_authority_drift_rejects_completion(self) -> None:
        authority = self.root / "docs/99.templates/registry.json"
        authority.write_bytes(authority.read_bytes() + b"\n")
        result, output = self.completion()
        self.assertEqual(result, 2, output)
        self.assertIn("AUTHORITY_DRIFT", output)

    def test_current_completion_rejects_legacy_spec_and_plan_states(self) -> None:
        for path, text, rule, legacy in (
            (self.spec, form_spec_text(), "COMPLETION-SPEC", "completed"),
            (self.plan, form_plan_text(), "COMPLETION-PLAN", "in-progress"),
        ):
            with self.subTest(path=path):
                self.write(
                    path, text.replace('status: "approved"', f'status: "{legacy}"')
                )
                self.stage()
                result, output = self.completion()
                self.assertEqual(result, 1, output)
                self.assertIn(rule, output)
                self.write(path, text)

    def test_required_in_progress_pass_and_cancelled_rows_refuse_handoff(self) -> None:
        for state, result_value in (("in-progress", "PASS"), ("cancelled", "NOT_RUN")):
            with self.subTest(state=state):
                self.write(
                    self.task,
                    task_text(
                        state,
                        [
                            row(
                                result=result_value,
                                evidence="Reason: work remains with platform",
                            )
                        ],
                    ),
                )
                self.stage()
                result, output = self.completion()
                self.assertEqual(result, 1, output)
                self.assertIn("COMPLETION-RESULT", output)

    def test_every_plan_assigned_task_must_pass_the_same_criterion(self) -> None:
        second = TASK.parent / "tsk-0002-example.md"
        plan = (self.root / self.plan).read_text(encoding="utf-8")
        extra = (
            "| WORK-002 | [VAL-P02-001](spec.md#criteria) | Verify | none | "
            "[SPEC-0106-TSK-0002](01.tasks/tsk-0002-example.md) | Focused test |\n"
        )
        first = next(
            line for line in plan.splitlines() if line.startswith("| WORK-001 |")
        )
        self.write(self.plan, plan.replace(first, first + "\n" + extra.rstrip()))
        self.write(
            self.task,
            task_text(
                "completed", [row(result="PASS", evidence="focused unit test PASS")]
            ),
        )
        self.write(
            second,
            task_text("ready", [row()]).replace(
                'artifact_id: "SPEC-0106-TSK-0001"',
                'artifact_id: "SPEC-0106-TSK-0002"',
            ),
        )
        self.stage()
        result, output = self.completion()
        self.assertEqual(result, 1, output)
        self.assertIn("COMPLETION-RESULT", output)

    def test_one_plan_work_unit_can_assign_multiple_required_criteria(self) -> None:
        spec = (
            (self.root / self.spec)
            .read_text()
            .replace(
                "| VAL-P02-001 | Focused test PASS |",
                "| VAL-P02-001 | Focused test PASS |\n| VAL-P02-002 | Second check |",
            )
            .replace(
                "| N/A — approved direct package | VAL-P02-001 | None apply: fixture | Focused test |",
                "| N/A — approved direct package | VAL-P02-001 | None apply: fixture | Focused test |\n| N/A — approved direct package | VAL-P02-002 | None apply: fixture | Second check |",
            )
        )
        self.write(self.spec, spec)
        criteria = "[VAL-P02-001](spec.md#criteria), [VAL-P02-002](spec.md#criteria)"
        self.write(
            self.plan,
            (self.root / self.plan)
            .read_text()
            .replace("[VAL-P02-001](spec.md#criteria)", criteria),
        )
        self.stage()
        self.commit()
        upstream = UPSTREAM + ", [VAL-P02-002](../spec.md#criteria)"
        self.write(
            self.task,
            task_text(
                "completed",
                [
                    row(
                        criterion=upstream,
                        result="PASS",
                        evidence="Both focused tests PASS",
                    )
                ],
            ),
        )
        self.stage()
        result, output = self.completion()
        self.assertEqual(result, 0, output)

    def test_completion_rejects_current_active_and_invalid_evidence_metadata(
        self,
    ) -> None:
        passed = task_text(
            "completed", [row(result="PASS", evidence="Focused test PASS")]
        )
        for changed_path, changed_text, expected in (
            (
                self.spec,
                (self.root / self.spec)
                .read_text()
                .replace('status: "approved"', 'status: "active"'),
                "FM-STATUS",
            ),
            (
                self.task,
                passed.replace("| Evidence ID | Criteria |", "| Result | Status |"),
                "TASK-EVIDENCE-COLUMNS",
            ),
            (
                self.task,
                passed.replace("| accepted |", "| bogus |"),
                "TASK-ACCEPTANCE-STATE",
            ),
            (
                self.task,
                passed.replace(
                    'parent_ids: ["SPEC-0106-PLAN-0001"]',
                    'parent_ids: ["SPEC-9999-PLAN-0001"]',
                ),
                "PARENT-IDENTITY",
            ),
        ):
            with self.subTest(expected=expected):
                original = (self.root / changed_path).read_text()
                self.write(self.task, passed)
                self.write(changed_path, changed_text)
                self.stage()
                result, output = self.completion()
                self.assertEqual(result, 1, output)
                self.assertIn(expected, output)
                self.write(changed_path, original)

    def test_post_binding_history_rejects_intermediate_row_reopen(self) -> None:
        base_text = task_text(
            "in-progress",
            [
                row(status="completed", result="PASS", evidence="focused test PASS"),
                row("WORK-002", status="in-progress"),
            ],
        )
        self.write(self.task, base_text)
        self.stage()
        parent = self.commit()
        reopened = task_text(
            "in-progress",
            [row(status="ready"), row("WORK-002", status="in-progress")],
        )
        self.write(self.task, reopened)
        self.stage()
        commit = self.commit()
        registry = load_registry(self.root)
        self.assertTrue(LIFECYCLE_CLI._committed_task_binding(self.root, commit))
        cache = LIFECYCLE_CLI._CumulativeHistoryCache(self.root, registry)
        findings = LIFECYCLE_CLI._history_event_diagnostics(
            self.root,
            registry,
            self.task,
            parent,
            commit,
            document_from_text(registry, self.task, base_text),
            document_from_text(registry, self.task, reopened),
            cache,
        )
        self.assertIn("TASK-ITEM-EDGE", {item.rule_id for item in findings})


class LifecycleItemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = load_registry(ROOT)

    def rules(self, before: str, after: str) -> set[str]:
        base = document_from_text(self.registry, TASK, before)
        proposed = document_from_text(self.registry, TASK, after)
        context = LIFECYCLE_CLI._evidence_context(
            self.registry,
            {TASK: base},
            {TASK: proposed},
            {TASK: before},
            {TASK: after},
        )
        return {
            item.rule_id
            for item in compare_lifecycle(
                self.registry,
                {TASK: base},
                {TASK: proposed},
                base_mode="staged",
                evidence_context=context,
                enforce_task_execution=True,
            )
        }

    def test_deleting_and_reopening_rows_fails_even_when_header_does_not_change(
        self,
    ) -> None:
        base = task_text(
            "in-progress",
            [
                row(status="completed", result="PASS", evidence="focused test PASS"),
                row("WORK-002", status="in-progress"),
            ],
        )
        deleted = task_text("in-progress", [row("WORK-002")])
        reopened = task_text(
            "in-progress",
            [
                row(status="ready"),
                row("WORK-002", status="in-progress"),
            ],
        )
        self.assertIn("TASK-ITEM-DELETE", self.rules(base, deleted))
        self.assertIn("TASK-ITEM-EDGE", self.rules(base, reopened))


class OptionalMultiRowStatusTests(unittest.TestCase):
    """A multi-row Task may omit its frontmatter summary; readers derive it."""

    @classmethod
    def setUpClass(cls) -> None:
        from document_contracts import classify_path, load_registry, task_status

        cls.task_status = staticmethod(task_status)
        cls.registry = load_registry(ROOT)
        cls.profile = classify_path(cls.registry, TASK)
        cls.binding = cls.profile.body_contract.task_execution
        single = task_text("completed", [row(result="PASS", evidence="test: PASS")])
        second = row(
            "WORK-099", status="completed", result="PASS", evidence="test: PASS"
        )
        cls.with_status = task_text(
            "completed",
            [row(status="completed", result="PASS", evidence="test: PASS"), second],
        )
        cls.without_status = cls.with_status.replace('status: "completed"\n', "", 1)
        cls.single = single
        cls.single_without = single.replace('status: "completed"\n', "", 1)

    def rows(self, *states: str) -> list[dict[str, str]]:
        return [
            {
                "ID": f"WORK-{index:03d}",
                "Upstream criterion": "N/A — synthetic",
                "Work item": "x",
                "Owner": "platform",
                "Status": state,
                "Result": "PASS" if state == "completed" else "NOT_RUN",
                "Evidence": "test: PASS",
            }
            for index, state in enumerate(states, 1)
        ]

    def rule_ids(self, status: str, *states: str) -> set[str]:
        return {
            rule
            for rule, _ in task_execution_issues(
                recorded(self.rows(*states)), status, self.binding
            )
        }

    def test_absent_summary_is_derived_and_present_summary_wins(self) -> None:
        self.assertEqual(
            self.task_status({}, self.without_status, self.profile), "completed"
        )
        self.assertEqual(
            self.task_status({"status": "draft"}, self.without_status, self.profile),
            "draft",
        )
        self.assertEqual(self.task_status({}, self.single_without, self.profile), "")

    def test_execution_rules_require_only_the_single_row_status(self) -> None:
        # An empty summary on parsed rows means the shared reader could not derive it.
        self.assertIn("TASK-EXECUTION-SUMMARY", self.rule_ids("", "completed", "draft"))
        self.assertNotIn(
            "TASK-EXECUTION-SUMMARY", self.rule_ids("in-progress", "completed", "draft")
        )
        self.assertIn(
            "TASK-EXECUTION-SUMMARY", self.rule_ids("draft", "completed", "draft")
        )
        self.assertIn("TASK-EXECUTION-STATUS", self.rule_ids("", "frontmatter"))

    def test_lifecycle_reads_the_derived_status(self) -> None:
        document = document_from_text(self.registry, TASK, self.without_status)
        self.assertEqual((document.status, document.state_issue), ("completed", None))
        document = document_from_text(self.registry, TASK, self.single_without)
        self.assertIsNone(document.status)

    def test_profile_validation_accepts_an_omitted_multi_row_summary(self) -> None:
        def rule_ids(text: str) -> set[str]:
            return {
                item.rule_id
                for item in MARKDOWN.validate_document_text(
                    text, TASK, self.profile, "strict"
                )
            }

        self.assertEqual(rule_ids(self.without_status), rule_ids(self.with_status))
        self.assertIn("TASK-EXECUTION-STATUS", rule_ids(self.single_without))
        hidden = self.without_status.replace(
            "### Lifecycle Traceability\n",
            "### Lifecycle Traceability\n<!--\n# x\n-->\n",
            1,
        )
        self.assertEqual(self.task_status({}, hidden, self.profile), "")
        self.assertIn("TASK-EXECUTION-SUMMARY", rule_ids(hidden))
        self.assertEqual(
            self.task_status({"status": None}, self.without_status, self.profile), ""
        )


class SpecArchitectureColumnTests(unittest.TestCase):
    """A Spec states its constraining architecture in one column."""

    def _diagnostics(self, header: str, row: str) -> list[str]:
        registry = load_registry(ROOT)
        profile = next(p for p in registry.profiles if p.profile_id == "sdlc/spec")
        path = PurePosixPath("docs/03.specs/0147-example/spec.md")
        text = ROOT.joinpath(
            "docs/99.templates/02.templates/03.specs/spec.template.md"
        ).read_text(encoding="utf-8")
        body, original_tail = text.split("##### Lifecycle Traceability", 1)
        outer_tail = "## 적용과 확인" + original_tail.split("## 적용과 확인", 1)[1]
        body = body.replace("{{TITLE}}", "Example").replace("{{OWNER}}", "platform")
        body = body.replace("{{UPDATED}}", "2026-11-06").replace(
            "{{ARTIFACT_ID}}", "SPEC-0147"
        )
        separator = "| " + " | ".join("---" for _ in header.split("|")[1:-1]) + " |"
        text = (
            f"{body}##### Lifecycle Traceability\n\n{header}\n{separator}\n{row}\n"
            f"{outer_tail}"
        )
        return [
            item.rule_id
            for item in MARKDOWN.validate_document_text(
                text, path, profile, "strict", body_contracts="audit"
            )
        ]

    def test_architecture_column_is_required_and_non_empty(self) -> None:
        registry = load_registry(ROOT)
        columns = {
            p.profile_id: p.body_contract.required_columns
            for p in registry.profiles
            if p.profile_id in {"sdlc/spec", "common/template-sdlc-spec"}
        }
        self.assertEqual(len(set(columns.values())), 1, columns)
        self.assertIn("Architecture", columns["sdlc/spec"])
        new = "| Requirement ID | Spec criterion | Architecture | Verification method |"
        old = "| Requirement ID | Spec criterion | Verification method |"
        self.assertNotIn(
            "BODY-CONTRACT-COLUMNS",
            self._diagnostics(
                new,
                "| REQ-0001-FR-0001 | VAL-FEATURE-001 | None apply: no boundary change | Named test |",
            ),
        )
        self.assertIn(
            "BODY-CONTRACT-COLUMNS",
            self._diagnostics(
                old, "| REQ-0001-FR-0001 | VAL-FEATURE-001 | Named test |"
            ),
        )
        self.assertIn(
            "BODY-CONTRACT-CELL",
            self._diagnostics(
                new, "| REQ-0001-FR-0001 | VAL-FEATURE-001 |  | Named test |"
            ),
        )


class TaskTableRowWidthTests(unittest.TestCase):
    """A row wider or narrower than its header is refused."""

    def test_misplaced_evidence_row_is_refused(self) -> None:
        registry = load_registry(ROOT)
        profile = next(p for p in registry.profiles if p.profile_id == "sdlc/task")
        second = "[VAL-P02-002](../spec.md#criteria)"
        good = task_text(
            "in-progress",
            [
                row(
                    "WORK-001", status="in-progress", result="PASS", evidence="EVD-001"
                ),
                row(
                    "WORK-002",
                    criterion=second,
                    status="in-progress",
                    result="PASS",
                    evidence="EVD-002",
                ),
            ],
        ).replace('status: "in-progress"\n', "", 1)
        misplaced = (
            f"| EVD-004 | {UPSTREAM} | WORK-001 | Check | Staged index | PASS | "
            "Local run | yes | none |"
        )
        bad = good.replace(
            "\n#### Verification Evidence",
            "\n" + misplaced + "\n#### Verification Evidence",
            1,
        )

        def rules(text: str) -> set[str]:
            return {
                item.rule_id
                for item in MARKDOWN.validate_document_text(
                    text, TASK, profile, "strict"
                )
            }

        self.assertNotIn("BODY-CONTRACT-ROW-WIDTH", rules(good))
        self.assertIn("BODY-CONTRACT-ROW-WIDTH", rules(bad))
        narrow = good.replace(
            "\n#### Verification Evidence",
            f"\n| WORK-003 | {UPSTREAM} | x |\n#### Verification Evidence",
            1,
        )
        self.assertIn("BODY-CONTRACT-ROW-WIDTH", rules(narrow))


class TaskFormRegistryCheckTests(unittest.TestCase):
    """The registry refuses a column or a binding the form does not own."""

    @classmethod
    def setUpClass(cls) -> None:
        import document_contracts

        cls.contracts = document_contracts
        cls.raw = json.loads(
            (ROOT / "docs/99.templates/registry.json").read_text(encoding="utf-8")
        )

    def faults(self, raw: dict) -> set[str]:
        profiles = {profile["id"]: profile for profile in raw["profiles"]}
        return {
            item.rule_id
            for item in self.contracts._form_registry_diagnostics(ROOT, raw, profiles)
        }

    def test_the_repository_registry_has_no_task_form_fault(self) -> None:
        self.assertEqual(self.faults(self.raw), set())

    def test_a_column_appended_to_the_core_results_table_is_refused(
        self,
    ) -> None:
        # The Results table is the core task.evidence table, so the core
        # check refuses an appended column; no local column extension remains.
        raw = json.loads(json.dumps(self.raw))
        twin = next(
            p for p in raw["profiles"] if p["id"] == "common/template-sdlc-task"
        )
        table = next(
            t for t in twin["template_definition"]["tables"] if t["name"] == "Results"
        )
        table["columns"].append(
            {"key": "Extra", "meaning": "x", "data_type": "string", "required": False}
        )
        self.assertIn("REGISTRY_CORE_TABLE", self.faults(raw))

    def test_a_binding_naming_a_section_the_form_lacks_is_refused(self) -> None:
        for key in ("evidence_section", "criterion_acceptance_section"):
            with self.subTest(key=key):
                raw = json.loads(json.dumps(self.raw))
                task = next(p for p in raw["profiles"] if p["id"] == "sdlc/task")
                task["relationships"]["body_contract"]["task_execution"][key] = (
                    "Task Evidence"
                )
                self.assertIn("REGISTRY_TASK_BINDING", self.faults(raw))

    def test_a_binding_column_that_is_neither_common_nor_registered_is_refused(
        self,
    ) -> None:
        raw = json.loads(json.dumps(self.raw))
        task = next(p for p in raw["profiles"] if p["id"] == "sdlc/task")
        task["relationships"]["body_contract"]["task_execution"][
            "evidence_columns"
        ].append("Extra")
        self.assertIn("REGISTRY_TASK_BINDING", self.faults(raw))


class ExecutionBriefCliTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="execution-brief-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.git("init", "--quiet", "--initial-branch=fixture")
        self.material = self.root / "request.md"
        self.material.write_text("Inspect the synthetic input.\n", encoding="utf-8")
        self.git("add", "request.md")
        self.baseline = self.git("commit-tree", self.git("write-tree"), "-m", "fixture")
        self.git("update-ref", "HEAD", self.baseline)
        self.current = {
            "request_ref": "fixture:user:1",
            "request_digest": hashlib.sha256(b"fixture request").hexdigest(),
            "request_revision": "r1",
            "workspace_id": str(self.root),
            "baseline_id": self.baseline,
            "brief_id": "fixture-brief",
            "revision": 1,
            "goal": "Review the fixture and record the approved note.",
            "in_scope": ["Inspect the fixture and edit the note if approved."],
            "out_of_scope": ["Publish the note."],
            "constraints": ["Local fixture only."],
            "acceptance_criteria": ["Preserve the synthetic input."],
            "allowed_mutations": ["notes.md"],
            "expected_checks": ["Review the note."],
            "risk": "low",
            "authority_ref": None,
            "material_inputs": {
                "request.md": hashlib.sha256(self.material.read_bytes()).hexdigest(),
                "notes.md": "absent",
            },
            "allowed_actions": {
                "inspect": {"operation": "dispatch", "paths": []},
                "resume-inspection": {"operation": "resume", "paths": []},
                "write": {"operation": "state-change", "paths": ["notes.md"]},
                "write-worker": {"operation": "dispatch", "paths": ["notes.md"]},
                "delete": {"operation": "state-change", "paths": ["notes.md"]},
            },
            "unresolved_questions": [],
            "state": "current",
        }
        self.brief = {
            **{
                key: value
                for key, value in self.current.items()
                if key != "allowed_actions"
            },
            "contract_version": "3.0.0",
            "known_facts": [],
            "assumptions": [],
            "state": "ready",
        }
        self.deletion_questions = [
            {
                "question": "May the note be removed?",
                "affected_actions": ["delete"],
                "recommendation": "Keep the note.",
            }
        ]

    def git(self, *args: str) -> str:
        return subprocess.run(
            [
                "/usr/bin/git",
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                *args,
            ],
            cwd=self.root,
            env={
                "PATH": "/usr/bin:/bin",
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": "/dev/null",
            },
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        ).stdout.strip()

    def run_brief(
        self,
        *,
        brief=None,
        current=None,
        operation="dispatch",
        action="inspect",
        path=None,
    ) -> subprocess.CompletedProcess[str]:
        brief_file = self.root / "brief.json"
        current_file = self.root / "current.json"
        brief_file.write_text(
            json.dumps(self.brief if brief is None else brief), encoding="utf-8"
        )
        current_file.write_text(
            json.dumps(self.current if current is None else current), encoding="utf-8"
        )
        command = [
            sys.executable,
            str(SCRIPTS / "validate-execution-brief.py"),
            "--root",
            str(self.root),
            "--brief",
            str(brief_file),
            "--current-request",
            str(current_file),
            "--operation",
            operation,
            "--action",
            action,
        ]
        if path is not None:
            command.extend(("--path", path))
        return subprocess.run(
            command, capture_output=True, text=True, timeout=10, check=False
        )

    def assert_refused(self, diagnostic, **arguments) -> None:
        result = self.run_brief(**arguments)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(diagnostic, result.stderr)

    def test_low_risk_dispatch_does_not_require_an_approval_reference(self) -> None:
        result = self.run_brief()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("authorization is separate", result.stdout)

    def test_changed_request_or_cancelled_request_blocks_resume(self) -> None:
        for change, message in (
            ({"request_revision": "r2"}, "does not match"),
            (
                {"request_digest": hashlib.sha256(b"different").hexdigest()},
                "does not match",
            ),
            ({"acceptance_criteria": ["Replace the input."]}, "does not match"),
            ({"goal": "Replace the input."}, "does not match"),
            ({"state": "withdrawn"}, "withdrawn or is unavailable"),
        ):
            with self.subTest(change=change):
                self.assert_refused(
                    message,
                    current={**self.current, **change},
                    operation="resume",
                    action="resume-inspection",
                )

    def test_missing_request_identity_and_malformed_request_digest_fail(self) -> None:
        current = {
            key: value for key, value in self.current.items() if key != "request_ref"
        }
        self.assert_refused("record fields", current=current)
        digest = "a guessed request hash"
        self.assert_refused(
            "request",
            brief={**self.brief, "request_digest": digest},
            current={**self.current, "request_digest": digest},
        )

    def test_changed_material_file_or_head_blocks_resume(self) -> None:
        original = self.material.read_bytes()
        self.material.write_bytes(original + b"New text.\n")
        self.assert_refused(
            "material input changed", operation="resume", action="resume-inspection"
        )
        self.material.write_bytes(original)
        head = self.git(
            "commit-tree", self.git("write-tree"), "-p", self.baseline, "-m", "updated"
        )
        self.git("update-ref", "HEAD", head)
        self.assert_refused(
            "Git baseline changed", operation="resume", action="resume-inspection"
        )

    def test_state_change_requires_path_and_separate_current_reference(self) -> None:
        self.assert_refused(
            "lacks a target path", operation="state-change", action="write"
        )
        self.assert_refused(
            "separately supplied authority reference",
            operation="state-change",
            action="write",
            path="notes.md",
        )
        self.assert_refused("record fields", brief={**self.brief, "approval": True})
        self.assert_refused(
            "does not match",
            brief={**self.brief, "authority_ref": "self-declared-approval"},
            operation="state-change",
            action="write",
            path="notes.md",
        )
        approval = {"authority_ref": "fixture:independent-source"}
        allowed = self.run_brief(
            brief={**self.brief, **approval},
            current={**self.current, **approval},
            operation="state-change",
            action="write",
            path="notes.md",
        )
        self.assertEqual(allowed.returncode, 0, allowed.stderr)
        self.assertIn("authorization is separate", allowed.stdout)

    def test_mutation_rejects_scope_expansion_escape_and_symbolic_link(self) -> None:
        approval = {"authority_ref": "fixture:independent-source"}
        self.assert_refused(
            "path",
            brief={**self.brief, **approval},
            current={**self.current, **approval},
            operation="state-change",
            action="write",
            path="other.md",
        )
        escape = {**approval, "allowed_mutations": ["../escape.md"]}
        self.assert_refused(
            "workspace-relative path",
            brief={**self.brief, **escape},
            current={**self.current, **escape},
            operation="state-change",
            action="write",
            path="../escape.md",
        )
        (self.root / "notes.md").symlink_to(self.material)
        self.assert_refused(
            "material input changed",
            brief={**self.brief, **approval},
            current={**self.current, **approval},
            operation="state-change",
            action="write",
            path="notes.md",
        )

    def test_only_affected_action_waits_for_an_unresolved_question(self) -> None:
        questions = {"unresolved_questions": self.deletion_questions}
        current = {**self.current, **questions}
        self.assert_refused(
            "state contradicts", brief={**self.brief, **questions}, current=current
        )
        brief = {**self.brief, **questions, "state": "needs-clarification"}
        self.assert_refused(
            "needs clarification",
            brief=brief,
            current=current,
            operation="state-change",
            action="delete",
            path="notes.md",
        )
        result = self.run_brief(brief=brief, current=current, action="inspect")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_same_request_cannot_reuse_or_strip_a_superseded_brief(self) -> None:
        approval = {"authority_ref": "fixture:independent-source"}
        current = {
            **self.current,
            **approval,
            "revision": 2,
            "unresolved_questions": self.deletion_questions,
        }
        old_brief = {**self.brief, **approval}
        for brief, field in (
            (old_brief, "revision"),
            ({**old_brief, "revision": 2}, "unresolved_questions"),
            (
                {
                    **old_brief,
                    "brief_id": "old-brief",
                    "revision": 2,
                    "state": "needs-clarification",
                    "unresolved_questions": self.deletion_questions,
                },
                "brief_id",
            ),
        ):
            with self.subTest(field=field):
                self.assert_refused(
                    f"does not match current {field}",
                    brief=brief,
                    current=current,
                    operation="state-change",
                    action="delete",
                    path="notes.md",
                )

    def test_operation_and_paths_must_match_the_current_action_binding(self) -> None:
        approval = {"authority_ref": "fixture:independent-source"}
        current = {**self.current, **approval}
        brief = {**self.brief, **approval}
        self.assert_refused(
            "operation",
            brief=brief,
            current=current,
            operation="state-change",
            action="inspect",
            path="notes.md",
        )
        self.assert_refused("path", brief=brief, current=current, action="write-worker")
        result = self.run_brief(
            brief=brief, current=current, action="write-worker", path="notes.md"
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_mutation_rejects_omitted_target_snapshot(self) -> None:
        (self.root / "notes.md").write_text("New worktree content\n", encoding="utf-8")
        binding = {
            "material_inputs": {},
            "authority_ref": "fixture:independent-source",
        }
        self.assert_refused(
            "lacks a material input binding",
            brief={**self.brief, **binding},
            current={**self.current, **binding},
            operation="state-change",
            action="write",
            path="notes.md",
        )

    def test_mutating_dispatch_checks_bound_file_at_unchanged_head(self) -> None:
        target = self.root / "notes.md"
        target.write_bytes(b"Reviewed contents\n")
        binding = {
            "material_inputs": {
                "notes.md": hashlib.sha256(target.read_bytes()).hexdigest()
            },
            "authority_ref": "fixture:independent-source",
        }
        arguments = {
            "brief": {**self.brief, **binding},
            "current": {**self.current, **binding},
            "action": "write-worker",
            "path": "notes.md",
        }
        result = self.run_brief(**arguments)
        self.assertEqual(result.returncode, 0, result.stderr)
        target.write_bytes(b"Concurrent contents\n")
        self.assert_refused("material input changed", **arguments)
        target.unlink()
        self.assert_refused("invalid or unavailable input", **arguments)

    def test_a_material_change_stops_only_the_actions_that_read_it(self) -> None:
        # D08 4.1.0: a material change invalidates only the affected work. An
        # action that names its inputs ignores an unrelated input; an action
        # that names none still binds every material input.
        task = self.root / "task.md"
        task.write_text("Evidence row one.\n", encoding="utf-8")
        self.git("add", "task.md")
        self.baseline = self.git("commit-tree", self.git("write-tree"), "-m", "task")
        self.git("update-ref", "HEAD", self.baseline)
        digest = hashlib.sha256(task.read_bytes()).hexdigest()
        current = {
            **self.current,
            "authority_ref": "fixture:independent-source",
            "baseline_id": self.baseline,
            "material_inputs": {**self.current["material_inputs"], "task.md": digest},
            "allowed_actions": {
                **self.current["allowed_actions"],
                "scoped-write": {
                    "operation": "state-change",
                    "paths": ["notes.md"],
                    "inputs": ["request.md"],
                },
            },
        }
        brief = {
            **self.brief,
            "authority_ref": "fixture:independent-source",
            "baseline_id": self.baseline,
            "material_inputs": current["material_inputs"],
        }
        self.assertEqual(
            self.run_brief(
                brief=brief,
                current=current,
                operation="state-change",
                action="scoped-write",
                path="notes.md",
            ).returncode,
            0,
        )
        # An evidence-only append to the Task, committed and re-bound.
        task.write_text("Evidence row one.\nEvidence row two.\n", encoding="utf-8")
        self.git("add", "task.md")
        self.baseline = self.git(
            "commit-tree", self.git("write-tree"), "-p", self.baseline, "-m", "append"
        )
        self.git("update-ref", "HEAD", self.baseline)
        changed = {
            **current,
            "baseline_id": self.baseline,
            "material_inputs": {
                **current["material_inputs"],
                "task.md": hashlib.sha256(task.read_bytes()).hexdigest(),
            },
        }
        stale = {**brief, "baseline_id": self.baseline}
        scoped = self.run_brief(
            brief=stale,
            current=changed,
            operation="state-change",
            action="scoped-write",
            path="notes.md",
        )
        self.assertEqual(scoped.returncode, 0, scoped.stderr)
        self.assert_refused(
            "material_inputs",
            brief=stale,
            current=changed,
            operation="state-change",
            action="write",
            path="notes.md",
        )
        reads_task = {
            **changed,
            "allowed_actions": {
                "scoped-write": {
                    "operation": "state-change",
                    "paths": ["notes.md"],
                    "inputs": ["task.md"],
                }
            },
        }
        self.assert_refused(
            "material_inputs",
            brief=stale,
            current=reads_task,
            operation="state-change",
            action="scoped-write",
            path="notes.md",
        )
        unknown = {
            **changed,
            "allowed_actions": {
                "scoped-write": {
                    "operation": "state-change",
                    "paths": ["notes.md"],
                    "inputs": ["missing.md"],
                }
            },
        }
        self.assert_refused(
            "material input",
            brief=stale,
            current=unknown,
            operation="state-change",
            action="scoped-write",
            path="notes.md",
        )

    def test_new_target_must_remain_absent(self) -> None:
        path = "new/notes.md"
        binding = {
            "material_inputs": {path: "absent"},
            "allowed_mutations": [path],
            "authority_ref": "fixture:independent-source",
        }
        arguments = {
            "brief": {**self.brief, **binding},
            "current": {
                **self.current,
                **binding,
                "allowed_actions": {"write": {"operation": "resume", "paths": [path]}},
            },
            "operation": "resume",
            "action": "write",
            "path": path,
        }
        for parent_exists in (False, True):
            with self.subTest(parent_exists=parent_exists):
                if parent_exists:
                    (self.root / "new").mkdir()
                result = self.run_brief(**arguments)
                self.assertEqual(result.returncode, 0, result.stderr)
        target = self.root / path
        target.mkdir()
        self.assert_refused("material input changed", **arguments)
        target.rmdir()
        target.write_bytes(b"Created after briefing\n")
        self.assert_refused("material input changed", **arguments)
        target.unlink()
        target.parent.rmdir()
        target.parent.symlink_to(self.root / "missing")
        self.assert_refused("invalid or unavailable input", **arguments)


if __name__ == "__main__":
    unittest.main()
