"""The common form model, its registry checks and heading-tree checks."""

from __future__ import annotations

from pathlib import Path
from pathlib import PurePosixPath
import copy
import dataclasses
import json
import tempfile
import unittest

from tests.common_form_tree_support import (
    A02B_FORMS,
    A02B_TEMPLATES,
    AGENTS,
    AGENTS_TABLE_KEYS,
    AGENTS_TREE,
    AUDIT,
    AUDIT_EXTENSIONS,
    AUDIT_TABLE_KEYS,
    AUDIT_TREE,
    AUTHORITY,
    CONTRACTS,
    CORE_STEP_COLUMNS,
    DATA_REFERENCE,
    DATA_REFERENCE_TABLE_KEYS,
    DATA_REFERENCE_TREE,
    FORM_PROFILES,
    FORM_TEMPLATES,
    GUIDE,
    GUIDE_EXTENSION,
    GUIDE_PATH,
    GUIDE_TABLE_KEYS,
    GUIDE_TREE,
    H1,
    INCIDENT,
    INCIDENT_EXTENSIONS,
    INCIDENT_TABLE_KEYS,
    INCIDENT_TREE,
    LIFECYCLE,
    LINKS,
    LOCAL_FORMS,
    LOCAL_LINK_ONLY,
    LOCAL_PROFILE_TABLES,
    LOCAL_TEMPLATES,
    MARKDOWN,
    OTHER,
    OVERVIEW,
    PACK_EXTENSIONS,
    PACK_FORM,
    PACK_FORM_TREE,
    PACK_NOT_REQUIRED,
    PLAN_FORM,
    PLAN_FORM_EXTENSIONS,
    PLAN_FORM_TABLE_KEYS,
    PLAN_FORM_TREE,
    POLICY_EXTENSION,
    POLICY_GOVERNANCE,
    POLICY_GOVERNANCE_TABLE_KEYS,
    POLICY_OPERATIONS,
    POLICY_OPERATIONS_TABLE_KEYS,
    POLICY_RULES_OPTIONAL,
    POLICY_TREE,
    POSTMORTEM,
    POSTMORTEM_EXTENSIONS,
    POSTMORTEM_TABLE_KEYS,
    POSTMORTEM_TREE,
    PROCEDURE,
    REGISTRY_CHECK,
    RELATED,
    REQUIREMENT,
    REQUIREMENT_EXTENSIONS,
    REQUIREMENT_TABLE_KEYS,
    REQUIREMENT_TREE,
    RESEARCH,
    RESEARCH_EXTENSIONS,
    RESEARCH_TABLE_KEYS,
    RESEARCH_TREE,
    ROLE_BINDINGS,
    ROOT,
    ROOT_FORM,
    ROOT_FORM_TREE,
    ROOT_TABLE_KEYS,
    RUNBOOK,
    RUNBOOK_EXTENSIONS,
    RUNBOOK_TABLE_KEYS,
    RUNBOOK_TREE,
    SDLC_TASK_FORM,
    SDLC_TASK_FORM_EXTENSIONS,
    SDLC_TASK_FORM_TABLE_KEYS,
    SDLC_TASK_FORM_TREE,
    SERVICE_FORM,
    SERVICE_FORM_TREE,
    SERVICE_TABLE_KEYS,
    SKILL_EXTENSION,
    SKILL_GOVERNANCE,
    SKILL_NATIVE,
    SKILL_TABLE_KEYS,
    SKILL_TREE,
    SPEC_FORM,
    SPEC_FORM_EXTENSIONS,
    SPEC_FORM_TABLE_KEYS,
    SPEC_FORM_TREE,
    STAGE_FORM,
    STAGE_FORM_TREE,
    STAGE_TABLE_KEYS,
    STEPS,
    VALID,
    definition,
    extension,
    guide_body,
    guide_sections,
    guide_tables,
    lists_of,
    load_raw,
    md,
    profile_of,
    rules_of,
    section_id_of,
    semantic_rules_of,
    typed_profiles,
    unbind_guide,
    with_form,
)


