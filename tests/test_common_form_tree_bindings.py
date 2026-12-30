"""Template record, spec/plan/task form, and core role binding tests."""

from __future__ import annotations

from pathlib import PurePosixPath
import copy
import dataclasses
import json
import re
import unittest

from tests.common_form_tree_support import (
    ARCHITECTURE_INTERFACE_COLUMNS,
    AUDIT,
    AUDIT_FINDINGS,
    AUTHORITY,
    COMMON_RECORD_ROLES,
    CONTRACTS,
    CORE_ACTION_COLUMNS,
    CORE_CHECK_COLUMNS,
    CORE_STEP_COLUMNS,
    CORE_WORK_UNIT_COLUMNS,
    DATA_REFERENCE,
    DATA_REFERENCE_SCHEMA,
    ENVELOPE_MERGED_ROLES,
    GUIDE,
    GUIDE_PATH,
    HEADINGS_EXTENSION,
    INCIDENT,
    LINKS,
    MARKDOWN,
    PACK_CLOSURES,
    PACK_FORM,
    PLAN_FORM,
    PLAN_FORM_EXTENSIONS,
    PLAN_FORM_TABLE_KEYS,
    PLAN_FORM_TREE,
    POLICY_GOVERNANCE,
    POLICY_OPERATIONS,
    POLICY_RULES_COLUMNS,
    POSTMORTEM,
    REGISTRY_CHECK,
    REQUIREMENT,
    REQUIREMENT_COLUMNS,
    ROOT,
    RUNBOOK,
    RUNBOOK_BODY,
    RUNBOOK_PATH,
    RUNBOOK_STEPS,
    SDLC_TASK_FORM,
    SDLC_TASK_FORM_EXTENSIONS,
    SDLC_TASK_FORM_TABLE_KEYS,
    SDLC_TASK_FORM_TREE,
    SPEC_FORM,
    SPEC_FORM_EXTENSIONS,
    SPEC_FORM_TABLE_KEYS,
    SPEC_FORM_TREE,
    core_bound_guide,
    current_rules,
    form_headings,
    guide_body,
    guide_tables,
    has_common_envelope,
    lists_of,
    load_raw,
    md,
    payload_markdown,
    profile_of,
    record_errors,
    record_schema,
    rules_of,
    semantic_rules_of,
    typed_profiles,
    unbind_guide,
    repository_registry,
)


