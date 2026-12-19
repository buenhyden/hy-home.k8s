"""Role, operations, governance, skill, and requirement form tree tests."""

from __future__ import annotations

from pathlib import PurePosixPath
import re
import unittest

from tests.common_form_tree_support import (
    AGENTS,
    AGENTS_TABLE_KEYS,
    AGENTS_TREE,
    AUDIT,
    AUDIT_FINDINGS,
    AUDIT_TREE,
    CONTRACTS,
    CORE_ACTION_COLUMNS,
    CORE_STEP_COLUMNS,
    DATA_REFERENCE,
    DATA_REFERENCE_SCHEMA,
    DATA_REFERENCE_TREE,
    FORMER_REFERENCE_H2,
    GOVERNANCE_DOCUMENT_TREE,
    GOVERNANCE_FORMS,
    GOVERNANCE_ROLE_H3,
    GOVERNANCE_ROLE_TREE,
    INCIDENT,
    INCIDENT_TABLE_KEYS,
    INCIDENT_TREE,
    MARKDOWN,
    PACK_CLOSURES,
    PACK_EXTENSIONS,
    PACK_FORM,
    PACK_FORM_TREE,
    PACK_NOT_REQUIRED,
    POLICY_GOVERNANCE,
    POLICY_GOVERNANCE_TABLE_KEYS,
    POLICY_OPERATIONS,
    POLICY_OPERATIONS_TABLE_KEYS,
    POLICY_RULES_COLUMNS,
    POLICY_RULES_OPTIONAL,
    POLICY_TREE,
    POSTMORTEM,
    POSTMORTEM_TABLE_KEYS,
    POSTMORTEM_TREE,
    REGISTRY_CHECK,
    REQUIREMENT,
    REQUIREMENT_COLUMNS,
    REQUIREMENT_EXTENSIONS,
    REQUIREMENT_TABLE_KEYS,
    REQUIREMENT_TREE,
    RESEARCH,
    RESEARCH_SOURCES,
    RESEARCH_TREE,
    ROOT,
    RUNBOOK,
    RUNBOOK_BODY,
    RUNBOOK_PATH,
    RUNBOOK_STEPS,
    RUNBOOK_TABLE_KEYS,
    RUNBOOK_TREE,
    SKILL_EXTENSION,
    SKILL_GOVERNANCE,
    SKILL_NATIVE,
    SKILL_TABLE_KEYS,
    SKILL_TREE,
    SMALL_FORMS,
    lists_of,
    load_raw,
    md,
    payload_markdown,
    profile_of,
    record_errors,
    rules_of,
    semantic_rules_of,
    typed_profiles,
)