class RepositoryRegistryTests(unittest.TestCase):
    def test_repository_registry_binds_clear_roles(self) -> None:
        raw = load_raw()
        self.assertIsInstance(raw["schema_version"], str)
        self.assertEqual(
            int(raw["schema_version"].split(".")[0]), AUTHORITY.REGISTRY_MAJOR
        )
        common = raw["common_forms"]
        self.assertEqual(common["contract_id"], "COMMON-DOC-FORM-1")
        self.assertEqual(common["version"], "2.0.0")
        by_id = {profile["id"]: profile for profile in raw["profiles"]}
        for form_id, tree, extensions, tables, profiles, body_section in (
            (
                "guide",
                GUIDE_TREE,
                [GUIDE_EXTENSION],
                GUIDE_TABLE_KEYS,
                GUIDE,
                "Troubleshooting",
            ),
            (
                "runbook",
                RUNBOOK_TREE,
                RUNBOOK_EXTENSIONS,
                RUNBOOK_TABLE_KEYS,
                RUNBOOK,
                "Verification",
            ),
            (
                "incident",
                INCIDENT_TREE,
                INCIDENT_EXTENSIONS,
                INCIDENT_TABLE_KEYS,
                INCIDENT,
                "Resolution",
            ),
            (
                "postmortem",
                POSTMORTEM_TREE,
                POSTMORTEM_EXTENSIONS,
                POSTMORTEM_TABLE_KEYS,
                POSTMORTEM,
                "Actions",
            ),
            (
                "root-readme",
                ROOT_FORM_TREE,
                [],
                ROOT_TABLE_KEYS,
                ROOT_FORM,
                None,
            ),
            (
                "stage-readme",
                STAGE_FORM_TREE,
                [],
                STAGE_TABLE_KEYS,
                STAGE_FORM,
                None,
            ),
            (
                "service-readme",
                SERVICE_FORM_TREE,
                [],
                SERVICE_TABLE_KEYS,
                SERVICE_FORM,
                None,
            ),
            (
                "policy",
                POLICY_TREE,
                [POLICY_EXTENSION],
                POLICY_GOVERNANCE_TABLE_KEYS,
                POLICY_GOVERNANCE,
                None,
            ),
            (
                "policy",
                POLICY_TREE,
                [POLICY_EXTENSION],
                POLICY_OPERATIONS_TABLE_KEYS,
                POLICY_OPERATIONS,
                "Ownership",
            ),
            ("agents", AGENTS_TREE, [], AGENTS_TABLE_KEYS, AGENTS, None),
            (
                "skill",
                SKILL_TREE,
                [SKILL_EXTENSION],
                SKILL_TABLE_KEYS,
                SKILL_GOVERNANCE,
                None,
            ),
            (
                "skill",
                SKILL_TREE,
                [SKILL_EXTENSION],
                SKILL_TABLE_KEYS,
                SKILL_NATIVE,
                None,
            ),
            (
                "reference-pack-readme",
                PACK_FORM_TREE,
                PACK_EXTENSIONS,
                {},
                PACK_FORM,
                None,
            ),
            *(
                (form_id, tree, [], tables, profiles, None)
                for form_id, _, profiles, tree, tables, _ in LOCAL_FORMS
            ),
            (
                "requirement",
                REQUIREMENT_TREE,
                REQUIREMENT_EXTENSIONS,
                REQUIREMENT_TABLE_KEYS,
                REQUIREMENT,
                "Traceability",
            ),
            (
                "spec",
                SPEC_FORM_TREE,
                SPEC_FORM_EXTENSIONS,
                SPEC_FORM_TABLE_KEYS,
                SPEC_FORM,
                "Acceptance Criteria",
            ),
            (
                "plan",
                PLAN_FORM_TREE,
                PLAN_FORM_EXTENSIONS,
                PLAN_FORM_TABLE_KEYS,
                PLAN_FORM,
                "Work Breakdown",
            ),
            (
                "task",
                SDLC_TASK_FORM_TREE,
                SDLC_TASK_FORM_EXTENSIONS,
                SDLC_TASK_FORM_TABLE_KEYS,
                SDLC_TASK_FORM,
                "Execution Log",
            ),
            (
                "research",
                RESEARCH_TREE,
                RESEARCH_EXTENSIONS,
                RESEARCH_TABLE_KEYS,
                RESEARCH,
                None,
            ),
            (
                "audit",
                AUDIT_TREE,
                AUDIT_EXTENSIONS,
                AUDIT_TABLE_KEYS,
                AUDIT,
                None,
            ),
            (
                "data-reference",
                DATA_REFERENCE_TREE,
                [],
                DATA_REFERENCE_TABLE_KEYS,
                DATA_REFERENCE,
                None,
            ),
        ):
            loaded = next(f for f in common["forms"] if f["form_id"] == form_id)
            self.assertEqual(loaded["h1"], "{{document_title}}")
            self.assertEqual(
                [
                    (
                        item["section_id"],
                        item["title"],
                        item["order"],
                        [
                            (child["section_id"], child["title"], child["order"])
                            for child in item["children"]
                        ],
                    )
                    for item in loaded["sections"]
                ],
                [
                    (
                        section_id_of(form_id, position, title),
                        title,
                        position,
                        [
                            (
                                section_id_of(form_id, position, title, n, child),
                                child,
                                n,
                            )
                            for n, child in enumerate(children, start=1)
                        ],
                    )
                    for position, (title, children) in enumerate(tree, start=1)
                ],
            )
            every = [
                node
                for item in loaded["sections"]
                for node in (item, *item["children"])
            ]
            conditional = {
                node["section_id"]
                for node in every
                if node["requiredness"] != "required"
            }
            self.assertEqual(
                conditional,
                {
                    "reference-pack-readme": {
                        f"reference-pack-readme-{title.lower().replace(' ', '-')}"
                        for title in PACK_NOT_REQUIRED
                    },
                }.get(form_id, set()),
            )
            self.assertTrue(all(isinstance(n.get("link_only"), bool) for n in every))
            self.assertEqual(
                {node["section_id"] for node in every if node.get("link_only")},
                LOCAL_LINK_ONLY.get(form_id, set()),
            )
            self.assertEqual(loaded["extensions"], extensions)
            for profile_id in profiles:
                profile = by_id[profile_id]
                # No profile carries an H2 list.
                self.assertNotIn("sections", profile)
                contract = profile["relationships"]["body_contract"]
                self.assertEqual(contract and contract["section"], body_section)
            for twin in (p for p in profiles if by_id[p]["mode"] == "template"):
                self.assertEqual(
                    sorted(
                        (
                            table["name"],
                            table["section"],
                            tuple(column["key"] for column in table["columns"]),
                            table["minimum_rows"],
                            table["row_identity"],
                        )
                        for table in by_id[twin]["template_definition"]["tables"]
                    ),
                    sorted(
                        [(name, *spec) for name, spec in tables.items()]
                        if isinstance(tables, dict)
                        else tables
                    ),
                )
                core_types = {
                    (t["table_id"], c["label"]): c["value_type"]
                    for t in loaded.get("core", {}).get("tables", ())
                    for c in t["columns"]
                }
                for table in by_id[twin]["template_definition"]["tables"]:
                    if "table_id" in table:
                        # A core table keeps the core value types; the strict
                        # registry check compares it (REGISTRY_CORE_TABLE).
                        continue
                    for column in table["columns"]:
                        self.assertTrue(column["meaning"])
                        # The research Sources table dates its retrieval (W03-D21);
                        # a core table takes the core value type.
                        self.assertEqual(
                            column["data_type"],
                            core_types.get(
                                (table.get("table_id"), column["key"]),
                                "date" if column["key"] == "Retrieved" else "string",
                            ),
                        )
                        self.assertIs(
                            column["required"],
                            not (
                                form_id == "policy"
                                and column["key"] in POLICY_RULES_OPTIONAL
                            ),
                        )
        for profile_id, profile in by_id.items():
            sources = profile["relationships"]["source_profile_ids"]
            expected = ROLE_BINDINGS.get(
                profile_id, ROLE_BINDINGS.get(sources[0]) if sources else None
            )
            with self.subTest(profile=profile_id):
                self.assertEqual(profile.get("document_role"), expected)
                if profile_id in FORM_TEMPLATES + LOCAL_TEMPLATES + A02B_TEMPLATES:
                    self.assertIn("template_definition", profile)
                else:
                    self.assertNotIn("template_definition", profile)
        self.assertEqual(
            {
                by_id[i]["document_role"]
                for i in (
                    "governance/rule",
                    "operation/policy",
                    "common/template-governance-rule",
                    "common/template-operation-policy",
                )
            },
            {"policy"},
        )

    def test_repository_registry_loads_role_forms_and_tables(self) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        forms = {item.form_id: item for item in registry.common_forms}
        tables = {
            "guide": ["Steps", "Lifecycle Traceability"],
            "runbook": ["Steps", "Lifecycle Traceability"],
            "incident": ["Events", "Actions", "Lifecycle Traceability"],
            "postmortem": ["Actions", "Lifecycle Traceability"],
            "root-readme": ["Directory Index"],
            "stage-readme": ["Index"],
            "service-readme": ["External Interfaces", "Commands"],
            "policy": [
                "Rules",
                "Rule Levels",
                "Control Register",
                "Responsibilities",
                "Lifecycle Traceability",
            ],
            "agents": [],
            "skill": ["Steps"],
            "reference-pack-readme": [],
            "requirement": [
                "Requirements",
                "Quality Measures",
                "Lifecycle Traceability",
            ],
            "architecture": [
                "External Interfaces",
                "Constraints",
                "Quality Scenarios",
                "Lifecycle Traceability",
            ],
            "adr": ["Options", "Alternatives", "Lifecycle Traceability"],
            "spec": ["Checks", "Criteria", "Lifecycle Traceability"],
            "plan": ["Units", "Checks", "Work Breakdown", "Promotion"],
            "task": [
                "Work Items",
                "Lifecycle Traceability",
                "Results",
                "Criterion Decisions",
            ],
            "research": list(RESEARCH_TABLE_KEYS),
            "audit": list(AUDIT_TABLE_KEYS),
            "data-reference": list(DATA_REFERENCE_TABLE_KEYS),
            **{
                form_id: [name for name, *_ in tables]
                for form_id, _, _, _, tables, _ in LOCAL_FORMS
            },
        }
        governance_tables = ["Rules", "Rule Levels"]
        tables.update({role: [] for role, _ in A02B_FORMS})
        for profile in registry.profiles:
            with self.subTest(profile=profile.profile_id):
                role = next(
                    (
                        form_id
                        for form_id, ids in (
                            ("guide", GUIDE),
                            ("runbook", RUNBOOK),
                            ("incident", INCIDENT),
                            ("postmortem", POSTMORTEM),
                            ("root-readme", ROOT_FORM),
                            ("stage-readme", STAGE_FORM),
                            ("service-readme", SERVICE_FORM),
                            ("policy", POLICY_GOVERNANCE + POLICY_OPERATIONS),
                            ("agents", AGENTS),
                            ("skill", SKILL_GOVERNANCE + SKILL_NATIVE),
                            ("reference-pack-readme", PACK_FORM),
                            ("requirement", REQUIREMENT),
                            ("spec", SPEC_FORM),
                            ("plan", PLAN_FORM),
                            ("task", SDLC_TASK_FORM),
                            ("research", RESEARCH),
                            ("audit", AUDIT),
                            ("data-reference", DATA_REFERENCE),
                            *(
                                (form_id, profiles)
                                for form_id, _, profiles, _, _, _ in LOCAL_FORMS
                            ),
                            *A02B_FORMS,
                        )
                        if profile.profile_id in ids
                    ),
                    None,
                )
                if role:
                    self.assertIs(profile.form, forms[role])
                    self.assertEqual(
                        [t.name for t in profile.tables],
                        governance_tables
                        if profile.profile_id in POLICY_GOVERNANCE
                        or profile.profile_id in A02B_FORMS[2][1]
                        or profile.profile_id in A02B_FORMS[3][1]
                        else ["Term ID"]
                        if profile.profile_id in A02B_FORMS[5][1]
                        else ["External Interfaces", "Constraints", "Quality Scenarios"]
                        if profile.profile_id in A02B_FORMS[6][1] + A02B_FORMS[8][1]
                        else ["Options", "Alternatives"]
                        if profile.profile_id in A02B_FORMS[7][1] + A02B_FORMS[9][1]
                        else tables[role],
                    )
                else:
                    # A role without a form: provider-native or no role.
                    self.assertIsNone(profile.form)
                    self.assertEqual(
                        [(t.name, t.section) for t in profile.tables],
                        LOCAL_PROFILE_TABLES.get(profile.profile_id, []),
                    )
                if (
                    profile.profile_id
                    in FORM_TEMPLATES + LOCAL_TEMPLATES + A02B_TEMPLATES
                ):
                    self.assertIsNotNone(profile.template_definition)
                else:
                    self.assertIsNone(profile.template_definition)
        by_id = {profile.profile_id: profile for profile in registry.profiles}
        self.assertEqual(by_id["governance/rule"].document_role, "policy")
        self.assertEqual(by_id["governance/role"].document_role, "governance-role")
        self.assertEqual(
            by_id["governance/provider"].document_role, "governance-document"
        )

    def test_registered_forms_are_bound_to_profiles_and_admitted_by_schema(
        self,
    ) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        forms = [form.form_id for form in registry.common_forms]
        self.assertCountEqual(
            forms,
            {profile.form.form_id for profile in registry.profiles if profile.form},
        )
        schema = json.loads(
            (
                ROOT / "docs/99.templates/01.contracts/document-profile.schema.json"
            ).read_text("utf-8")
        )
        allowed = schema["$defs"]["common_form"]["properties"]["form_id"]["enum"]
        self.assertLessEqual(set(forms), set(allowed))
        self.assertEqual(
            schema["$defs"]["section"]["properties"]["level"]["enum"], [2, 3]
        )
        self.assertIn("link_only", schema["$defs"]["section"]["properties"])