class TemplateRecordTests(unittest.TestCase):
    """VAL-TDREC-001: a record per template, derived from its owners."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = load_raw()
        cls.forms = {item["form_id"]: item for item in cls.raw["common_forms"]["forms"]}
        cls.profiles = {item["id"]: item for item in cls.raw["profiles"]}
        cls.templates = [
            item
            for item in cls.raw["profiles"]
            if item["mode"] == "template" and "template_definition" in item
        ]
        cls.records = {
            item["id"]: CONTRACTS.template_definition_record(cls.raw, item["id"])
            for item in cls.templates
        }

    def tolerated(self, profile: dict, errors: list) -> list:
        """The findings left once the one tolerated `headings` finding is dropped."""

        if profile["document_role"] in self.forms:
            return errors
        return [
            error
            for error in errors
            if not (error.validator == "minItems" and list(error.path) == ["headings"])
        ]

    def test_the_record_fields_follow_the_required_list_of_the_schema(
        self,
    ) -> None:
        self.assertEqual(
            list(CONTRACTS.TEMPLATE_RECORD_FIELDS), record_schema()["required"]
        )

    def test_current_registry_exposes_the_normalized_template_record(self) -> None:
        registry = repository_registry()
        profile_id = "common/template-readme-research-pack"
        profile = next(p for p in registry.profiles if p.profile_id == profile_id)
        self.assertEqual(profile.template_definition, self.records[profile_id])
        closure = next(
            section
            for section in profile.template_definition["headings"]
            if section["title"] == PACK_CLOSURES[PACK_FORM[0]]
        )
        self.assertEqual(
            closure["applicability"],
            {"source_profile_ids": [PACK_FORM[0]], "required": True},
        )

    def test_every_template_with_a_definition_has_a_valid_record(
        self,
    ) -> None:
        self.assertTrue(self.templates)
        for profile in self.templates:
            with self.subTest(template=profile["id"]):
                record = self.records[profile["id"]]
                self.assertEqual(list(record), record_schema()["required"])
                self.assertEqual(self.tolerated(profile, record_errors(record)), [])

    def test_the_record_is_derived_from_the_profile_and_form(self) -> None:
        for profile in self.templates:
            with self.subTest(template=profile["id"]):
                record = self.records[profile["id"]]
                definition = profile["template_definition"]
                self.assertEqual(record["template_id"], profile["id"])
                self.assertEqual(record["role"], profile["document_role"])
                for key in (
                    "contract_id",
                    "contract_version",
                    "purpose",
                    "responsibility",
                    "non_goals",
                    "policy_refs",
                    "vocabulary_refs",
                    "applicability",
                    "consumer_paths",
                    "validation",
                    "migration",
                ):
                    self.assertEqual(record[key], definition[key])
                # The record keeps its own table fields; a core table's
                # binding stays in the registry.
                self.assertEqual(
                    record["tables"],
                    [
                        {
                            "name": table["name"],
                            "section": table["section"],
                            "columns": [
                                {
                                    key: column[key]
                                    for key in (
                                        "key",
                                        "meaning",
                                        "data_type",
                                        "required",
                                    )
                                }
                                for column in table["columns"]
                            ],
                            "minimum_rows": table["minimum_rows"],
                            "row_identity": table["row_identity"],
                        }
                        for table in definition["tables"]
                    ],
                )
                form = self.forms.get(profile["document_role"])
                self.assertEqual(
                    record["headings"],
                    []
                    if form is None
                    else [form_headings(item) for item in form["sections"]],
                )
                source = self.profiles[
                    profile["relationships"]["source_profile_ids"][0]
                ]
                lists = source["frontmatter"]
                listed = (
                    []
                    if lists["mode"] == "absent"
                    else [*lists["required"], *lists["optional"], *lists["forbidden"]]
                )
                self.assertEqual([item["name"] for item in record["metadata"]], listed)

    def test_the_templates_of_one_role_share_headings_extensions_and_version(
        self,
    ) -> None:
        by_role: dict[str, list[dict]] = {}
        for profile in self.templates:
            by_role.setdefault(profile["document_role"], []).append(
                self.records[profile["id"]]
            )
        self.assertGreater(len(by_role), 1)
        for role, records in by_role.items():
            for key in ("headings", "extensions", "contract_id", "contract_version"):
                with self.subTest(role=role, key=key):
                    self.assertEqual(
                        len(
                            {json.dumps(item[key], sort_keys=True) for item in records}
                        ),
                        1,
                    )

    def test_the_contract_fields_name_the_contract_of_its_role(self) -> None:
        common = self.raw["common_forms"]
        for profile in self.templates:
            role = profile["document_role"]
            expected = (
                (common["contract_id"], common["version"])
                if role in COMMON_RECORD_ROLES
                else (
                    "STAGE99-LOCAL-FORM-1",
                    # The decision forms merged their Alternatives table in 3.0.0.
                    "3.0.0"
                    if role in ENVELOPE_MERGED_ROLES
                    or role.endswith("architecture-decision")
                    # A rule level row may name a range of rules since 2.1.0.
                    else "2.1.0"
                    if role
                    in ("workspace-quality-standard", "workspace-process-policy")
                    else "2.0.0",
                )
            )
            definition = profile["template_definition"]
            with self.subTest(template=profile["id"]):
                self.assertEqual(
                    (definition["contract_id"], definition["contract_version"]),
                    expected,
                )

    def test_every_template_carries_a_definition_since_the_task_form(self) -> None:
        # Every SDLC template, the Task included, has a definition, so no
        # template is left without one and the record is derived for each.
        without = [
            item
            for item in self.raw["profiles"]
            if item["mode"] == "template" and "template_definition" not in item
        ]
        self.assertEqual(without, [])
        for profile in self.templates:
            with self.subTest(template=profile["id"]):
                self.assertIsInstance(
                    CONTRACTS.template_definition_record(self.raw, profile["id"]),
                    dict,
                )
        self.assertIn(SDLC_TASK_FORM[1], {item["id"] for item in self.templates})

    def test_the_function_refuses_a_profile_that_is_not_a_template(self) -> None:
        for profile_id in ("operation/guide", "no/such-profile"):
            with self.subTest(profile=profile_id):
                with self.assertRaises(ValueError):
                    CONTRACTS.template_definition_record(self.raw, profile_id)

    def test_the_function_reads_the_mapping_only_and_is_repeatable(self) -> None:
        raw = copy.deepcopy(self.raw)
        first = CONTRACTS.template_definition_record(raw, GUIDE[1])
        self.assertEqual(raw, self.raw)
        self.assertEqual(first, CONTRACTS.template_definition_record(raw, GUIDE[1]))

    def test_relationships_hold_one_sentence_per_relation_naming_the_profile(
        self,
    ) -> None:
        contract = self.raw["relationship_contract"]
        for profile in self.templates:
            source = profile["relationships"]["source_profile_ids"][0]
            named = [
                item["id"]
                for item in contract["relations"]
                if {profile["id"], source}
                & {*item["source_profile_ids"], *item["target_profile_ids"]}
            ]
            sentences = self.records[profile["id"]]["relationships"]
            with self.subTest(template=profile["id"]):
                self.assertEqual(len(sentences), len(named))
                for relation in named:
                    self.assertEqual(
                        sum(f"Relation {relation} " in item for item in sentences), 1
                    )
                for relation in ("policy-authority", "consumer-impact"):
                    self.assertIn(relation, named)

    def test_the_lifecycle_sentence_names_the_family_or_says_there_is_none(
        self,
    ) -> None:
        guide = self.records[GUIDE[1]]["lifecycle"]
        self.assertIn("governance-operations", guide)
        self.assertIn("draft", guide)
        readme = self.records["common/template-readme-repository"]["lifecycle"]
        self.assertIn("binds no lifecycle domain", readme)

    def test_the_language_sentence_reads_the_document_language_contract(
        self,
    ) -> None:
        self.assertIn("korean-first", self.records[GUIDE[1]]["language"])
        native = self.records["common/template-exception-provider-native-metadata"]
        self.assertIn("english-only", native["language"])
        self.assertIn(
            self.forms["guide"]["language_rule"], self.records[GUIDE[1]]["language"]
        )

    def test_the_extensions_come_from_the_form_or_the_headings_extension(
        self,
    ) -> None:
        runbook = self.records[RUNBOOK[1]]["extensions"]
        form = self.forms["runbook"]["extensions"]
        self.assertTrue(form)
        self.assertEqual(len(runbook), len(form))
        for item, stored in zip(runbook, form, strict=True):
            self.assertEqual(item["condition"], stored["condition"])
            self.assertEqual(item["owner"], stored["owner"])
            self.assertIn(stored["id"], item["delta"])
            self.assertIn(stored["kind"], item["delta"])
            self.assertEqual(item["validation"], stored["verification"])
            self.assertIn(stored["review"], item["expiry_or_review"])
            self.assertIn(stored["removal"], item["expiry_or_review"])
        for profile in self.templates:
            if profile["document_role"] == "provider-native":
                stored = profile["template_definition"]["headings_extension"]
                (item,) = self.records[profile["id"]]["extensions"]
                self.assertIn("empty_headings", item["delta"])
                self.assertIn(stored["id"], item["delta"])

    def test_the_provider_native_templates_carry_the_complete_extension(self) -> None:
        native = [
            item
            for item in self.templates
            if item["document_role"] == "provider-native"
        ]
        self.assertEqual(len(native), 3)
        for profile in native:
            with self.subTest(template=profile["id"]):
                stored = profile["template_definition"]["headings_extension"]
                self.assertEqual(set(stored), set(HEADINGS_EXTENSION))
                self.assertEqual(stored["id"], HEADINGS_EXTENSION["id"])
                self.assertTrue(all(value.strip() for value in stored.values()))
        for profile in self.templates:
            if profile["document_role"] != "provider-native":
                self.assertNotIn("headings_extension", profile["template_definition"])

    def test_the_repository_registry_passes_both_registry_rules(self) -> None:
        self.assertEqual(current_rules(self.raw), set())
        self.assertEqual(rules_of(self.raw), set())


class TemplateRecordRuleTests(unittest.TestCase):
    """VAL-TDREC-001: REGISTRY_TEMPLATE_RECORD and REGISTRY_TEMPLATE_EXTENSION refuse."""

    NATIVE = "common/template-exception-provider-native-metadata"
    NATIVES = (
        NATIVE,
        "common/template-exception-provider-native-command",
        "common/template-exception-provider-native-codex",
    )

    def definition(self, raw: dict, profile_id: str) -> dict:
        return profile_of(raw, profile_id)["template_definition"]

    def test_a_definition_without_contract_version_fails_the_schema(self) -> None:
        raw = load_raw()
        del self.definition(raw, GUIDE[1])["contract_version"]
        self.assertIn("REGISTRY_SCHEMA", rules_of(raw))

    def test_definition_and_record_require_distinct_contract_fields(self) -> None:
        raw = load_raw()
        stored = self.definition(raw, GUIDE[1])
        self.assertEqual(stored["contract_id"], "COMMON-DOC-FORM-1")
        self.assertEqual(stored["contract_version"], "2.0.0")
        record = CONTRACTS.template_definition_record(raw, GUIDE[1])
        self.assertEqual(record["contract_id"], stored["contract_id"])
        self.assertEqual(record["contract_version"], stored["contract_version"])
        for invalid in (
            "COMMON-DOC-FORM-1/1.0.0",
            "1.0.0-rc.1",
            "1.0.0+local",
            "1.0.0\n",
        ):
            with self.subTest(version=invalid):
                self.assertTrue(record_errors({**record, "contract_version": invalid}))
        del stored["contract_id"]
        self.assertIn("REGISTRY_SCHEMA", rules_of(raw))

    def test_a_common_value_that_differs_from_the_common_form_version_fails(
        self,
    ) -> None:
        raw = load_raw()
        self.definition(raw, GUIDE[1])["contract_version"] = "9.9.9"
        self.assertIn("REGISTRY_TEMPLATE_RECORD", current_rules(raw))

    def test_a_common_value_on_a_role_without_a_form_fails(self) -> None:
        raw = load_raw()
        for profile_id in self.NATIVES:
            self.definition(raw, profile_id)["contract_id"] = "COMMON-DOC-FORM-1"
        self.assertIn("REGISTRY_TEMPLATE_RECORD", current_rules(raw))

    def test_a_value_outside_the_grammar_fails(self) -> None:
        invalid = {
            "contract_id": (
                "common-doc-form-1",
                "COMMON-DOC-FORM-1/1.0.0",
                "STAGE99-LOCAL-FORM-1\n",
            ),
            "contract_version": (
                "1.0",
                "v1.0.0",
                "01.0.0",
                "１.0.0",
                "1.0.0\n",
                "1.0.0-rc.1",
                "1.0.0+build",
            ),
        }
        for field, values in invalid.items():
            for value in values:
                raw = load_raw()
                self.definition(raw, "common/template-governance-prompt")[field] = value
                with self.subTest(field=field, value=value):
                    self.assertIn("REGISTRY_TEMPLATE_RECORD", current_rules(raw))
                    self.assertIn("REGISTRY_SCHEMA", rules_of(raw))

    def test_two_values_on_one_role_fail(self) -> None:
        raw = load_raw()
        self.definition(raw, "common/template-readme-stage-index")["contract_id"] = (
            "STAGE99-LOCAL-FORM-1"
        )
        self.assertIn("REGISTRY_TEMPLATE_RECORD", current_rules(raw))

    def test_a_record_with_a_missing_added_or_wrong_field_fails_the_schema(
        self,
    ) -> None:
        good = CONTRACTS.template_definition_record(load_raw(), GUIDE[1])
        self.assertEqual(record_errors(good), [])

        def h3(record: dict) -> dict:
            return next(
                child for item in record["headings"] for child in item["children"]
            )

        cases = {
            "missing field": lambda r: r.pop("language"),
            "added field": lambda r: r.update(extra="x"),
            "Release role": lambda r: r.update(role="Release"),
            "H3 with children": lambda r: h3(r)["children"].append(
                copy.deepcopy(h3(r))
            ),
            "H2 with a parent": lambda r: r["headings"][0].update(parent_id="x"),
            "empty headings": lambda r: r.update(headings=[]),
        }
        for name, change in cases.items():
            record = copy.deepcopy(good)
            change(record)
            with self.subTest(case=name):
                self.assertTrue(record_errors(record))

    def test_an_empty_headings_list_on_a_role_with_a_form_fails(self) -> None:
        raw = load_raw()
        for item in raw["common_forms"]["forms"]:
            if item["form_id"] == "guide":
                item["sections"] = []
        self.assertIn("REGISTRY_TEMPLATE_RECORD", current_rules(raw))

    def test_a_provider_native_definition_needs_its_complete_extension(self) -> None:
        raw = load_raw()
        del self.definition(raw, self.NATIVE)["headings_extension"]
        found = current_rules(raw)
        self.assertIn("REGISTRY_TEMPLATE_EXTENSION", found)
        self.assertIn("REGISTRY_TEMPLATE_RECORD", found)

    def test_each_malformed_extension_fails(self) -> None:
        cases = {
            "missing field": lambda e: e.pop("review"),
            "empty field": lambda e: e.update(removal=""),
            "whitespace field": lambda e: e.update(condition="   \t"),
            "non-text field": lambda e: e.update(verification=["x"]),
            "extra key": lambda e: e.update(note="x"),
            "wrong id": lambda e: e.update(id="other"),
            "unregistered owner": lambda e: e.update(owner="nobody"),
        }
        for name, change in cases.items():
            raw = load_raw()
            change(self.definition(raw, self.NATIVE)["headings_extension"])
            with self.subTest(case=name):
                self.assertIn("REGISTRY_TEMPLATE_EXTENSION", current_rules(raw))

    def test_the_owner_set_is_read_from_the_registry(self) -> None:
        raw = load_raw()
        self.assertEqual(current_rules(raw), set())
        extension = self.definition(raw, self.NATIVE)["headings_extension"]
        self.assertEqual(extension["owner"], "platform")
        extension["owner"] = raw["shared_contract"]["owner"]
        self.assertEqual(current_rules(raw), set())
        extension["owner"] = "newowner"
        self.assertIn("REGISTRY_TEMPLATE_EXTENSION", current_rules(raw))
        next(
            item for form in raw["common_forms"]["forms"] for item in form["extensions"]
        )["owner"] = "newowner"
        self.assertEqual(current_rules(raw), set())

    def test_a_record_on_a_role_with_a_form_fails(self) -> None:
        raw = load_raw()
        self.definition(raw, GUIDE[1])["headings_extension"] = dict(HEADINGS_EXTENSION)
        self.assertIn("REGISTRY_TEMPLATE_EXTENSION", current_rules(raw))

    def test_a_record_off_the_provider_native_role_fails(self) -> None:
        raw = load_raw()
        raw["common_forms"]["forms"] = [
            item
            for item in raw["common_forms"]["forms"]
            if item["form_id"] != "vocabulary"
        ]
        self.definition(raw, "common/template-governance-vocabulary")[
            "headings_extension"
        ] = dict(HEADINGS_EXTENSION)
        self.assertIn("REGISTRY_TEMPLATE_EXTENSION", current_rules(raw))

    def test_a_complete_record_does_not_hide_another_schema_finding(self) -> None:
        raw = load_raw()
        self.definition(raw, self.NATIVE)["non_goals"] = []
        found = current_rules(raw)
        self.assertIn("REGISTRY_TEMPLATE_RECORD", found)
        self.assertNotIn("REGISTRY_TEMPLATE_EXTENSION", found)


SPEC_PATH = PurePosixPath("docs/03.specs/0900-form-fixture/spec.md")
PLAN_PATH = PurePosixPath("docs/03.specs/0900-form-fixture/plan.md")


def form_table(header: tuple[str, ...], *, rows: int = 1) -> str:
    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join("---" for _ in header) + " |",
    ]
    for number in range(rows):
        lines.append("| " + " | ".join(f"{key} {number}" for key in header) + " |")
    return "\n".join(lines)


def spec_form_body(*, header: tuple[str, ...] | None = None) -> str:
    keys = SPEC_FORM_TABLE_KEYS
    blocks = ["# Spec title"]
    for h2, children in SPEC_FORM_TREE:
        blocks.append(f"## {h2}")
        for h3 in children:
            text = f"The {h3} of the change."
            if h3 == "Criteria":
                text += "\n\n" + form_table(header or keys["Criteria"][1])
            blocks.append(f"### {h3}\n\n{text}")
    blocks.append(
        "### Lifecycle Traceability\n\n" + form_table(keys["Lifecycle Traceability"][1])
    )
    return md(*blocks)


def plan_form_body(*, constraints_first: bool = False) -> str:
    keys = PLAN_FORM_TABLE_KEYS
    blocks = ["# Plan title"]
    for h2, children in PLAN_FORM_TREE:
        blocks.append(f"## {h2}")
        for h3 in children:
            text = f"The {h3} of the work."
            if h3 == "Constraints":
                text += "\n\n#### Global Constraints\n\nKeep the Spec constraints."
            if h3 == "Work Units":
                text += "\n\n" + form_table(keys["Work Breakdown"][1])
            if h3 == "Durable Owners":
                text += "\n\n" + form_table(keys["Promotion"][1])
            blocks.append(f"### {h3}\n\n{text}")
    return md(*blocks)


class SpecPlanFormTests(unittest.TestCase):
    """The Spec and Plan forms, extension and tables."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = load_raw()
        cls.registry = repository_registry()
        cls.profiles = {p.profile_id: p for p in cls.registry.profiles}

    def tree(self, path: PurePosixPath, profile_id: str, text: str) -> list[str]:
        return sorted(
            item.rule_id
            for item in MARKDOWN._body_diagnostics(
                path, self.profiles[profile_id], text, "active"
            )
        )

    def test_each_form_has_the_common_sections_all_required_and_no_link_only(
        self,
    ) -> None:
        for form_id, tree, extensions in (
            ("spec", SPEC_FORM_TREE, SPEC_FORM_EXTENSIONS),
            ("plan", PLAN_FORM_TREE, PLAN_FORM_EXTENSIONS),
        ):
            with self.subTest(form=form_id):
                form = next(
                    f for f in self.registry.common_forms if f.form_id == form_id
                )
                self.assertEqual(
                    [
                        (s.title, tuple(c.title for c in s.children))
                        for s in form.sections
                    ],
                    list(tree),
                )
                every = [n for s in form.sections for n in (s, *s.children)]
                self.assertEqual(
                    [n.title for n in every if n.requiredness != "required"], []
                )
                self.assertFalse(any(n.link_only for n in every))
                self.assertEqual(
                    [(e.extension_id, e.parent_id, e.title) for e in form.extensions],
                    [(e["id"], e.get("parent_id"), e.get("title")) for e in extensions],
                )
        self.assertEqual(
            self.registry.schema_version.split(".")[0], str(AUTHORITY.REGISTRY_MAJOR)
        )

    def test_the_four_profiles_carry_no_h2_list_and_the_moved_body_contracts(
        self,
    ) -> None:
        for profile_id, section, heading, columns in (
            (
                "sdlc/spec",
                "Acceptance Criteria",
                "Lifecycle Traceability",
                SPEC_FORM_TABLE_KEYS["Lifecycle Traceability"][1],
            ),
            (
                "common/template-sdlc-spec",
                "Acceptance Criteria",
                "Lifecycle Traceability",
                SPEC_FORM_TABLE_KEYS["Lifecycle Traceability"][1],
            ),
            (
                "sdlc/plan",
                "Work Breakdown",
                "Work Units",
                PLAN_FORM_TABLE_KEYS["Work Breakdown"][1],
            ),
            (
                "common/template-sdlc-plan",
                "Work Breakdown",
                "Work Units",
                PLAN_FORM_TABLE_KEYS["Work Breakdown"][1],
            ),
        ):
            with self.subTest(profile=profile_id):
                raw = next(p for p in self.raw["profiles"] if p["id"] == profile_id)
                self.assertNotIn("sections", raw)
                contract = raw["relationships"]["body_contract"]
                self.assertEqual(contract["section"], section)
                self.assertEqual(contract["table_heading"], heading)
                self.assertEqual(contract["required_columns"], list(columns))
        for profile_id in SPEC_FORM:
            contract = next(p for p in self.raw["profiles"] if p["id"] == profile_id)[
                "relationships"
            ]["body_contract"]
            self.assertEqual(contract["target_link_column"], "Architecture")
            self.assertEqual(
                contract["allowed_target_profile_ids"],
                [
                    "workspace/architecture-description",
                    "workspace/architecture-decision",
                    "product/architecture-description",
                    "product/architecture-decision",
                ],
            )
            self.assertTrue(contract["allow_explicit_exclusion"])

    def test_the_tables_are_recorded_on_the_twin_and_copied_to_the_source(self) -> None:
        for pair, expected in (
            (SPEC_FORM, SPEC_FORM_TABLE_KEYS),
            (PLAN_FORM, PLAN_FORM_TABLE_KEYS),
        ):
            twin, source = (self.profiles[i] for i in reversed(pair))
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
                expected,
            )
            self.assertTrue(all(c.required for t in twin.tables for c in t.columns))

    def test_the_registry_is_valid_and_each_twin_names_the_form_version(self) -> None:
        self.assertEqual(rules_of(self.raw), set())
        REGISTRY_CHECK._assert_template_source_parity(self.registry)
        for twin in (SPEC_FORM[1], PLAN_FORM[1]):
            with self.subTest(twin=twin):
                definition_ = self.profiles[twin].template_definition
                self.assertEqual(definition_["contract_id"], "COMMON-DOC-FORM-1")
                self.assertEqual(definition_["contract_version"], "2.0.0")
                record = CONTRACTS.template_definition_record(self.raw, twin)
                self.assertEqual(record["contract_id"], definition_["contract_id"])
                self.assertEqual(
                    record["contract_version"], definition_["contract_version"]
                )
                for path in definition_["consumer_paths"]:
                    self.assertTrue((ROOT / path).is_file(), path)
                self.assertIn(
                    "tests/test_common_form_tree.py", definition_["consumer_paths"]
                )

    def test_a_complete_document_passes_the_tree_and_a_previous_h2_fails(self) -> None:
        self.assertEqual(self.tree(SPEC_PATH, "sdlc/spec", spec_form_body()), [])
        self.assertEqual(self.tree(PLAN_PATH, "sdlc/plan", plan_form_body()), [])
        old_spec = spec_form_body().replace("## Acceptance Criteria", "## Traceability")
        self.assertLessEqual(
            {"BODY-HEADING-REQUIRED", "BODY-HEADING-UNSUPPORTED"},
            set(self.tree(SPEC_PATH, "sdlc/spec", old_spec)),
        )
        old_plan = plan_form_body().replace("## Promotion Map", "## Promotion")
        self.assertLessEqual(
            {"BODY-HEADING-REQUIRED", "BODY-HEADING-UNSUPPORTED"},
            set(self.tree(PLAN_PATH, "sdlc/plan", old_plan)),
        )

    def test_lifecycle_traceability_belongs_under_acceptance_criteria(self) -> None:
        body = spec_form_body()
        block = "### Lifecycle Traceability\n\n" + form_table(
            SPEC_FORM_TABLE_KEYS["Lifecycle Traceability"][1]
        )
        moved = body.replace(block, "").replace("## Scope", block + "\n\n## Scope", 1)
        self.assertEqual(self.tree(SPEC_PATH, "sdlc/spec", moved), ["BODY-H3-PARENT"])

    def test_the_criteria_and_promotion_headers_take_the_common_names(self) -> None:
        old = spec_form_body(header=("Criterion", "Acceptance evidence"))
        found = sorted(
            item.rule_id
            for item in MARKDOWN._table_diagnostics(
                SPEC_PATH, self.profiles["sdlc/spec"], old
            )
        )
        self.assertTrue(
            found and set(found) <= {"BODY-TABLE-COLUMNS", "BODY-TABLE-ROWS"}
        )
        old_plan = plan_form_body().replace(
            "| Promotion ID | Target Owner | Acceptance | Evidence |",
            "| Durable contract | Promoted to | Where |",
        )
        found = sorted(
            item.rule_id
            for item in MARKDOWN._table_diagnostics(
                PLAN_PATH, self.profiles["sdlc/plan"], old_plan
            )
        )
        self.assertTrue(
            found and set(found) <= {"BODY-TABLE-COLUMNS", "BODY-TABLE-ROWS"}
        )

    def test_the_templates_pass_the_form_tree_and_put_global_constraints_after_text(
        self,
    ) -> None:
        for twin_id, forbidden in (
            (SPEC_FORM[1], r"(?m)^## Success Criteria & Verification Plan"),
            (PLAN_FORM[1], r"(?m)^## Global Constraints"),
        ):
            twin = self.profiles[twin_id]
            path = PurePosixPath(twin.template)
            text = (ROOT / path).read_text(encoding="utf-8")
            with self.subTest(template=twin_id):
                self.assertEqual(
                    [
                        item.rule_id
                        for item in MARKDOWN.validate_document_text(
                            text, path, twin, "strict"
                        )
                    ],
                    [],
                )
                self.assertNotRegex(text, forbidden)
        plan = (ROOT / self.profiles[PLAN_FORM[1]].template).read_text(encoding="utf-8")
        constraints = plan.split("### Constraints", 1)[1].split("## Dependencies", 1)[0]
        before, found, _ = constraints.partition("#### Global Constraints")
        self.assertTrue(found)
        self.assertNotIn("####", before)
        self.assertTrue(before.strip())
        self.assertIn("| Promotion ID | Target Owner | Acceptance | Evidence |", plan)