class RunbookFormTests(unittest.TestCase):
    """The Runbook form, its tables and extensions."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.profile = typed_profiles(load_raw())[RUNBOOK[0]]

    def tree(self, text: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._body_diagnostics(
                RUNBOOK_PATH, self.profile, text, "active"
            )
        )

    def tables(self, text: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._table_diagnostics(RUNBOOK_PATH, self.profile, text)
        )

    def under(self, heading: str, block: str) -> str:
        """Insert an H3 block just before the given H2 (or at the end)."""

        if not heading:
            return RUNBOOK_BODY + "\n" + block + "\n"
        return RUNBOOK_BODY.replace(heading, block + "\n\n" + heading)

    def test_the_loaded_runbook_heading_lists_equal_the_form_h2_titles(self) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        titles = tuple(title for title, _ in RUNBOOK_TREE)
        loaded = next(f for f in registry.common_forms if f.form_id == "runbook")
        self.assertEqual(tuple(item.title for item in loaded.sections), titles)
        by_id = {profile.profile_id: profile for profile in registry.profiles}
        for profile_id in RUNBOOK:
            with self.subTest(profile=profile_id):
                headings = CONTRACTS.heading_contract(by_id[profile_id])
                self.assertEqual(headings.required, titles)
                self.assertEqual(headings.allowed, titles)
                self.assertFalse(headings.substantive_body)
                self.assertFalse(headings.ordered)

    def test_the_loader_copies_the_runbook_tables_to_the_source_profile(self) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        by_id = {profile.profile_id: profile for profile in registry.profiles}
        twin, source = by_id[RUNBOOK[1]], by_id[RUNBOOK[0]]
        self.assertEqual(source.tables, twin.tables)
        steps, lifecycle = twin.tables
        self.assertEqual(
            (steps.name, steps.section, steps.minimum_rows, steps.row_identity),
            ("Steps", "runbook.procedure", 0, "Step"),
        )
        self.assertEqual(
            [column.key for column in steps.columns], list(CORE_STEP_COLUMNS)
        )
        self.assertEqual(
            [column.key for column in lifecycle.columns],
            list(RUNBOOK_TABLE_KEYS["Lifecycle Traceability"][1]),
        )
        self.assertTrue(all(column.required for column in steps.columns))

    def test_the_repository_runbook_registry_is_valid_and_its_twin_matches(
        self,
    ) -> None:
        self.assertEqual(rules_of(load_raw()), set())
        REGISTRY_CHECK._assert_template_source_parity(CONTRACTS.load_registry(ROOT))

    def test_a_complete_runbook_passes_the_tree(self) -> None:
        self.assertEqual(self.tree(RUNBOOK_BODY), [])

    def test_recovery_or_forward_repair_is_required_as_the_core_states(self) -> None:
        without = RUNBOOK_BODY.replace(
            "\n\n### Recovery or Forward Repair\n\nUndo step 1.", ""
        )
        self.assertNotIn("Recovery or Forward Repair", without)
        self.assertNotEqual(self.tree(without), [])

    def test_a_steps_table_passes_when_it_keeps_the_core_columns(
        self,
    ) -> None:
        body = RUNBOOK_BODY.replace("Run it.", "Run it.\n\n" + RUNBOOK_STEPS)
        self.assertEqual(self.tables(body), [])

    def test_a_header_only_steps_table_passes_because_the_minimum_is_zero(
        self,
    ) -> None:
        header_only = "| Step | Action | Expected Result | On Failure |\n| --- | --- | --- | --- |"
        self.assertEqual(self.tables(RUNBOOK_BODY.replace("Run it.", header_only)), [])
        self.assertEqual(self.tables(RUNBOOK_BODY), [])

    def test_a_reordered_relabeled_or_missing_steps_column_fails(self) -> None:
        for header in (
            "| Step | Expected Result | Action | On Failure |",
            "| Step | Action | Expected Result |",
            "| Step | Action | Expected Result | On Failure | Note |",
            "| Step | Action | Expected result | Stop / escalate when |",
        ):
            cells = header.count("|") - 1
            table = f"{header}\n" + "| --- " * cells + "|\n" + "| a " * cells + "|"
            with self.subTest(header=header):
                self.assertEqual(
                    self.tables(RUNBOOK_BODY.replace("Run it.", table)),
                    ["BODY-TABLE-COLUMNS"],
                )

    def test_a_steps_table_outside_procedure_is_not_looked_at(self) -> None:
        wrong = "| Step | Action |\n| --- | --- |\n| a | b |"
        self.assertEqual(
            self.tables(RUNBOOK_BODY.replace("Read the status.", wrong)), []
        )
        inside = RUNBOOK_BODY.replace("Stop on error.", wrong)
        self.assertEqual(self.tables(inside), ["BODY-TABLE-COLUMNS"])

    def test_recovery_procedures_is_accepted_under_recovery(self) -> None:
        block = "### Recovery Procedures\n\nRestore the replica from the snapshot."
        self.assertEqual(self.tree(self.under("", block)), [])
        before_rollback = RUNBOOK_BODY.replace(
            "### Next Owner\n\nCall the owner.",
            "### Next Owner\n\nCall the owner.\n\n" + block,
        )
        self.assertLess(
            before_rollback.index("### Recovery Procedures"),
            before_rollback.index("### Recovery or Forward Repair"),
        )
        self.assertEqual(self.tree(before_rollback), [])

    def test_recovery_procedures_under_another_h2_is_refused(self) -> None:
        block = "### Recovery Procedures\n\nRestore the replica."
        self.assertEqual(
            self.tree(self.under("## Verification", block)), ["BODY-H3-PARENT"]
        )

    def test_an_absent_recovery_procedures_passes_and_an_empty_one_fails(self) -> None:
        self.assertNotIn("Recovery Procedures", RUNBOOK_BODY)
        self.assertEqual(self.tree(RUNBOOK_BODY), [])
        self.assertEqual(
            self.tree(self.under("", "### Recovery Procedures\n")),
            ["BODY-SECTION-EMPTY"],
        )

    def test_lifecycle_traceability_belongs_under_validation(self) -> None:
        block = (
            "### Lifecycle Traceability\n\n"
            "| Promoted owner | Trigger or control | Evidence or recovery owner |\n"
            "| --- | --- | --- |\n| N/A | None | None |"
        )
        self.assertEqual(self.tree(self.under("## Escalation", block)), [])
        self.assertEqual(
            self.tree(self.under("## Procedure", block)), ["BODY-H3-PARENT"]
        )


INCIDENT_PATH = PurePosixPath(
    "docs/05.operations/04.incidents/2026/inc-0001-example/incident.md"
)
INCIDENT_BODY = md(
    "# Incident title",
    "## Impact",
    "### Affected Users\n\nOne team.",
    "### Observed Scope\n\nSEV-2 for one hour.",
    "#### Event\n\n| Field | Value |\n| --- | --- |\n| Severity | SEV-2 |",
    "#### Current Status\n\nInvestigating.",
    "## Response",
    "### Timeline\n\nThe alert fired.",
    "#### Decisions\n\nThe commander chose rollback.",
    "### Actions\n\nRolled back.",
    "## Resolution",
    "### Verified State\n\nChecks pass.",
    "### Remaining Work\n\nA Task owner.",
    "#### Evidence Sources\n\nA log link.",
)
POSTMORTEM_PATH = PurePosixPath(
    "docs/05.operations/04.incidents/2026/inc-0001-example/postmortem.md"
)
POSTMORTEM_BODY = md(
    "# Postmortem title",
    "## Facts",
    "### Timeline\n\nIncident INC-0001 as recorded in the incident folder.",
    "#### Review Scope\n\nThe whole event.",
    "### Impact\n\nOne team.",
    "#### Detection and Response\n\nAn alert fired.",
    "## Causes",
    "### Contributing Factors\n\nNo canary.",
    "#### Causal Analysis\n\nA bad rollout.",
    "### Uncertainty\n\nNone: no open question remains.",
    "## Actions",
    "### Prevention\n\nAdd a canary.",
    "### Owners and Checks\n\nThe canary catches it.",
    "#### Source Records\n\nA log link.",
    "#### Review Decision\n\nApproved.",
)


class RoleFormBody(unittest.TestCase):
    """Shared checks for a role form; each subclass names its form and body."""

    PATH: PurePosixPath
    PROFILES: tuple[str, str]
    FORM_ID: str
    TREE: tuple
    TABLE_KEYS: dict
    BODY: str
    HEADER: tuple[str, ...]  # its required columns, in order
    OPTIONAL: tuple[str, ...] = ()  # its optional trailing columns, in order
    ALL_OPTIONAL: tuple[str, ...] | None = None  # every table's, when it differs
    HOME: str  # the H3 line its table belongs under

    @classmethod
    def setUpClass(cls) -> None:
        if cls is RoleFormBody:
            raise unittest.SkipTest("shared base; its subclasses run the checks")
        cls.profile = typed_profiles(load_raw())[cls.PROFILES[0]]

    def tree(self, text: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._body_diagnostics(
                self.PATH, self.profile, text, "active"
            )
        )

    def tables(self, text: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._table_diagnostics(self.PATH, self.profile, text)
        )

    def under(self, heading: str, block: str) -> str:
        """Insert an H3 block just before the given H2 (or at the end)."""

        if not heading:
            return self.BODY + "\n" + block + "\n"
        return self.BODY.replace("\n" + heading, "\n" + block + "\n\n" + heading, 1)

    def table(self, header: tuple[str, ...], *rows: tuple[str, ...]) -> str:
        lines = [
            "| " + " | ".join(header) + " |",
            "| " + " | ".join("---" for _ in header) + " |",
        ]
        lines += ["| " + " | ".join(row) + " |" for row in rows]
        return "\n".join(lines)

    def with_table(self, table: str, *, home: str | None = None) -> str:
        home = home or self.HOME
        return self.BODY.replace(home, home + "\n\n" + table, 1)

    def test_the_loaded_heading_lists_equal_the_form_h2_titles(self) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        titles = tuple(title for title, _ in self.TREE)
        loaded = next(f for f in registry.common_forms if f.form_id == self.FORM_ID)
        self.assertEqual(tuple(item.title for item in loaded.sections), titles)
        by_id = {profile.profile_id: profile for profile in registry.profiles}
        for profile_id in self.PROFILES:
            with self.subTest(profile=profile_id):
                headings = CONTRACTS.heading_contract(by_id[profile_id])
                self.assertEqual(headings.required, titles)
                self.assertEqual(headings.allowed, titles)
                self.assertFalse(headings.substantive_body)
                self.assertFalse(headings.ordered)

    def test_the_loader_copies_the_tables_to_the_source_profile(self) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        by_id = {profile.profile_id: profile for profile in registry.profiles}
        twin, source = by_id[self.PROFILES[1]], by_id[self.PROFILES[0]]
        self.assertEqual(source.tables, twin.tables)
        self.assertEqual(
            {
                t.name: (
                    t.section,
                    tuple(c.key for c in t.columns),
                    t.minimum_rows,
                    t.row_identity,
                )
                for t in twin.tables
            },
            self.TABLE_KEYS,
        )
        self.assertEqual(
            tuple(c.key for t in twin.tables for c in t.columns if not c.required),
            self.OPTIONAL if self.ALL_OPTIONAL is None else self.ALL_OPTIONAL,
        )

    def test_the_repository_registry_is_valid_and_its_twin_matches(self) -> None:
        self.assertEqual(rules_of(load_raw()), set())
        REGISTRY_CHECK._assert_template_source_parity(CONTRACTS.load_registry(ROOT))

    def test_a_complete_document_passes_the_tree(self) -> None:
        self.assertEqual(self.tree(self.BODY), [])
        self.assertEqual(self.tables(self.BODY), [])


class RoleFormTableBody(RoleFormBody):
    """Shared checks for a role form that carries a table."""

    @classmethod
    def setUpClass(cls) -> None:
        if cls is RoleFormTableBody:
            raise unittest.SkipTest("shared base; its subclasses run the checks")
        super().setUpClass()

    def test_the_optional_table_passes_with_the_registered_columns(self) -> None:
        row = tuple("x" for _ in self.HEADER)
        body = self.with_table(self.table(self.HEADER, row))
        self.assertEqual(self.tables(body), [])
        self.assertEqual(self.tree(body), [])

    def test_a_header_only_table_passes_because_the_minimum_is_zero(self) -> None:
        self.assertEqual(self.tables(self.with_table(self.table(self.HEADER))), [])

    def test_a_reordered_missing_or_extra_column_fails(self) -> None:
        first, second, third, *rest = self.HEADER
        for header in (
            (first, third, second, *rest),
            self.HEADER[:-1],
            (*self.HEADER, *self.OPTIONAL, "Note"),
        ):
            table = self.table(header, tuple("x" for _ in header))
            with self.subTest(header=header):
                self.assertEqual(
                    self.tables(self.with_table(table)), ["BODY-TABLE-COLUMNS"]
                )

    def test_the_optional_trailing_columns_may_be_present_or_omitted(self) -> None:
        full = (*self.HEADER, *self.OPTIONAL)
        for header in {self.HEADER, full}:
            table = self.table(header, tuple("x" for _ in header))
            with self.subTest(header=header):
                self.assertEqual(self.tables(self.with_table(table)), [])
        if self.OPTIONAL:
            wrong = (self.HEADER[0], *self.OPTIONAL, *self.HEADER[1:])
            table = self.table(wrong, tuple("x" for _ in wrong))
            self.assertEqual(
                self.tables(self.with_table(table)), ["BODY-TABLE-COLUMNS"]
            )

    def test_the_table_is_not_looked_at_outside_its_section(self) -> None:
        wrong = self.table(self.HEADER[:2], ("a", "b"))
        body = self.with_table(wrong, home="#### Source Records")
        self.assertEqual(self.tables(body), [])


class IncidentFormTests(RoleFormTableBody):
    """The Incident form, its tables and extension."""

    PATH = INCIDENT_PATH
    PROFILES = INCIDENT
    FORM_ID = "incident"
    TREE = INCIDENT_TREE
    TABLE_KEYS = INCIDENT_TABLE_KEYS
    BODY = INCIDENT_BODY
    HEADER = ("Timestamp", "Event", "Actor")
    HOME = "The alert fired."

    def test_the_table_is_not_looked_at_outside_its_section(self) -> None:
        wrong = self.table(("Timestamp", "Event"), ("a", "b"))
        body = INCIDENT_BODY.replace("Checks pass.", wrong)
        self.assertEqual(self.tables(body), [])

    def test_the_core_actions_table_belongs_to_the_response_section(self) -> None:
        # Incident.actions sits under Response > Actions.
        core = self.table(CORE_ACTION_COLUMNS, ("Roll back", "Ops", "Alert", "none"))
        body = self.with_table(core, home="Rolled back.")
        self.assertEqual(self.tables(body), [])
        self.assertEqual(self.tree(body), [])
        old = self.table(("Action", "Owner", "Verification"), ("a", "b", "c"))
        self.assertEqual(
            self.tables(self.with_table(old, home="Rolled back.")),
            ["BODY-TABLE-COLUMNS"],
        )
        self.assertEqual(self.tables(self.with_table(old, home="Checks pass.")), [])

    def test_the_metadata_table_is_not_a_contract_table(self) -> None:
        self.assertIn("| Field | Value |", INCIDENT_BODY)
        self.assertEqual(self.tables(INCIDENT_BODY), [])
        wrong = self.table(("Field",), ("Severity",))
        self.assertEqual(self.tables(self.with_table(wrong, home="Investigating.")), [])

    def test_lifecycle_traceability_belongs_under_evidence(self) -> None:
        block = (
            "### Lifecycle Traceability\n\n"
            "| Timeline or action | Evidence | Follow-up Task |\n"
            "| --- | --- | --- |\n| Alert | A log | N/A |"
        )
        self.assertEqual(self.tree(self.under("", block)), [])
        self.assertEqual(
            self.tree(self.under("## Resolution", block)), ["BODY-H3-PARENT"]
        )


class PostmortemFormTests(RoleFormTableBody):
    """The Postmortem form, tables and extensions."""

    PATH = POSTMORTEM_PATH
    PROFILES = POSTMORTEM
    FORM_ID = "postmortem"
    TREE = POSTMORTEM_TREE
    TABLE_KEYS = POSTMORTEM_TABLE_KEYS
    BODY = POSTMORTEM_BODY
    HEADER = CORE_ACTION_COLUMNS
    HOME = "Add a canary."

    def test_the_table_is_not_looked_at_outside_its_section(self) -> None:
        # The core table belongs to the whole Actions H2.
        wrong = self.table(self.HEADER[:2], ("a", "b"))
        self.assertEqual(self.tables(self.with_table(wrong, home="No canary.")), [])
        inside = self.with_table(wrong, home="#### Source Records")
        self.assertEqual(self.tables(inside), ["BODY-TABLE-COLUMNS"])

    WELL = "### What Went Well\n\nThe alert fired within a minute."

    def test_what_went_well_is_accepted_under_impact(self) -> None:
        self.assertEqual(self.tree(self.under("## Causes", self.WELL)), [])
        after_detection = POSTMORTEM_BODY.replace(
            "## Causes", self.WELL + "\n\n## Causes"
        )
        self.assertLess(
            after_detection.index("### Detection and Response"),
            after_detection.index("### What Went Well"),
        )

    def test_what_went_well_under_another_h2_is_refused(self) -> None:
        for heading in ("## Actions", "### Owners and Checks"):
            with self.subTest(before=heading):
                self.assertEqual(
                    self.tree(self.under(heading, self.WELL)), ["BODY-H3-PARENT"]
                )
        self.assertEqual(self.tree(self.under("", self.WELL)), ["BODY-H3-PARENT"])

    def test_an_absent_what_went_well_passes_and_an_empty_one_fails(self) -> None:
        self.assertNotIn("What Went Well", POSTMORTEM_BODY)
        self.assertEqual(self.tree(POSTMORTEM_BODY), [])
        empty = self.under("## Causes", "### What Went Well\n")
        self.assertEqual(self.tree(empty), ["BODY-SECTION-EMPTY"])

    def test_what_went_wrong_is_an_h4_under_contributing_factors(self) -> None:
        body = POSTMORTEM_BODY.replace(
            "No canary.", "No canary.\n\n#### What Went Wrong\n\nA wrong assumption."
        )
        self.assertEqual(self.tree(body), [])

    def test_lifecycle_traceability_belongs_under_corrective_actions(self) -> None:
        block = (
            "### Lifecycle Traceability\n\n"
            "| Root cause or action | Owner and due state | Follow-up Task "
            "| Feedback target |\n| --- | --- | --- | --- |\n"
            "| Cause | Platform | N/A | Spec |"
        )
        self.assertEqual(self.tree(self.under("", block)), [])
        self.assertEqual(self.tree(self.under("## Actions", block)), ["BODY-H3-PARENT"])


GOVERNANCE_POLICY_PATH = PurePosixPath(".agents/governance/agent-execution.md")
OPERATIONS_POLICY_PATH = PurePosixPath(
    "docs/05.operations/02.policies/0001-k8s-gitops-operations-policy.md"
)


def policy_body() -> str:
    return md(
        "# Policy title",
        "## Purpose and Scope",
        "### Objective\n\nKeep changes reviewable.",
        "### Applies To\n\nEvery change.",
        "#### Exclusions\n\nNone: nothing is excluded.",
        "## Rules",
        "### Requirements\n\nReview every change.",
        "### Exceptions\n\nNone: no exception exists.",
        "#### Approval and Review\n\nThe owner approves.",
        "## Enforcement",
        "### Mechanisms\n\nCI checks it.",
        "### Limits\n\nCI cannot see a manual change.",
        "## Ownership",
        "### Owner\n\nPlatform owns this policy.",
        "#### Responsibilities\n\nPlatform.",
        "### Review Triggers\n\nChanges follow the Spec.",
    )


class GovernancePolicyFormTests(RoleFormTableBody):
    """The Policy form on governance rules."""

    PATH = GOVERNANCE_POLICY_PATH
    PROFILES = POLICY_GOVERNANCE
    FORM_ID = "policy"
    TREE = POLICY_TREE
    TABLE_KEYS = POLICY_GOVERNANCE_TABLE_KEYS
    BODY = policy_body()
    HEADER = POLICY_RULES_COLUMNS
    ALL_OPTIONAL = POLICY_RULES_OPTIONAL
    HOME = "Review every change."

    def tables(self, text: str) -> list[str]:
        # The rule check owns both rule tables of an authored policy, so
        # the generic table check is read on the template twin.
        twin = typed_profiles(load_raw())[self.PROFILES[1]]
        return sorted(
            item.rule_id for item in MARKDOWN._table_diagnostics(self.PATH, twin, text)
        )

    def test_the_loader_copies_the_tables_to_the_source_profile(self) -> None:
        super().test_the_loader_copies_the_tables_to_the_source_profile()
        self.assertIsNone(typed_profiles(load_raw())[self.PROFILES[0]].body_contract)

    def test_the_table_is_not_looked_at_outside_its_section(self) -> None:
        wrong = self.table(self.HEADER[:2], ("a", "b"))
        body = self.with_table(wrong, home="Platform owns this policy.")
        self.assertEqual(self.tables(body), [])


class OperationsPolicyFormTests(RoleFormTableBody):
    """The Policy form on operations policies."""

    PATH = OPERATIONS_POLICY_PATH
    PROFILES = POLICY_OPERATIONS
    FORM_ID = "policy"
    TREE = POLICY_TREE
    TABLE_KEYS = POLICY_OPERATIONS_TABLE_KEYS
    BODY = policy_body()
    HEADER = POLICY_RULES_COLUMNS
    ALL_OPTIONAL = POLICY_RULES_OPTIONAL
    HOME = "Review every change."

    def tables(self, text: str) -> list[str]:
        # The rule check owns both rule tables of an authored policy, so
        # the generic table check is read on the template twin.
        twin = typed_profiles(load_raw())[self.PROFILES[1]]
        return sorted(
            item.rule_id for item in MARKDOWN._table_diagnostics(self.PATH, twin, text)
        )

    BLOCK = (
        "### Lifecycle Traceability\n\n"
        "| Promoted owner | Control owner | Enforcement surface |\n"
        "| --- | --- | --- |\n| N/A | Platform | CI |"
    )

    def test_the_table_is_not_looked_at_outside_its_section(self) -> None:
        wrong = self.table(self.HEADER[:2], ("a", "b"))
        body = self.with_table(wrong, home="Platform owns this policy.")
        self.assertEqual(self.tables(body), [])

    def test_the_loader_copies_the_tables_to_the_source_profile(self) -> None:
        super().test_the_loader_copies_the_tables_to_the_source_profile()
        contract = typed_profiles(load_raw())[self.PROFILES[0]].body_contract
        self.assertEqual(contract.section, "Ownership")
        self.assertEqual(contract.table_heading, "Lifecycle Traceability")

    def test_lifecycle_traceability_is_accepted_after_change_and_adoption(
        self,
    ) -> None:
        body = self.under("", self.BLOCK)
        self.assertLess(
            body.index("### Review Triggers"),
            body.index("### Lifecycle Traceability"),
        )
        self.assertEqual(self.tree(body), [])
        self.assertEqual(self.tables(body), [])

    def test_lifecycle_traceability_under_another_h2_is_refused(self) -> None:
        for heading in ("## Rules", "## Enforcement", "## Ownership"):
            with self.subTest(before=heading):
                self.assertEqual(
                    self.tree(self.under(heading, self.BLOCK)), ["BODY-H3-PARENT"]
                )

    def test_an_absent_lifecycle_traceability_passes_and_an_empty_one_fails(
        self,
    ) -> None:
        self.assertNotIn("Lifecycle Traceability", self.BODY)
        empty = self.under("", "### Lifecycle Traceability\n")
        self.assertEqual(self.tree(empty), ["BODY-SECTION-EMPTY"])


AGENTS_PATH = PurePosixPath("scripts/AGENTS.md")


def agents_body() -> str:
    return md(
        "# AGENTS.md",
        "Agent instructions for `scripts/`.",
        "## Scope",
        "### Allowed Scope\n\nValidators only.",
        "#### Non-goals\n\nThis folder adds no non-goal beyond the parent "
        "`AGENTS.md`; if work here must be excluded, state it here.",
        "### Instruction Precedence",
        "#### Canonical Sources\n\nThe quality policy.",
        "## Workflow",
        "### Intake",
        "#### Local Obligations\n\n1. Keep the change small.",
        "### Execution\n\nFollow the rules above.",
        "## Boundaries",
        "### Authority",
        "#### Stop and Escalate\n\nStop on a failed check.",
        "### Secrets and External Effects",
        "#### Protected Actions\n\nNone beyond the policy.",
        "## Verification",
        "### Checks\n\nRun the suite.",
        "### Reporting",
        "#### Evidence and Limits\n\nRepository-static only.",
        "#### Handoff\n\nThis folder hands off through the work lifecycle's "
        "Completion steps with no extra field; if it needs one, state it here.",
    )


# The agent-instructions core members the form carries.
AGENTS_CORE_IDS = (
    "agent-instructions.scope",
    "agent-instructions.scope.1",
    "agent-instructions.scope.2",
    "agent-instructions.workflow",
    "agent-instructions.workflow.1",
    "agent-instructions.workflow.2",
    "agent-instructions.limits",
    "agent-instructions.limits.1",
    "agent-instructions.limits.2",
    "agent-instructions.verification",
    "agent-instructions.verification.1",
    "agent-instructions.verification.2",
)
AGENTS_CORE_H2 = {
    "agent-instructions.scope": ("실행 범위", "작업 경로·우선권·허용 행동"),
    "agent-instructions.workflow": ("절차", "필요 정책·계획·브리핑"),
    "agent-instructions.limits": ("제한", "권한·실패·중단"),
    "agent-instructions.verification": ("완료", "관련 검사와 보고"),
}


class AgentsFormTests(RoleFormBody):
    """The AGENTS form on every AGENTS.md
    WORK-007 binds it to the agent-instructions core tree."""

    PATH = AGENTS_PATH
    PROFILES = AGENTS
    FORM_ID = "agents"
    TREE = AGENTS_TREE
    TABLE_KEYS = AGENTS_TABLE_KEYS
    BODY = agents_body()

    def test_the_form_binds_the_agent_instructions_core(self) -> None:
        form = next(
            f for f in load_raw()["common_forms"]["forms"] if f["form_id"] == "agents"
        )
        self.assertEqual(form["core_role"], "agent-instructions")
        core = form["core"]
        self.assertEqual(core["purpose"], "허용 범위의 도구 독립 실행 규칙")
        self.assertEqual(core["non_goals"], "다른 역할의 상태·정책 정본 대체")
        self.assertEqual(core["tables"], [])
        self.assertEqual(core["status"], "DESIGN_PROPOSAL_NOT_ADOPTED")
        self.assertEqual(core["metadata_policy"]["envelope"], "native")
        self.assertEqual(
            core["rules"],
            [
                "single-meaning-owner",
                "no-synthetic-evidence",
                "no-release-document-role",
                "no-package-path-runtime-dependency",
            ],
        )
        nodes = [n for s in form["sections"] for n in (s, *s["children"])]
        self.assertEqual(tuple(n["section_id"] for n in nodes), AGENTS_CORE_IDS)
        for node in nodes:
            with self.subTest(section=node["section_id"]):
                self.assertEqual(node["condition"], "always")
                self.assertEqual(node["core"]["required_when"], "always")
                if node["level"] == 2:
                    self.assertEqual(
                        (node["core"]["title_ko"], node["core"]["content_rule"]),
                        AGENTS_CORE_H2[node["section_id"]],
                    )
                else:
                    self.assertEqual(node["core"]["title_ko"], node["title"])
                    self.assertIn(node["title"], node["core"]["content_rule"])

    def test_the_template_carries_no_table(self) -> None:
        twin = profile_of(load_raw(), self.PROFILES[1])
        self.assertEqual(twin["template_definition"]["tables"], [])
        template = (ROOT / twin["template_source"]).read_text(encoding="utf-8")
        self.assertNotIn("|", payload_markdown(template, profile_id=self.PROFILES[1]))

    def test_the_loaded_heading_lists_equal_the_form_h2_titles(self) -> None:
        # The AGENTS profiles stay native: they carry no H2 lists, so an empty
        # section is a review matter, not a BODY-SECTION-EMPTY diagnostic.
        registry = CONTRACTS.load_registry(ROOT)
        loaded = next(f for f in registry.common_forms if f.form_id == self.FORM_ID)
        self.assertEqual(
            tuple(item.title for item in loaded.sections),
            tuple(title for title, _ in self.TREE),
        )
        by_id = {profile.profile_id: profile for profile in registry.profiles}
        for profile_id in self.PROFILES:
            with self.subTest(profile=profile_id):
                raw = profile_of(load_raw(), profile_id)
                self.assertNotIn("sections", raw)
                self.assertIs(by_id[profile_id].form, loaded)

    def test_the_profiles_are_native_and_the_template_is_exact(self) -> None:
        raw = load_raw()
        folder, twin = (profile_of(raw, profile_id) for profile_id in self.PROFILES)
        self.assertEqual(folder["mode"], "native")
        self.assertEqual(folder["frontmatter"]["mode"], "absent")
        self.assertEqual(
            folder["template_source"],
            "docs/99.templates/02.templates/93.common/agents.template.md",
        )
        self.assertEqual(twin["mode"], "template")
        self.assertEqual(twin["frontmatter"]["mode"], "required")
        self.assertEqual(
            set(twin["frontmatter"]["required"]),
            {"title", "version", "type", "status", "owner", "updated"},
        )
        self.assertEqual(twin["placeholder_policy"], "template-only")
        self.assertEqual(
            twin["relationships"]["source_profile_ids"], [self.PROFILES[0]]
        )
        self.assertEqual(
            twin["path_pattern"],
            "^docs/99\\.templates/02\\.templates/93\\.common/agents\\.template\\.md$",
        )

    def test_the_form_has_no_extension_and_no_body_section(self) -> None:
        form = next(
            f for f in load_raw()["common_forms"]["forms"] if f["form_id"] == "agents"
        )
        self.assertEqual(form["extensions"], [])
        for profile_id in self.PROFILES:
            self.assertIsNone(
                profile_of(load_raw(), profile_id)["relationships"]["body_contract"]
            )

    def test_the_root_and_every_folder_file_resolve_to_the_agents_profile(
        self,
    ) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        for path in (
            "AGENTS.md",
            "scripts/AGENTS.md",
            "docs/03.specs/AGENTS.md",
            "examples/azure/AGENTS.md",
        ):
            with self.subTest(path=path):
                profile = CONTRACTS.classify_path(registry, PurePosixPath(path))
                self.assertEqual(profile.profile_id, AGENTS[0])
                self.assertEqual(profile.document_role, "agents")
        self.assertEqual(
            CONTRACTS.classify_path(registry, PurePosixPath("CLAUDE.md")).profile_id,
            "common/root-provider-shim",
        )
        self.assertIsNone(
            CONTRACTS.classify_path(registry, PurePosixPath("CLAUDE.md")).document_role
        )
        self.assertEqual(
            CONTRACTS.classify_path(
                registry, PurePosixPath("scripts/CLAUDE.md")
            ).profile_id,
            "common/folder-claude-import",
        )

    def test_the_archive_has_no_agents_profile(self) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        try:
            profile = CONTRACTS.classify_path(
                registry, PurePosixPath("docs/98.archive/AGENTS.md")
            )
        except CONTRACTS.DocumentContractError:
            return
        self.assertNotEqual(profile.profile_id, AGENTS[0])

    def test_a_missing_or_renamed_form_heading_fails_the_tree(self) -> None:
        self.assertEqual(
            self.tree(self.BODY.replace("### Reporting", "### Report")),
            ["BODY-H3-REQUIRED", "BODY-H3-UNSUPPORTED"],
        )
        self.assertEqual(
            self.tree(self.BODY.replace("### Checks\n", "### Checks\n\n#### Deep\n")),
            [],
        )
        self.assertEqual(
            self.tree(self.under("## Verification", "### Stray\n\nText.")),
            ["BODY-H3-UNSUPPORTED"],
        )

    def test_a_former_form_heading_is_refused_as_an_h3(self) -> None:
        for old, new in (
            ("### Allowed Scope", "### Allowed Surface"),
            ("#### Local Obligations", "### Local Obligations"),
            ("## Boundaries", "## Safety"),
        ):
            with self.subTest(heading=new):
                self.assertNotEqual(self.tree(self.BODY.replace(old, new)), [])


GOVERNANCE_SKILL_PATH = PurePosixPath(".agents/workflows/work-lifecycle.md")
NATIVE_SKILL_PATH = PurePosixPath(".agents/skills/example/SKILL.md")
SKILL_AUTHORITY = "### Authority Boundary\n\nThis procedure applies existing policy."


class BareSectionTests(unittest.TestCase):
    """BODY-SECTION-BARE refuses a bare statement."""

    NONE = "None is stated in this document."
    KOREAN = "이 README에는 분류 표가 없다."

    @classmethod
    def setUpClass(cls) -> None:
        profiles = typed_profiles(load_raw())
        cls.native = profiles[AGENTS[0]]
        cls.template = profiles[AGENTS[1]]
        cls.no_form = profiles["common/native-changelog"]

    def found(self, text: str, profile=None) -> list[str]:
        profile = profile or self.native
        return sorted(
            item.rule_id
            for item in MARKDOWN._body_diagnostics(AGENTS_PATH, profile, text, "active")
        )

    def with_line(self, line: str, heading: str = "### Execution") -> str:
        body = agents_body()
        start = body.index(heading) + len(heading)
        end = body.index("\n\n##", start)
        return body[:start] + "\n\n" + line + body[end:]

    def test_each_bare_shape_fails(self) -> None:
        for line in (
            self.NONE,
            "This file states no separate handoff rule.",
            "This policy marks no subject as excluded from its scope.",
            "This skill states no failure branch of its own.",
            self.KOREAN,
            "이 문서에는 runbook이나 링크가 없다.",
            "이 정책에는 예외 조건, 승인 단계가 없다.",
        ):
            with self.subTest(line=line):
                self.assertEqual(
                    self.found(self.with_line(line)), ["BODY-SECTION-BARE"]
                )

    def test_an_explained_none_passes(self) -> None:
        for line in (
            "This folder hands off through the work lifecycle's Completion steps "
            "with no extra field; if it needs one, state it here.",
            "This file states no separate handoff rule; it is a provider gateway.",
            "이 문서는 분류 표를 따로 두지 않는다. 분류 표를 두게 되면 여기에 둔다.",
            "이 디렉터리는 라우터이며 로컬 작업 절차가 없다.",
            "이 정책은 예외가 없으므로 별도 승인이 없다.",
        ):
            with self.subTest(line=line):
                self.assertEqual(self.found(self.with_line(line)), [])

    def test_a_pointer_passes(self) -> None:
        line = "Handoff is stated in rules 3 and 5 under Local Obligations."
        self.assertEqual(self.found(self.with_line(line)), [])

    def test_a_reworded_bare_statement_passes_which_is_the_stated_limit(self) -> None:
        line = "Nothing is stated here."
        self.assertEqual(self.found(self.with_line(line)), [])

    def test_a_statement_with_more_than_one_line_or_in_code_passes(self) -> None:
        self.assertEqual(self.found(self.with_line(self.NONE + "\n\nMore.")), [])
        self.assertEqual(self.found(self.with_line("```\n" + self.NONE + "\n```")), [])

    def test_a_template_and_a_role_without_a_form_are_not_checked(self) -> None:
        body = self.with_line(self.NONE)
        self.assertEqual(self.found(body, self.template), [])
        self.assertEqual(self.found(self.NONE, self.no_form), [])

    def test_the_agents_fixture_carries_only_explained_lines(self) -> None:
        self.assertEqual(self.found(agents_body()), [])


def skill_body(*, preface: str = "") -> str:
    blocks = (
        "# Skill title",
        "## Trigger",
        "### When to Use\n\nUse it when a change needs review.",
        "### When Not to Use\n\nNot for a one-line fix.",
        "## Procedure",
        "### Steps\n\n1. Run the check.",
        "### Failure Handling\n\nStop on a failed check.",
        "## Outputs",
        "### Artifacts\n\nA report.",
        "### Handoff\n\nRecord the result.",
        "## Verification",
        "### Checks\n\nRun the suite.",
        "### Limits\n\nThe suite does not prove live state.",
    )
    return md(*((preface,) if preface else ()), *blocks)


# TestCase is named again so the static collector sees a runnable base.
class SkillFormBody(RoleFormTableBody, unittest.TestCase):
    """Shared Skill checks; the two Skill profile pairs share one form."""

    FORM_ID = "skill"
    TREE = SKILL_TREE
    TABLE_KEYS = SKILL_TABLE_KEYS
    BODY = skill_body()
    HEADER = ("Step", "Input", "Output")
    HOME = "1. Run the check."

    @classmethod
    def setUpClass(cls) -> None:
        if cls is SkillFormBody:
            raise unittest.SkipTest("shared base; its subclasses run the checks")
        super().setUpClass()

    def test_the_table_is_not_looked_at_outside_its_section(self) -> None:
        wrong = self.table(self.HEADER[:2], ("a", "b"))
        body = self.with_table(wrong, home="A report.")
        self.assertEqual(self.tables(body), [])

    def test_the_table_keys_are_the_step_input_output_columns(self) -> None:
        raw = profile_of(load_raw(), self.PROFILES[1])
        (table,) = raw["template_definition"]["tables"]
        self.assertEqual(table["section"], "skill.procedure.1")
        self.assertEqual(table["row_identity"], "Step")
        self.assertEqual(table["minimum_rows"], 0)
        self.assertEqual(
            [(c["key"], c["required"]) for c in table["columns"]],
            [("Step", True), ("Input", True), ("Output", True)],
        )

    def test_the_form_has_one_local_extension_and_no_body_section(self) -> None:
        form = next(
            f for f in load_raw()["common_forms"]["forms"] if f["form_id"] == "skill"
        )
        self.assertEqual(form["extensions"], [SKILL_EXTENSION])
        for profile_id in self.PROFILES:
            self.assertIsNone(
                profile_of(load_raw(), profile_id)["relationships"]["body_contract"]
            )

    def test_the_template_twin_names_every_real_consumer(self) -> None:
        twin = profile_of(load_raw(), self.PROFILES[1])
        paths = twin["template_definition"]["consumer_paths"]
        self.assertEqual(len(paths), len(set(paths)))
        for path in paths:
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).is_file())
        self.assertIn(twin["template_source"], paths)

    def test_a_missing_or_renamed_form_heading_fails_the_tree(self) -> None:
        self.assertEqual(
            self.tree(self.BODY.replace("### Checks", "### Tests")),
            ["BODY-H3-REQUIRED", "BODY-H3-UNSUPPORTED"],
        )
        self.assertEqual(
            self.tree(self.BODY.replace("## Procedure", "## Workflow Steps")),
            [
                "BODY-H3-PARENT",
                "BODY-H3-PARENT",
                "BODY-HEADING-REQUIRED",
                "BODY-HEADING-UNSUPPORTED",
            ],
        )
        self.assertEqual(
            self.tree(self.under("## Verification", "### Stray\n\nText.")),
            ["BODY-H3-UNSUPPORTED"],
        )

    def test_deeper_headings_stay_inside_their_form_h3(self) -> None:
        body = self.BODY.replace(
            "Stop on a failed check.", "Stop.\n\n#### Deep\n\nDetail.\n\n##### Deeper"
        )
        self.assertEqual(self.tree(body), [])

    def test_authority_boundary_is_accepted_after_when_not_to_use(self) -> None:
        body = self.under("## Procedure", SKILL_AUTHORITY)
        self.assertLess(
            body.index("### When Not to Use"), body.index("### Authority Boundary")
        )
        self.assertEqual(self.tree(body), [])

    def test_authority_boundary_under_another_h2_is_refused(self) -> None:
        for heading in ("## Outputs", "## Verification"):
            with self.subTest(before=heading):
                self.assertEqual(
                    self.tree(self.under(heading, SKILL_AUTHORITY)),
                    ["BODY-H3-PARENT"],
                )
        self.assertEqual(self.tree(self.under("", SKILL_AUTHORITY)), ["BODY-H3-PARENT"])

    def test_the_steps_table_passes_and_a_wrong_table_there_fails(self) -> None:
        good = self.table(self.HEADER, ("1", "A request", "A report"))
        self.assertEqual(self.tables(self.with_table(good)), [])
        old = self.table(("Step", "Action", "Check"), ("1", "a", "b"))
        self.assertEqual(self.tables(self.with_table(old)), ["BODY-TABLE-COLUMNS"])


class GovernanceSkillFormTests(SkillFormBody):
    """The Skill form on the common workflows."""

    PATH = GOVERNANCE_SKILL_PATH
    PROFILES = SKILL_GOVERNANCE

    def test_the_authored_profile_keeps_a_form_and_empty_h2_lists(self) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        by_id = {profile.profile_id: profile for profile in registry.profiles}
        self.assertEqual(by_id[self.PROFILES[0]].mode, "authored")
        self.assertNotIn("sections", profile_of(load_raw(), self.PROFILES[0]))

    def test_an_absent_authority_boundary_passes_and_an_empty_one_fails(self) -> None:
        self.assertNotIn("Authority Boundary", self.BODY)
        self.assertEqual(self.tree(self.BODY), [])
        empty = self.under("## Procedure", "### Authority Boundary\n")
        self.assertEqual(self.tree(empty), ["BODY-SECTION-EMPTY"])

    def test_both_workflows_resolve_to_the_skill_profile(self) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        for path in (
            ".agents/workflows/work-lifecycle.md",
            ".agents/workflows/delegated-development.md",
        ):
            with self.subTest(path=path):
                profile = CONTRACTS.classify_path(registry, PurePosixPath(path))
                self.assertEqual(profile.profile_id, SKILL_GOVERNANCE[0])
                self.assertEqual(profile.document_role, "skill")


class NativeSkillFormTests(SkillFormBody):
    """The Skill form on native SKILL.md packages."""

    PATH = NATIVE_SKILL_PATH
    PROFILES = SKILL_NATIVE

    def test_the_loaded_heading_lists_equal_the_form_h2_titles(self) -> None:
        # The native Skill profiles carry no H2 lists, like the AGENTS ones.
        registry = CONTRACTS.load_registry(ROOT)
        loaded = next(f for f in registry.common_forms if f.form_id == self.FORM_ID)
        self.assertEqual(
            tuple(item.title for item in loaded.sections),
            tuple(title for title, _ in self.TREE),
        )
        by_id = {profile.profile_id: profile for profile in registry.profiles}
        for profile_id in self.PROFILES:
            with self.subTest(profile=profile_id):
                raw = profile_of(load_raw(), profile_id)
                self.assertNotIn("sections", raw)
                self.assertIs(by_id[profile_id].form, loaded)

    def test_the_package_is_native_and_its_template_is_the_exact_twin(self) -> None:
        raw = load_raw()
        package, twin = (profile_of(raw, profile_id) for profile_id in self.PROFILES)
        self.assertEqual(package["mode"], "native")
        self.assertEqual(
            package["template_source"],
            "docs/99.templates/02.templates/93.common/native-skill.template.md",
        )
        self.assertEqual(twin["mode"], "template")
        self.assertEqual(twin["placeholder_policy"], "template-only")
        self.assertEqual(twin["frontmatter"]["mode"], "required")
        self.assertEqual(
            set(twin["frontmatter"]["required"]),
            {"title", "version", "type", "status", "owner", "updated"},
        )
        self.assertEqual(
            package["frontmatter"]["constants"], {"disable-model-invocation": True}
        )
        template = (ROOT / twin["template_source"]).read_text(encoding="utf-8")
        native = payload_markdown(template, profile_id=self.PROFILES[1])
        self.assertIn('name: "{{SKILL_NAME}}"', native)
        self.assertNotIn("## 문서 개요", native)
        self.assertEqual(
            twin["relationships"]["source_profile_ids"], [self.PROFILES[0]]
        )
        self.assertEqual(
            twin["path_pattern"],
            "^docs/99\\.templates/02\\.templates/93\\.common/native\\-skill\\.template\\.md$",
        )

    def test_the_authority_sentence_before_the_h1_does_not_disturb_the_tree(
        self,
    ) -> None:
        body = skill_body(preface="Read the policy before using this procedure.")
        self.assertEqual(self.tree(body), [])
        self.assertEqual(self.tables(body), [])

    def test_reference_files_and_assets_keep_no_role(self) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        by_id = {profile.profile_id: profile for profile in registry.profiles}
        for profile_id in (
            "common/native-skill-reference",
            "common/native-skill-asset",
        ):
            with self.subTest(profile=profile_id):
                self.assertIsNone(by_id[profile_id].document_role)
                self.assertIsNone(by_id[profile_id].form)


PACK_PATH = PurePosixPath("docs/90.references/01.research/0001-example/README.md")
LOCAL_FORM_CONSUMERS = (
    "docs/99.templates/registry.json",
    "docs/99.templates/01.contracts/document-profile.schema.json",
    "docs/99.templates/README.md",
    "scripts/document_contracts.py",
    "scripts/validate-markdown-profiles.py",
    "scripts/validate-document-contract-registry.py",
    "scripts/validate-links-and-owners.py",
    "scripts/validation/repository/form_contracts.py",
    "scripts/validation/repository/quality.py",
    "tests/test_common_form_tree.py",
)


def workspace_body() -> str:
    return md(
        "# Workspace area",
        "## Overview\n\nA local staging area.",
        "## Scope",
        "### Permitted Artifacts\n\nAnalysis output.",
        "### Forbidden Local State\n\nNo secrets.",
        "## Structure\n\nOne folder per kind.",
        "## Usage",
        "### Promotion and Cleanup\n\nPromote, then delete.",
        "### Tracking Rules\n\nIgnored by Git.",
        "## Related Documents\n\n- [Root](../README.md)",
    )


def pack_body(
    *extra: tuple[str, str], closure: str | None = PACK_CLOSURES[PACK_FORM[0]]
) -> str:
    """A pack README with its closure section and any supplied overrides."""

    later = {closure: "The pack records its review boundary."} if closure else {}
    later.update(extra)
    blocks = ["# Research pack"]
    for title, _ in PACK_FORM_TREE:
        if title == "Related Documents":
            blocks.append("## Related Documents\n\n- [Stage](../README.md)")
        elif title in PACK_NOT_REQUIRED:
            if title in later:
                blocks.append(f"## {title}\n\n{later[title]}")
        else:
            blocks.append(f"## {title}\n\nThe {title} of the pack.")
    return md(*blocks)


# TestCase is named again so the static collector sees a runnable base.
class LocalReadmeForm(unittest.TestCase):
    """Shared checks for a Stage 99 local README role (W03-D09, W03-D10)."""

    PATH: PurePosixPath
    PROFILES: tuple[str, ...]  # source, twin, ...
    FORM_ID: str
    FORM_TITLE: str
    TREE: tuple
    BODY: str

    @classmethod
    def setUpClass(cls) -> None:
        if cls is LocalReadmeForm:
            raise unittest.SkipTest("shared base; its subclasses run the checks")
        cls.profile = typed_profiles(load_raw())[cls.PROFILES[0]]

    def tree(self, text: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._body_diagnostics(
                self.PATH, self.profile, text, "active"
            )
        )

    def under(self, heading: str, block: str) -> str:
        """Insert a block just before the given H2 (or at the end)."""

        if not heading:
            return self.BODY + "\n" + block + "\n"
        return self.BODY.replace("\n" + heading, "\n" + block + "\n\n" + heading, 1)

    def raw_form(self) -> dict:
        return next(
            f
            for f in load_raw()["common_forms"]["forms"]
            if f["form_id"] == self.FORM_ID
        )

    def test_the_form_is_a_stage_99_local_role_with_the_readme_language_rule(
        self,
    ) -> None:
        raw = self.raw_form()
        stage = next(
            f
            for f in load_raw()["common_forms"]["forms"]
            if f["form_id"] == "stage-readme"
        )
        self.assertEqual(raw["title"], self.FORM_TITLE)
        self.assertEqual(raw["h1"], "{{document_title}}")
        self.assertEqual(raw["language_rule"], stage["language_rule"])
        policy = raw["extension_policy"]
        for needle in ("Stage 99", "W03-D09", "W03-D10", "COMMON-DOC-FORM-1"):
            self.assertIn(needle, policy)
        self.assertNotEqual(policy, stage["extension_policy"])

    def test_the_form_tree_has_the_registered_titles_and_no_body_section(self) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        loaded = next(f for f in registry.common_forms if f.form_id == self.FORM_ID)
        self.assertEqual(
            tuple(
                (item.title, tuple(child.title for child in item.children))
                for item in loaded.sections
            ),
            self.TREE,
        )
        for profile_id in self.PROFILES:
            with self.subTest(profile=profile_id):
                profile = profile_of(load_raw(), profile_id)
                self.assertEqual(profile["document_role"], self.FORM_ID)
                self.assertNotIn("sections", profile)
                self.assertIsNone(profile["relationships"]["body_contract"])

    def test_the_repository_registry_is_valid_and_its_twins_match(self) -> None:
        self.assertEqual(rules_of(load_raw()), set())
        REGISTRY_CHECK._assert_template_source_parity(CONTRACTS.load_registry(ROOT))

    def test_every_template_twin_has_a_definition_without_tables(self) -> None:
        for profile_id in self.PROFILES:
            profile = profile_of(load_raw(), profile_id)
            if profile["mode"] != "template":
                continue
            with self.subTest(profile=profile_id):
                definition_ = profile["template_definition"]
                self.assertEqual(definition_["tables"], [])
                self.assertEqual(
                    definition_["policy_refs"],
                    [
                        "docs/00.workspace/03.process/0002-document-authoring.md",
                        "docs/00.workspace/03.process/0003-document-lifecycle.md",
                    ],
                )
                self.assertEqual(
                    definition_["vocabulary_refs"],
                    [".agents/knowledge/glossary.md"],
                )
                paths = definition_["consumer_paths"]
                self.assertEqual(len(paths), len(set(paths)))
                self.assertIn(profile["template_source"], paths)
                for path in (*LOCAL_FORM_CONSUMERS, *paths):
                    self.assertTrue((ROOT / path).is_file(), path)
                for path in LOCAL_FORM_CONSUMERS:
                    self.assertIn(path, paths)

    def test_a_complete_document_passes_the_tree(self) -> None:
        self.assertEqual(self.tree(self.BODY), [])

    def test_a_missing_or_renamed_h2_fails_the_tree(self) -> None:
        self.assertEqual(
            self.tree(self.BODY.replace("## Structure", "## Layout")),
            ["BODY-HEADING-REQUIRED", "BODY-HEADING-UNSUPPORTED"],
        )

    def test_an_unregistered_h3_is_refused(self) -> None:
        self.assertEqual(
            self.tree(self.under("## Related Documents", "### Stray\n\nText.")),
            ["BODY-H3-UNSUPPORTED"],
        )


class ReferencePackFormTests(LocalReadmeForm):
    """The Reference Pack README form."""

    PATH = PACK_PATH
    PROFILES = PACK_FORM
    FORM_ID = "reference-pack-readme"
    FORM_TITLE = "Reference Pack README"
    TREE = PACK_FORM_TREE
    BODY = pack_body()

    def test_pack_must_include_only_its_own_closure_section(self) -> None:
        self.assertEqual(self.tree(pack_body(closure=None)), ["BODY-HEADING-REQUIRED"])
        research = ("Refresh and Succession", "Review the cited sources.")
        self.assertEqual(self.tree(pack_body(research)), [])
        audit = ("Review and Closure", "Close verified audit items.")
        self.assertEqual(
            self.tree(pack_body(research, audit)), ["BODY-HEADING-INAPPLICABLE"]
        )

    def test_related_documents_may_be_a_link_list_and_no_other_section(self) -> None:
        self.assertEqual(self.tree(self.BODY), [])
        plain = re.sub(r"(## Structure\n\n)[^\n]*", r"\1- [a](a.md)", self.BODY)
        self.assertEqual(self.tree(plain), ["BODY-SECTION-EMPTY"])
        bare = re.sub(r"(## Related Documents\n\n)[^\n]*", r"\1", self.BODY)
        self.assertEqual(self.tree(bare), ["BODY-SECTION-EMPTY"])

    def test_the_form_has_the_two_registered_local_h3s(self) -> None:
        self.assertEqual(self.raw_form()["extensions"], PACK_EXTENSIONS)

    def test_closure_sections_are_conditional_and_method_is_optional(self) -> None:
        sections = {s["title"]: s for s in self.raw_form()["sections"]}
        for title in PACK_NOT_REQUIRED:
            with self.subTest(section=title):
                self.assertNotEqual(sections[title]["requiredness"], "required")
                self.assertNotEqual(sections[title]["condition"], "always")
        self.assertEqual(sections["Method"]["requiredness"], "optional")
        for title in PACK_NOT_REQUIRED[1:]:
            self.assertEqual(sections[title]["requiredness"], "conditional")

    def test_the_profiles_derive_the_required_headings_from_the_form(self) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        every = tuple(title for title, _ in PACK_FORM_TREE)
        by_id = {profile.profile_id: profile for profile in registry.profiles}
        for profile_id in PACK_FORM:
            with self.subTest(profile=profile_id):
                profile = by_id[profile_id]
                source_id = next(iter(profile.source_profile_ids), profile_id)
                headings = CONTRACTS.heading_contract(profile)
                closure = PACK_CLOSURES[source_id]
                self.assertEqual(
                    headings.required,
                    tuple(
                        t for t in every if t == closure or t not in PACK_NOT_REQUIRED
                    ),
                )
                self.assertEqual(
                    headings.allowed,
                    tuple(
                        t
                        for t in every
                        if t == closure or t not in PACK_CLOSURES.values()
                    ),
                )

    def test_optional_method_may_be_absent_and_present_sections_need_content(
        self,
    ) -> None:
        self.assertEqual(self.tree(self.BODY), [])
        for title in ("Method", PACK_CLOSURES[PACK_FORM[0]]):
            with self.subTest(section=title):
                body = pack_body((title, "The pack states it."))
                self.assertEqual(self.tree(body), [])
                empty = pack_body((title, ""))
                self.assertEqual(self.tree(empty), ["BODY-SECTION-EMPTY"])

    def test_the_applicable_closure_section_keeps_form_order(self) -> None:
        closure = PACK_CLOSURES[PACK_FORM[0]]
        body = pack_body((closure, "Stated."))
        self.assertEqual(self.tree(body), [])
        early = body.replace("## Usage", f"## {closure}\n\nEarly.\n\n## Usage", 1)
        early = early.replace(f"## {closure}\n\nStated.\n\n", "", 1)
        self.assertEqual(self.tree(early), ["BODY-H2-ORDER"])

    def test_applicability_refuses_missing_other_role_and_template_sources(
        self,
    ) -> None:
        for profile_id in (
            "reference/unknown-pack",
            "reference/research",
            "common/template-readme-research-pack",
        ):
            with self.subTest(profile=profile_id):
                raw = load_raw()
                form = next(
                    f
                    for f in raw["common_forms"]["forms"]
                    if f["form_id"] == self.FORM_ID
                )
                section = next(
                    s
                    for s in form["sections"]
                    if s["title"] == PACK_CLOSURES[PACK_FORM[0]]
                )
                section["applicability"]["source_profile_ids"] = [profile_id]
                self.assertIn("REGISTRY_FORM_CONDITION", semantic_rules_of(raw))

    def test_an_old_pack_heading_is_refused(self) -> None:
        for old, new in (
            ("## Pack Contract", "## Research Contract"),
            ("## Pack Index", "## Report Index"),
        ):
            with self.subTest(old=new):
                self.assertEqual(
                    self.tree(self.BODY.replace(old, new)),
                    ["BODY-HEADING-REQUIRED", "BODY-HEADING-UNSUPPORTED"],
                )

    def test_the_local_h3s_are_accepted_under_pack_contract_only(self) -> None:
        for title in ("External Finding Vocabulary", "Separate Evidence Axes"):
            block = f"### {title}\n\nThe pack keeps it."
            with self.subTest(h3=title):
                self.assertEqual(self.tree(self.under("## Structure", block)), [])
                for heading in ("## Pack Contract", "## Usage", "## Related Documents"):
                    self.assertEqual(
                        self.tree(self.under(heading, block)), ["BODY-H3-PARENT"]
                    )
                self.assertEqual(self.tree(self.under("", block)), ["BODY-H3-PARENT"])

    def test_an_empty_local_h3_fails_and_an_absent_one_passes(self) -> None:
        self.assertNotIn("External Finding Vocabulary", self.BODY)
        empty = self.under("## Structure", "### Separate Evidence Axes\n")
        self.assertEqual(self.tree(empty), ["BODY-SECTION-EMPTY"])

    def test_both_local_h3s_are_accepted_together_under_pack_contract(self) -> None:
        both = self.under(
            "## Structure",
            "### External Finding Vocabulary\n\nTerms.\n\n"
            "### Separate Evidence Axes\n\nAxes.",
        )
        self.assertEqual(self.tree(both), [])

    def test_the_three_pack_profiles_read_navigation_from_pack_index(self) -> None:
        navigation = load_raw()["readme_navigation"]["profiles"]
        for profile_id in (
            "reference/audit-pack",
            "reference/data-pack",
            "reference/research-pack",
        ):
            with self.subTest(profile=profile_id):
                self.assertEqual(
                    navigation[profile_id], {"section": "Pack Index", "complete": True}
                )

    def test_the_pack_readmes_resolve_to_the_pack_profiles(self) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        for path, profile_id in (
            (
                "docs/90.references/01.research/0001-example/README.md",
                "reference/research-pack",
            ),
            (
                "docs/90.references/02.audits/0001-example/README.md",
                "reference/audit-pack",
            ),
            (
                "docs/90.references/03.data/0001-example/README.md",
                "reference/data-pack",
            ),
        ):
            with self.subTest(path=path):
                profile = CONTRACTS.classify_path(registry, PurePosixPath(path))
                self.assertEqual(profile.profile_id, profile_id)
                self.assertEqual(profile.document_role, "reference-pack-readme")


class SmallLocalFormTests(unittest.TestCase):
    """The six small local forms (W03-D26)."""

    PATHS = {
        "knowledge-map": PurePosixPath(".agents/knowledge/domains.md"),
        "vocabulary": PurePosixPath(".agents/knowledge/glossary.md"),
        "prompt": PurePosixPath(".agents/prompts/doc-update.md"),
        "evaluation-task": PurePosixPath(".agents/evaluations/harnesses/x/task.md"),
        "evaluation-score": PurePosixPath(".agents/evaluations/harnesses/x/score.md"),
        "evaluation-results": PurePosixPath(".agents/evaluations/results.md"),
    }
    NONE = "None is stated in this document."

    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = load_raw()
        cls.profiles = typed_profiles(cls.raw)

    @staticmethod
    def body(tree: tuple, link: str, *, skip: str = "", swap: bool = False) -> str:
        titles = [title for title, _ in tree if title != skip]
        if swap:
            titles[0], titles[1] = titles[1], titles[0]
        blocks = ["# Document title"]
        for title in titles:
            text = "- [Owner](owner.md)" if title == link else f"The {title} text."
            blocks.append(f"## {title}\n\n{text}")
        return md(*blocks)

    def tree_rules(self, form_id: str, source: str, text: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._body_diagnostics(
                self.PATHS[form_id], self.profiles[source], text, "active"
            )
        )

    def test_the_forms_are_stage_99_local_forms_with_only_required_h2_sections(
        self,
    ) -> None:
        forms = {f["form_id"]: f for f in self.raw["common_forms"]["forms"]}
        stage = forms["stage-readme"]
        for form_id, title, _, tree, _, link in SMALL_FORMS:
            with self.subTest(form=form_id):
                form = forms[form_id]
                self.assertEqual(form["title"], title)
                self.assertEqual(form["h1"], "{{document_title}}")
                self.assertEqual(form["language_rule"], stage["language_rule"])
                self.assertEqual(form["extensions"], [])
                for needle in ("Stage 99", "W03-D09", "W03-D20", "W03-D26"):
                    self.assertIn(needle, form["extension_policy"])
                self.assertIn("COMMON-DOC-FORM-1", form["extension_policy"])
                self.assertNotEqual(form["extension_policy"], stage["extension_policy"])
                self.assertEqual(
                    [
                        (s["section_id"], s["title"], s["order"])
                        for s in form["sections"]
                    ],
                    [
                        (f"{form_id}-{name.lower().replace(' ', '-')}", name, n)
                        for n, (name, _) in enumerate(tree, start=1)
                    ],
                )
                for s in form["sections"]:
                    self.assertEqual(s["level"], 2)
                    self.assertEqual(s["requiredness"], "required")
                    self.assertEqual(s["condition"], "always")
                    self.assertEqual(s["children"], [])
                    self.assertEqual(
                        s["empty_policy"], "explain_none_or_not_applicable"
                    )
                    self.assertEqual(
                        s["validation_ids"], ["FORM-STRUCTURE", "FORM-CONTENT-REVIEW"]
                    )
                    self.assertTrue(s["required_content"] and s["prohibited_content"])
                    self.assertIs(s["link_only"], s["title"] == link)
        self.assertEqual(
            sum(
                len(f["sections"])
                for f in forms.values()
                if f["form_id"] in {x[0] for x in SMALL_FORMS}
            ),
            34,
        )

    def test_the_twelve_profiles_use_the_form_and_hold_no_h2_list(self) -> None:
        self.assertEqual(sum(len(x[2]) for x in SMALL_FORMS), 12)
        for form_id, _, profiles, _, _, _ in SMALL_FORMS:
            for profile_id in profiles:
                with self.subTest(profile=profile_id):
                    raw = profile_of(self.raw, profile_id)
                    self.assertEqual(raw["document_role"], form_id)
                    self.assertNotIn("sections", raw)
                    self.assertEqual(self.profiles[profile_id].form.form_id, form_id)
        self.assertNotIn("sections", profile_of(self.raw, "evaluation/raw-output"))
        self.assertIsNone(self.profiles["evaluation/raw-output"].form)

    def test_the_twin_definitions_name_the_form_and_record_section_id_tables(
        self,
    ) -> None:
        for form_id, _, (_, twin), _, tables, _ in SMALL_FORMS:
            with self.subTest(form=form_id):
                definition_ = profile_of(self.raw, twin)["template_definition"]
                self.assertEqual(
                    [
                        (
                            t["name"],
                            t["section"],
                            tuple(c["key"] for c in t["columns"]),
                            t["minimum_rows"],
                            t["row_identity"],
                        )
                        for t in definition_["tables"]
                    ],
                    tables,
                )
                joined = " ".join(definition_["non_goals"])
                self.assertIn("W03-D26", joined)
                self.assertNotIn("has no form", joined)
                self.assertNotIn("stay as the profile records them", joined)
                self.assertIn("owned by the form", joined)
                for path in (
                    "scripts/validate-document-contract-registry.py",
                    "scripts/validation/repository/form_contracts.py",
                    "scripts/validation/repository/quality.py",
                    "tests/test_common_form_tree.py",
                ):
                    self.assertIn(path, definition_["consumer_paths"])
                for path in definition_["consumer_paths"]:
                    self.assertTrue((ROOT / path).is_file(), path)
                checks = " ".join(
                    definition_["validation"]["positive"]
                    + definition_["validation"]["negative"]
                )
                self.assertNotIn("heading line", checks)
                self.assertEqual("REGISTRY_TABLE_SECTION" in checks, bool(tables))
                self.assertEqual("BODY-TABLE-COLUMNS" in checks, bool(tables))
                self.assertEqual("BODY-TABLE-ROWS" in checks, bool(tables))

    def test_the_repository_registry_is_valid_and_its_twins_match(self) -> None:
        self.assertEqual(rules_of(load_raw()), set())
        REGISTRY_CHECK._assert_template_source_parity(CONTRACTS.load_registry(ROOT))

    def test_a_complete_document_passes_the_tree(self) -> None:
        for form_id, _, (source, twin), tree, _, link in SMALL_FORMS:
            with self.subTest(form=form_id):
                text = self.body(tree, link)
                self.assertEqual(self.tree_rules(form_id, source, text), [])
                self.assertEqual(self.tree_rules(form_id, twin, text), [])

    def test_a_missing_h2_fails_the_tree(self) -> None:
        for form_id, _, (source, _), tree, _, link in SMALL_FORMS:
            with self.subTest(form=form_id):
                text = self.body(tree, link, skip=tree[1][0])
                self.assertEqual(
                    self.tree_rules(form_id, source, text), ["BODY-HEADING-REQUIRED"]
                )

    def test_a_reordered_required_h2_fails_the_tree(self) -> None:
        for form_id, _, (source, _), tree, _, link in SMALL_FORMS:
            with self.subTest(form=form_id):
                text = self.body(tree, link, swap=True)
                self.assertEqual(
                    self.tree_rules(form_id, source, text), ["BODY-H2-ORDER"]
                )

    def test_a_stray_h3_is_refused(self) -> None:
        for form_id, _, (source, _), tree, _, link in SMALL_FORMS:
            with self.subTest(form=form_id):
                text = self.body(tree, link).replace(
                    f"## {tree[0][0]}\n\n",
                    f"## {tree[0][0]}\n\n### Stray\n\nText.\n\n",
                    1,
                )
                self.assertEqual(
                    self.tree_rules(form_id, source, text), ["BODY-H3-UNSUPPORTED"]
                )

    def test_a_bare_section_fails_and_a_template_is_not_checked(self) -> None:
        for form_id, _, (source, twin), tree, _, link in SMALL_FORMS:
            with self.subTest(form=form_id):
                name = tree[0][0]
                text = self.body(tree, link).replace(f"The {name} text.", self.NONE)
                self.assertEqual(
                    self.tree_rules(form_id, source, text), ["BODY-SECTION-BARE"]
                )
                self.assertEqual(self.tree_rules(form_id, twin, text), [])

    def test_only_the_link_section_may_hold_links_alone(self) -> None:
        for form_id, _, (source, _), tree, _, link in SMALL_FORMS:
            with self.subTest(form=form_id):
                self.assertIn(
                    f"## {link}\n\n- [Owner](owner.md)", self.body(tree, link)
                )
                other = tree[0][0]
                text = self.body(tree, link).replace(
                    f"The {other} text.", "- [Owner](owner.md)"
                )
                self.assertEqual(
                    self.tree_rules(form_id, source, text), ["BODY-SECTION-EMPTY"]
                )
                self.assertEqual(
                    self.tree_rules(form_id, source, self.body(tree, link)), []
                )

    def test_the_h2_titles_two_scripts_read_by_name_stay_literal(self) -> None:
        titles = {
            form_id: {name for name, _ in tree}
            for form_id, _, _, tree, _, _ in SMALL_FORMS
        }
        self.assertIn("Pointer Index", titles["knowledge-map"])
        self.assertLessEqual(
            {"Repository Vocabulary", "Local Extensions"}, titles["vocabulary"]
        )
        self.assertIn("Inputs", titles["prompt"])

    def test_a_table_is_read_by_its_section_id_and_checked_by_column(self) -> None:
        for form_id, _, (source, _), tree, tables, link in SMALL_FORMS:
            for name, section_id, keys, _, _ in tables:
                with self.subTest(form=form_id, section=section_id):
                    title = next(
                        n
                        for n, _ in tree
                        if f"{form_id}-{n.lower().replace(' ', '-')}" == section_id
                    )
                    # The identity column stays first, so a swap needs three.
                    variants = [(keys, []), (keys[:-1], ["BODY-TABLE-COLUMNS"])]
                    if len(keys) > 2:
                        swapped = (*keys[:-2], keys[-1], keys[-2])
                        variants.append((swapped, ["BODY-TABLE-COLUMNS"]))
                    for header, expected in variants:
                        table = "\n".join(
                            (
                                "| " + " | ".join(header) + " |",
                                "| " + " | ".join("---" for _ in header) + " |",
                                "| " + " | ".join("x" for _ in header) + " |",
                            )
                        )
                        text = self.body(tree, link).replace(
                            f"## {title}\n\n", f"## {title}\n\n{table}\n\n", 1
                        )
                        found = sorted(
                            item.rule_id
                            for item in MARKDOWN._table_diagnostics(
                                self.PATHS[form_id], self.profiles[source], text
                            )
                        )
                        self.assertEqual(found, expected)

    def test_an_unknown_table_section_id_is_refused(self) -> None:
        for form_id, _, (_, twin), _, tables, _ in SMALL_FORMS:
            if not tables:
                continue
            with self.subTest(form=form_id):
                raw = load_raw()
                profile_of(raw, twin)["template_definition"]["tables"][0]["section"] = (
                    f"{form_id}-no-such-section"
                )
                self.assertIn("REGISTRY_TABLE_SECTION", rules_of(raw))
                raw = load_raw()
                profile_of(raw, twin)["template_definition"]["tables"][0]["section"] = (
                    "## Overview"
                )
                self.assertIn("REGISTRY_TABLE_SECTION", rules_of(raw))

    def test_a_profile_of_these_roles_with_an_h2_list_is_refused(self) -> None:
        for form_id, _, (source, twin), _, _, _ in SMALL_FORMS:
            for profile_id in (source, twin):
                with self.subTest(profile=profile_id):
                    raw = load_raw()
                    profile_of(raw, profile_id)["sections"] = lists_of(
                        required=["Overview"]
                    )
                    self.assertIn("REGISTRY_FORM_LEGACY_LISTS", semantic_rules_of(raw))


class GovernanceRoleFormTests(unittest.TestCase):
    """The governance role and document forms."""

    PATHS = {
        "governance-role": PurePosixPath(".agents/roles/quality-engineer.md"),
        "governance-document": PurePosixPath(".claude/provider.md"),
    }
    NONE = "None is stated in this document."

    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = load_raw()
        cls.profiles = typed_profiles(cls.raw)

    @staticmethod
    def body(tree: tuple, *, mutate=None) -> str:
        blocks = ["# Document title"]
        for title, children in tree:
            text = (
                "- [Owner](owner.md)"
                if title == "Related Documents"
                else f"The {title} text."
            )
            blocks.append(f"## {title}\n\n{text}")
            for child in children:
                blocks.append(f"### {child}\n\nThe {child} text.")
        text = md(*blocks)
        return mutate(text) if mutate else text

    def tree_rules(self, form_id: str, text: str) -> list[str]:
        source = {"governance-role": "governance/role"}.get(
            form_id, "governance/provider"
        )
        return sorted(
            item.rule_id
            for item in MARKDOWN._body_diagnostics(
                self.PATHS[form_id], self.profiles[source], text, "active"
            )
        )

    def test_the_forms_hold_twenty_sections_and_no_extension(self) -> None:
        forms = {f["form_id"]: f for f in self.raw["common_forms"]["forms"]}
        stage = forms["stage-readme"]
        counts = {}
        for form_id, title, _, tree, _, link in GOVERNANCE_FORMS:
            with self.subTest(form=form_id):
                form = forms[form_id]
                self.assertEqual(form["title"], title)
                self.assertEqual(form["h1"], "{{document_title}}")
                self.assertEqual(form["language_rule"], stage["language_rule"])
                self.assertEqual(form["extensions"], [])
                for needle in ("Stage 99", "W03-D09", "W03-D20", "W03-D26", "W03-D34"):
                    self.assertIn(needle, form["extension_policy"])
                self.assertIn("COMMON-DOC-FORM-1", form["extension_policy"])
                nodes = [n for s in form["sections"] for n in (s, *s["children"])]
                counts[form_id] = len(nodes)
                for node in nodes:
                    self.assertEqual(node["requiredness"], "required")
                    self.assertEqual(node["condition"], "always")
                    self.assertEqual(
                        node["empty_policy"], "explain_none_or_not_applicable"
                    )
                    self.assertEqual(
                        node["validation_ids"],
                        ["FORM-STRUCTURE", "FORM-CONTENT-REVIEW"],
                    )
                    self.assertTrue(
                        node["required_content"] and node["prohibited_content"]
                    )
                    self.assertIs(node["link_only"], node["title"] == link)
        self.assertEqual(counts, {"governance-document": 6, "governance-role": 14})
        role = forms["governance-role"]["sections"][3]
        self.assertEqual(
            [c["section_id"] for c in role["children"]][4:7],
            [
                "governance-role-current-contract-guardrails",
                "governance-role-current-contract-capability-and-evidence",
                "governance-role-current-contract-handoff-escalation",
            ],
        )
        document = forms["governance-document"]["sections"][3]
        self.assertEqual(document["children"], [])
        self.assertIn("여덟 H3", " ".join(document["prohibited_content"]))

    def test_the_four_profiles_hold_no_h2_list_and_the_role_pair_is_rebound(
        self,
    ) -> None:
        for form_id, _, profiles, _, _, _ in GOVERNANCE_FORMS:
            for profile_id in profiles:
                with self.subTest(profile=profile_id):
                    raw = profile_of(self.raw, profile_id)
                    self.assertEqual(raw["document_role"], form_id)
                    self.assertNotIn("sections", raw)
                    self.assertEqual(self.profiles[profile_id].form.form_id, form_id)
        bound = sorted(
            p["id"]
            for p in self.raw["profiles"]
            if p.get("document_role") == "governance-document"
        )
        self.assertEqual(
            bound, ["common/template-governance-provider", "governance/provider"]
        )

    def test_the_twin_definitions_name_the_forms_and_the_new_consumers(self) -> None:
        for form_id, _, (_, twin), _, _, _ in GOVERNANCE_FORMS:
            with self.subTest(form=form_id):
                definition_ = profile_of(self.raw, twin)["template_definition"]
                self.assertEqual(definition_["tables"], [])
                joined = " ".join(definition_["non_goals"])
                self.assertIn("W03-D26", joined)
                self.assertNotIn("has no form", joined)
                self.assertNotIn("stay as the profile records them", joined)
                self.assertIn("owned by the form", joined)
                self.assertEqual("W03-D34" in joined, form_id == "governance-role")
                for path in (
                    "scripts/validate-document-contract-registry.py",
                    "scripts/validation/repository/form_contracts.py",
                    "scripts/validation/repository/quality.py",
                    "tests/test_common_form_tree.py",
                ):
                    self.assertIn(path, definition_["consumer_paths"])
                for path in definition_["consumer_paths"]:
                    self.assertTrue((ROOT / path).is_file(), path)
                checks = " ".join(
                    definition_["validation"]["positive"]
                    + definition_["validation"]["negative"]
                )
                self.assertNotIn("H2 list the profile records", checks)
                self.assertIn("form tree", checks)

    def test_the_repository_registry_is_valid_and_its_twins_match(self) -> None:
        self.assertEqual(rules_of(load_raw()), set())
        REGISTRY_CHECK._assert_template_source_parity(CONTRACTS.load_registry(ROOT))

    def test_a_complete_document_passes_the_tree(self) -> None:
        for form_id, _, (source, twin), tree, _, _ in GOVERNANCE_FORMS:
            with self.subTest(form=form_id):
                self.assertEqual(self.tree_rules(form_id, self.body(tree)), [])

    def test_a_missing_extra_or_reordered_h3_fails_the_role_tree(self) -> None:
        tree = GOVERNANCE_ROLE_TREE
        for name, mutate, expected in (
            (
                "missing",
                lambda t: t.replace("### Inputs\n\nThe Inputs text.\n\n", ""),
                ["BODY-H3-REQUIRED"],
            ),
            (
                "extra",
                lambda t: t.replace(
                    "### Role\n\n", "### Stray\n\nText.\n\n### Role\n\n", 1
                ),
                ["BODY-H3-UNSUPPORTED"],
            ),
            (
                "reordered",
                lambda t: (
                    t.replace("### Inputs", "### TMP")
                    .replace("### Outputs", "### Inputs")
                    .replace("### TMP", "### Outputs")
                ),
                ["BODY-H3-ORDER"],
            ),
        ):
            with self.subTest(case=name):
                found = self.tree_rules(
                    "governance-role", self.body(tree, mutate=mutate)
                )
                self.assertTrue(found, name)
                self.assertEqual(found, expected)

    def test_a_stray_h3_in_a_governance_document_tree_is_refused(self) -> None:
        text = self.body(GOVERNANCE_DOCUMENT_TREE).replace(
            "## Current Contract\n\n",
            "## Current Contract\n\n### Role\n\nText.\n\n",
            1,
        )
        self.assertEqual(
            self.tree_rules("governance-document", text), ["BODY-H3-UNSUPPORTED"]
        )

    def test_a_bare_section_fails_and_only_related_documents_may_be_links(
        self,
    ) -> None:
        for form_id, _, _, tree, _, _ in GOVERNANCE_FORMS:
            with self.subTest(form=form_id):
                text = self.body(tree).replace("The Overview text.", self.NONE)
                self.assertEqual(self.tree_rules(form_id, text), ["BODY-SECTION-BARE"])
                text = self.body(tree).replace(
                    "The Overview text.", "- [Owner](owner.md)"
                )
                self.assertEqual(self.tree_rules(form_id, text), ["BODY-SECTION-EMPTY"])

    def test_a_profile_of_these_roles_with_an_h2_list_is_refused(self) -> None:
        for _, _, (source, twin), _, _, _ in GOVERNANCE_FORMS:
            for profile_id in (source, twin):
                with self.subTest(profile=profile_id):
                    raw = load_raw()
                    profile_of(raw, profile_id)["sections"] = lists_of(
                        required=["Overview"]
                    )
                    self.assertIn("REGISTRY_FORM_LEGACY_LISTS", semantic_rules_of(raw))

    def test_the_role_template_holds_the_eight_h3_each_with_an_author_prompt(
        self,
    ) -> None:
        text = (
            ROOT / "docs/99.templates/02.templates/91.agent-governance/role.template.md"
        ).read_text(encoding="utf-8")
        text = payload_markdown(text, profile_id="common/template-governance-role")
        section = text.split("## Current Contract\n", 1)[1].split("\n## ", 1)[0]
        headings = [x[4:] for x in section.splitlines() if x.startswith("### ")]
        self.assertEqual(tuple(headings), GOVERNANCE_ROLE_H3)
        for part in section.split("\n### ")[1:]:
            self.assertIn("<!-- 작성 규칙:", part)
        self.assertEqual(
            self.tree_rules("governance-role", self.body(GOVERNANCE_ROLE_TREE)),
            [],
        )


class DataReferenceFormTests(unittest.TestCase):
    """The data reports bind the data-reference core role."""

    PATH = PurePosixPath("docs/90.references/03.data/0001-sample/m0001-sample.md")

    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = load_raw()
        cls.profiles = typed_profiles(cls.raw)
        cls.form = next(
            f
            for f in cls.raw["common_forms"]["forms"]
            if f["form_id"] == "data-reference"
        )

    @staticmethod
    def body(tree=DATA_REFERENCE_TREE) -> str:
        blocks = ["# Reference: Sample"]
        for h2, children in tree:
            blocks.append(f"## {h2}")
            blocks += [f"### {child}\n\nThe {child} text." for child in children]
        return md(*blocks)

    def rules(self, text: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._body_diagnostics(
                self.PATH, self.profiles["reference/data"], text, "published"
            )
        )

    def test_the_form_carries_the_data_reference_core(self) -> None:
        form = self.form
        self.assertEqual(form["core_role"], "data-reference")
        self.assertNotIn("classification", form)
        core = form["core"]
        self.assertEqual(core["purpose"], "생성 자료의 입력·출처·해석")
        self.assertEqual(core["non_goals"], "다른 역할의 상태·정책 정본 대체")
        self.assertEqual(core["status"], "DESIGN_PROPOSAL_NOT_ADOPTED")
        self.assertEqual(
            core["rules"],
            [
                "single-meaning-owner",
                "no-synthetic-evidence",
                "no-release-document-role",
                "no-package-path-runtime-dependency",
            ],
        )
        (table,) = core["tables"]
        self.assertEqual(
            (table["table_id"], table["section_id"], table["required_when"]),
            ("data-reference.schema", "data-reference.interpretation", "always"),
        )
        self.assertEqual(
            [(c["label"], c["key"], c["value_type"]) for c in table["columns"]],
            list(DATA_REFERENCE_SCHEMA),
        )
        self.assertTrue(all(c["required"] for c in table["columns"]))
        for item in form["sections"]:
            for node in (item, *item["children"]):
                with self.subTest(section=node["section_id"]):
                    self.assertEqual(node["condition"], "always")
                    self.assertEqual(node["requiredness"], "required")
                    self.assertEqual(node["core"]["required_when"], "always")
                    self.assertTrue(node["core"]["title_ko"].strip())
                    self.assertTrue(node["core"]["content_rule"].strip())
                    self.assertEqual(
                        "prohibited_content" in node["core"], node["level"] == 2
                    )
        self.assertEqual(form["extensions"], [])
        self.assertEqual(rules_of(self.raw), set())

    def test_the_template_carries_the_core_schema_table_and_local_tables(
        self,
    ) -> None:
        twin = profile_of(self.raw, DATA_REFERENCE[1])
        tables = twin["template_definition"]["tables"]
        (core,) = [t for t in tables if "table_id" in t]
        self.assertEqual(core["table_id"], "data-reference.schema")
        self.assertEqual(
            [(c["key"], c["id"], c["data_type"]) for c in core["columns"]],
            list(DATA_REFERENCE_SCHEMA),
        )
        local = [t["name"] for t in tables if "table_id" not in t]
        self.assertEqual(local, ["Producer", "Source", "Generation command"])
        dropped = load_raw()
        table = next(
            t
            for t in profile_of(dropped, DATA_REFERENCE[1])["template_definition"][
                "tables"
            ]
            if t.get("table_id") == "data-reference.schema"
        )
        table["columns"][2]["data_type"] = "string"
        self.assertIn("REGISTRY_CORE_TABLE", rules_of(dropped))

    def test_the_registry_carries_the_core_table_and_the_record_stays_projected(
        self,
    ) -> None:
        # The core table identity stays in the registry.
        tables = profile_of(self.raw, DATA_REFERENCE[1])["template_definition"][
            "tables"
        ]
        (core,) = [t for t in tables if "table_id" in t]
        self.assertEqual(core["table_id"], "data-reference.schema")
        self.assertEqual(
            [c["id"] for c in core["columns"]],
            [key for _, key, _ in DATA_REFERENCE_SCHEMA],
        )
        record = CONTRACTS.template_definition_record(self.raw, DATA_REFERENCE[1])
        self.assertEqual(record_errors(record), [])
        self.assertFalse(any("table_id" in t for t in record["tables"]))

    def test_the_data_profiles_leave_the_reference_report_form(self) -> None:
        for profile_id in DATA_REFERENCE:
            with self.subTest(profile=profile_id):
                self.assertEqual(
                    profile_of(self.raw, profile_id)["document_role"],
                    "data-reference",
                )
        self.assertNotIn(
            "reference-report",
            {f["form_id"] for f in self.raw["common_forms"]["forms"]},
        )

    def test_the_template_passes_the_form_tree(self) -> None:
        twin = self.profiles[DATA_REFERENCE[1]]
        path = PurePosixPath(twin.template)
        text = (ROOT / path).read_text(encoding="utf-8")
        found = MARKDOWN.validate_document_text(text, path, twin, "strict")
        self.assertEqual([item.rule_id for item in found], [])
        self.assertIn("| Field | Type | Unit | Meaning | Limits |", text)

    def test_a_data_report_takes_the_core_tree_and_refuses_the_former_one(
        self,
    ) -> None:
        self.assertEqual(self.rules(self.body()), [])
        former = md(
            "# Reference: Sample",
            *(f"## {h2}\n\nThe {h2} text." for h2 in FORMER_REFERENCE_H2),
        )
        found = self.rules(former)
        self.assertIn("BODY-HEADING-UNSUPPORTED", found)
        self.assertIn("BODY-HEADING-REQUIRED", found)
        missing = (
            ("Purpose", ("Consumers",)),
            *DATA_REFERENCE_TREE[1:],
        )
        self.assertEqual(self.rules(self.body(missing)), ["BODY-H3-REQUIRED"])


class ResearchAuditFormTests(unittest.TestCase):
    """The research and audit reports bind their core roles."""

    RES = "docs/90.references/01.research/0001-sample/m{:04d}-sample.md"
    AUD = "docs/90.references/02.audits/0001-sample/m{:04d}-sample.md"

    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = load_raw()
        cls.profiles = typed_profiles(cls.raw)
        cls.forms = {f["form_id"]: f for f in cls.raw["common_forms"]["forms"]}

    @staticmethod
    def body(tree, extra: str = "") -> str:
        blocks = ["# Reference: Sample"]
        for h2, children in tree:
            blocks.append(f"## {h2}")
            blocks += [f"### {child}\n\nThe {child} text." for child in children]
            if h2 == "Analysis" and extra:
                blocks.append(extra)
        return md(*blocks)

    @staticmethod
    def former() -> str:
        return md(
            "# Reference: Sample",
            *(f"## {h2}\n\nThe {h2} text." for h2 in FORMER_REFERENCE_H2),
        )

    def rules(self, profile_id: str, path: str, text: str, status: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._body_diagnostics(
                PurePosixPath(path), self.profiles[profile_id], text, status
            )
        )

    def test_the_forms_carry_their_core_members_and_tables(self) -> None:
        for form_id, purpose, table_id, columns in (
            (
                "research",
                "외부 근거의 적용 가능한 의미",
                "research.sources",
                RESEARCH_SOURCES,
            ),
            ("audit", "주장과 증거 사이 차이", "audit.findings", AUDIT_FINDINGS),
        ):
            form = self.forms[form_id]
            with self.subTest(form=form_id):
                self.assertEqual(form["core_role"], form_id)
                self.assertEqual(form["core"]["purpose"], purpose)
                (table,) = form["core"]["tables"]
                self.assertEqual(
                    (table["table_id"], table["section_id"], table["required_when"]),
                    (table_id, table_id, "always"),
                )
                self.assertEqual(
                    [(c["label"], c["key"], c["value_type"]) for c in table["columns"]],
                    list(columns),
                )
                for item in form["sections"]:
                    for node in (item, *item["children"]):
                        self.assertEqual(node["condition"], "always")
                        self.assertEqual(node["core"]["required_when"], "always")
        classification = self.forms["audit"]["core"]["tables"][0]["columns"][3]
        self.assertEqual(
            classification["allowed_values"],
            ["confirmed", "gap", "conflict", "unverified", "not-applicable"],
        )
        self.assertNotIn("reference-report", self.forms)
        self.assertEqual(rules_of(self.raw), set())

    def test_the_templates_carry_the_core_tables_and_pass_the_tree(self) -> None:
        for twin, header, columns in (
            (RESEARCH[1], "| Source ID | Source | Version |", RESEARCH_SOURCES),
            (AUDIT[1], "| Finding ID | Requirement | Evidence |", AUDIT_FINDINGS),
        ):
            with self.subTest(twin=twin):
                tables = profile_of(self.raw, twin)["template_definition"]["tables"]
                (core,) = [t for t in tables if "table_id" in t]
                self.assertEqual(
                    [(c["key"], c["id"], c["data_type"]) for c in core["columns"]],
                    list(columns),
                )
                typed = self.profiles[twin]
                path = PurePosixPath(typed.template)
                text = (ROOT / path).read_text(encoding="utf-8")
                found = MARKDOWN.validate_document_text(text, path, typed, "strict")
                self.assertEqual([item.rule_id for item in found], [])
                self.assertIn(header, text)

    def test_no_reference_member_keeps_the_former_form(self) -> None:
        research, audit = "reference/research", "reference/audit"
        for profile_id, path in (
            (research, self.RES.format(1)),
            (research, self.RES.format(12)),
            (audit, self.AUD.format(1)),
            (research, self.RES.format(13)),
            (audit, self.AUD.format(3)),
        ):
            with self.subTest(path=path):
                self.assertIn(
                    "BODY-HEADING-UNSUPPORTED",
                    self.rules(profile_id, path, self.former(), "published"),
                )
        self.assertEqual(
            self.rules(
                research, self.RES.format(15), self.body(RESEARCH_TREE), "draft"
            ),
            [],
        )
        self.assertEqual(
            self.rules(audit, self.AUD.format(3), self.body(AUDIT_TREE), "draft"), []
        )

    def test_the_extensions_name_their_authority_and_removal(self) -> None:
        for form_id in ("research", "audit"):
            for extension in self.forms[form_id]["extensions"]:
                with self.subTest(extension=extension["id"]):
                    self.assertEqual(extension["authority_ref"], "WS-ADR-0013")

    def test_the_claim_matrix_is_a_local_h3_under_analysis_only(self) -> None:
        research = "reference/research"
        path = self.RES.format(15)
        matrix = "### Claim-Source Matrix\n\nThe matrix text."
        self.assertEqual(
            self.rules(research, path, self.body(RESEARCH_TREE, matrix), "draft"), []
        )
        wrong = self.body(RESEARCH_TREE).replace(
            "### Primary Sources", matrix + "\n\n### Primary Sources"
        )
        self.assertIn("BODY-H3-PARENT", self.rules(research, path, wrong, "draft"))

    def test_artifact_ids_stay_on_the_research_form_only(self) -> None:
        raw = load_raw()
        guide = next(f for f in raw["common_forms"]["forms"] if f["form_id"] == "guide")
        guide["extensions"][0]["artifact_ids"] = ["RES-0001-m0001"]
        self.assertIn("REGISTRY_FORM_EXTENSION", rules_of(raw))


# A synthetic path, so no test depends on a real number.
REQUIREMENT_PATH = PurePosixPath("docs/01.requirements/0001-synthetic-requirement.md")
REQUIREMENT_HEADER = REQUIREMENT_COLUMNS
OLD_REQUIREMENT_HEADER = (
    "Requirement ID",
    "Requirement",
    "Priority",
    "Verification intent",
)


def requirement_table(
    header: tuple[str, ...] = REQUIREMENT_HEADER, *, rows: int = 1, kind: str = "FR"
) -> str:
    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join("---" for _ in header) + " |",
    ]
    for number in range(1, rows + 1):
        cells = {
            "Requirement ID": f"REQ-0001-{kind}-{number:04d}",
            "Priority": "must",
        }
        lines.append(
            "| " + " | ".join(cells.get(key, f"A {key} cell.") for key in header) + " |"
        )
    return "\n".join(lines)


def requirement_body(*, quality: bool = True) -> str:
    blocks = [
        "# Requirement title",
        "## Overview",
        "### Problem and Outcome\n\nOperators lack a safe delivery path.",
        "### Stakeholders\n\nPlatform engineers.",
        "## Scope",
        "### In Scope\n\nThe controller.",
        "### Constraints and Exclusions\n\nNo multi-cluster use.",
        "## Requirements",
        "### Functional Requirements\n\n" + requirement_table(),
    ]
    if quality:
        blocks.append("### Quality Requirements\n\n" + requirement_table(kind="NFR"))
    blocks += [
        "## Traceability",
        "### Sources\n\nNo upstream requirement exists.",
        "### Verification Links\n\n- **AD**: [AD 0004](../02.architecture/x.md)"
        "\n\n#### Acceptance Conditions\n\nThe controller is available."
        "\n\n#### Verification Method\n\nEach Acceptance cell names its evidence.",
        "### Lifecycle Traceability\n\n"
        "| Requirement ID | Acceptance criterion |\n"
        "| --- | --- |\n"
        "| REQ-0001-FR-0001 | The controller is available. |",
    ]
    return md(*blocks)


class RequirementFormTests(unittest.TestCase):
    """The Requirement form, extensions and tables."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = load_raw()
        cls.registry = CONTRACTS.load_registry(ROOT)
        cls.profiles = {p.profile_id: p for p in cls.registry.profiles}
        cls.profile = cls.profiles[REQUIREMENT[0]]

    def tree(self, text: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._body_diagnostics(
                REQUIREMENT_PATH, self.profile, text, "approved"
            )
        )

    def tables(self, text: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._table_diagnostics(
                REQUIREMENT_PATH, self.profile, text
            )
        )

    def test_the_form_has_four_h2_eight_h3_all_required(self) -> None:
        # The core requires Quality Requirements always.
        form = next(f for f in self.registry.common_forms if f.form_id == "requirement")
        self.assertEqual(form.title, "Requirement")
        self.assertEqual(
            [(s.title, tuple(c.title for c in s.children)) for s in form.sections],
            list(REQUIREMENT_TREE),
        )
        every = [n for s in form.sections for n in (s, *s.children)]
        self.assertEqual([n.title for n in every if n.requiredness != "required"], [])
        self.assertFalse(any(n.link_only for n in every))
        self.assertEqual(
            [(e.extension_id, e.parent_id, e.title) for e in form.extensions],
            [(e["id"], e["parent_id"], e["title"]) for e in REQUIREMENT_EXTENSIONS],
        )

    def test_the_two_profiles_derive_their_headings_and_keep_the_body_contract(
        self,
    ) -> None:
        titles = tuple(title for title, _ in REQUIREMENT_TREE)
        for profile_id in REQUIREMENT:
            with self.subTest(profile=profile_id):
                raw = next(p for p in self.raw["profiles"] if p["id"] == profile_id)
                self.assertNotIn("sections", raw)
                self.assertEqual(raw["document_role"], "requirement")
                headings = CONTRACTS.heading_contract(self.profiles[profile_id])
                self.assertEqual(headings.required, titles)
                self.assertEqual(headings.allowed, titles)
                contract = raw["relationships"]["body_contract"]
                self.assertEqual(contract["section"], "Traceability")
                self.assertEqual(contract["table_heading"], "Lifecycle Traceability")
                self.assertEqual(
                    contract["required_columns"],
                    ["Requirement ID", "Acceptance criterion"],
                )
                self.assertIsNone(contract["target_link_column"])
                self.assertIsNone(contract["source_link_column"])
                self.assertEqual(
                    contract["enforced_statuses"], ["draft", "in-review", "approved"]
                )
                self.assertEqual(
                    contract["allowed_target_profile_ids"],
                    [],
                )

    def test_the_three_tables_are_recorded_on_the_twin_and_copied_to_the_source(
        self,
    ) -> None:
        twin, source = (self.profiles[i] for i in reversed(REQUIREMENT))
        self.assertEqual(source.tables, twin.tables)
        self.assertEqual(
            {
                t.name: (
                    t.section,
                    tuple(c.key for c in t.columns),
                    t.minimum_rows,
                    t.row_identity,
                )
                for t in twin.tables
            },
            REQUIREMENT_TABLE_KEYS,
        )
        self.assertTrue(all(c.required for t in twin.tables for c in t.columns))
        (priority,) = (c for t in twin.tables for c in t.columns if c.key == "Priority")
        self.assertEqual(
            (priority.data_type, priority.allowed_values),
            ("enum", ("must", "should", "could")),
        )

    def test_the_repository_registry_is_valid_and_its_twin_matches(self) -> None:
        self.assertEqual(rules_of(self.raw), set())
        REGISTRY_CHECK._assert_template_source_parity(self.registry)

    def test_the_twin_definition_names_the_form_and_every_real_consumer(self) -> None:
        definition_ = self.profiles[REQUIREMENT[1]].template_definition
        for path in (
            "docs/99.templates/registry.json",
            "docs/99.templates/01.contracts/document-profile.schema.json",
            "docs/99.templates/02.templates/01.requirements/requirement-package.template.md",
            # Every current requirement document, found by the
            # profile route rather than by number.
            *sorted(
                path.relative_to(ROOT).as_posix()
                for path in (ROOT / "docs/01.requirements").glob(
                    "[0-9][0-9][0-9][0-9]-*.md"
                )
            ),
            "docs/01.requirements/README.md",
            "docs/99.templates/README.md",
            "scripts/document_contracts.py",
            "scripts/document_lifecycle.py",
            "scripts/validate-document-contract-registry.py",
            "scripts/validate-markdown-profiles.py",
            "scripts/validate-links-and-owners.py",
            "scripts/validate-document-lifecycle.py",
            "tests/test_common_form_tree.py",
        ):
            with self.subTest(path=path):
                self.assertIn(path, definition_["consumer_paths"])
        self.assertEqual(
            definition_["policy_refs"],
            [
                "docs/00.workspace/03.process/0002-document-authoring.md",
                "docs/00.workspace/03.process/0001-sdlc.md",
            ],
        )
        self.assertEqual(
            definition_["vocabulary_refs"], [".agents/knowledge/glossary.md"]
        )

    def test_a_complete_document_passes_and_quality_requirements_is_required(
        self,
    ) -> None:
        body = requirement_body()
        self.assertEqual(self.tree(body), [])
        self.assertEqual(self.tables(body), [])
        without = requirement_body(quality=False)
        self.assertNotIn("Quality Requirements", without)
        self.assertEqual(self.tree(without), ["BODY-H3-REQUIRED"])

    def test_a_priority_outside_the_core_values_is_refused(self) -> None:
        body = requirement_body()
        for value in ("Must", "high", ""):
            with self.subTest(value=value):
                changed = body.replace("| must |", f"| {value} |", 1)
                self.assertNotEqual(changed, body)
                found = [
                    item.rule_id
                    for item in MARKDOWN._core_table_diagnostics(
                        REQUIREMENT_PATH, self.profile, changed, "approved"
                    )
                ]
                self.assertEqual(found, ["BODY-CORE-TABLE-CELL"])
        # A row of author prompts is the author-prompt check's, not a value.
        prompt_row = (
            "| "
            + " | ".join(
                f"<!-- Author prompt: Name the {key}. -->" for key in REQUIREMENT_HEADER
            )
            + " |"
        )
        prompt = body.replace(
            requirement_table(), requirement_table() + "\n" + prompt_row, 1
        )
        self.assertIn(prompt_row, prompt)
        self.assertEqual(self.tables(prompt), [])

    def test_declared_nfr_needs_its_quality_member(self) -> None:
        frontmatter = (
            '---\ntitle: "Requirement"\nversion: "1.0.0"\ntype: "sdlc/requirement"\n'
            'status: "approved"\nowner: "platform"\nupdated: "2026-11-12"\n'
            'artifact_id: "REQ-0001"\n---\n\n'
        )

        def quality_rules(body):
            return {
                item.rule_id
                for item in MARKDOWN.validate_document_text(
                    frontmatter + body, REQUIREMENT_PATH, self.profile, "strict"
                )
                if item.rule_id.startswith("BODY-QUALITY-")
            }

        trace = "| REQ-0001-FR-0001 | The controller is available. |"
        nfr_trace = "| `REQ-0001-NFR-0001` | The controller is available. |"
        plain = requirement_body(quality=False)
        self.assertEqual(
            quality_rules(plain.replace(trace, nfr_trace)), {"BODY-QUALITY-MEMBER"}
        )
        misplaced = plain.replace(requirement_table(), requirement_table(kind="NFR"))
        self.assertIn("BODY-QUALITY-PLACEMENT", quality_rules(misplaced))
        for kind in ("FR", "IF"):
            with self.subTest(kind=kind):
                misplaced = requirement_body().replace(
                    requirement_table(kind="NFR"), requirement_table(kind=kind)
                )
                self.assertEqual(quality_rules(misplaced), {"BODY-QUALITY-PLACEMENT"})
        correct = requirement_body().replace(trace, trace + "\n" + nfr_trace)
        self.assertEqual(quality_rules(correct), set())
        self.assertEqual(quality_rules(plain + "\nSee REQ-0001-NFR-0001.\n"), set())
        foreign = nfr_trace.replace("REQ-0001-", "REQ-0002-")
        self.assertEqual(quality_rules(plain.replace(trace, foreign)), set())
        hidden = f"<pre>\n| Requirement ID | Acceptance criterion |\n| --- | --- |\n{nfr_trace}\n</pre>"
        self.assertEqual(
            quality_rules(plain.replace(trace, trace + "\n\n" + hidden)), set()
        )

    def test_a_removed_h2_or_a_missing_h3_fails_the_tree(self) -> None:
        old = requirement_body().replace("## Scope", "## Scope and Non-goals")
        found = set(self.tree(old))
        self.assertLessEqual(
            {"BODY-HEADING-REQUIRED", "BODY-HEADING-UNSUPPORTED"}, found
        )
        lost = requirement_body().replace(
            "### Sources\n\nNo upstream requirement exists.\n\n",
            "",
        )
        self.assertEqual(self.tree(lost), ["BODY-H3-REQUIRED"])

    def test_an_h3_under_the_wrong_h2_is_refused(self) -> None:
        body = requirement_body()
        quality = "### Quality Requirements\n\n" + requirement_table(kind="NFR")
        moved = body.replace(quality + "\n\n", "").replace(
            "## Scope", quality + "\n\n## Scope"
        )
        # Quality Requirements is required, so moving it
        # also leaves Requirements without it.
        self.assertEqual(self.tree(moved), ["BODY-H3-PARENT", "BODY-H3-REQUIRED"])

    def test_an_archived_lineage_section_is_refused(self) -> None:
        lineage = "\n\n### Archived Lineage\n\nSPEC-0004 left the tree.\n"
        self.assertEqual(self.tree(requirement_body()), [])
        self.assertEqual(
            self.tree(requirement_body() + lineage), ["BODY-H3-UNSUPPORTED"]
        )

    def test_the_old_four_column_header_is_refused_and_the_new_one_accepted(
        self,
    ) -> None:
        old = requirement_body().replace(
            requirement_table(), requirement_table(OLD_REQUIREMENT_HEADER)
        )
        self.assertEqual(self.tables(old), ["BODY-TABLE-COLUMNS"])
        body = requirement_body().replace(
            requirement_table(), requirement_table(REQUIREMENT_HEADER)
        )
        self.assertEqual(self.tables(body), [])
        # The core requires Priority, so the former
        # four-column header without it no longer passes.
        for header in (
            REQUIREMENT_HEADER[:-1],
            REQUIREMENT_HEADER[:-2],
            (
                REQUIREMENT_HEADER[0],
                REQUIREMENT_HEADER[2],
                REQUIREMENT_HEADER[1],
                *REQUIREMENT_HEADER[3:],
            ),
            (*REQUIREMENT_HEADER, "Note"),
            (REQUIREMENT_HEADER[0], "Priority", *REQUIREMENT_HEADER[1:4]),
        ):
            with self.subTest(header=header):
                body = requirement_body().replace(
                    requirement_table(), requirement_table(header)
                )
                self.assertEqual(self.tables(body), ["BODY-TABLE-COLUMNS"])

    def test_a_header_only_functional_table_fails_and_a_header_only_quality_passes(
        self,
    ) -> None:
        def rules(text: str) -> list[str]:
            # The core table counts rows across both H3; the quality check keeps
            # the functional minimum of one member.
            return sorted(
                [
                    *self.tables(text),
                    *(
                        item.rule_id
                        for item in MARKDOWN._requirement_quality_diagnostics(
                            REQUIREMENT_PATH, self.profile, text
                        )
                    ),
                ]
            )

        body = requirement_body()
        empty_quality = body.replace(
            requirement_table(kind="NFR"), requirement_table(kind="NFR", rows=0)
        )
        self.assertEqual(rules(empty_quality), [])
        empty_functional = body.replace(requirement_table(), requirement_table(rows=0))
        self.assertEqual(rules(empty_functional), ["BODY-TABLE-ROWS"])
        both = empty_functional.replace(
            requirement_table(kind="NFR"), requirement_table(kind="NFR", rows=0)
        )
        self.assertEqual(rules(both), ["BODY-TABLE-ROWS", "BODY-TABLE-ROWS"])

    def test_the_body_contract_table_is_not_read_as_a_requirement_table(self) -> None:
        body = requirement_body()
        self.assertIn("| Requirement ID | Acceptance criterion |", body)
        self.assertNotIn("Downstream owner", body)
        self.assertEqual(self.tables(body), [])

    def test_the_old_three_column_body_contract_table_fails_the_column_check(
        self,
    ) -> None:
        old = requirement_body().replace(
            "| Requirement ID | Acceptance criterion |\n| --- | --- |\n"
            "| REQ-0001-FR-0001 | The controller is available. |",
            "| Requirement ID | Acceptance criterion | Downstream owner |\n"
            "| --- | --- | --- |\n"
            "| REQ-0001-FR-0001 | The controller is available. | AD 0004 |",
        )
        self.assertIn("Downstream owner", old)

        def contract(text: str) -> list[str]:
            return sorted(
                item.rule_id
                for item in MARKDOWN._body_contract_diagnostics(
                    REQUIREMENT_PATH, self.profile, text, "approved", "registry"
                )
            )

        self.assertEqual(contract(requirement_body()), [])
        self.assertIn("BODY-CONTRACT-COLUMNS", contract(old))

    def test_the_template_passes_the_form_tree_and_carries_no_archived_lineage(
        self,
    ) -> None:
        twin = self.profiles[REQUIREMENT[1]]
        path = PurePosixPath(twin.template)
        text = (ROOT / path).read_text(encoding="utf-8")
        self.assertEqual(
            [
                item.rule_id
                for item in MARKDOWN.validate_document_text(text, path, twin, "strict")
            ],
            [],
        )
        self.assertNotIn("Archived Lineage", text)
        self.assertNotIn("Verification intent", text)
        self.assertNotIn("| Requirement | Priority |", text)
        text = payload_markdown(text, profile_id=REQUIREMENT[1])
        for h3 in (h for _, children in REQUIREMENT_TREE for h in children):
            with self.subTest(h3=h3):
                self.assertRegex(text, rf"(?m)^### {re.escape(h3)}\n\s*<!-- 작성 규칙:")


# The full TemplateDefinition record.


if __name__ == "__main__":
    unittest.main()