class ArchitectureCoreBindingTests(unittest.TestCase):
    """The A02B decision forms bind the core decision role; the description forms
    stay domain because their sections do not match the core architecture role."""

    def test_decision_forms_bind_the_core_decision_role(self) -> None:
        raw = load_raw()
        forms = {form["form_id"]: form for form in raw["common_forms"]["forms"]}
        for form_id in (
            "workspace-architecture-decision",
            "product-architecture-decision",
        ):
            with self.subTest(form=form_id):
                form = forms[form_id]
                self.assertEqual(form["core_role"], "decision")
                self.assertNotIn("classification", form)
                self.assertEqual(
                    [section["section_id"] for section in form["sections"]],
                    [
                        "decision.context",
                        "decision.options",
                        "decision.decision",
                        "decision.consequences",
                    ],
                )
                self.assertTrue(
                    all(len(section["children"]) == 2 for section in form["sections"])
                )
                template = profile_of(raw, f"common/template-{form_id}")
                self.assertIn(
                    "decision.options",
                    {
                        table.get("table_id")
                        for table in template["template_definition"]["tables"]
                    },
                )

    def test_description_forms_stay_domain_with_a_reason(self) -> None:
        raw = load_raw()
        forms = {form["form_id"]: form for form in raw["common_forms"]["forms"]}
        for form_id in (
            "workspace-architecture-description",
            "product-architecture-description",
        ):
            with self.subTest(form=form_id):
                form = forms[form_id]
                self.assertEqual(form["core_role"], "domain")
                self.assertIn(
                    "core architecture role", form["classification"]["reason"]
                )
                self.assertEqual(form["classification"]["authority_ref"], "WS-ADR-0013")


class FormRegistryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.raw = load_raw()

    def candidate(self, sections: list[dict] | None = None, **extra) -> dict:
        return with_form(
            self.raw, "guide", GUIDE, sections or guide_sections(), **extra
        )

    def test_valid_form_binds_to_every_profile_of_its_role(self) -> None:
        registry = CONTRACTS.validate_registry(ROOT, self.candidate())
        loaded = next(form for form in registry.common_forms if form.form_id == "guide")
        self.assertEqual(
            [item.title for item in loaded.sections],
            ["Overview", "Procedure", "Related Documents"],
        )
        self.assertEqual(
            [child.title for child in loaded.sections[0].children],
            ["Purpose", "Context"],
        )
        self.assertTrue(loaded.sections[2].link_only)
        self.assertFalse(loaded.sections[0].link_only)
        by_id = {profile.profile_id: profile for profile in registry.profiles}
        for profile_id in GUIDE:
            self.assertIs(by_id[profile_id].form, loaded)
        self.assertIsNone(by_id["common/provider-native-command"].form)

    def test_valid_extensions_are_typed(self) -> None:
        registry = CONTRACTS.validate_registry(
            ROOT, self.candidate(extensions=[extension()])
        )
        (local,) = registry.common_forms[0].extensions
        self.assertEqual(
            (local.kind, local.parent_id, local.title),
            ("local_h3", "g-procedure", "Cluster Notes"),
        )
        self.assertEqual(local.owner, "platform")

    def test_a_retained_form_extension_is_refused(self) -> None:
        retained = {
            "id": "g-legacy",
            "kind": "retained_form",
            "condition": "terminal documents keep their H2 headings",
            "owner": "platform",
            "verification": "tests/test_common_form_tree.py",
            "review": "each release",
            "removal": "when no terminal guide remains",
            "authority_ref": "WS-ADR-0013",
            "statuses": ["retired"],
            "retained_sections": {
                "required": ["Overview"],
                "optional": [],
                "forbidden": [],
            },
        }
        # The complete former shape, which the retired contract admitted.
        self.assertIn(
            "REGISTRY_SCHEMA",
            rules_of(self.candidate(extensions=[extension(), retained])),
        )

    def test_bad_parent_is_refused(self) -> None:
        sections = guide_sections()
        sections[0]["children"][1]["parent_id"] = "g-procedure"
        self.assertIn("REGISTRY_FORM_PARENT", rules_of(self.candidate(sections)))

    def test_wrong_level_is_refused(self) -> None:
        sections = guide_sections()
        sections[0]["children"][0]["level"] = 2
        self.assertIn("REGISTRY_FORM_LEVEL", rules_of(self.candidate(sections)))
        sections = guide_sections()
        sections[1]["level"] = 3
        self.assertIn("REGISTRY_FORM_LEVEL", rules_of(self.candidate(sections)))

    def test_duplicate_or_unsorted_sibling_order_is_refused(self) -> None:
        sections = guide_sections()
        sections[0]["children"][1]["order"] = 1
        self.assertIn("REGISTRY_FORM_ORDER", rules_of(self.candidate(sections)))
        sections = guide_sections()
        sections[1]["order"] = 1
        self.assertIn("REGISTRY_FORM_ORDER", rules_of(self.candidate(sections)))
        sections = guide_sections()
        sections[0]["children"].reverse()
        self.assertIn("REGISTRY_FORM_ORDER", rules_of(self.candidate(sections)))

    def test_conditional_section_cannot_be_always(self) -> None:
        sections = guide_sections()
        sections[1]["children"][1]["condition"] = "always"
        self.assertIn("REGISTRY_FORM_CONDITION", rules_of(self.candidate(sections)))

    def test_duplicate_section_ids_and_sibling_titles_are_refused(self) -> None:
        sections = guide_sections()
        sections[1]["children"][0]["section_id"] = "g-purpose"
        self.assertIn("REGISTRY_FORM_SECTION", rules_of(self.candidate(sections)))
        sections = guide_sections()
        sections[0]["children"][1]["title"] = "Purpose"
        self.assertIn("REGISTRY_FORM_SECTION", rules_of(self.candidate(sections)))

    def test_legacy_h2_lists_beside_a_form_are_refused(self) -> None:
        raw = self.candidate()
        profile = next(item for item in raw["profiles"] if item["id"] == GUIDE[0])
        profile["sections"] = lists_of(required=["Overview"])
        self.assertIn("REGISTRY_FORM_LEGACY_LISTS", semantic_rules_of(raw))
        self.assertEqual(rules_of(raw), {"REGISTRY_SCHEMA"})
        raw = self.candidate()
        profile = next(item for item in raw["profiles"] if item["id"] == GUIDE[1])
        profile["sections"] = lists_of(forbidden=["Scratch"])
        self.assertIn("REGISTRY_FORM_LEGACY_LISTS", semantic_rules_of(raw))

    def test_duplicate_form_ids_are_refused(self) -> None:
        raw = self.candidate()
        raw["common_forms"]["forms"].append(
            copy.deepcopy(raw["common_forms"]["forms"][0])
        )
        self.assertIn("REGISTRY_FORM_DUPLICATE", rules_of(raw))

    def test_extension_without_an_owner_is_refused(self) -> None:
        for key in ("owner", "condition", "verification", "review", "removal"):
            item = extension()
            del item[key]
            with self.subTest(missing=key):
                self.assertIn(
                    "REGISTRY_SCHEMA", rules_of(self.candidate(extensions=[item]))
                )

    def test_extension_shape_and_parent_are_checked(self) -> None:
        for bad in (
            extension(parent_id="g-missing"),
            extension(parent_id="g-steps"),
            extension(title="Steps"),
        ):
            with self.subTest(extension=bad):
                self.assertIn(
                    "REGISTRY_FORM_EXTENSION",
                    rules_of(self.candidate(extensions=[bad])),
                )
        item = extension()
        del item["parent_id"]
        self.assertIn("REGISTRY_SCHEMA", rules_of(self.candidate(extensions=[item])))
        retained = extension(kind="retained_form")
        self.assertIn(
            "REGISTRY_SCHEMA", rules_of(self.candidate(extensions=[retained]))
        )
        twice = [extension(), extension(title="Other Notes")]
        self.assertIn(
            "REGISTRY_FORM_EXTENSION", rules_of(self.candidate(extensions=twice))
        )

    def test_unknown_roles_are_refused_by_the_schema(self) -> None:
        raw = self.candidate()
        raw["common_forms"]["forms"][0]["form_id"] = "release"
        self.assertIn("REGISTRY_SCHEMA", rules_of(raw))
        raw = load_raw()
        next(item for item in raw["profiles"] if item["id"] == GUIDE[0])[
            "document_role"
        ] = "release"
        self.assertIn("REGISTRY_SCHEMA", rules_of(raw))

    def test_agent_fields_stay_forbidden_everywhere(self) -> None:
        raw = load_raw()
        next(item for item in raw["profiles"] if item["id"] == GUIDE[0])["role"] = (
            "guide"
        )
        with self.assertRaisesRegex(AUTHORITY.AuthorityError, "STAGE99_AGENT_FIELD"):
            AUTHORITY.validate_registry_authority(raw)
        self.assertIn("REGISTRY_SCHEMA", rules_of(raw))
        raw = self.candidate()
        raw["common_forms"]["forms"][0]["skill"] = "docs"
        with self.assertRaisesRegex(AUTHORITY.AuthorityError, "STAGE99_AGENT_FIELD"):
            AUTHORITY.validate_registry_authority(raw)
        raw = self.candidate()
        raw["common_forms"]["forms"][0]["sections"][0]["roles"] = ["guide"]
        with self.assertRaisesRegex(AUTHORITY.AuthorityError, "STAGE99_AGENT_FIELD"):
            AUTHORITY.validate_registry_authority(raw)

    def test_authority_admits_the_profile_keys_and_requires_every_section(
        self,
    ) -> None:
        raw = self.candidate()
        AUTHORITY.validate_registry_authority(raw)
        profile = next(item for item in raw["profiles"] if item["id"] == GUIDE[1])
        profile["template_definition"] = {}
        AUTHORITY.validate_registry_authority(raw)
        profile["document_roles"] = "guide"
        with self.assertRaisesRegex(
            AUTHORITY.AuthorityError, "REGISTRY_PROFILE_FIELDS"
        ):
            AUTHORITY.validate_registry_authority(raw)
        raw = load_raw()
        raw["common_form"] = {}
        with self.assertRaisesRegex(AUTHORITY.AuthorityError, "REGISTRY_TOP_LEVEL"):
            AUTHORITY.validate_registry_authority(raw)
        del raw["common_form"]
        AUTHORITY.validate_registry_authority(raw)
        # Every top-level section is required; none may be left out.
        for section in (
            "common_forms",
            "frontmatter_keys",
            "frontmatter_dialect",
            "policy_rule_ids",
        ):
            with self.subTest(section=section):
                candidate = load_raw()
                del candidate[section]
                with self.assertRaisesRegex(
                    AUTHORITY.AuthorityError, "REGISTRY_TOP_LEVEL"
                ):
                    AUTHORITY.validate_registry_authority(candidate)
        raw = {**load_raw(), "frontmatter_key": {}}
        with self.assertRaisesRegex(AUTHORITY.AuthorityError, "REGISTRY_TOP_LEVEL"):
            AUTHORITY.validate_registry_authority(raw)

    def test_policy_roles_cannot_differ(self) -> None:
        for mutate in (
            lambda by_id: by_id["operation/policy"].update(document_role="guide"),
            lambda by_id: by_id["governance/rule"].pop("document_role"),
            lambda by_id: by_id["common/template-operation-policy"].update(
                document_role="runbook"
            ),
        ):
            raw = load_raw()
            mutate({profile["id"]: profile for profile in raw["profiles"]})
            self.assertIn("REGISTRY_POLICY_ROLE", rules_of(raw))
        raw = load_raw()
        a02b = {item for _, pair in A02B_FORMS for item in pair}
        for profile in raw["profiles"]:
            if profile["id"] not in FORM_PROFILES and profile["id"] not in a02b:
                # A local role's template holds a definition, which needs a role.
                profile.pop("document_role", None)
                profile.pop("template_definition", None)
        # Only the new rule fires; an authored, router or template profile
        # without a role has no form.
        self.assertEqual(rules_of(raw), {"REGISTRY_FORM_REQUIRED"})

    def test_template_twin_must_share_its_sources_role(self) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        REGISTRY_CHECK._assert_template_source_parity(registry)
        raw = self.candidate()
        profile_of(raw, GUIDE[1])["document_role"] = "runbook"
        # The moved template also lacks the runbook core table.
        self.assertEqual(rules_of(raw), {"REGISTRY_CORE_TABLE"})
        loaded = CONTRACTS._typed_registry_from_mapping(raw)
        with self.assertRaisesRegex(AssertionError, "template/source contract differs"):
            REGISTRY_CHECK._assert_template_source_parity(loaded)
        raw = self.candidate()
        twin = profile_of(raw, GUIDE[1])
        twin.pop("document_role")
        twin.pop("template_definition")
        self.assertEqual(rules_of(raw), {"REGISTRY_FORM_REQUIRED"})
        loaded = CONTRACTS._typed_registry_from_mapping(raw)
        with self.assertRaisesRegex(AssertionError, "template/source contract differs"):
            REGISTRY_CHECK._assert_template_source_parity(loaded)

    def test_twin_with_the_same_role_shares_the_form(self) -> None:
        loaded = CONTRACTS.validate_registry(ROOT, self.candidate())
        REGISTRY_CHECK._assert_template_source_parity(loaded)