class FormlessRoleTableTests(unittest.TestCase):
    """VAL-TDREC-002: a role without a form records no table."""

    NATIVE = "common/template-exception-provider-native-metadata"
    TABLE = {
        "name": "Rows",
        "columns": [
            {
                "key": "Key",
                "meaning": "The key.",
                "data_type": "string",
                "required": True,
            }
        ],
        "minimum_rows": 0,
        "row_identity": "Key",
        "authority_ref": "WS-ADR-0013",
    }

    def test_a_table_on_a_role_without_a_form_fails(self) -> None:
        for section in ("### Rows", "## Overview", "native-rows"):
            raw = load_raw()
            profile_of(raw, self.NATIVE)["template_definition"]["tables"] = [
                {**self.TABLE, "section": section}
            ]
            with self.subTest(section=section):
                self.assertIn("REGISTRY_TABLE_SECTION", rules_of(raw))

    def test_the_repository_roles_without_a_form_record_no_table(self) -> None:
        raw = load_raw()
        forms = {item["form_id"] for item in raw["common_forms"]["forms"]}
        for profile in raw["profiles"]:
            definition = profile.get("template_definition")
            if definition is not None and profile["document_role"] not in forms:
                self.assertEqual(definition["tables"], [], profile["id"])
        for profile in raw["profiles"]:
            for table in (profile.get("template_definition") or {}).get("tables", ()):
                self.assertFalse(table["section"].startswith("#"), profile["id"])


TASK_PATH = PurePosixPath(
    "docs/03.specs/0900-form-fixture/01.tasks/tsk-0001-fixture.md"
)


def task_form_body(*, evidence_header: tuple[str, ...] | None = None) -> str:
    keys = SDLC_TASK_FORM_TABLE_KEYS
    blocks = ["# Task title"]
    for h2, children in SDLC_TASK_FORM_TREE:
        blocks.append(f"## {h2}")
        for h3 in children:
            text = f"The {h3} of the execution."
            if h3 == "Results":
                text += "\n\n" + form_table(evidence_header or keys["Results"][1])
            if h3 == "Criterion Decisions":
                text += "\n\n" + form_table(keys["Criterion Decisions"][1])
            blocks.append(f"### {h3}\n\n{text}")
            if h3 == "Blockers and Decisions":
                blocks.append(
                    "### Lifecycle Traceability\n\n"
                    + form_table(keys["Lifecycle Traceability"][1])
                )
    return md(*blocks)


