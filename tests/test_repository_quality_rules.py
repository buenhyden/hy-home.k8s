"""Independent synthetic cases for production repository-quality rules."""

import ast
import html
import importlib.util
import pathlib
import re
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import document_contracts as contracts  # noqa: E402
from validation import document_content as content  # noqa: E402


class RepositoryQualityRuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = ROOT / "scripts/validation/repository/quality.py"
        tree = ast.parse(path.read_text())
        names = {
            "strip_multiline_html_comments",
            "visible_markdown_lines",
            "canonical_markdown_owns_generic_residue",
            "generic_template_residue_lines",
            "has_nearby_marker",
            "is_inert_prohibition",
            "is_bare_or_main_push",
            "is_unmarked_command",
            "is_task_evidence_record",
            "rel",
            "agents_router_gaps",
            "folder_claude_import_gaps",
            "diagram_block_gaps",
            "labeler_codeowners_registry_parity_gaps",
        }
        nodes = [
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name in names
        ]
        if {node.name for node in nodes} != names:
            raise AssertionError("production rule extraction is incomplete")
        residue = next(
            node
            for node in tree.body
            if isinstance(node, ast.Assign)
            and any(
                isinstance(t, ast.Name) and t.id == "authored_template_residue"
                for t in node.targets
            )
        )
        boundary = next(
            node
            for node in tree.body
            if isinstance(node, ast.Assign)
            and any(
                isinstance(t, ast.Name) and t.id == "command_boundary_rules"
                for t in node.targets
            )
        )
        push_pattern = next(
            node
            for node in tree.body
            if isinstance(node, ast.Assign)
            and any(
                isinstance(t, ast.Name) and t.id == "git_push_pattern"
                for t in node.targets
            )
        )
        allowed_push = next(
            node
            for node in tree.body
            if isinstance(node, ast.Assign)
            and any(
                isinstance(t, ast.Name) and t.id == "allowed_push_branch"
                for t in node.targets
            )
        )
        cls.rules = {
            "html": html,
            "re": re,
            "pathlib": pathlib,
            "root": ROOT,
            "document_registry": contracts.load_registry(ROOT),
            "classify_path": contracts.classify_path,
            "heading_contract": contracts.heading_contract,
            "DocumentContractError": contracts.DocumentContractError,
        }
        exec(
            compile(
                ast.Module(
                    body=[residue, boundary, push_pattern, allowed_push, *nodes],
                    type_ignores=[],
                ),
                str(path),
                "exec",
            ),
            cls.rules,
        )
        source = ROOT / "scripts/validate-markdown-profiles.py"
        spec = importlib.util.spec_from_file_location("selected_document_rules", source)
        cls.document_validator = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = cls.document_validator
        spec.loader.exec_module(cls.document_validator)
        cls.document_registry = cls.document_validator.load_registry(ROOT)

    def test_folder_agents_file_needs_its_human_router(self):
        gaps = self.rules["agents_router_gaps"]
        self.assertEqual(gaps({"AGENTS.md", "docs/AGENTS.md", "docs/README.md"}), [])
        self.assertEqual(gaps({"gitops/AGENTS.md"}), ["gitops/README.md"])
        self.assertEqual(
            gaps({".github/AGENTS.md", ".github/README.md"}),
            [".github/repository-surface.md"],
        )

    def test_folder_agents_file_needs_its_claude_import(self):
        gaps = self.rules["folder_claude_import_gaps"]
        good = {"docs/CLAUDE.md": "@AGENTS.md\n"}
        read = lambda path: good.get(path, "other\n")  # noqa: E731
        tracked = {"AGENTS.md", "CLAUDE.md", ".claude/CLAUDE.md", "docs/AGENTS.md"}
        self.assertEqual(gaps(tracked | {"docs/CLAUDE.md"}, read), [])
        self.assertEqual(gaps(tracked, read), ["docs/CLAUDE.md: missing"])
        self.assertEqual(
            gaps({"gitops/CLAUDE.md", "gitops/AGENTS.md"}, read),
            ["gitops/CLAUDE.md: content must be exactly @AGENTS.md"],
        )
        self.assertEqual(
            gaps({"policy/CLAUDE.md"}, lambda path: "@AGENTS.md\n"),
            ["policy/AGENTS.md: missing for policy/CLAUDE.md"],
        )
        self.assertEqual(gaps({"docs/98.archive/x/AGENTS.md"}, read), [])

    def test_a_diagram_block_matches_its_svg(self):
        gaps = self.rules["diagram_block_gaps"]
        block = (
            '<!-- DIAGRAM:START id="a-flow" type="flowchart"\nmermaid:\n'
            'flowchart LR\n  A["Read<br/>R&D"]\n  B{"Open?"}\n'
            '  A ==>|"Yes"| B\n-->\n![What it shows](./assets/a-flow.svg)\n'
            "<!-- DIAGRAM:END -->\n"
        )
        svg = (
            '<svg><title>T</title><text x="1">Read</text><text>R&amp;D</text>'
            "<text>Open?</text><text>YES</text></svg>"
        )
        doc, image = "docs/x/a.md", "docs/x/assets/a-flow.svg"

        def check(text=block, picture=svg, tracked=(doc, image), **more):
            files = {doc: text, image: picture, **more}
            return gaps(set(tracked) | set(more), files.__getitem__)

        self.assertEqual(check(), [])
        self.assertEqual(check("Prose names `DIAGRAM:START` only.\n"), [])
        self.assertEqual(check(block.replace("<br/>", "<br>")), [])
        chain = block.replace("| B\n", '| B ==>|"No"| C(["End"])\n')
        more = svg.replace("</svg>", "<text>NO</text><text>End</text></svg>")
        self.assertEqual(check(chain, more), [])
        self.assertEqual(check(tracked=(doc,)), [f"{doc}: a-flow has no {image}"])
        for text, picture in (
            (block.replace("Open?", "Closed?"), svg),
            (block, svg.replace("<text>YES</text>", "")),
            (block, svg.replace("</svg>", "<text>Old</text></svg>")),
            (block, svg.replace("</svg>", "<text><tspan>Old</tspan></text></svg>")),
        ):
            with self.subTest(text=text, picture=picture):
                self.assertEqual(
                    check(text, picture),
                    [f"{doc}: a-flow and its SVG show different text"],
                )
        malformed = [f"{doc}: a DIAGRAM block is malformed"]
        for old, new in (
            ("==>", "-->"),
            ("<!-- DIAGRAM:END -->", ""),
            ("(./assets/a-flow.svg)", "(./assets/other.svg)"),
            ("![What it shows]", "![]"),
            ('["Read<br/>R&D"]', "[Read<br/>R&D]"),
            ('|"Yes"|', "|Yes|"),
            ('==>|"Yes"|', "== Yes ==>"),
            ('==>|"Yes"|', "-. Yes .->"),
            ("<!-- DIAGRAM:START", "  <!-- DIAGRAM:START"),
        ):
            with self.subTest(new=new):
                self.assertEqual(check(block.replace(old, new)), malformed)
        self.assertEqual(
            check(**{"docs/y/b.md": block, "docs/y/assets/a-flow.svg": svg}),
            ["docs/y/b.md: a-flow is already used in docs/x/a.md"],
        )
        self.assertEqual(
            gaps({"docs/98.archive/x.md"}, lambda path: "<!-- DIAGRAM:START"), []
        )

    def test_current_collection_index_header_uses_shared_navigation_contract(self):
        validator = self.document_validator
        path = pathlib.PurePosixPath("docs/05.operations/01.guides/README.md")
        text = (ROOT / path).read_text(encoding="utf-8")
        profile = validator.classify_path(self.document_registry, path)
        self.assertEqual(
            validator.document_content_diagnostics(ROOT, path, profile, text), []
        )
        changed = text.replace("| Path |", "| 문서 |", 1)
        self.assertNotEqual(text, changed)
        issues = validator.document_content_diagnostics(ROOT, path, profile, changed)
        self.assertIn("DOC-INDEX-HEADER", {issue.rule_id for issue in issues})
        # The index is the core paths table, read from its core H2
        # whatever deeper heading holds it, and it takes no appended column.
        moved = text.replace("#### 문서 인덱스", "#### Documents", 1)
        self.assertNotEqual(text, moved)
        self.assertEqual(
            validator.document_content_diagnostics(ROOT, path, profile, moved), []
        )
        owner = text.replace(
            "| Path | Purpose |\n| --- | --- |",
            "| Path | Purpose | Owner |\n| --- | --- | --- |",
            1,
        )
        self.assertNotEqual(text, owner)
        issues = validator.document_content_diagnostics(ROOT, path, profile, owner)
        self.assertIn("DOC-INDEX-HEADER", {issue.rule_id for issue in issues})

    def test_selected_document_gate_keeps_live_matrix_relationships(self):
        validator = self.document_validator
        registry = self.document_registry

        def findings(relative, mutate=None):
            path = pathlib.PurePosixPath(relative)
            text = (ROOT / path).read_text(encoding="utf-8")
            if mutate is not None:
                changed = mutate(text)
                self.assertNotEqual(text, changed)
                text = changed
            profile = validator.classify_path(registry, path)
            return validator.document_content_diagnostics(ROOT, path, profile, text)

        for path in (
            "examples/README.md",
            ".github/repository-surface.md",
            "infrastructure/verify/README.md",
        ):
            with self.subTest(path=path):
                self.assertEqual(findings(path), [])

        mutations = (
            (
                "examples/README.md",
                lambda text: re.sub(
                    r"(?m)^###### Example Role Matrix$",
                    "###### Missing Example Role Matrix",
                    text,
                    count=1,
                ),
            ),
            (
                "examples/README.md",
                lambda text: text.replace("| `sample-app/` |", "| `missing-app/` |", 1),
            ),
            (
                ".github/repository-surface.md",
                lambda text: text.replace("No deploy CD", "Deploy CD", 1),
            ),
            (
                "infrastructure/verify/README.md",
                lambda text: re.sub(
                    r"(?m)^\| .*`verify-gitops\.sh`.*\n", "", text, count=1
                ),
            ),
        )
        for path, mutate in mutations:
            with self.subTest(path=path, mutation=mutate):
                self.assertTrue(findings(path, mutate))

    def test_incident_state_tracks_each_record_kind_independently(self):
        validator = self.document_validator
        path = pathlib.PurePosixPath("docs/05.operations/04.incidents/README.md")
        text = (ROOT / path).read_text(encoding="utf-8")
        profile = validator.classify_path(self.document_registry, path)
        self.assertEqual(
            validator.document_content_diagnostics(ROOT, path, profile, text), []
        )
        # A README that claims no records of either kind; the live README
        # lists a real incident record since inc-2026-0001.
        claimed_empty = re.sub(
            r"\|\s*`inc-\d{4}-\d{4}`(?:,\s*`inc-\d{4}-\d{4}`)*\s*\|",
            "| No tracked incident records. |",
            text,
            count=1,
        )
        self.assertIn("No tracked incident records.", claimed_empty)
        self.assertIn("No tracked postmortems.", claimed_empty)
        for filename in ("incident.md", "postmortem.md"):
            with self.subTest(filename=filename), tempfile.TemporaryDirectory() as temp:
                sample = (
                    pathlib.Path(temp)
                    / "docs/05.operations/04.incidents/2026/inc-0001-example"
                    / filename
                )
                sample.parent.mkdir(parents=True)
                sample.write_text("record", encoding="utf-8")
                findings = validator.document_content_diagnostics(
                    pathlib.Path(temp),
                    path,
                    profile,
                    claimed_empty,
                    registry=self.document_registry,
                )
                self.assertIn("DOC-INCIDENT-STATE", {item.rule_id for item in findings})

    def test_document_inventory_rejects_unsafe_or_incomplete_scans(self):
        validator = self.document_validator
        registry = self.document_registry
        guide = pathlib.PurePosixPath("docs/05.operations/01.guides/README.md")
        guide_profile = validator.classify_path(registry, guide)
        empty_index = "## Current Contents\n\n| Path | Purpose |\n| --- | --- |\n"
        with (
            tempfile.TemporaryDirectory() as temp,
            tempfile.TemporaryDirectory() as outside,
        ):
            root = pathlib.Path(temp)
            guide_parent = root / "docs/05.operations"
            guide_parent.mkdir(parents=True)
            (guide_parent / "guides").symlink_to(outside, target_is_directory=True)
            issues = validator.document_content_diagnostics(
                root, guide, guide_profile, empty_index, registry=registry
            )
            self.assertIn("DOC-INDEX-INPUT", {item.rule_id for item in issues})

        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            guides = root / "docs/05.operations/01.guides"
            guides.mkdir(parents=True)
            (guides / "linked.md").symlink_to(ROOT / guide)
            with self.assertRaises(content.BoundedInputError):
                content._children(root, "docs/05.operations/01.guides", "file")
            with mock.patch.object(content.os, "scandir", side_effect=PermissionError):
                with self.assertRaises(content.BoundedInputError):
                    content._children(root, "docs/05.operations/01.guides", "file")

        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            examples = root / "examples"
            examples.mkdir()
            for index in range(content.MAX_DIRECTORY_ENTRIES + 1):
                (examples / f"example-{index}").mkdir()
            with self.assertRaises(content.BoundedInputError):
                content._children(root, "examples", "dir")

        with (
            tempfile.TemporaryDirectory() as temp,
            tempfile.TemporaryDirectory() as outside,
        ):
            root = pathlib.Path(temp)
            incident = pathlib.PurePosixPath(
                "docs/05.operations/04.incidents/README.md"
            )
            incident_profile = validator.classify_path(registry, incident)
            incident_parent = root / "docs/05.operations"
            incident_parent.mkdir(parents=True)
            (incident_parent / "incidents").symlink_to(
                outside, target_is_directory=True
            )
            text = (ROOT / incident).read_text(encoding="utf-8")
            issues = validator.document_content_diagnostics(
                root, incident, incident_profile, text, registry=registry
            )
            self.assertIn("DOC-INCIDENT-INPUT", {item.rule_id for item in issues})

    def test_incident_inventory_reports_noncanonical_depth(self):
        validator = self.document_validator
        registry = self.document_registry
        path = pathlib.PurePosixPath("docs/05.operations/04.incidents/README.md")
        profile = validator.classify_path(registry, path)
        text = (ROOT / path).read_text(encoding="utf-8")
        for parts in (
            ("2026", "incident.md"),
            ("2026", "inc-0001-example", "deeper", "incident.md"),
        ):
            with self.subTest(parts=parts), tempfile.TemporaryDirectory() as temp:
                root = pathlib.Path(temp)
                misplaced = (
                    root / "docs/05.operations/04.incidents" / pathlib.Path(*parts)
                )
                misplaced.parent.mkdir(parents=True)
                misplaced.write_text("record", encoding="utf-8")
                issues = validator.document_content_diagnostics(
                    root, path, profile, text, registry=registry
                )
                self.assertIn("DOC-INCIDENT-PATH", {item.rule_id for item in issues})

    def test_readme_tables_retain_visible_headings_and_unique_diagnostics(self):
        title = "Probe Index"
        table = "\n| Name | Value |\n| --- | --- |\n| alpha | one |\n"
        parse = self.document_validator._document_content_table
        hidden_table = table.replace("alpha | one", "hidden | ignored")
        for hidden in (
            "",
            f"```markdown\n## {title}{hidden_table}```\n",
            f"~~~markdown\n### {title}{hidden_table}~~~\n",
            f"<!--\n## {title}{hidden_table}-->\n",
        ):
            with self.subTest(hidden=hidden):
                self.assertEqual(
                    parse(hidden + f"### {title}" + table, title),
                    (["Name", "Value"], [["alpha", "one"]]),
                )
        self.assertIsNone(parse(f"## {title}\n### {title}" + table, title))
        self.assertEqual(
            parse(f"## Contents\n\n#### {title}" + table, title),
            (["Name", "Value"], [["alpha", "one"]]),
        )
        for outer in ("##", "###"):
            self.assertIsNone(parse(f"{outer} {title}\n#### {title}" + table, title))
        self.assertIsNone(parse(f"#### {title}\n#### {title}" + table, title))
        self.assertIsNone(parse(f"##### {title}" + table, title))
        self.assertIsNone(parse(f"```markdown\n## {title}{table}```\n", title))

    def test_generic_residue_retains_lines_and_delegates_structural_markdown(self):
        residue = self.rules["generic_template_residue_lines"]
        self.assertEqual(residue("route: Use this " + "template"), [1])
        self.assertEqual(residue("Target: " + "docs/example.md"), [1])
        self.assertEqual(residue("valid configuration\n"), [])
        self.assertEqual(
            residue("valid\nTarget: " + "docs/example.md\nUse this " + "template"),
            [2, 3],
        )
        owns = self.rules["canonical_markdown_owns_generic_residue"]
        self.assertTrue(owns(ROOT / "docs/01.requirements/9999-projection.md"))
        # The AGENTS form gives the root AGENTS.md headings, so the canonical
        # Markdown check owns its residue; the native CLAUDE.md gateway stays out.
        self.assertTrue(owns(ROOT / "AGENTS.md"))
        self.assertTrue(owns(ROOT / "scripts/AGENTS.md"))
        self.assertFalse(owns(ROOT / "CLAUDE.md"))

    def test_secret_value_output_is_detected_with_or_without_namespace_flag(self):
        rule = next(
            pattern
            for label, pattern, _markers in self.rules["command_boundary_rules"]
            if label == "kubectl get secret yaml/json"
        )
        for command in (
            "kubectl get secret app -o yaml",
            'kubectl get secret app -o yaml""',
            "kubectl get secret app -o=json",
            "kubectl get secret app -oyaml",
            "kubectl -n argocd get secret argocd-external-valkey -o yaml",
            "kubectl --namespace apps get secrets -o json",
            "kubectl get secret app --output yaml",
            "kubectl get secret app --output=yaml",
            "kubectl get secret app --output=json''",
            "kubectl -n apps get secrets --output=json",
        ):
            with self.subTest(command=command):
                self.assertIsNotNone(rule.search(command))
        for option in ("-o ", "-o=", "--output ", "--output="):
            for value in ("yaml", "json"):
                for quote in ("'", '"'):
                    command = f"kubectl get secret app {option}{quote}{value}{quote}"
                    with self.subTest(command=command):
                        self.assertIsNotNone(rule.search(command))
        for command in (
            "kubectl -n argocd get secret argocd-local-tls -o jsonpath='{.type}'",
            "kubectl -n apps get secret app --output=jsonpath='{.type}'",
            "kubectl -n apps get secret app --output='jsonpath={.type}'",
            "kubectl get secret app -o 'json'path='{.type}'",
            "kubectl get secret app --output='json'path='{.type}'",
            "kubectl -n argocd get externalsecret argocd-external-valkey -o yaml",
            "kubectl -n headlamp get secret headlamp-tls",
            "kubectl get secret app -o 'yaml\"",
            "kubectl get secret app -o=\"json'",
            "kubectl get secret app --output='yaml\"",
        ):
            with self.subTest(command=command):
                self.assertIsNone(rule.search(command))

    def test_raw_secret_output_rejects_nearby_safety_claims(self):
        label, pattern, markers = next(
            row
            for row in self.rules["command_boundary_rules"]
            if row[0] == "kubectl get secret yaml/json"
        )
        decide = self.rules["is_unmarked_command"]
        raw = "kubectl -n apps get secret app -o yaml"
        for lines in (
            ["metadata-only redacted status-only jsonpath no secret value", raw],
            [raw + " # redacted metadata-only"],
            ["# prohibited-example: `kubectl get secret app -o yaml`", raw],
            ["redacted", "kubectl get secret app --output=yaml"],
            ["redacted", "kubectl get secret app -o 'yaml'"],
            ["redacted", 'kubectl get secret app --output="json"'],
            ["redacted", 'kubectl get secret app -o yaml""'],
            ["redacted", "kubectl get secret app --output=json''"],
        ):
            with self.subTest(lines=lines):
                self.assertTrue(
                    decide(lines, len(lines) - 1, label, pattern, markers, False)
                )
        self.assertFalse(
            decide(
                ["prohibited-example: `kubectl get secret app -o yaml`"],
                0,
                label,
                pattern,
                markers,
                True,
            )
        )
        self.assertFalse(
            decide(
                ["- do-not-run: `kubectl get secret app -o json`"],
                0,
                label,
                pattern,
                markers,
                True,
            )
        )
        self.assertFalse(
            decide(
                ['do-not-run: `kubectl get secret app --output="json"`'],
                0,
                label,
                pattern,
                markers,
                True,
            )
        )
        self.assertFalse(
            decide(
                ["kubectl get secret app --output='json'path='{.type}'"],
                0,
                label,
                pattern,
                markers,
                False,
            )
        )
        fenced = "```sh\n# do-not-run: `kubectl get secret app -o 'yaml'`\n```\n"
        visible = {index for index, _ in self.rules["visible_markdown_lines"](fenced)}
        self.assertNotIn(1, visible)
        self.assertTrue(
            decide(fenced.splitlines(), 1, label, pattern, markers, 1 in visible)
        )
        self.assertTrue(
            decide(
                ["prohibited-example: `kubectl get secret app -o yaml`"],
                0,
                label,
                pattern,
                markers,
                False,
            )
        )
        self.assertTrue(
            decide(
                ["# prohibited-example: `kubectl get secret app -o yaml`"],
                0,
                label,
                pattern,
                markers,
                True,
            )
        )
        self.assertTrue(
            decide(
                ["    prohibited-example: `kubectl get secret app -o yaml`"],
                0,
                label,
                pattern,
                markers,
                True,
            )
        )
        self.assertTrue(
            decide(
                ["> do-not-run: `kubectl get secret app -o yaml`"],
                0,
                label,
                pattern,
                markers,
                True,
            )
        )
        self.assertFalse(
            decide(
                ["kubectl -n apps get secret app -o jsonpath='{.type}'"],
                0,
                label,
                pattern,
                markers,
                False,
            )
        )

    def test_task_evidence_rows_cite_commands_as_records(self):
        record = self.rules["is_task_evidence_record"]
        row = "| EVD-011 | [VAL-X](../spec.md) | WORK-001 | Review | head | FAIL | scan of `kubectl apply` and `git push` removed | yes | none |"
        task = "docs/03.specs/0140-archive-check-removal/01.tasks/tsk-0001-archive-check-removal.md"
        self.assertTrue(record(task, row))
        self.assertFalse(record(task, "Run `kubectl apply -f app.yaml` now."))
        self.assertFalse(record(task, "| WORK-001 | `kubectl apply` |"))
        self.assertFalse(record("docs/05.operations/03.runbooks/0001-x.md", row))
        self.assertFalse(
            record("docs/03.specs/0140-archive-check-removal/spec.md", row)
        )

    def test_kubeconfig_rule_flags_only_mutating_config_commands(self):
        rule = next(
            entry
            for entry in self.rules["command_boundary_rules"]
            if entry[0] == "kubeconfig mutation"
        )
        pattern = rule[1]
        for command in (
            "kubectl config use-context prod",
            "kubectl config set-context dev",
            "kubectl config delete-context old",
            "kubectl config set users.x.token y",
            "aws eks update-kubeconfig --name c",
        ):
            self.assertIsNotNone(pattern.search(command), command)
        for command in (
            "kubectl config current-context",
            "kubectl config get-contexts",
            "kubectl config view --minify",
        ):
            self.assertIsNone(pattern.search(command), command)

    def test_prohibited_prose_does_not_hide_other_live_commands(self):
        decide = self.rules["is_unmarked_command"]
        label, pattern, markers = self.rules["command_boundary_rules"][0]
        fenced = "```sh\ndo-not-run: `kubectl apply -f app.yaml`\n```\n"
        visible = {index for index, _ in self.rules["visible_markdown_lines"](fenced)}
        self.assertNotIn(1, visible)
        self.assertTrue(
            decide(
                fenced.splitlines(),
                1,
                label,
                pattern,
                markers,
                1 in visible,
            )
        )
        self.assertFalse(
            decide(
                ["do-not-run: `kubectl apply -f app.yaml`"],
                0,
                label,
                pattern,
                markers,
                True,
            )
        )
        self.assertTrue(
            decide(
                ["do-not-run: `kubectl apply -f app.yaml`"],
                0,
                label,
                pattern,
                markers,
                False,
            )
        )
        self.assertTrue(
            decide(
                [
                    "do-not-run: `kubectl apply -f app.yaml`; kubectl apply -f other.yaml"
                ],
                0,
                label,
                pattern,
                markers,
                True,
            )
        )
        self.assertTrue(
            decide(
                ["kubectl apply -f app.yaml"],
                0,
                label,
                pattern,
                markers,
                True,
            )
        )
        push = self.rules["is_bare_or_main_push"]
        self.assertFalse(push("prohibited-example: `git push origin main`", True))
        self.assertTrue(push("prohibited-example: `git push origin main`", False))
        self.assertTrue(
            push("git push origin main # do-not-run: `git push origin main`", True)
        )

    def test_allowed_push_branch_matches_approved_prefixes(self):
        pattern = self.rules["allowed_push_branch"]
        for prefix in (
            "feat",
            "fix",
            "docs",
            "refactor",
            "test",
            "chore",
            "ci",
            "release",
            "hotfix",
            "codex",
            "claude",
            "antigravity",
            "dependabot",
        ):
            with self.subTest(prefix=prefix):
                self.assertIsNotNone(pattern.search(f"git push origin {prefix}/sample"))
        self.assertIsNone(pattern.search("git push origin main"))
        self.assertIsNone(pattern.search("git push origin renovate/sample"))

    def test_labeler_codeowners_registry_parity_gaps(self):
        import json
        import yaml

        parity = self.rules["labeler_codeowners_registry_parity_gaps"]
        labeler = yaml.safe_load((ROOT / ".github/labeler.yml").read_text())
        codeowners = (ROOT / ".github/CODEOWNERS").read_text()
        registry = json.loads((ROOT / "scripts/validation/registry.json").read_text())
        tracked = {
            ".agents/README.md",
            ".claude/settings.json",
            ".codex/hooks.json",
            ".github/CODEOWNERS",
            ".rtk/filters.toml",
            "docs/00.workspace/README.md",
            "docs/99.templates/registry.json",
            "examples/README.md",
            "gitops/README.md",
            "infrastructure/README.md",
            "policy/README.md",
            "scripts/qa.py",
            "secrets/README.md",
            "tests/test_repository_quality_rules.py",
        }
        self.assertEqual(parity(labeler, codeowners, registry, tracked), [])

        uncovered = parity(labeler, codeowners, registry, {*tracked, "newdir/a.txt"})
        self.assertTrue(any("newdir/" in item for item in uncovered))

        broken_labeler = {**labeler, "review/high-risk": []}
        high_risk_gaps = parity(broken_labeler, codeowners, registry, tracked)
        self.assertTrue(any(".github/CODEOWNERS" in item for item in high_risk_gaps))
        self.assertTrue(
            any("scripts/antigravity_hook.py" in item for item in high_risk_gaps)
        )

        broken_codeowners = codeowners.replace("/scripts/ @buenhyden\n", "")
        co_gaps = parity(labeler, broken_codeowners, registry, tracked)
        self.assertTrue(any("/scripts/" in item for item in co_gaps))

        stale_codeowners = codeowners + "\n/nonexistent/ @buenhyden\n"
        stale_gaps = parity(labeler, stale_codeowners, registry, tracked)
        self.assertTrue(any("/nonexistent/" in item for item in stale_gaps))

        for extra, expected in (
            ("/scripts/ @other\n", "repeats an earlier path: /scripts/"),
            ("* @other\n", "repeats an earlier path: *"),
            ("/docs/ @other\n", "/docs/00.workspace/ decides no tracked file"),
            ("/docs/** @other\n", "/docs/99.templates/ decides no tracked file"),
            ("docs/ @a\n/docs/ @b\n", "docs/ decides no tracked file"),
            ("/scripts @other\n", "/scripts/ decides no tracked file"),
            ("** @other\n", "/scripts/ decides no tracked file"),
            ("**/* @other\n", "/scripts/ decides no tracked file"),
            ("/scripts/qa.py @a\nqa.py @b\n", "/scripts/qa.py decides no tracked file"),
            ("/scripts/qa.py @a\n*.py @b\n", "/scripts/qa.py decides no tracked file"),
            ("/scripts-old/ @other\n", "/scripts-old/ decides no tracked file"),
            ("/script[s]/ @other\n", "/script[s]/ is not a plain path"),
            ("!/scripts/ @other\n", "!/scripts/ is not a plain path"),
        ):
            with self.subTest(codeowners=extra):
                gaps = parity(labeler, codeowners + extra, registry, tracked)
                self.assertTrue(any(expected in item for item in gaps), gaps)
        siblings = {
            *tracked,
            "README.md",
            "docs/index.md",
            "scripts/nested/a.py",
            *(f"{path.rsplit('/', 1)[0]}/sibling.txt" for path in tracked),
        }
        for extra in (
            # A narrower rule after a broader one is the normal order.
            "/scripts/qa.py @other\n",
            # The first rule still owns every nested README.
            "README.md @a\n/README.md @b\n",
            # "/docs/*" does not reach a nested file.
            "/docs/* @other\n",
            # A wildcard directory rule covers what is below it.
            "/scripts/n*/ @other\n",
            "/scripts/n* @other\n",
            # Every file of a required directory has a narrower rule.
            "/policy/README.md @a\n/policy/sibling.txt @a\n",
        ):
            with self.subTest(allowed=extra):
                self.assertEqual(
                    parity(
                        labeler,
                        codeowners + extra,
                        registry,
                        siblings,
                    ),
                    [],
                )

        def label(*globs):
            return [{"changed-files": [{"any-glob-to-any-file": list(globs)}]}]

        for changed, expected in (
            (
                {"area/scripts": label("scripts/**", "scripts/**")},
                "area/scripts repeats a glob: scripts/**",
            ),
            (
                {"area/scripts": label("scripts/**", "{policy,scripts}/**")},
                "area/scripts repeats a glob: scripts/**",
            ),
            (
                {"area/scripts": label("scripts/**", "tests/**")},
                "gives tests/test_repository_quality_rules.py both "
                "area/scripts and area/tests",
            ),
            (
                {"area/scripts": label("scripts/**", "infrastructure/verify/**")},
                "gives infrastructure/verify/verify.sh both area/infrastructure "
                "and area/scripts and area/tests",
            ),
            (
                {
                    "area/scripts": [
                        {
                            "all": [
                                {
                                    "changed-files": [
                                        {"any-glob-to-any-file": "scripts/**"},
                                        {"all-globs-to-all-files": "!scripts/x/**"},
                                    ]
                                }
                            ]
                        }
                    ]
                },
                "area/scripts is not a plain any-glob-to-any-file list",
            ),
            (
                {
                    "area/scripts": [
                        *label("scripts/**"),
                        {"changed-files": [{"all-globs-to-any-file": ["!scripts/**"]}]},
                    ]
                },
                "area/scripts is not a plain any-glob-to-any-file list",
            ),
            (
                {"area/scripts": label("scripts/**", "infrastructure/@(vault|x)/**")},
                "area/scripts is not a plain any-glob-to-any-file list",
            ),
            (
                {
                    "area/tests": label(
                        "tests/**", "infrastructure/verify/**", "infrastructure/*.md"
                    )
                },
                "gives infrastructure/README.md both area/infrastructure and area/tests",
            ),
            (
                {"area/scripts": label("scripts/**", "!tests/**")},
                "area/scripts is not a plain any-glob-to-any-file list",
            ),
            (
                {
                    "area/scripts": [
                        *label("scripts/**"),
                        {"changed-files": [{"all-globs-to-any-file": ["tests/**"]}]},
                    ]
                },
                "area/scripts is not a plain any-glob-to-any-file list",
            ),
            (
                {"area/scripts": label("scripts/**", "tests/test_*.py")},
                "gives tests/test_repository_quality_rules.py both "
                "area/scripts and area/tests",
            ),
        ):
            with self.subTest(labeler=expected):
                gaps = parity(
                    {**labeler, **changed},
                    codeowners,
                    registry,
                    {*tracked, "infrastructure/verify/verify.sh"},
                )
                self.assertTrue(any(expected in item for item in gaps), gaps)
        # The verify scripts are infrastructure and tests on purpose, and a
        # label outside area/* may share a glob with an area.
        self.assertEqual(
            parity(
                {**labeler, "review/extra": label("scripts/**")},
                codeowners,
                registry,
                {*tracked, "infrastructure/verify/verify.sh"},
            ),
            [],
        )


if __name__ == "__main__":
    unittest.main()