class TemplateDefinitionTests(unittest.TestCase):
    def candidate(self, given: dict | None, *, on: str = GUIDE[1]) -> dict:
        raw = with_form(load_raw(), "guide", GUIDE, guide_sections(), definitions=False)
        if given is not None:
            next(item for item in raw["profiles"] if item["id"] == on)[
                "template_definition"
            ] = given
        return raw

    def test_complete_definition_on_a_template_profile_is_accepted(self) -> None:
        raw = self.candidate(definition())
        self.assertEqual(rules_of(raw), set())
        profile = {
            item.profile_id: item
            for item in CONTRACTS.validate_registry(ROOT, raw).profiles
        }[GUIDE[1]]
        self.assertEqual(
            profile.template_definition["purpose"], "Give authors the guide form."
        )

    def test_form_role_requires_a_definition_on_its_template_twin(self) -> None:
        self.assertIn("REGISTRY_TEMPLATE_DEFINITION", rules_of(self.candidate(None)))

    def test_definition_is_refused_off_template_profiles_or_without_a_role(
        self,
    ) -> None:
        self.assertIn(
            "REGISTRY_TEMPLATE_DEFINITION",
            rules_of(self.candidate(definition(), on=GUIDE[0])),
        )
        raw = load_raw()
        twin = next(
            item
            for item in raw["profiles"]
            if item["id"] == "common/template-governance-role"
        )
        # The template holds its definition; without a role it is refused.
        self.assertEqual(twin["document_role"], "governance-role")
        self.assertEqual(rules_of(raw), set())
        del twin["document_role"]
        self.assertIn("REGISTRY_TEMPLATE_DEFINITION", rules_of(raw))

    def test_named_paths_must_exist(self) -> None:
        raw = self.candidate(definition(consumer_paths=["scripts/missing.py"]))
        self.assertIn("REGISTRY_TEMPLATE_DEFINITION", rules_of(raw))

    def test_incomplete_definition_fails_the_schema(self) -> None:
        for key in (
            "contract_id",
            "contract_version",
            "purpose",
            "consumer_paths",
            "migration",
            "validation",
            "tables",
        ):
            incomplete = definition()
            del incomplete[key]
            with self.subTest(missing=key):
                self.assertIn("REGISTRY_SCHEMA", rules_of(self.candidate(incomplete)))
        self.assertIn(
            "REGISTRY_SCHEMA",
            rules_of(self.candidate(definition(role="Release"))),
        )