class TaskFormTests(unittest.TestCase):
    """The Task form, its extensions and its tables."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = load_raw()
        cls.registry = repository_registry()
        cls.profiles = {p.profile_id: p for p in cls.registry.profiles}

    def test_the_form_has_the_common_sections_and_two_registered_extensions(
        self,
    ) -> None:
        form = next(f for f in self.registry.common_forms if f.form_id == "task")
        self.assertEqual(
            [(s.title, tuple(c.title for c in s.children)) for s in form.sections],
            list(SDLC_TASK_FORM_TREE),
        )
        every = [n for s in form.sections for n in (s, *s.children)]
        self.assertEqual([n.title for n in every if n.requiredness != "required"], [])
        self.assertFalse(any(n.link_only for n in every))
        raw_form = next(
            f for f in self.raw["common_forms"]["forms"] if f["form_id"] == "task"
        )
        self.assertEqual(raw_form["extensions"], SDLC_TASK_FORM_EXTENSIONS)
        # The core evidence table names Work Unit, Location, Required
        # and Resolves, so no column extension remains.
        self.assertEqual({e.kind for e in form.extensions}, {"local_h3"})

    def test_the_two_profiles_carry_no_h2_list_and_the_moved_contract_and_binding(
        self,
    ) -> None:
        for profile_id in SDLC_TASK_FORM:
            with self.subTest(profile=profile_id):
                raw = next(p for p in self.raw["profiles"] if p["id"] == profile_id)
                self.assertNotIn("sections", raw)
                contract = raw["relationships"]["body_contract"]
                self.assertEqual(contract["section"], "Execution Log")
                self.assertEqual(contract["table_heading"], "Lifecycle Traceability")
                binding = contract["task_execution"]
                self.assertEqual(binding["evidence_section"], "Verification Evidence")
                self.assertEqual(
                    binding["criterion_acceptance_section"], "Acceptance Decision"
                )
                self.assertEqual(
                    binding["evidence_columns"],
                    list(SDLC_TASK_FORM_TABLE_KEYS["Results"][1]),
                )
        self.assertEqual(
            self.raw["work_residue"]["task_table"]["section"], "Verification Evidence"
        )

    def test_the_tables_and_the_definition_are_recorded_on_the_twin(self) -> None:
        twin, source = (self.profiles[i] for i in reversed(SDLC_TASK_FORM))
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
            SDLC_TASK_FORM_TABLE_KEYS,
        )
        self.assertEqual(twin.template_definition["contract_id"], "COMMON-DOC-FORM-1")
        self.assertEqual(twin.template_definition["contract_version"], "2.0.0")
        self.assertEqual(rules_of(self.raw), set())
        record = CONTRACTS.template_definition_record(self.raw, SDLC_TASK_FORM[1])
        self.assertEqual(record["contract_id"], twin.template_definition["contract_id"])
        self.assertEqual(
            record["contract_version"], twin.template_definition["contract_version"]
        )
        for path in twin.template_definition["consumer_paths"]:
            self.assertTrue((ROOT / path).is_file(), path)

    def test_a_complete_task_passes_the_tree_and_a_previous_h2_fails(self) -> None:
        def tree(text: str) -> set[str]:
            return {
                item.rule_id
                for item in MARKDOWN._body_diagnostics(
                    TASK_PATH, self.profiles["sdlc/task"], text, "active"
                )
            }

        self.assertEqual(
            {r for r in tree(task_form_body()) if r.startswith("BODY-HEADING")}, set()
        )
        old = task_form_body().replace("## Verification Evidence", "## Task Evidence")
        self.assertLessEqual(
            {"BODY-HEADING-REQUIRED", "BODY-HEADING-UNSUPPORTED"}, tree(old)
        )

    def test_a_column_extension_is_refused(self) -> None:
        # No local table column extends a core table.
        raw = copy.deepcopy(self.raw)
        form = next(f for f in raw["common_forms"]["forms"] if f["form_id"] == "task")
        form["extensions"].append(
            {
                "id": "task-extra-columns",
                "kind": "local_columns",
                "condition": "c",
                "owner": "platform",
                "verification": "v",
                "review": "r",
                "removal": "x",
                "authority_ref": "WS-ADR-0013",
                "table": "Results",
                "columns": ["Extra"],
            }
        )
        self.assertIn("REGISTRY_SCHEMA", rules_of(raw))
        raw = copy.deepcopy(self.raw)
        form = next(f for f in raw["common_forms"]["forms"] if f["form_id"] == "task")
        next(e for e in form["extensions"] if e["id"] == "task-lifecycle-traceability")[
            "columns"
        ] = ["Extra"]
        self.assertTrue(rules_of(raw))

    def test_the_only_extension_kind_is_the_local_h3(self) -> None:
        schema = json.loads(
            (
                ROOT / "docs/99.templates/01.contracts/document-profile.schema.json"
            ).read_text(encoding="utf-8")
        )
        kinds = schema["$defs"]["form_extension"]["properties"]["kind"]["enum"]
        self.assertEqual(kinds, ["local_h3"])


class HeadingListRemovalTests(unittest.TestCase):
    """No profile carries an H2 list; every reader takes its H2
    from the form of the profile's role through one accessor."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = load_raw()
        cls.registry = repository_registry()
        cls.schema = json.loads(
            (
                ROOT / "docs/99.templates/01.contracts/document-profile.schema.json"
            ).read_text(encoding="utf-8")
        )

    def test_the_registry_schema_and_guard_carry_no_sections_key(self) -> None:
        for profile in self.raw["profiles"]:
            self.assertNotIn("sections", profile)
        item = self.schema["properties"]["profiles"]["items"]
        self.assertNotIn("sections", item["properties"])
        self.assertNotIn("sections", item["required"])
        self.assertNotIn("sections", AUTHORITY.PROFILE_KEYS)
        # The list definition stays for the retained form of the accepted ADRs.
        self.assertIn("heading_lists", self.schema["$defs"])

    def test_a_sections_key_is_refused_by_the_schema_the_guard_and_the_check(
        self,
    ) -> None:
        for profile_id in ("sdlc/spec", "common/provider-native-metadata"):
            with self.subTest(profile=profile_id):
                raw = load_raw()
                profile_of(raw, profile_id)["sections"] = lists_of()
                self.assertEqual(rules_of(raw), {"REGISTRY_SCHEMA"})
                with self.assertRaises(AUTHORITY.AuthorityError):
                    AUTHORITY.validate_registry_authority(raw)
                self.assertIn("REGISTRY_FORM_LEGACY_LISTS", semantic_rules_of(raw))

    def test_the_accessor_gives_each_form_profile_its_form_titles(self) -> None:
        for profile in self.registry.profiles:
            headings = CONTRACTS.heading_contract(profile)
            with self.subTest(profile=profile.profile_id):
                if profile.form is None:
                    self.assertEqual((headings.required, headings.allowed), ((), ()))
                    continue
                sources = set(profile.source_profile_ids or (profile.profile_id,))
                applicable = [
                    item
                    for item in profile.form.sections
                    if not item.applicable_source_profiles
                    or sources.intersection(item.applicable_source_profiles)
                ]
                self.assertEqual(
                    headings.required,
                    tuple(
                        item.title
                        for item in applicable
                        if item.requiredness == "required"
                        or item.required_if_applicable
                    ),
                )
                self.assertEqual(
                    headings.allowed,
                    tuple(item.title for item in applicable),
                )

    def test_the_old_field_is_gone_so_a_reader_of_it_fails_loudly(self) -> None:
        for profile in self.registry.profiles:
            with self.subTest(profile=profile.profile_id):
                with self.assertRaises(AttributeError):
                    profile.headings
                # The history list field left with the older MAJORs.
                with self.assertRaises(AttributeError):
                    profile.listed_headings

    def test_a_registry_of_any_major_is_read_with_no_list(self) -> None:
        # No reader keeps an older generation, so stale H2
        # lists are ignored whatever MAJOR the blob names.
        for version in (
            f"{AUTHORITY.REGISTRY_MAJOR - 1}.0.0",
            f"{AUTHORITY.REGISTRY_MAJOR}.0.0",
        ):
            raw = load_raw()
            raw["schema_version"] = version
            for profile in raw["profiles"]:
                profile["sections"] = lists_of(required=["Stale"])
                profile.pop("document_role", None)
            loaded = CONTRACTS._typed_registry_from_mapping(raw)
            self.assertEqual(loaded.schema_version, version)
            for profile in loaded.profiles:
                with self.subTest(version=version, profile=profile.profile_id):
                    self.assertFalse(hasattr(profile, "listed_headings"))
                    self.assertEqual(
                        CONTRACTS.heading_contract(profile),
                        CONTRACTS.HeadingContract(required=(), allowed=()),
                    )

    def test_every_profile_meets_the_form_requirement(self) -> None:
        by_id = {profile.profile_id: profile for profile in self.registry.profiles}
        self.assertEqual(len(by_id), len(self.raw["profiles"]))
        self.assertEqual(semantic_rules_of(self.raw), set())
        for profile_id, profile in by_id.items():
            with self.subTest(profile=profile_id):
                if profile.form is not None:
                    continue
                self.assertTrue(
                    profile.mode in {"native", "non-target"}
                    or profile.document_role == "provider-native"
                )

    def test_the_form_requirement_refuses_an_authored_profile_without_a_form(
        self,
    ) -> None:
        for profile_id in (
            "sdlc/spec",
            "common/template-sdlc-spec",
            "common/readme-repository",
        ):
            with self.subTest(profile=profile_id):
                raw = load_raw()
                profile_of(raw, profile_id).pop("document_role")
                self.assertIn("REGISTRY_FORM_REQUIRED", semantic_rules_of(raw))
        raw = load_raw()
        for profile in raw["profiles"]:
            if profile.get("document_role") == "provider-native":
                profile.pop("document_role")
                profile["mode"] = "native"
                profile.pop("template_definition", None)
        self.assertNotIn("REGISTRY_FORM_REQUIRED", semantic_rules_of(raw))
        raw = load_raw()
        native = next(p for p in raw["profiles"] if p["mode"] == "native")
        native.pop("document_role", None)
        self.assertNotIn("REGISTRY_FORM_REQUIRED", semantic_rules_of(raw))

    def test_the_provider_native_role_is_admitted_without_a_form(self) -> None:
        roles = {
            profile["id"]: (profile["mode"], profile.get("document_role"))
            for profile in self.raw["profiles"]
            if profile.get("document_role") == "provider-native"
        }
        self.assertEqual(len(roles), 6)
        self.assertIn("template", {mode for mode, _ in roles.values()})
        self.assertNotIn("REGISTRY_FORM_REQUIRED", semantic_rules_of(self.raw))

    def test_a_body_section_must_be_a_required_h2_of_the_form(self) -> None:
        raw = load_raw()
        profile_of(raw, "sdlc/spec")["relationships"]["body_contract"]["section"] = (
            "Nope"
        )
        self.assertIn("REGISTRY_BODY_SECTION", semantic_rules_of(raw))

    def test_the_link_reader_refuses_a_document_without_a_required_h2(self) -> None:
        policy = next(
            p for p in self.registry.profiles if p.profile_id == "governance/rule"
        )
        path = PurePosixPath(".agents/governance/agent-execution.md")
        text = (ROOT / path).read_text(encoding="utf-8")
        mapping = {path: "governance/rule"}
        self.assertTrue(
            LINKS.lifecycle_markdown_evidence(
                path, text, policy, mapping
            ).relationship_section_valid
        )
        required = CONTRACTS.heading_contract(policy).required[0]
        missing = re.sub(
            rf"(?m)^#### {re.escape(required)}\s*$", "#### Elsewhere", text, count=1
        )
        self.assertNotEqual(missing, text)
        for broken in (missing, text + "\n## Not In The Form\n"):
            self.assertFalse(
                LINKS.lifecycle_markdown_evidence(
                    path, broken, policy, mapping
                ).relationship_section_valid
            )

    def test_the_parity_check_reads_the_form_through_the_accessor(self) -> None:
        by_id = {profile.profile_id: profile for profile in self.registry.profiles}
        twin = by_id["common/template-sdlc-spec"]
        shorter = dataclasses.replace(twin.form, sections=twin.form.sections[:-1])
        profiles = tuple(
            dataclasses.replace(profile, form=shorter) if profile is twin else profile
            for profile in self.registry.profiles
        )
        with self.assertRaisesRegex(AssertionError, "template/source contract differs"):
            REGISTRY_CHECK._assert_template_source_parity(
                dataclasses.replace(self.registry, profiles=profiles)
            )

    def test_the_quality_gate_test_for_a_heading_contract_follows_the_form(
        self,
    ) -> None:
        for profile in self.registry.profiles:
            headings = CONTRACTS.heading_contract(profile)
            with self.subTest(profile=profile.profile_id):
                self.assertEqual(
                    bool(headings.required or headings.allowed),
                    profile.form is not None,
                )

    def test_a_profile_without_a_form_keeps_its_fence_and_frontmatter_checks(
        self,
    ) -> None:
        profile = next(
            p
            for p in self.registry.profiles
            if p.profile_id == "common/provider-native-metadata"
        )
        self.assertIsNone(profile.form)
        path = PurePosixPath(".claude/agents/example.md")
        unclosed = MARKDOWN._body_diagnostics(
            path, profile, "# Example\n\n```text\nopen\n"
        )
        self.assertEqual({item.rule_id for item in unclosed}, {"BODY-FENCE-UNCLOSED"})
        self.assertEqual(
            MARKDOWN._body_diagnostics(path, profile, "# Example\n\nBody text.\n"), []
        )


class MeaningMapRecoveryPointerTests(unittest.TestCase):
    """No meaning map points at a Task that left the tree."""

    @staticmethod
    def meaning_maps(node: object) -> list[str]:
        found: list[str] = []
        if isinstance(node, dict):
            migration = node.get("migration")
            if isinstance(migration, dict) and "meaning_map" in migration:
                found.append(migration["meaning_map"])
            for value in node.values():
                found.extend(MeaningMapRecoveryPointerTests.meaning_maps(value))
        elif isinstance(node, list):
            for value in node:
                found.extend(MeaningMapRecoveryPointerTests.meaning_maps(value))
        return found

    def test_no_meaning_map_ends_with_the_dangling_task_clause(self) -> None:
        maps = self.meaning_maps(load_raw())
        self.assertGreaterEqual(len(maps), 32)
        self.assertEqual([item for item in maps if "the Task records it" in item], [])

    def test_a_recovery_pointer_names_the_package_of_its_own_token(self) -> None:
        pointer = re.compile(
            r"recover the map from the (SPEC-[0-9]{4}) recovery proof "
            r"in the REQ-0003 Archived Lineage\.$"
        )
        # A later migration replaces a role's map, so the number of
        # pointers is history, not a contract; every map that names a recovery
        # proof must point to it in the one form and name its own package.
        for text in self.meaning_maps(load_raw()):
            if "recovery proof" not in text:
                continue
            match = pointer.search(text)
            self.assertIsNotNone(match, text)
            self.assertEqual(re.search(r"SPEC-[0-9]{4}", text).group(0), match[1])


# The README and skill forms bind their core roles; each
# template of a role carries the role's core tables with these columns.
README_CORE_PATHS = (
    ("Path", "path", "path", "정규 위치"),
    ("Purpose", "purpose", "string", "독자가 찾을 내용"),
)
README_CORE_BINDINGS = {
    "root-readme": (
        "사람의 진입·사용·탐색",
        {"root-readme.paths": ("root-readme.map", "always", README_CORE_PATHS)},
    ),
    "stage-readme": (
        "단계의 소유 내용·현재 탐색",
        {"stage-readme.paths": ("stage-readme.contents", "always", README_CORE_PATHS)},
    ),
    "service-readme": (
        "선택 서비스 사용과 경계",
        {
            "service-readme.interface": (
                "service-readme.service",
                "external_interface",
                (
                    ("Interface", "interface", "identifier", "경계"),
                    ("Producer", "producer", "string", "생산자"),
                    ("Consumer", "consumer", "string", "소비자"),
                    ("Contract", "contract", "reference", "입출력 의미"),
                    ("Failure", "failure", "string", "실패 처리"),
                ),
            )
        },
    ),
    "skill": ("반복 가능한 호출형 절차", {}),
}


class ReadmeAndSkillCoreBindingTests(unittest.TestCase):
    """Root, stage and service README and skill forms."""

    def test_each_form_binds_its_core_role_and_members(self) -> None:
        raw = load_raw()
        forms = {form["form_id"]: form for form in raw["common_forms"]["forms"]}
        for role, (purpose, tables) in README_CORE_BINDINGS.items():
            with self.subTest(role=role):
                form = forms[role]
                self.assertEqual(form.get("core_role"), role)
                self.assertEqual(form["core"]["purpose"], purpose)
                self.assertEqual(form["core"]["status"], "DESIGN_PROPOSAL_NOT_ADOPTED")
                self.assertEqual(
                    [table["table_id"] for table in form["core"]["tables"]],
                    list(tables),
                )
                for section in form["sections"]:
                    for item in (section, *section["children"]):
                        self.assertEqual(
                            item["core"]["required_when"], item["condition"]
                        )
        self.assertEqual(rules_of(raw), set())

    def test_each_template_carries_its_core_tables_exactly(self) -> None:
        raw = load_raw()
        for role, (_, tables) in README_CORE_BINDINGS.items():
            templates = [
                profile
                for profile in raw["profiles"]
                if profile["mode"] == "template"
                and profile.get("document_role") == role
            ]
            self.assertTrue(templates)
            for profile in templates:
                with self.subTest(profile=profile["id"]):
                    core = [
                        table
                        for table in profile["template_definition"]["tables"]
                        if "table_id" in table
                    ]
                    self.assertEqual(
                        {
                            table["table_id"]: (
                                table["section"],
                                table["required_when"],
                                tuple(
                                    (c["key"], c["id"], c["data_type"], c["meaning"])
                                    for c in table["columns"]
                                ),
                            )
                            for table in core
                        },
                        tables,
                    )
                    for table in core:
                        self.assertTrue(all(c["required"] for c in table["columns"]))


class CoreRoleBindingTests(unittest.TestCase):
    """The registry carries the common core binding."""

    def test_the_repository_records_the_core_identity_and_classifications(
        self,
    ) -> None:
        raw = load_raw()
        self.assertEqual(
            raw["common_forms"]["core"]["contract_id"],
            "workspace-document-role-design",
        )
        self.assertEqual(raw["common_forms"]["core"]["contract_version"], "4.0.0")
        forms = raw["common_forms"]["forms"]
        for form in forms:
            for extension in form["extensions"]:
                with self.subTest(extension=extension["id"]):
                    self.assertTrue(extension["authority_ref"].strip())
            if form.get("core_role") == "domain":
                self.assertTrue(form["classification"]["authority_ref"].strip())
        natives = [
            p
            for p in raw["profiles"]
            if (p.get("template_definition") or {}).get("core_role") == "native"
        ]
        self.assertTrue(natives)
        for profile in natives:
            self.assertEqual(profile["document_role"], "provider-native")
        self.assertEqual(rules_of(raw), set())

    def test_the_schema_refuses_a_misplaced_or_missing_core_member(self) -> None:
        cases = {}
        raw = load_raw()
        domain = next(
            f for f in raw["common_forms"]["forms"] if f.get("core_role") == "domain"
        )
        domain["core"] = {}
        cases["domain with core"] = raw
        raw = load_raw()
        form = next(f for f in raw["common_forms"]["forms"] if f["form_id"] == "guide")
        self.assertEqual(form["core_role"], "guide")
        del form["core"]
        cases["core role without core"] = raw
        raw = load_raw()
        del raw["common_forms"]["forms"][0]["extensions"][0]["authority_ref"]
        cases["extension without authority_ref"] = raw
        raw = load_raw()
        native = next(
            p
            for p in raw["profiles"]
            if (p.get("template_definition") or {}).get("core_role") == "native"
        )
        del native["template_definition"]["classification"]
        cases["native without classification"] = raw
        for name, payload in cases.items():
            with self.subTest(case=name):
                self.assertIn("REGISTRY_SCHEMA", rules_of(payload))

    def test_a_core_bound_form_with_its_exact_table_passes(self) -> None:
        self.assertEqual(rules_of(core_bound_guide(load_raw())), set())

    def test_each_table_drift_is_refused(self) -> None:
        def drift(change) -> set[str]:
            raw = core_bound_guide(load_raw())
            table = next(t for t in guide_tables(raw) if t["name"] == "Steps")
            change(table)
            return rules_of(raw)

        cases = {
            "relabeled column": lambda t: t["columns"][0].update(key="Order"),
            "same label, other type": lambda t: t["columns"][0].update(
                data_type="string"
            ),
            "appended column": lambda t: t["columns"].append(
                {
                    "key": "Note",
                    "id": "note",
                    "data_type": "string",
                    "meaning": "m",
                    "required": False,
                }
            ),
            "reordered columns": lambda t: t["columns"].reverse(),
            "dropped column": lambda t: t["columns"].pop(),
            "same type, other allowed values": lambda t: t["columns"][1].update(
                allowed_values=["run"]
            ),
            "allowed values dropped": lambda t: t["columns"][1].pop("allowed_values"),
            "other condition": lambda t: t.update(required_when="always"),
            "other section": lambda t: t.update(section="guide.purpose"),
        }
        for name, change in cases.items():
            with self.subTest(case=name):
                self.assertIn("REGISTRY_CORE_TABLE", drift(change))

    def test_a_missing_core_table_or_section_member_is_refused(self) -> None:
        raw = core_bound_guide(load_raw())
        table = next(t for t in guide_tables(raw) if t["name"] == "Steps")
        for key in ("table_id", "required_when", "empty_policy"):
            del table[key]
        # A valid local table now, so only the missing core table is refused.
        table["authority_ref"] = "WS-ADR-0013"
        self.assertEqual(rules_of(raw), {"REGISTRY_CORE_TABLE"})
        raw = core_bound_guide(load_raw())
        form = next(f for f in raw["common_forms"]["forms"] if f["form_id"] == "guide")
        del form["sections"][0]["core"]["empty_policy"]
        self.assertEqual(rules_of(raw), {"REGISTRY_CORE_SECTION"})

    def test_a_core_table_id_outside_a_core_role_form_is_refused(self) -> None:
        raw = unbind_guide(load_raw())
        table = next(t for t in guide_tables(raw) if t["name"] == "Steps")
        del table["authority_ref"]
        table.update(table_id="guide.steps", required_when="w", empty_policy="e")
        self.assertEqual(rules_of(raw), {"REGISTRY_CORE_TABLE"})

    def test_a_repeated_core_table_id_cannot_hide_a_drifted_copy(self) -> None:
        raw = core_bound_guide(load_raw())
        tables = guide_tables(raw)
        exact = next(t for t in tables if t["name"] == "Steps")
        copy = json.loads(json.dumps(exact))
        copy["name"] = "Shadow"
        copy["columns"][0]["data_type"] = "string"
        tables.insert(0, copy)
        self.assertIn("REGISTRY_CORE_TABLE", rules_of(raw))
        raw = core_bound_guide(load_raw())
        form = next(f for f in raw["common_forms"]["forms"] if f["form_id"] == "guide")
        form["core"]["tables"].append(json.loads(json.dumps(form["core"]["tables"][0])))
        self.assertIn("REGISTRY_CORE_TABLE", rules_of(raw))

    def test_an_extra_core_table_id_is_refused(self) -> None:
        raw = core_bound_guide(load_raw())
        table = next(t for t in guide_tables(raw) if t["name"] != "Steps")
        del table["authority_ref"]
        table.update(table_id="guide.other", required_when="w", empty_policy="e")
        self.assertIn("REGISTRY_CORE_TABLE", rules_of(raw))

    def test_the_core_identity_is_required_once_a_form_binds_a_core_role(
        self,
    ) -> None:
        raw = core_bound_guide(load_raw())
        del raw["common_forms"]["core"]
        self.assertEqual(rules_of(raw), {"REGISTRY_CORE_IDENTITY"})

    def test_a_native_core_role_only_on_a_form_less_provider_native_template(
        self,
    ) -> None:
        raw = load_raw()
        profile_of(raw, GUIDE[1])["template_definition"].update(
            core_role="native",
            classification={
                "owner": "platform",
                "reason": "r",
                "review_trigger": "t",
                "authority_ref": "a",
            },
        )
        self.assertEqual(rules_of(raw), {"REGISTRY_CORE_ROLE"})

    def test_section_core_members_follow_the_core(self) -> None:
        cases = {
            "condition differs": lambda f: f["sections"][0].update(condition="x"),
            "missing core": lambda f: f["sections"][0].pop("core"),
            "H2 missing prohibited_content": lambda f: f["sections"][0]["core"].pop(
                "prohibited_content"
            ),
            "H3 carries empty_policy": lambda f: f["sections"][0]["children"][0][
                "core"
            ].update(empty_policy="e"),
        }
        for name, change in cases.items():
            with self.subTest(case=name):
                raw = core_bound_guide(load_raw())
                form = next(
                    f for f in raw["common_forms"]["forms"] if f["form_id"] == "guide"
                )
                change(form)
                self.assertEqual(rules_of(raw), {"REGISTRY_CORE_SECTION"})


OPERATIONS_CORE = {
    "guide": {
        "guide.steps": ("guide.steps", "ordered_procedure", CORE_STEP_COLUMNS),
    },
    "runbook": {
        "runbook.steps": ("runbook.procedure", "always", CORE_STEP_COLUMNS),
    },
    "incident": {
        "incident.actions": ("incident.response", "always", CORE_ACTION_COLUMNS),
    },
    "postmortem": {
        "postmortem.actions": ("postmortem.actions", "always", CORE_ACTION_COLUMNS),
    },
    "policy": {
        "policy.rules": ("policy.rules", "always", POLICY_RULES_COLUMNS),
    },
}
OPERATIONS_TEMPLATES = {
    "guide": GUIDE[1],
    "runbook": RUNBOOK[1],
    "incident": INCIDENT[1],
    "postmortem": POSTMORTEM[1],
    "policy": POLICY_GOVERNANCE[1],
}