class GuideFormRegistryTests(unittest.TestCase):
    """The Guide form, its tables and their checks."""

    def test_the_repository_registry_is_valid(self) -> None:
        self.assertEqual(rules_of(load_raw()), set())

    def test_loaded_guide_heading_lists_equal_the_form_h2_titles(self) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        titles = tuple(title for title, _ in GUIDE_TREE)
        self.assertEqual(
            tuple(item.title for item in registry.common_forms[0].sections), titles
        )
        by_id = {profile.profile_id: profile for profile in registry.profiles}
        for profile_id in GUIDE:
            with self.subTest(profile=profile_id):
                headings = CONTRACTS.heading_contract(by_id[profile_id])
                self.assertEqual(headings.required, titles)
                self.assertEqual(headings.allowed, titles)
                self.assertFalse(headings.substantive_body)
                self.assertFalse(headings.ordered)

    def test_derived_required_list_skips_a_conditional_h2(self) -> None:
        sections = guide_sections()
        sections[1]["requiredness"] = "conditional"
        sections[1]["condition"] = "the guide has steps"
        profile = typed_profiles(with_form(load_raw(), "guide", GUIDE, sections))[
            GUIDE[0]
        ]
        self.assertEqual(
            CONTRACTS.heading_contract(profile).required,
            ("Overview", "Related Documents"),
        )
        self.assertEqual(
            CONTRACTS.heading_contract(profile).allowed,
            ("Overview", "Procedure", "Related Documents"),
        )

    def test_the_loader_types_the_tables_and_copies_them_to_the_source(self) -> None:
        registry = CONTRACTS.load_registry(ROOT)
        by_id = {profile.profile_id: profile for profile in registry.profiles}
        twin, source = by_id[GUIDE[1]], by_id[GUIDE[0]]
        self.assertEqual(source.tables, twin.tables)
        steps, lifecycle = twin.tables
        self.assertEqual(
            (steps.name, steps.section, steps.minimum_rows, steps.row_identity),
            ("Steps", "guide.steps", 0, "Step"),
        )
        self.assertEqual(
            [column.key for column in lifecycle.columns],
            list(GUIDE_TABLE_KEYS["Lifecycle Traceability"][1]),
        )
        self.assertTrue(all(column.required for column in steps.columns))
        with self.assertRaises(dataclasses.FrozenInstanceError):
            steps.name = "Other"  # type: ignore[misc]

    def test_body_section_must_be_a_required_h2_of_the_form(self) -> None:
        for bad in ("Related Documents", "Lifecycle Traceability", "Actions"):
            for profile_id in GUIDE:
                raw = load_raw()
                profile_of(raw, profile_id)["relationships"]["body_contract"][
                    "section"
                ] = bad
                with self.subTest(section=bad, profile=profile_id):
                    self.assertIn("REGISTRY_BODY_SECTION", rules_of(raw))

    def test_a_guide_profile_with_h2_lists_is_refused(self) -> None:
        for key in ("required", "optional", "forbidden"):
            for profile_id in GUIDE:
                raw = load_raw()
                profile_of(raw, profile_id)["sections"] = lists_of(
                    **{key: ["Verification"]}
                )
                with self.subTest(list=key, profile=profile_id):
                    self.assertIn("REGISTRY_FORM_LEGACY_LISTS", semantic_rules_of(raw))

    def test_a_table_section_must_be_a_form_section_or_extension(self) -> None:
        raw = load_raw()
        guide_tables(raw)[0]["section"] = "guide-missing"
        self.assertIn("REGISTRY_TABLE_SECTION", rules_of(raw))
        raw = load_raw()
        guide_tables(raw)[0]["section"] = "Actions"
        self.assertIn("REGISTRY_TABLE_SECTION", rules_of(raw))
        for accepted in ("guide.purpose", "guide.troubleshoot.1"):
            raw = unbind_guide(load_raw())
            guide_tables(raw)[0]["section"] = accepted
            with self.subTest(section=accepted):
                self.assertEqual(rules_of(raw), set())

    def test_a_table_needs_a_form_to_name_a_section(self) -> None:
        raw = load_raw()
        raw["common_forms"]["forms"] = []
        self.assertIn("REGISTRY_TABLE_SECTION", rules_of(raw))

    def test_column_keys_must_be_unique_and_name_the_row_identity(self) -> None:
        raw = load_raw()
        columns = guide_tables(raw)[0]["columns"]
        columns[2]["key"] = "Action"
        self.assertIn("REGISTRY_TABLE_COLUMNS", rules_of(raw))
        raw = load_raw()
        guide_tables(raw)[0]["row_identity"] = "Number"
        self.assertIn("REGISTRY_TABLE_COLUMNS", rules_of(raw))

    def test_the_body_contract_table_keeps_the_body_contract_columns(self) -> None:
        for mutate in (
            lambda keys: keys.reverse(),
            lambda keys: keys.__setitem__(2, "Surface"),
            lambda keys: keys.pop(),
            lambda keys: keys.append("Notes"),
        ):
            raw = load_raw()
            table = guide_tables(raw)[1]
            keys = [column["key"] for column in table["columns"]]
            mutate(keys)
            table["columns"] = [
                {"key": key, "meaning": "m", "data_type": "string", "required": True}
                for key in keys
            ]
            with self.subTest(keys=keys):
                self.assertIn("REGISTRY_TABLE_BODY_CONTRACT", rules_of(raw))

    def test_a_definition_without_tables_fails_the_schema(self) -> None:
        raw = load_raw()
        del profile_of(raw, GUIDE[1])["template_definition"]["tables"]
        self.assertIn("REGISTRY_SCHEMA", rules_of(raw))

    def test_the_table_schema_is_closed(self) -> None:
        def broken(change) -> dict:
            raw = load_raw()
            change(guide_tables(raw)[0])
            return raw

        for label, change in (
            ("extra table key", lambda t: t.update(extra=1)),
            ("extra column key", lambda t: t["columns"][0].update(extra=1)),
            ("column without required", lambda t: t["columns"][0].pop("required")),
            ("column without meaning", lambda t: t["columns"][0].pop("meaning")),
            ("no columns", lambda t: t.update(columns=[])),
            ("negative minimum", lambda t: t.update(minimum_rows=-1)),
            ("no row identity", lambda t: t.pop("row_identity")),
            ("no minimum rows", lambda t: t.pop("minimum_rows")),
        ):
            with self.subTest(label):
                self.assertIn("REGISTRY_SCHEMA", rules_of(broken(change)))


class HeadingScanBodyTests(unittest.TestCase):
    def test_bodies_follow_headings_and_flag_fenced_lines(self) -> None:
        scan = MARKDOWN.scan_headings(
            md(
                "# T",
                "## A",
                "text\n```\n### x\n```\n<!-- ### y -->\n> ### z",
                "### B",
                "body",
            )
        )
        self.assertEqual(scan.headings, ((1, "T"), (2, "A"), (3, "B")))
        self.assertEqual(len(scan.bodies), 3)
        self.assertEqual(
            scan.bodies[1],
            (
                ("", False),
                ("text", False),
                ("### x", True),
                ("", False),
                ("> ### z", False),
                ("", False),
            ),
        )
        self.assertEqual(scan.bodies[2], (("", False), ("body", False)))
        self.assertFalse(scan.unclosed_fence)


class HeadingTreeTests(unittest.TestCase):
    """The heading-tree checks on one temporary guide form."""

    @classmethod
    def setUpClass(cls) -> None:
        raw = with_form(
            load_raw(), "guide", GUIDE, guide_sections(), extensions=[extension()]
        )
        profiles = typed_profiles(raw)
        cls.profile = profiles[GUIDE[0]]
        cls.template = profiles[GUIDE[1]]

    def found(self, text: str, *, profile=None, status: str = "active") -> list[str]:
        diagnostics = MARKDOWN._body_diagnostics(
            GUIDE_PATH, profile or self.profile, text, status
        )
        return sorted(item.rule_id for item in diagnostics)

    def test_a_complete_document_passes(self) -> None:
        self.assertEqual(self.found(VALID), [])

    def test_a_missing_conditional_h3_passes_and_a_present_one_needs_content(
        self,
    ) -> None:
        self.assertNotIn("Rollback", VALID)
        with_rollback = VALID.replace(
            "## Related Documents",
            "### Rollback\n\nRestore the previous value.\n\n## Related Documents",
        )
        self.assertEqual(self.found(with_rollback), [])
        empty = VALID.replace(
            "## Related Documents", "### Rollback\n\n## Related Documents"
        )
        self.assertEqual(self.found(empty), ["BODY-SECTION-EMPTY"])

    def test_a_bare_childless_h2_fails_and_an_explained_one_passes(self) -> None:
        bare = VALID.replace(
            "- [Specification](spec.md)", "None is stated in this document."
        )
        self.assertEqual(self.found(bare), ["BODY-SECTION-BARE"])
        explained = VALID.replace(
            "- [Specification](spec.md)",
            "This guide has no related document; link one here when it exists.",
        )
        self.assertEqual(self.found(explained), [])
        self.assertEqual(self.found(bare, profile=self.template), [])

    def test_wrong_parent(self) -> None:
        text = md(
            H1,
            "## Overview",
            "### Purpose\n\nWhy.",
            "### Context\n\nWhere.",
            "### Steps\n\nRun it.",
            "## Procedure",
            "Do things.",
            *RELATED,
        )
        self.assertEqual(self.found(text), ["BODY-H3-PARENT", "BODY-H3-REQUIRED"])

    def test_an_h3_without_an_h2_above_has_no_parent(self) -> None:
        self.assertEqual(
            self.found(md(H1, "### Stray\n\nText.", *OVERVIEW, *PROCEDURE, *RELATED)),
            ["BODY-H3-PARENT"],
        )

    def test_unknown_h3(self) -> None:
        text = VALID.replace("## Procedure", "### Mystery\n\nText.\n\n## Procedure")
        self.assertEqual(self.found(text), ["BODY-H3-UNSUPPORTED"])

    def test_duplicate_h3(self) -> None:
        text = VALID.replace("## Procedure", "### Purpose\n\nAgain.\n\n## Procedure")
        self.assertEqual(self.found(text), ["BODY-H3-DUPLICATE"])

    def test_reordered_h3_siblings(self) -> None:
        text = md(
            H1,
            "## Overview",
            "### Context\n\nWhere.",
            "### Purpose\n\nWhy.",
            *PROCEDURE,
            *RELATED,
        )
        self.assertEqual(self.found(text), ["BODY-H3-ORDER"])

    def test_missing_required_h3_under_a_present_h2(self) -> None:
        text = md(H1, "## Overview", "### Purpose\n\nWhy.", *PROCEDURE, *RELATED)
        self.assertEqual(self.found(text), ["BODY-H3-REQUIRED"])

    def test_a_missing_h2_reports_only_the_h2(self) -> None:
        self.assertEqual(
            self.found(md(H1, *PROCEDURE, *RELATED)), ["BODY-HEADING-REQUIRED"]
        )

    def test_h2_level_checks_use_the_registry_tree(self) -> None:
        self.assertEqual(
            self.found(VALID + "\n## Extras\n\nText.\n"), ["BODY-HEADING-UNSUPPORTED"]
        )
        self.assertEqual(
            self.found(md(H1, *PROCEDURE, *OVERVIEW, *RELATED)), ["BODY-H2-ORDER"]
        )
        self.assertEqual(
            self.found(VALID + "\n" + md(*PROCEDURE)), ["BODY-H2-DUPLICATE"]
        )

    def test_empty_and_bare_placeholder_sections_fail(self) -> None:
        for body in (
            "",
            "N/A",
            "N/A.",
            "TBD",
            "pending",
            "&nbsp;",
            "**&#160;**",
            "| Key | Value |\n| --- | --- |\n| &nbsp; | &#160; |",
        ):
            text = VALID.replace("Name where the guide applies.", body)
            with self.subTest(body=body):
                self.assertEqual(self.found(text), ["BODY-SECTION-EMPTY"])

    def test_not_applicable_with_a_reason_passes(self) -> None:
        text = VALID.replace(
            "Name where the guide applies.", "N/A: the guide has no wider context."
        )
        self.assertEqual(self.found(text), [])

    def test_table_and_code_content_count(self) -> None:
        table = VALID.replace(
            "Name where the guide applies.", "| Key | Value |\n| --- | --- |\n| a | b |"
        )
        self.assertEqual(self.found(table), [])
        for code in (
            "```text\nkubectl get pods\n```",
            "```text\n&nbsp;\n```",
            "`&nbsp;`",
        ):
            with self.subTest(code=code):
                text = VALID.replace("Name where the guide applies.", code)
                self.assertEqual(self.found(text), [])

    def test_link_only_sections_may_consist_of_links_alone(self) -> None:
        self.assertEqual(self.found(VALID), [])
        plain = VALID.replace(
            "Explain why the guide exists.", "- [Specification](spec.md)"
        )
        self.assertEqual(self.found(plain), ["BODY-SECTION-EMPTY"])
        bare = VALID.replace("- [Specification](spec.md)", "")
        self.assertEqual(self.found(bare), ["BODY-SECTION-EMPTY"])

    def test_headings_in_fences_comments_and_quotes_are_not_headings(self) -> None:
        for fake in (
            "```markdown\n### Bogus\n```",
            "<!-- ### Bogus -->",
            "> ### Bogus",
            "~~~\n## Extras\n~~~",
        ):
            text = VALID.replace(
                "Run the command and read the output.", fake + "\n\nRun it."
            )
            with self.subTest(fake=fake):
                self.assertEqual(self.found(text), [])
        fenced_required = md(
            H1, *OVERVIEW, "## Procedure", "```markdown\n### Steps\n```", *RELATED
        )
        self.assertEqual(self.found(fenced_required), ["BODY-H3-REQUIRED"])

    def test_deeper_headings_belong_to_their_h3(self) -> None:
        text = VALID.replace(
            "Run the command and read the output.",
            "#### Detail\n\nRun the command.",
        )
        self.assertEqual(self.found(text), [])

    def test_registered_extension_h3_needs_its_parent(self) -> None:
        notes = "### Cluster Notes\n\nThis step differs on this cluster."
        under_procedure = VALID.replace(
            "## Related Documents", notes + "\n\n## Related Documents"
        )
        self.assertEqual(self.found(under_procedure), [])
        under_overview = VALID.replace("## Procedure", notes + "\n\n## Procedure")
        self.assertEqual(self.found(under_overview), ["BODY-H3-PARENT"])
        empty = VALID.replace(
            "## Related Documents", "### Cluster Notes\n\n## Related Documents"
        )
        self.assertEqual(self.found(empty), ["BODY-SECTION-EMPTY"])

    def test_a_template_form_keeps_structure_checks_but_not_the_empty_rule(
        self,
    ) -> None:
        placeholders = md(
            "# {{DOCUMENT_TITLE}}",
            "## Overview",
            "### Purpose\n\n[Describe the purpose.]",
            "### Context\n\n",
            *PROCEDURE,
            *RELATED,
        )
        self.assertEqual(self.found(placeholders, profile=self.template), [])
        broken = placeholders.replace(
            "### Steps\n\nRun the command and read the output.", ""
        )
        self.assertEqual(
            self.found(broken, profile=self.template), ["BODY-H3-REQUIRED"]
        )

    def test_the_h1_and_author_prompt_checks_still_apply(self) -> None:
        self.assertEqual(self.found(VALID.replace(H1 + "\n\n", "")), ["BODY-H1"])
        self.assertEqual(
            self.found(VALID.replace(H1, H1 + "\n\n# Second")), ["BODY-H1"]
        )
        prompt = VALID.replace(H1, H1 + "\n\n<!-- Author prompt: fill this in -->")
        self.assertEqual(self.found(prompt), ["BODY-AUTHOR-PROMPT"])
        self.assertEqual(self.found(VALID + "\n```\n"), ["BODY-FENCE-UNCLOSED"])

    def test_an_end_to_end_document_in_a_temporary_root(self) -> None:
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / GUIDE_PATH
            path.parent.mkdir(parents=True)
            path.write_text(VALID, encoding="utf-8")
            clean = MARKDOWN.validate_document(
                Path(root), GUIDE_PATH, self.profile, "strict"
            )
            path.write_text(
                VALID.replace("## Procedure", "### Mystery\n\nText.\n\n## Procedure"),
                encoding="utf-8",
            )
            broken = MARKDOWN.validate_document(
                Path(root), GUIDE_PATH, self.profile, "strict"
            )
        self.assertEqual(
            [i.rule_id for i in clean if i.rule_id.startswith("BODY-")],
            ["BODY-COMMON-ENVELOPE"],
        )
        self.assertIn("BODY-H3-UNSUPPORTED", [i.rule_id for i in broken])