class OperationsCoreBindingTests(unittest.TestCase):
    """Guide, runbook, incident and postmortem bind the core."""

    @staticmethod
    def form(raw: dict, role: str) -> dict:
        return next(f for f in raw["common_forms"]["forms"] if f["form_id"] == role)

    def test_each_form_binds_its_core_role_and_core_tables(self) -> None:
        raw = load_raw()
        for role, expected in OPERATIONS_CORE.items():
            with self.subTest(role=role):
                form = self.form(raw, role)
                self.assertEqual(form["core_role"], role)
                self.assertEqual(
                    {
                        t["table_id"]: (
                            t["section_id"],
                            t["required_when"],
                            tuple(c["label"] for c in t["columns"]),
                        )
                        for t in form["core"]["tables"]
                    },
                    expected,
                )
                stack = list(form["sections"])
                while stack:
                    item = stack.pop()
                    stack.extend(item["children"])
                    self.assertEqual(item["condition"], "always")
                    self.assertEqual(item["core"]["required_when"], "always")
                tables = {
                    t["table_id"]: t
                    for t in profile_of(raw, OPERATIONS_TEMPLATES[role])[
                        "template_definition"
                    ]["tables"]
                    if "table_id" in t
                }
                self.assertEqual(set(tables), set(expected))
                for table_id, (section_id, condition, labels) in expected.items():
                    table = tables[table_id]
                    self.assertEqual(
                        (table["section"], table["required_when"]),
                        (section_id, condition),
                    )
                    self.assertEqual(tuple(c["key"] for c in table["columns"]), labels)
                    self.assertEqual(table["row_identity"], labels[0])
        self.assertEqual(rules_of(raw), set())

    def test_the_core_value_types_reach_the_template_columns(self) -> None:
        raw = load_raw()
        types = {
            role: [
                (c["id"], c["data_type"])
                for t in profile_of(raw, OPERATIONS_TEMPLATES[role])[
                    "template_definition"
                ]["tables"]
                if "table_id" in t
                for c in t["columns"]
            ]
            for role in OPERATIONS_CORE
        }
        steps = [
            ("step", "integer"),
            ("action", "string"),
            ("expected", "string"),
            ("on_failure", "string"),
        ]
        actions = [
            ("action", "string"),
            ("owner", "string"),
            ("condition", "string"),
            ("evidence", "reference-or-none"),
        ]
        policy = [
            ("rule_id", "identifier"),
            ("condition", "condition"),
            ("requirement", "string"),
            ("enforcement", "reference-or-none"),
            ("evidence", "reference-or-none"),
        ]
        self.assertEqual(
            types,
            {
                "guide": steps,
                "runbook": steps,
                "incident": actions,
                "postmortem": actions,
                "policy": policy,
            },
        )
        # Both policy templates carry the same core table.
        twins = [
            next(
                t
                for t in profile_of(raw, template)["template_definition"]["tables"]
                if "table_id" in t
            )
            for template in (POLICY_GOVERNANCE[1], POLICY_OPERATIONS[1])
        ]
        self.assertEqual(twins[0], twins[1])

    def test_a_drifted_operations_core_table_is_refused(self) -> None:
        cases = {
            "relabeled": lambda t: t["columns"][0].update(key="Order"),
            "other type": lambda t: t["columns"][0].update(data_type="text"),
            "appended": lambda t: t["columns"].append(
                {
                    "key": "Note",
                    "id": "note",
                    "data_type": "string",
                    "meaning": "m",
                    "required": False,
                }
            ),
            "other section": lambda t: t.update(section=t["section"] + ".1"),
        }
        for role in OPERATIONS_CORE:
            for name, change in cases.items():
                with self.subTest(role=role, case=name):
                    raw = load_raw()
                    table = next(
                        t
                        for t in profile_of(raw, OPERATIONS_TEMPLATES[role])[
                            "template_definition"
                        ]["tables"]
                        if "table_id" in t
                    )
                    change(table)
                    self.assertIn("REGISTRY_CORE_TABLE", rules_of(raw))

    def test_the_registry_carries_the_core_tables_and_the_record_stays_projected(
        self,
    ) -> None:
        # The core binding of a table stays in the registry,
        # which the core check reads; the record keeps its own table fields.
        raw = load_raw()
        for role, template in OPERATIONS_TEMPLATES.items():
            with self.subTest(role=role):
                tables = profile_of(raw, template)["template_definition"]["tables"]
                self.assertEqual(
                    {t["table_id"] for t in tables if "table_id" in t},
                    set(OPERATIONS_CORE[role]),
                )
                record = CONTRACTS.template_definition_record(raw, template)
                self.assertEqual(record_errors(record), [])
                self.assertFalse(any("table_id" in t for t in record["tables"]))

    def test_every_runbook_renders_the_always_core_steps_table(self) -> None:
        # Runbook.steps is always required; a runbook whose steps lack
        # a stated Expected Result keeps its header-only table (W04-CONTENT).
        profile = typed_profiles(load_raw())[RUNBOOK[0]]
        paths = sorted((ROOT / "docs/05.operations/03.runbooks").glob("0*.md"))
        self.assertTrue(paths)
        for path in paths:
            text = path.read_text(encoding="utf-8")
            relative = PurePosixPath(path.relative_to(ROOT).as_posix())
            with self.subTest(path=path.name):
                projected = payload_markdown(text, profile_id=RUNBOOK[0])
                section = MARKDOWN._exact_heading_section(projected, "## Procedure")
                headers = [
                    tuple(header)
                    for header, _ in MARKDOWN._visible_tables(section)
                    if header[0] == "Step"
                ]
                self.assertEqual(headers, [CORE_STEP_COLUMNS])
                self.assertEqual(
                    MARKDOWN._table_diagnostics(relative, profile, text), []
                )

    def test_the_converted_runbook_passes_and_its_former_header_fails(self) -> None:
        path = PurePosixPath(
            "docs/05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md"
        )
        text = (ROOT / path).read_text(encoding="utf-8")
        profile = typed_profiles(load_raw())[RUNBOOK[0]]
        self.assertIn("| Step | Action | Expected Result | On Failure |", text)
        self.assertEqual(MARKDOWN._table_diagnostics(path, profile, text), [])
        former = text.replace(
            "| Step | Action | Expected Result | On Failure |",
            "| Step | Action | Expected result | Stop / escalate when |",
        )
        self.assertEqual(
            [d.rule_id for d in MARKDOWN._table_diagnostics(path, profile, former)],
            ["BODY-TABLE-COLUMNS"],
        )


DECISION_CORE_TREE = [
    ("decision.context", "문제와 조건", ["decision.context.1", "decision.context.2"]),
    ("decision.options", "대안", ["decision.options.1", "decision.options.2"]),
    ("decision.decision", "결정", ["decision.decision.1", "decision.decision.2"]),
    (
        "decision.consequences",
        "영향",
        ["decision.consequences.1", "decision.consequences.2"],
    ),
]
DECISION_OPTIONS_COLUMNS = [
    ("Option", "option"),
    ("Benefit", "benefit"),
    ("Cost and Risk", "cost"),
    ("Reason", "reason"),
]


CORE_CHECK_TYPES = (
    ("Check ID", "check_id", "identifier"),
    ("Guarantee", "guarantee", "string"),
    ("Input", "input", "string"),
    ("Trust Boundary", "trust", "string"),
    ("Required When", "required_when", "condition"),
    ("Evidence", "evidence", "string"),
)
# The requirement, architecture, spec and plan forms bind
# their core roles; each existing table without a core counterpart stays a
# registered local table of its own (`authority_ref: WS-ADR-0013`).
SDLC_CORE = {
    "requirement": (
        "필요·목표·검증 가능한 요구",
        REQUIREMENT[1],
        {
            "requirement.requirements": (
                "requirement.requirements",
                "always",
                (
                    ("Requirement ID", "requirement_id", "identifier"),
                    ("Statement", "statement", "string"),
                    ("Rationale", "rationale", "string"),
                    ("Acceptance", "acceptance", "string"),
                    ("Priority", "priority", "enum"),
                ),
            ),
            "requirement.quality": (
                "requirement.requirements",
                "quality_requirement",
                (
                    ("Requirement ID", "requirement_id", "identifier"),
                    ("Attribute", "attribute", "string"),
                    ("Measure", "measure", "string"),
                    ("Unit", "unit", "string"),
                    ("Environment", "environment", "string"),
                    ("Criterion", "criterion", "string"),
                ),
            ),
        },
        ("Lifecycle Traceability",),
    ),
    "spec": (
        "범위 있는 변경의 관측 가능한 계약",
        SPEC_FORM[1],
        {"spec.checks": ("spec.acceptance", "always", CORE_CHECK_TYPES)},
        ("Criteria", "Lifecycle Traceability"),
    ),
    "plan": (
        "실행 전략과 의존성",
        PLAN_FORM[1],
        {
            "plan.work_units": (
                "plan.work",
                "always",
                (
                    ("Work Unit", "work_unit", "identifier"),
                    ("Outcome", "outcome", "string"),
                    ("Depends On", "depends_on", "reference-list"),
                    ("Owner", "owner", "string"),
                    ("Write Scope", "write_scope", "path-list"),
                    ("Acceptance", "acceptance", "reference-list"),
                    ("Checks", "checks", "reference-list"),
                ),
            ),
            "plan.checks": ("plan.verification", "always", CORE_CHECK_TYPES),
        },
        ("Work Breakdown", "Promotion"),
    ),
}
# Architecture descriptions that state an external interface render the core
# table; with no stated failure handling per interface it stays header-only and
# the missing facts are residue (W04-CONTENT).
AD_INTERFACE_TABLES: dict[str, int] = {}
WS_AD_INTERFACE_TABLES = {
    "0001-workspace-agent-governance-platform.md": 5,
    "0002-document-governance-and-lifecycle-architecture.md": 6,
    "0003-agent-governance-provider-and-runtime-architecture.md": 5,
    "0004-quality-ci-release-and-environment-architecture.md": 6,
    "0005-local-k3d-gitops-platform.md": 7,
}


def _frontmatter_value(text: str, key: str) -> str:
    match = re.search(rf'(?m)^{key}: "([^"]*)"$', text.split("\n---", 1)[0])
    return match.group(1) if match else ""