class TableCheckTests(unittest.TestCase):
    """The document table check in isolation."""

    @classmethod
    def setUpClass(cls) -> None:
        raw = load_raw()
        cls.profile = typed_profiles(raw)[GUIDE[0]]
        guide_tables(raw)[0]["minimum_rows"] = 2
        profiles = typed_profiles(raw)
        cls.strict = profiles[GUIDE[0]]
        cls.template = profiles[GUIDE[1]]

    def found(self, body: str, profile=None) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._table_diagnostics(
                GUIDE_PATH, profile or self.profile, body
            )
        )

    def test_a_matching_table_passes(self) -> None:
        self.assertEqual(self.found(guide_body(STEPS)), [])

    def test_a_missing_optional_table_or_section_passes(self) -> None:
        self.assertEqual(self.found(guide_body("Run the command.")), [])
        self.assertEqual(self.found(md("# Guide", "## Procedure")), [])
        self.assertEqual(self.found(md("# Guide", "## Purpose")), [])

    def test_other_tables_in_the_section_are_ignored(self) -> None:
        self.assertEqual(self.found(guide_body(OTHER + "\n\n" + STEPS)), [])
        self.assertEqual(self.found(guide_body(OTHER)), [])
        # An ignored table never counts towards the minimum.
        self.assertEqual(
            self.found(guide_body(OTHER), self.strict), ["BODY-TABLE-ROWS"]
        )

    def test_a_reordered_missing_or_extra_column_fails(self) -> None:
        for header in (
            "| Step | Expected Result | Action | On Failure |",
            "| Action | Step | Expected Result | On Failure |",
            "| Step | Action | Expected Result |",
            "| Step | Action | Expected Result | On Failure | Note |",
            "| Step | Action | Check | On Failure |",
        ):
            cells = header.count("|") - 1
            body = f"{header}\n" + "| --- " * cells + "|\n" + "| 1 " * cells + "|"
            with self.subTest(header=header):
                self.assertEqual(self.found(guide_body(body)), ["BODY-TABLE-COLUMNS"])

    def test_every_identified_table_is_checked(self) -> None:
        wrong = "| Step | Action |\n| --- | --- |\n| 1 | Run |"
        body = STEPS + "\n\n" + wrong
        self.assertEqual(self.found(guide_body(body)), ["BODY-TABLE-COLUMNS"])

    def test_the_minimum_rows_count_every_identified_table_in_the_section(
        self,
    ) -> None:
        header_only = "| Step | Action | Expected Result | On Failure |\n| --- | --- | --- | --- |"
        self.assertEqual(
            self.found(guide_body(header_only), self.strict), ["BODY-TABLE-ROWS"]
        )
        self.assertEqual(
            self.found(guide_body(STEPS), self.strict), ["BODY-TABLE-ROWS"]
        )
        self.assertEqual(
            self.found(guide_body(STEPS + "\n| 2 | Run | Read | Stop |"), self.strict),
            [],
        )
        split = guide_body(STEPS + "\n\n#### Detail\n\n" + STEPS)
        self.assertEqual(self.found(split, self.strict), [])

    def test_a_table_in_another_section_is_not_looked_at(self) -> None:
        body = md(
            "# Guide",
            "## Procedure",
            "### Steps",
            "Run it.",
            "## Troubleshooting",
            "### Next Action",
            "| Step | Action |\n| --- | --- |\n| 1 | Run |",
        )
        self.assertEqual(self.found(body), [])
        self.assertEqual(self.found(body, self.strict), ["BODY-TABLE-ROWS"])

    def test_a_non_unique_section_heading_is_left_to_the_tree_check(self) -> None:
        # The core table belongs to the Procedure H2.
        body = guide_body(STEPS) + "\n## Procedure\n\n" + OTHER + "\n"
        self.assertEqual(self.found(body, self.strict), [])

    def test_the_body_contract_table_is_not_checked_twice(self) -> None:
        wrong = LIFECYCLE.replace("Operating surface", "Surface")
        body = guide_body(STEPS, "### Lifecycle Traceability\n\n" + wrong)
        self.assertEqual(self.found(body), [])
        self.assertEqual(
            sorted(
                item.rule_id
                for item in MARKDOWN._body_contract_diagnostics(
                    GUIDE_PATH, self.profile, body, "active", "registry"
                )
            ),
            ["BODY-CONTRACT-COLUMNS"],
        )

    def test_a_profile_without_tables_is_not_checked(self) -> None:
        role = typed_profiles(load_raw())["governance/role"]
        self.assertEqual(role.tables, ())
        self.assertEqual(self.found(guide_body(STEPS), role), [])

    def test_template_columns_are_checked_without_authored_row_minima(self) -> None:
        wrong = "| Step | Action |\n| --- | --- |\n| 1 | Run |"
        text = (
            "---\n"
            'title: "Guide"\nversion: "1.0.0"\ntype: "operation/guide"\n'
            'status: "active"\nowner: "platform"\nupdated: "2026-11-12"\n'
            'artifact_id: "GDE-9001"\n---\n\n' + guide_body(wrong)
        )

        def rules(profile) -> list[str]:
            return [
                item.rule_id
                for item in MARKDOWN.validate_document_text(
                    text, GUIDE_PATH, profile, "strict"
                )
                if item.rule_id.startswith("BODY-TABLE-")
            ]

        self.assertEqual(rules(self.profile), ["BODY-TABLE-COLUMNS"])
        self.assertEqual(rules(self.template), ["BODY-TABLE-COLUMNS"])
        self.assertEqual(rules(self.strict), ["BODY-TABLE-COLUMNS", "BODY-TABLE-ROWS"])
        self.assertEqual(
            rules(dataclasses.replace(self.strict, mode="template")),
            ["BODY-TABLE-COLUMNS"],
        )


class OptionalTrailingColumnTests(unittest.TestCase):
    """Optional columns may only trail the required ones."""

    @classmethod
    def raw_with_note(cls, required: bool = False) -> dict:
        # A core table refuses an appended column; the trailing-column rule is
        # a local table rule, read here on the unbound guide table.
        raw = unbind_guide(load_raw())
        columns = guide_tables(raw)[0]["columns"]
        columns.append(
            {"key": "Note", "meaning": "m", "data_type": "string", "required": required}
        )
        return raw

    @classmethod
    def setUpClass(cls) -> None:
        cls.profile = typed_profiles(cls.raw_with_note())[GUIDE[0]]

    def found(self, header: tuple[str, ...]) -> list[str]:
        cells = len(header)
        body = (
            "| "
            + " | ".join(header)
            + " |\n"
            + "| --- " * cells
            + "|\n"
            + "| x " * cells
            + "|"
        )
        return sorted(
            item.rule_id
            for item in MARKDOWN._table_diagnostics(
                GUIDE_PATH, self.profile, guide_body(body)
            )
        )

    def test_an_omitted_optional_trailing_column_passes(self) -> None:
        self.assertEqual(self.found(CORE_STEP_COLUMNS), [])

    def test_a_present_optional_trailing_column_passes(self) -> None:
        self.assertEqual(self.found((*CORE_STEP_COLUMNS, "Note")), [])

    def test_a_missing_required_column_fails(self) -> None:
        for header in (("Step", "Action", "Expected Result"), ("Step",)):
            with self.subTest(header=header):
                self.assertEqual(self.found(header), ["BODY-TABLE-COLUMNS"])

    def test_a_reordered_or_extra_column_still_fails(self) -> None:
        for header in (
            ("Step", "Action", "Expected Result", "Note"),
            ("Step", "Action", "Expected Result", "Note", "On Failure"),
            (*CORE_STEP_COLUMNS, "Note", "Extra"),
        ):
            with self.subTest(header=header):
                self.assertEqual(self.found(header), ["BODY-TABLE-COLUMNS"])

    def test_a_required_column_after_an_optional_one_is_refused(self) -> None:
        self.assertEqual(rules_of(self.raw_with_note()), set())
        raw = self.raw_with_note()
        columns = guide_tables(raw)[0]["columns"]
        columns[1]["required"] = False
        self.assertIn("REGISTRY_TABLE_COLUMNS", rules_of(raw))
        raw = self.raw_with_note(required=True)
        guide_tables(raw)[0]["columns"][2]["required"] = False
        self.assertIn("REGISTRY_TABLE_COLUMNS", rules_of(raw))


class RootReadmeFormTests(unittest.TestCase):
    """The Root README form and its table in the repository registry."""

    BODY = md(
        "# Project",
        *(
            f"{'## ' + title}\n\n" + "\n\n".join(f"### {h3}\n\nText." for h3 in h3s)
            for title, h3s in ROOT_FORM_TREE
        ),
    )

    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = CONTRACTS.load_registry(ROOT)
        cls.profile = {p.profile_id: p for p in cls.registry.profiles}[ROOT_FORM[0]]

    def tree(self, text: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._body_diagnostics(
                PurePosixPath("README.md"), self.profile, text
            )
        )

    def test_the_heading_lists_equal_the_form_h2_titles(self) -> None:
        titles = tuple(title for title, _ in ROOT_FORM_TREE)
        headings = CONTRACTS.heading_contract(self.profile)
        self.assertEqual(headings.required, titles)
        self.assertEqual(headings.allowed, titles)

    def test_a_complete_body_passes_the_tree_and_an_h4_is_allowed(self) -> None:
        self.assertEqual(self.tree(self.BODY), [])
        deeper = self.BODY.replace(
            "### Outcome\n\nText.",
            "### Outcome\n\nText.\n\n#### In Scope\n\nText.",
        )
        self.assertEqual(self.tree(deeper), [])

    def test_a_missing_h3_or_an_old_h2_fails_the_tree(self) -> None:
        self.assertIn(
            "BODY-H3-REQUIRED",
            self.tree(self.BODY.replace("### Current Paths", "#### Current Paths")),
        )
        self.assertNotEqual(self.tree(self.BODY + "\n## Structure\n\nText.\n"), [])

    def test_the_paths_table_is_read_anywhere_in_repository_map(self) -> None:
        def tables(home: str, header: str) -> list[str]:
            row = "| " + " | ".join("x" for _ in header.split("|")[1:-1]) + " |"
            delimiter = "|" + " --- |" * len(header.split("|")[1:-1])
            text = self.BODY.replace(home, f"{home}\n\n{header}\n{delimiter}\n{row}", 1)
            return sorted(
                item.rule_id
                for item in MARKDOWN._table_diagnostics(
                    PurePosixPath("README.md"), self.profile, text
                )
            )

        for home in ("### Current Paths\n\nText.", "### Owners\n\nText."):
            with self.subTest(home=home):
                self.assertEqual(tables(home, "| Path | Purpose |"), [])
                self.assertEqual(
                    tables(home, "| Path | Purpose | Owner |"), ["BODY-TABLE-COLUMNS"]
                )
        self.assertEqual(tables("### Help\n\nText.", "| Path | Purpose | Owner |"), [])

    def test_the_navigation_section_is_the_current_paths_h3(self) -> None:
        navigation = self.registry.readme_navigation.profiles[ROOT_FORM[0]]
        self.assertEqual(
            (navigation.section, navigation.complete), ("Current Paths", False)
        )


class StageReadmeFormTests(unittest.TestCase):
    """The Stage README form, its Index table and its navigation."""

    HOME = "### Paths\n\nText."
    HEADER = ("Path", "Purpose")
    BODY = md(
        "# Stage",
        *(
            f"{'## ' + title}\n\n" + "\n\n".join(f"### {h3}\n\nText." for h3 in h3s)
            for title, h3s in STAGE_FORM_TREE
        ),
    )

    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = CONTRACTS.load_registry(ROOT)
        cls.by_id = {p.profile_id: p for p in cls.registry.profiles}

    def tree(self, profile_id: str, text: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._body_diagnostics(
                PurePosixPath("docs/README.md"), self.by_id[profile_id], text
            )
        )

    def tables(self, profile_id: str, text: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._table_diagnostics(
                PurePosixPath("docs/README.md"), self.by_id[profile_id], text
            )
        )

    def with_table(self, *lines: str, home: str | None = None) -> str:
        home = home or self.HOME
        return self.BODY.replace(home, home + "\n\n" + "\n".join(lines), 1)

    def test_the_heading_lists_equal_the_form_h2_titles(self) -> None:
        titles = tuple(title for title, _ in STAGE_FORM_TREE)
        for profile_id in STAGE_FORM:
            with self.subTest(profile=profile_id):
                headings = CONTRACTS.heading_contract(self.by_id[profile_id])
                self.assertEqual(headings.required, titles)
                self.assertEqual(headings.allowed, titles)

    def test_a_complete_body_passes_and_an_old_h2_fails_the_tree(self) -> None:
        for profile_id in STAGE_FORM[::2]:
            with self.subTest(profile=profile_id):
                self.assertEqual(self.tree(profile_id, self.BODY), [])
                deeper = self.BODY.replace(
                    "### Owners\n\nText.",
                    "### Owners\n\nText.\n\n#### Matrix\n\nText.",
                )
                self.assertEqual(self.tree(profile_id, deeper), [])
                self.assertNotEqual(
                    self.tree(profile_id, self.BODY + "\n## Structure\n\nText.\n"), []
                )
                self.assertIn(
                    "BODY-H3-REQUIRED",
                    self.tree(
                        profile_id,
                        self.BODY.replace("### Paths", "#### Paths"),
                    ),
                )

    def test_the_index_table_accepts_its_registered_columns(self) -> None:
        for profile_id in STAGE_FORM[::2]:
            for header in (self.HEADER,):
                row = tuple("x" for _ in header)
                text = self.with_table(
                    "| " + " | ".join(header) + " |",
                    "| " + " | ".join("---" for _ in header) + " |",
                    "| " + " | ".join(row) + " |",
                )
                with self.subTest(profile=profile_id, header=header):
                    self.assertEqual(self.tables(profile_id, text), [])
            header_only = self.with_table("| Path | Purpose |", "| --- | --- |")
            with self.subTest(profile=profile_id, header="header only"):
                self.assertEqual(self.tables(profile_id, header_only), [])

    def test_a_reordered_missing_or_extra_column_fails(self) -> None:
        for profile_id in STAGE_FORM[::2]:
            for header in (
                ("Path",),
                ("Purpose", "Path"),
                (*self.HEADER, "Owner"),
            ):
                text = self.with_table(
                    "| " + " | ".join(header) + " |",
                    "| " + " | ".join("---" for _ in header) + " |",
                    "| " + " | ".join("x" for _ in header) + " |",
                )
                with self.subTest(profile=profile_id, header=header):
                    self.assertEqual(
                        self.tables(profile_id, text), ["BODY-TABLE-COLUMNS"]
                    )

    def test_the_table_is_read_in_its_core_h2_and_not_outside(self) -> None:
        # The core table belongs to Current Contents, so an Owners
        # table is read and a Usage table is not.
        inside = self.with_table("| Path |", "| --- |", "| a |", home="### Owners")
        wrong = self.with_table("| Path |", "| --- |", "| a |", home="### Entry Points")
        for profile_id in STAGE_FORM[::2]:
            with self.subTest(profile=profile_id):
                self.assertEqual(
                    self.tables(profile_id, inside), ["BODY-TABLE-COLUMNS"]
                )
                self.assertEqual(self.tables(profile_id, wrong), [])

    def test_the_navigation_section_is_the_paths_h3(self) -> None:
        for profile_id in STAGE_FORM[::2]:
            navigation = self.registry.readme_navigation.profiles[profile_id]
            with self.subTest(profile=profile_id):
                self.assertEqual(
                    (navigation.section, navigation.complete), ("Paths", True)
                )