class SdlcCoreBindingTests(unittest.TestCase):
    """Requirement, architecture, spec and plan bind the core."""

    @staticmethod
    def form(raw: dict, role: str) -> dict:
        return next(f for f in raw["common_forms"]["forms"] if f["form_id"] == role)

    @staticmethod
    def visible_headers(text: str, heading: str) -> list[tuple[str, ...]]:
        section = MARKDOWN._exact_heading_section(text, heading) or ""
        return [tuple(header) for header, _ in MARKDOWN._visible_tables(section)]

    def test_each_form_binds_its_core_role_members_and_section_conditions(
        self,
    ) -> None:
        raw = load_raw()
        for role, (purpose, _, tables, _) in SDLC_CORE.items():
            with self.subTest(role=role):
                form = self.form(raw, role)
                self.assertEqual(form["core_role"], role)
                self.assertEqual(form["core"]["purpose"], purpose)
                self.assertEqual(form["core"]["status"], "DESIGN_PROPOSAL_NOT_ADOPTED")
                self.assertEqual(
                    {
                        t["table_id"]: (
                            t["section_id"],
                            t["required_when"],
                            tuple(
                                (c["label"], c["key"], c["value_type"])
                                for c in t["columns"]
                            ),
                        )
                        for t in form["core"]["tables"]
                    },
                    tables,
                )
                stack = list(form["sections"])
                while stack:
                    item = stack.pop()
                    stack.extend(item["children"])
                    self.assertEqual(item["condition"], "always")
                    self.assertEqual(item["requiredness"], "required")
                    self.assertEqual(item["core"]["required_when"], "always")
        self.assertEqual(rules_of(raw), set())

    def test_each_template_carries_its_core_tables_and_local_tables_of_its_own(
        self,
    ) -> None:
        raw = load_raw()
        for role, (_, template, tables, local) in SDLC_CORE.items():
            with self.subTest(role=role):
                definition_ = profile_of(raw, template)["template_definition"]
                core = {
                    t["table_id"]: t for t in definition_["tables"] if "table_id" in t
                }
                self.assertEqual(
                    {
                        table_id: (
                            t["section"],
                            t["required_when"],
                            tuple(
                                (c["key"], c["id"], c["data_type"])
                                for c in t["columns"]
                            ),
                        )
                        for table_id, t in core.items()
                    },
                    tables,
                )
                for table in core.values():
                    self.assertTrue(all(c["required"] for c in table["columns"]))
                    self.assertEqual(table["row_identity"], table["columns"][0]["key"])
                    self.assertNotIn("authority_ref", table)
                own = [t for t in definition_["tables"] if "table_id" not in t]
                self.assertEqual(sorted(t["name"] for t in own), sorted(local))
                for table in own:
                    self.assertEqual(table["authority_ref"], "WS-ADR-0013")
                # The record keeps its own table fields (WORK-001).
                record = CONTRACTS.template_definition_record(raw, template)
                self.assertEqual(record_errors(record), [])
                self.assertFalse(any("table_id" in t for t in record["tables"]))
        priority = next(
            c
            for t in profile_of(raw, REQUIREMENT[1])["template_definition"]["tables"]
            if t.get("table_id") == "requirement.requirements"
            for c in t["columns"]
            if c["key"] == "Priority"
        )
        self.assertEqual(priority["allowed_values"], ["must", "should", "could"])
        self.assertEqual(rules_of(raw), set())

    def test_a_drifted_sdlc_core_table_is_refused(self) -> None:
        cases = {
            "relabeled": lambda t: t["columns"][0].update(key="Name"),
            "other type": lambda t: t["columns"][0].update(data_type="string"),
            "appended": lambda t: t["columns"].append(
                {
                    "key": "Note",
                    "id": "note",
                    "data_type": "string",
                    "meaning": "m",
                    "required": False,
                }
            ),
            "other section": lambda t: t.update(section=t["section"] + ".1"),
            "dropped": lambda t: t["columns"].pop(),
        }
        for role, (_, template, tables, _) in SDLC_CORE.items():
            for table_id in tables:
                for name, change in cases.items():
                    with self.subTest(role=role, table=table_id, case=name):
                        raw = load_raw()
                        table = next(
                            t
                            for t in profile_of(raw, template)["template_definition"][
                                "tables"
                            ]
                            if t.get("table_id") == table_id
                        )
                        change(table)
                        self.assertIn("REGISTRY_CORE_TABLE", rules_of(raw))
        raw = load_raw()
        self.form(raw, "requirement")["sections"][2]["children"][1].update(
            condition="품질 요구가 적용됨"
        )
        self.assertIn("REGISTRY_CORE_SECTION", rules_of(raw))

    def test_every_requirement_renders_the_core_table_with_core_priorities(
        self,
    ) -> None:
        profile = typed_profiles(load_raw())[REQUIREMENT[0]]
        paths = sorted((ROOT / "docs/01.requirements").glob("0*.md"))
        self.assertTrue(paths)
        for path in paths:
            text = path.read_text(encoding="utf-8")
            relative = PurePosixPath(path.relative_to(ROOT).as_posix())
            with self.subTest(path=path.name):
                projected = payload_markdown(text, profile_id=REQUIREMENT[0])
                section = MARKDOWN._exact_heading_section(projected, "## Requirements")
                self.assertIsNotNone(section)
                self.assertIn("### Quality Requirements", section)
                tables = [
                    (header, rows)
                    for header, rows in MARKDOWN._visible_tables(section)
                    if header[0] == "Requirement ID"
                ]
                self.assertTrue(tables)
                for header, rows in tables:
                    self.assertEqual(tuple(header), REQUIREMENT_COLUMNS)
                    for row in rows:
                        self.assertIn(row[-1], {"must", "should", "could"})
                self.assertEqual(
                    MARKDOWN._table_diagnostics(relative, profile, text), []
                )
                self.assertEqual(
                    MARKDOWN._requirement_quality_diagnostics(relative, profile, text),
                    [],
                )

    def test_each_description_renders_the_interface_table_where_it_applies(
        self,
    ) -> None:
        profile = typed_profiles(load_raw())["product/architecture-description"]
        # A02B: the product description form carries the interface table under
        # its component and data-flow section.
        folders = (ROOT / "docs/02.architecture/01.descriptions",)
        located = {p.name: p.parent for f in folders for p in f.glob("0*.md")}
        self.assertEqual(sorted(located), sorted(AD_INTERFACE_TABLES))
        for name, rows in AD_INTERFACE_TABLES.items():
            folder = located[name]
            text = (folder / name).read_text(encoding="utf-8")
            with self.subTest(path=name):
                projected = payload_markdown(
                    text, profile_id="product/architecture-description"
                )
                section = (
                    MARKDOWN._exact_heading_section(
                        projected, "## 컴포넌트 및 데이터 흐름"
                    )
                    or ""
                )
                found = [
                    len(data)
                    for header, data in MARKDOWN._visible_tables(section)
                    if tuple(header) == ARCHITECTURE_INTERFACE_COLUMNS
                ]
                self.assertEqual(found, [] if rows is None else [rows])
                relative = PurePosixPath((folder / name).relative_to(ROOT).as_posix())
                self.assertEqual(
                    MARKDOWN._table_diagnostics(relative, profile, text), []
                )
        ws_profile = typed_profiles(load_raw())["workspace/architecture-description"]
        ws_folder = ROOT / "docs/00.workspace/02.architecture/01.descriptions"
        ws_located = {p.name: p.parent for p in ws_folder.glob("0*.md")}
        self.assertEqual(sorted(ws_located), sorted(WS_AD_INTERFACE_TABLES))
        for name, rows in WS_AD_INTERFACE_TABLES.items():
            text = (ws_folder / name).read_text(encoding="utf-8")
            with self.subTest(path=name):
                projected = payload_markdown(
                    text, profile_id="workspace/architecture-description"
                )
                section = (
                    MARKDOWN._exact_heading_section(
                        projected, "## 구성 요소와 인터페이스"
                    )
                    or ""
                )
                found = [
                    len(data)
                    for header, data in MARKDOWN._visible_tables(section)
                    if tuple(header) == ARCHITECTURE_INTERFACE_COLUMNS
                ]
                self.assertEqual(found, [rows])
                relative = PurePosixPath(
                    (ws_folder / name).relative_to(ROOT).as_posix()
                )
                self.assertEqual(
                    MARKDOWN._table_diagnostics(relative, ws_profile, text), []
                )

    def test_every_current_spec_and_plan_renders_its_core_tables(
        self,
    ) -> None:
        profiles = typed_profiles(load_raw())
        cases = {
            "spec.md": ("sdlc/spec", {"## Acceptance Criteria": [CORE_CHECK_COLUMNS]}),
            "plan.md": (
                "sdlc/plan",
                {
                    "## Work Breakdown": [CORE_WORK_UNIT_COLUMNS],
                    "## Verification Plan": [CORE_CHECK_COLUMNS],
                },
            ),
        }
        for package in sorted((ROOT / "docs/03.specs").glob("0*/")):
            for name, (profile_id, headings) in cases.items():
                path = package / name
                if not path.is_file():
                    continue
                text = path.read_text(encoding="utf-8")
                profile = profiles[profile_id]
                status = _frontmatter_value(text, "status")
                relative = PurePosixPath(path.relative_to(ROOT).as_posix())
                with self.subTest(path=str(relative)):
                    # Approved, completed packages retain their historical form.
                    projected = (
                        payload_markdown(text, profile_id=profile_id)
                        if has_common_envelope(text)
                        else text
                    )
                    core = {CORE_CHECK_COLUMNS, CORE_WORK_UNIT_COLUMNS}
                    for heading, expected in headings.items():
                        found = [
                            header
                            for header in self.visible_headers(projected, heading)
                            if header in core
                        ]
                        self.assertEqual(found, expected)
                    self.assertEqual(
                        MARKDOWN._table_diagnostics(relative, profile, text, status),
                        [],
                    )

    def test_the_core_tables_sit_beside_the_local_tables_their_readers_use(
        self,
    ) -> None:
        profiles = typed_profiles(load_raw())
        spec = spec_form_body().replace(
            "### Verification Strategy\n\nThe Verification Strategy of the change.",
            "### Verification Strategy\n\nThe Verification Strategy of the change.\n\n"
            + form_table(CORE_CHECK_COLUMNS),
        )
        plan = (
            plan_form_body()
            .replace(
                form_table(PLAN_FORM_TABLE_KEYS["Work Breakdown"][1]),
                form_table(PLAN_FORM_TABLE_KEYS["Work Breakdown"][1])
                + "\n\n"
                + form_table(CORE_WORK_UNIT_COLUMNS),
            )
            .replace(
                "### Selected Checks\n\nThe Selected Checks of the work.",
                "### Selected Checks\n\nThe Selected Checks of the work.\n\n"
                + form_table(CORE_CHECK_COLUMNS),
            )
        )
        for path, profile_id, text in (
            (SPEC_PATH, "sdlc/spec", spec),
            (PLAN_PATH, "sdlc/plan", plan),
        ):
            with self.subTest(profile=profile_id):
                profile = profiles[profile_id]
                self.assertEqual(MARKDOWN._table_diagnostics(path, profile, text), [])
                rows = LINKS._body_contract_rows(text, profile)
                self.assertTrue(rows)
                self.assertEqual(
                    tuple(rows[0]), tuple(profile.body_contract.required_columns)
                )
                wrong = text.replace(
                    "| Check ID | Guarantee |", "| Check ID | Promise |"
                )
                self.assertEqual(
                    [
                        d.rule_id
                        for d in MARKDOWN._table_diagnostics(path, profile, wrong)
                    ],
                    ["BODY-TABLE-COLUMNS"],
                )
        relabeled = plan.replace("| Depends On |", "| Dependencies |", 1)
        self.assertNotIn("Work Unit | Outcome | Depends On", relabeled)
        self.assertEqual(
            [
                d.rule_id
                for d in MARKDOWN._table_diagnostics(
                    PLAN_PATH, profiles["sdlc/plan"], relabeled
                )
            ],
            ["BODY-TABLE-COLUMNS"],
        )