class ServiceReadmeFormTests(unittest.TestCase):
    """The Service README form, its Commands table and navigation."""

    HOME = "### Readiness\n\nText."
    HEADER = ("Command", "Output")
    BODY = md(
        "# Service",
        *(
            f"{'## ' + title}\n\n" + "\n\n".join(f"### {h3}\n\nText." for h3 in h3s)
            for title, h3s in SERVICE_FORM_TREE
        ),
    )

    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = CONTRACTS.load_registry(ROOT)
        cls.by_id = {p.profile_id: p for p in cls.registry.profiles}

    def tree(self, profile_id: str, text: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._body_diagnostics(
                PurePosixPath("gitops/README.md"), self.by_id[profile_id], text
            )
        )

    def tables(self, profile_id: str, text: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._table_diagnostics(
                PurePosixPath("gitops/README.md"), self.by_id[profile_id], text
            )
        )

    def with_table(self, *lines: str, home: str | None = None) -> str:
        home = home or self.HOME
        return self.BODY.replace(home, home + "\n\n" + "\n".join(lines), 1)

    def test_the_heading_lists_equal_the_form_h2_titles(self) -> None:
        titles = tuple(title for title, _ in SERVICE_FORM_TREE)
        for profile_id in SERVICE_FORM:
            with self.subTest(profile=profile_id):
                headings = CONTRACTS.heading_contract(self.by_id[profile_id])
                self.assertEqual(headings.required, titles)
                self.assertEqual(headings.allowed, titles)

    def test_a_complete_body_passes_and_an_old_h2_fails_the_tree(self) -> None:
        for profile_id in SERVICE_FORM[::2]:
            with self.subTest(profile=profile_id):
                self.assertEqual(self.tree(profile_id, self.BODY), [])
                deeper = self.BODY.replace(
                    "### Purpose\n\nText.",
                    "### Purpose\n\nText.\n\n#### Matrix\n\nText.",
                )
                self.assertEqual(self.tree(profile_id, deeper), [])
                self.assertNotEqual(
                    self.tree(profile_id, self.BODY + "\n## Structure\n\nText.\n"), []
                )
                self.assertIn(
                    "BODY-H3-REQUIRED",
                    self.tree(
                        profile_id,
                        self.BODY.replace("### Readiness", "#### Readiness"),
                    ),
                )

    def test_the_commands_table_accepts_its_registered_columns(self) -> None:
        for profile_id in SERVICE_FORM[::2]:
            text = self.with_table(
                "| Command | Output |", "| --- | --- |", "| make test | ok |"
            )
            with self.subTest(profile=profile_id):
                self.assertEqual(self.tables(profile_id, text), [])
            header_only = self.with_table("| Command | Output |", "| --- | --- |")
            with self.subTest(profile=profile_id, header="header only"):
                self.assertEqual(self.tables(profile_id, header_only), [])

    def test_a_reordered_missing_or_extra_column_fails(self) -> None:
        for profile_id in SERVICE_FORM[::2]:
            for header in (
                ("Command",),
                ("Command", "Note", "Output"),
                (*self.HEADER, "Note"),
            ):
                text = self.with_table(
                    "| " + " | ".join(header) + " |",
                    "| " + " | ".join("---" for _ in header) + " |",
                    "| " + " | ".join("x" for _ in header) + " |",
                )
                with self.subTest(profile=profile_id, header=header):
                    self.assertEqual(
                        self.tables(profile_id, text), ["BODY-TABLE-COLUMNS"]
                    )

    def test_the_table_is_not_looked_at_outside_its_section(self) -> None:
        wrong = self.with_table(
            "| Command |", "| --- |", "| a |", home="### Selected Start"
        )
        for profile_id in SERVICE_FORM[::2]:
            with self.subTest(profile=profile_id):
                self.assertEqual(self.tables(profile_id, wrong), [])

    def test_the_interface_table_is_read_in_the_service_h2(self) -> None:
        header = "| Interface | Producer | Consumer | Contract | Failure |"
        delimiter = "| --- | --- | --- | --- | --- |"
        row = "| `api` | p | c | [contract](c.md) | f |"
        for profile_id in SERVICE_FORM[::2]:
            for home in ("### Interfaces\n\nText.", "### Purpose\n\nText."):
                with self.subTest(profile=profile_id, home=home):
                    ok = self.with_table(header, delimiter, row, home=home)
                    self.assertEqual(self.tables(profile_id, ok), [])
                    relabeled = self.with_table(
                        header.replace("Failure", "Failure mode"),
                        delimiter,
                        row,
                        home=home,
                    )
                    self.assertEqual(
                        self.tables(profile_id, relabeled), ["BODY-TABLE-COLUMNS"]
                    )
            # A document without an external interface renders no table.
            self.assertEqual(self.tables(profile_id, self.BODY), [])

    def test_the_navigation_section_is_the_purpose_h3(self) -> None:
        navigation = self.registry.readme_navigation.profiles[SERVICE_FORM[0]]
        self.assertEqual((navigation.section, navigation.complete), ("Purpose", False))
        self.assertNotIn(SERVICE_FORM[2], self.registry.readme_navigation.profiles)


class TableIteratorTests(unittest.TestCase):
    def test_only_root_rendered_tables_can_supply_form_evidence(self) -> None:
        hidden = "| Example |\n| --- |\n| Opaque |"
        visible = "| Outcome |\n| --- |\n| Observed |"
        for example in (
            f"<pre>\n{hidden}\n</pre>",
            f"<![CDATA[\n```\n{hidden}\n]]>",
            "\n".join("> " + line for line in hidden.splitlines()),
            "- Example\n\n" + "\n".join("  " + line for line in hidden.splitlines()),
        ):
            with self.subTest(example=example):
                text = example + "\n\n" + visible
                expected = (["Outcome"], [["Observed"]])
                self.assertEqual(list(MARKDOWN._visible_tables(text)), [expected])
                self.assertEqual(LINKS._first_visible_table(text), expected)

    def test_the_link_reader_uses_the_rendered_root_heading(self) -> None:
        text = "<pre>\n## Scope\nFake.\n</pre>\n\n## Scope\n\nActual.\n"
        expected = "\nActual."
        self.assertEqual(MARKDOWN._exact_heading_section(text, "## Scope"), expected)
        self.assertEqual(LINKS._exact_heading_section(text, "## Scope"), expected)

    def test_opaque_markup_does_not_hide_subsequent_author_prompts(self) -> None:
        text = "<pre>\n```\n</pre>\n\n<!-- Author prompt: fill this in -->\n"
        self.assertIn(
            "<!-- Author prompt: fill this in -->",
            MARKDOWN.text_outside_fenced_code(text),
        )

    def test_every_table_is_yielded_in_order(self) -> None:
        text = md(
            "| A | B |\n| --- | --- |\n| 1 | 2 |\n| 3 | 4 |",
            "text",
            "```\n| X | Y |\n| - | - |\n```",
            "| C |\n| :---: |",
        )
        self.assertEqual(
            list(MARKDOWN._visible_tables(text)),
            [(["A", "B"], [["1", "2"], ["3", "4"]]), (["C"], [])],
        )
        self.assertEqual(
            MARKDOWN._first_visible_table(text),
            (["A", "B"], [["1", "2"], ["3", "4"]]),
        )
        self.assertIsNone(MARKDOWN._first_visible_table("no table here"))


if __name__ == "__main__":
    unittest.main()