class CoreTableDocumentTests(unittest.TestCase):
    """The document validators refuse a missing always core
    table, a drifted core header and a core cell of the wrong type."""

    AUDIT_PATH = PurePosixPath(
        "docs/90.references/02.audits/0001-sample/m0003-sample.md"
    )
    DATA_PATH = PurePosixPath("docs/90.references/03.data/0001-sample/m0001-sample.md")
    RES_PATH = "docs/90.references/01.research/0001-sample/m{:04d}-sample.md"
    RUNBOOK_TEMPLATE = PurePosixPath(
        "docs/99.templates/02.templates/05.operations/runbook.template.md"
    )
    FINDINGS = "| " + " | ".join(label for label, _, _ in AUDIT_FINDINGS) + " |"
    SCHEMA = "| " + " | ".join(label for label, _, _ in DATA_REFERENCE_SCHEMA) + " |"

    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = load_raw()
        cls.profiles = typed_profiles(cls.raw)

    def rules(
        self, profile_id: str, path: PurePosixPath, body: str, status: str = "active"
    ) -> list[str]:
        profile = self.profiles[profile_id]
        return sorted(
            item.rule_id
            for item in (
                *MARKDOWN._table_diagnostics(path, profile, body, status),
                *MARKDOWN._core_table_diagnostics(path, profile, body, status),
            )
        )

    @staticmethod
    def table(header: str, *rows: str) -> str:
        cells = header.count("|") - 1
        return "\n".join((header, "| --- " * cells + "|", *rows))

    def runbook(self, steps: str) -> str:
        return RUNBOOK_BODY.replace("### Steps\n\nRun it.", "### Steps\n\n" + steps)

    def audit(self, *rows: str, header: str = "") -> str:
        return md(
            "# Reference: Sample",
            "## Findings",
            self.table(header or self.FINDINGS, *rows),
        )

    def test_a_missing_always_core_table_is_refused(self) -> None:
        self.assertEqual(
            self.rules(RUNBOOK[0], RUNBOOK_PATH, RUNBOOK_BODY),
            ["BODY-CORE-TABLE-MISSING"],
        )
        self.assertEqual(
            self.rules(RUNBOOK[0], RUNBOOK_PATH, self.runbook(RUNBOOK_STEPS)), []
        )
        # The table counts only inside its core H2.
        moved = RUNBOOK_BODY + "\n" + RUNBOOK_STEPS + "\n"
        self.assertEqual(
            self.rules(RUNBOOK[0], RUNBOOK_PATH, moved), ["BODY-CORE-TABLE-MISSING"]
        )
        # A header-only core table is present: rows come when facts occur.
        header_only = RUNBOOK_STEPS.rsplit("\n", 1)[0]
        self.assertEqual(
            self.rules(RUNBOOK[0], RUNBOOK_PATH, self.runbook(header_only)), []
        )

    def test_a_relabeled_reordered_appended_or_dropped_column_is_refused(
        self,
    ) -> None:
        row = "| 1 | Restart | Ready | Stop |"
        for header in (
            "| Step | Action | Result | On Failure |",
            "| Step | Expected Result | Action | On Failure |",
            "| Step | Action | Expected Result | On Failure | Note |",
            "| Step | Action | Expected Result |",
        ):
            with self.subTest(header=header):
                body = self.runbook(self.table(header, row))
                self.assertEqual(
                    self.rules(RUNBOOK[0], RUNBOOK_PATH, body),
                    ["BODY-CORE-TABLE-MISSING", "BODY-TABLE-COLUMNS"],
                )
                # Beside an exact core table the drifted copy is still refused.
                both = self.runbook(RUNBOOK_STEPS + "\n\n" + self.table(header, row))
                self.assertEqual(
                    self.rules(RUNBOOK[0], RUNBOOK_PATH, both), ["BODY-TABLE-COLUMNS"]
                )
        relabeled_first = self.table("| No. | Action | Expected Result | On Failure |")
        self.assertEqual(
            self.rules(RUNBOOK[0], RUNBOOK_PATH, self.runbook(relabeled_first)),
            ["BODY-CORE-TABLE-MISSING"],
        )

    def test_a_core_cell_of_the_wrong_type_is_refused(self) -> None:
        good = "| F-001 | REQ-0001 | EVD-001 | gap | Fix it | platform | Reviewed |"
        self.assertEqual(
            self.rules(AUDIT[0], self.AUDIT_PATH, self.audit(good), "draft"), []
        )
        for row in (
            good.replace("| gap |", "| maybe |"),
            good.replace("| gap |", "| `gap` |"),
            good.replace("| Fix it |", "|  |"),
            "| F-001 | REQ-0001 | EVD-001 | gap |",
        ):
            with self.subTest(row=row):
                # A short row leaves each missing required cell empty.
                self.assertEqual(
                    set(
                        self.rules(AUDIT[0], self.AUDIT_PATH, self.audit(row), "draft")
                    ),
                    {"BODY-CORE-TABLE-CELL"},
                )
        integer = RUNBOOK_STEPS.replace("| 1 |", "| one |")
        self.assertEqual(
            self.rules(RUNBOOK[0], RUNBOOK_PATH, self.runbook(integer)),
            ["BODY-CORE-TABLE-CELL"],
        )

    def test_a_drifted_finding_detail_table_is_refused(self) -> None:
        good = "| F-001 | REQ-0001 | EVD-001 | gap | Fix it | platform | Reviewed |"

        def audit(header: str) -> str:
            return md(
                "# Reference: Sample",
                "## Findings",
                self.table(self.FINDINGS, good)
                + "\n\n### Conflicts and Gaps\n\n"
                + self.table(header),
            )

        for header, expected in (
            ("| Finding ID | Finding or gap | Fact or hypothesis | Severity |", set()),
            ("| Finding ID | Finding or gap | Severity |", {"BODY-TABLE-COLUMNS"}),
        ):
            with self.subTest(header=header):
                self.assertEqual(
                    set(self.rules(AUDIT[0], self.AUDIT_PATH, audit(header), "draft")),
                    expected,
                )

    def test_the_shared_cell_check_reads_booleans_and_integer_or_none(self) -> None:
        column = CONTRACTS.TableColumn
        table = CONTRACTS.TableContract(
            name="T",
            section="s",
            columns=(
                column("Count", "m", "integer-or-none", True),
                column("Flag", "m", "boolean", True, (True, False)),
            ),
            minimum_rows=0,
            row_identity="Count",
            table_id="t",
            required_when="always",
        )
        self.assertEqual(
            CONTRACTS.core_cell_faults(table, [["none", "true"], ["3", "false"]]), []
        )
        self.assertEqual(
            CONTRACTS.core_cell_faults(table, [["x", "yes"]]),
            ["row 1: Count 'x'", "row 1: Flag 'yes'"],
        )

    def test_the_shared_cell_check_reads_a_timestamp_as_an_iso_date(self) -> None:
        """DOC-S90: a Checked At cell holds a date a check reads, or the gap marker."""
        table = CONTRACTS.TableContract(
            name="T",
            section="s",
            columns=(CONTRACTS.TableColumn("Checked At", "m", "timestamp", True),),
            minimum_rows=0,
            row_identity="Checked At",
            table_id="t",
            required_when="always",
        )
        for cell in (
            "2026-08-10",
            "2026-08-10T09:30Z",
            "2026-08-10T09:30:15",
            "not stated in this document",
        ):
            with self.subTest(cell=cell):
                self.assertEqual(CONTRACTS.core_cell_faults(table, [[cell]]), [])
        for cell in (
            "2026-08-08, re-checked 2026-08-10",
            "per-row Checked on dates in the register",
            "2026-8-10",
            "Not stated in this document",
        ):
            with self.subTest(cell=cell):
                self.assertEqual(
                    CONTRACTS.core_cell_faults(table, [[cell]]),
                    [f"row 1: Checked At {cell!r}"],
                )

    def test_a_registered_local_table_with_the_same_first_cell_is_accepted(
        self,
    ) -> None:
        schema = self.table(self.SCHEMA, "| f | text | none | A field | None |")
        local = self.table("| Field | Producer |", "| f | the collector |")
        body = md("# Reference: Sample", "## Interpretation", schema, local)
        self.assertEqual(self.rules(DATA_REFERENCE[0], self.DATA_PATH, body), [])
        # A header that matches no registered table exactly stays the core's.
        for header in ("| Field | Producer | Note |", "| Field | Type | Meaning |"):
            with self.subTest(header=header):
                drifted = md(
                    "# Reference: Sample",
                    "## Interpretation",
                    schema,
                    self.table(header),
                )
                self.assertEqual(
                    self.rules(DATA_REFERENCE[0], self.DATA_PATH, drifted),
                    ["BODY-TABLE-COLUMNS"],
                )

    def test_a_conditional_core_table_is_required_only_where_present(self) -> None:
        self.assertEqual(self.rules(GUIDE[0], GUIDE_PATH, guide_body("Run it.")), [])
        wrong = self.table(
            "| Step | Action | Expected Result | On Failure |", "| one | a | b | c |"
        )
        self.assertEqual(
            self.rules(GUIDE[0], GUIDE_PATH, guide_body(wrong)),
            ["BODY-CORE-TABLE-CELL"],
        )

    def test_a_conditional_core_table_with_a_drifted_first_column_is_refused(
        self,
    ) -> None:
        # Reviewer probe: a relabeled or dropped first column must not read as
        # "not rendered".
        for header in (
            "| Stage | Action | Expected Result | On Failure |",
            "| Action | Expected Result | On Failure |",
        ):
            with self.subTest(header=header):
                body = guide_body(self.table(header))
                self.assertEqual(
                    self.rules(GUIDE[0], GUIDE_PATH, body), ["BODY-TABLE-COLUMNS"]
                )
        unrelated = guide_body(self.table("| Stage | Owner |", "| one | platform |"))
        self.assertEqual(self.rules(GUIDE[0], GUIDE_PATH, unrelated), [])

    def test_a_template_is_checked_for_the_core_header_only(self) -> None:
        prompt = self.table(
            "| Step | Action | Expected Result | On Failure |",
            "| {{STEP}} | {{ACTION}} | {{RESULT}} | {{ON_FAILURE}} |",
        )
        self.assertEqual(
            self.rules(RUNBOOK[1], self.RUNBOOK_TEMPLATE, self.runbook(prompt)), []
        )
        self.assertEqual(
            self.rules(RUNBOOK[1], self.RUNBOOK_TEMPLATE, RUNBOOK_BODY),
            ["BODY-CORE-TABLE-MISSING"],
        )

    def test_task_and_forms_without_a_core_table_are_not_checked(self) -> None:
        for profile in self.profiles.values():
            if profile.mode == "native":
                continue
            core = any(table.table_id for table in profile.tables)
            task = bool(profile.body_contract and profile.body_contract.task_execution)
            if core and not task:
                continue
            with self.subTest(profile=profile.profile_id):
                self.assertEqual(
                    MARKDOWN._core_table_diagnostics(
                        GUIDE_PATH, profile, "# Title\n", "active"
                    ),
                    [],
                )

    def test_every_local_template_table_carries_its_authority(self) -> None:
        refs = {
            (profile["id"], table["name"]): table.get("authority_ref")
            for profile in self.raw["profiles"]
            for table in (profile.get("template_definition") or {}).get("tables", ())
            if "table_id" not in table
        }
        self.assertTrue(refs)
        self.assertEqual(set(refs.values()), {"WS-ADR-0013"})

    def test_a_local_template_table_without_authority_is_refused(self) -> None:
        raw = load_raw()
        table = next(
            t
            for t in profile_of(raw, RUNBOOK[1])["template_definition"]["tables"]
            if "table_id" not in t
        )
        del table["authority_ref"]
        self.assertIn("REGISTRY_SCHEMA", rules_of(raw))

    def test_every_current_document_of_a_core_role_passes(self) -> None:
        registry = repository_registry()
        checked = []
        found = []
        for path in CONTRACTS.enumerate_target_markdown(ROOT).current_paths:
            profile = CONTRACTS.classify_path(registry, path)
            if profile.mode == "native" or not any(t.table_id for t in profile.tables):
                continue
            checked.append(path)
            text = CONTRACTS.read_repository_text(ROOT, path)
            found += [
                f"{path}: {item.rule_id}"
                for item in MARKDOWN.validate_document_text(
                    text, path, profile, "strict"
                )
                if item.rule_id.startswith("BODY-CORE-")
                or item.rule_id == "BODY-TABLE-COLUMNS"
            ]
        self.assertTrue(checked)
        self.assertEqual(found, [])


class TemplateTwinTableTests(unittest.TestCase):
    """Two tabled twins may not name one source profile."""

    def second_twin(self, raw: dict, *, tables: bool) -> dict:
        twin = copy.deepcopy(profile_of(raw, GUIDE[1]))
        twin["id"] = "common/template-operation-guide-second"
        twin["path_pattern"] = (
            "^docs/99\\.templates/02\\.templates/05\\.operations/guide\\.second$"
        )
        if not tables:
            twin["template_definition"]["tables"] = []
        raw["profiles"].append(twin)
        return raw

    def test_the_repository_registry_names_each_source_once(self) -> None:
        self.assertNotIn("REGISTRY_TABLE_TWIN", rules_of(load_raw()))

    def test_a_source_named_by_two_tabled_twins_is_refused(self) -> None:
        raw = self.second_twin(load_raw(), tables=True)
        self.assertIn("REGISTRY_TABLE_TWIN", rules_of(raw))

    def test_a_second_twin_without_tables_is_not_refused(self) -> None:
        raw = self.second_twin(load_raw(), tables=False)
        # The twin rule stays silent; the core rule still asks every
        # guide template for the core guide.steps table.
        self.assertEqual(rules_of(raw), {"REGISTRY_CORE_TABLE"})


if __name__ == "__main__":
    unittest.main()
