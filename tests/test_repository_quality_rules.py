"""Independent synthetic cases for production repository-quality rules."""

import ast
import hashlib
import html
import importlib.util
import pathlib
import posixpath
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
            "hashlib": hashlib,
            "html": html,
            "posixpath": posixpath,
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
        area = "docs/00.workspace/02.architecture"
        source = 'flowchart LR\n  A["Read<br/>R&D"]\n  B{"Open?"}\n  A ==>|"Yes"| B'
        block = (
            '#### Steps\n\n<!-- DIAGRAM:START id="a-flow" type="process"\nmermaid:\n'
            f"{source}\n-->\n\n![What it shows](../02.architecture/03.diagrams/a-flow.svg)"
            "\n\n<!-- DIAGRAM:END -->\n"
        )
        shown = (
            '<title>T</title><text x="1">Read</text><text>R&amp;D</text>'
            "<text>Open?</text><text>YES</text></svg>"
        )

        def picture(text=block, body=shown):
            found = re.search(r"mermaid:\n(.*?)\n-->", text, re.S)
            digest = hashlib.sha256((found[1] if found else "").encode()).hexdigest()
            return f'<svg data-mermaid="sha256:{digest}">{body}'

        doc, image = (
            "docs/00.workspace/03.process/a.md",
            f"{area}/03.diagrams/a-flow.svg",
        )
        index = f"{area}/README.md"
        row = f"| `a-flow` | What it shows | `process` | Steps | `{doc}` |\n"

        def check(text=block, svg=None, rows=row, without=(), **more):
            files = {doc: text, image: svg or picture(text), index: rows, **more}
            files = {name: body for name, body in files.items() if name not in without}
            return gaps(set(files), files.__getitem__)

        self.assertEqual(check(), [])
        self.assertEqual(
            check("Prose names `DIAGRAM:START` only.\n", rows="", without=(image,)), []
        )
        self.assertEqual(check(block.replace("<br/>", "<br>")), [])
        chain = block.replace("| B\n", '| B ==>|"No"| C(["End"])\n')
        more = shown.replace("</svg>", "<text>NO</text><text>End</text></svg>")
        self.assertEqual(check(chain, picture(chain, more)), [])
        self.assertEqual(check(without=(image,)), [f"{doc}: a-flow has no {image}"])
        for text, body in (
            (block.replace("Open?", "Closed?"), shown),
            (block, shown.replace("<text>YES</text>", "")),
            (block, shown.replace("</svg>", "<text>Old</text></svg>")),
            (block, shown.replace("</svg>", "<text><tspan>Old</tspan></text></svg>")),
        ):
            with self.subTest(text=text, body=body):
                self.assertEqual(
                    check(text, picture(text, body)),
                    [f"{doc}: a-flow and its SVG show different text"],
                )
        # A moved arrow keeps every label, so only the digest shows it.
        moved = block.replace("A ==>", "B ==>").replace("| B\n", "| A\n")
        self.assertNotEqual(moved, block)
        self.assertEqual(
            check(moved, picture()), [f"{doc}: a-flow was drawn from another source"]
        )
        malformed = [f"{doc}: a DIAGRAM block is malformed"]
        for old, new in (
            ("==>", "-->"),
            ("<!-- DIAGRAM:END -->", ""),
            ("![What it shows]", "![]"),
            ('["Read<br/>R&D"]', "[Read<br/>R&D]"),
            ('|"Yes"|', "|Yes|"),
            ('==>|"Yes"|', "== Yes ==>"),
            ('==>|"Yes"|', "-. Yes .->"),
            ("<!-- DIAGRAM:START", "  <!-- DIAGRAM:START"),
            ('type="process"', 'type="flowchart"'),
        ):
            with self.subTest(new=new):
                self.assertEqual(
                    check(block.replace(old, new), rows="", without=(image,)), malformed
                )
        for link in ("./assets/a-flow.svg", "../02.architecture/03.diagrams/b.svg"):
            with self.subTest(link=link):
                text = re.sub(r"\]\(\S+\)", f"]({link})", block)
                self.assertEqual(
                    check(text),
                    [
                        f"{doc}: a-flow must link ../02.architecture/03.diagrams/a-flow.svg"
                    ],
                )
        other = "docs/00.workspace/03.process/b.md"
        self.assertEqual(
            check(**{other: block}), [f"{other}: a-flow is already used in {doc}"]
        )
        for stray in (
            f"{area}/03.diagrams/old.svg",
            "docs/00.workspace/03.process/assets/a.svg",
        ):
            with self.subTest(stray=stray):
                self.assertEqual(check(**{stray: ""}), [f"{stray}: no diagram uses it"])
        for rows in (
            row + row.replace("`process`", "context"),
            row + row,
            row.replace("Steps", "Other"),
            row.replace("`process`", "`context`"),
        ):
            with self.subTest(rows=rows):
                self.assertEqual(
                    check(rows=rows),
                    [f"{index}: a-flow needs its type, section and {doc}"],
                )
        for rows, expected in (
            ("", f"{index}: a-flow needs its type, section and {doc}"),
            (
                row.replace("a.md", "b.md"),
                f"{index}: a-flow needs its type, section and {doc}",
            ),
            (
                row + row.replace("a-flow", "gone"),
                f"{index}: gone is listed without a diagram",
            ),
        ):
            with self.subTest(rows=rows):
                self.assertEqual(check(rows=rows), [expected])
        for body in (
            "<script/>",
            '<g onload="fetch(1)"/>',
            "<!DOCTYPE svg>",
            "<IMAGE/>",
            "<svg:foreignObject/>",
            '<a href="https://x"/>',
            "<style>a{fill:URL(https://x)}</style>",
            "<style>@import 'x';</style>",
            "<style>a{fill:image-set('x')}</style>",
            '<set attributeName="href" to="https://x"/>',
        ):
            with self.subTest(body=body):
                svg = picture().replace("<title>", body + "<title>")
                self.assertEqual(
                    check(svg=svg), [f"{image}: loads something from outside"]
                )
        inside = '<use href="#x"/><path marker-end="url( #arrow)"/><title>'
        self.assertEqual(check(svg=picture().replace("<title>", inside)), [])
        runbook = {
            "docs/05.operations/x.md": block.replace(
                "../02.architecture/03.diagrams/", "./assets/"
            ),
            "docs/05.operations/assets/a-flow.svg": picture(),
        }
        self.assertEqual(gaps(set(runbook), runbook.__getitem__), [])
        self.assertEqual(
            gaps({"docs/98.archive/x.md"}, lambda path: "<!-- DIAGRAM:START"), []
        )

    def test_a_diagram_type_fits_its_section(self):
        gaps = self.rules["diagram_block_gaps"]
        area = "docs/00.workspace/02.architecture"
        digest = hashlib.sha256(b'A["x"]').hexdigest()

        def check(kind, section, folder="01.descriptions"):
            doc = f"{area}/{folder}/a.md"
            files = {
                doc: f"#### {section}\n\nText.\n\n"
                f'<!-- DIAGRAM:START id="a" type="{kind}"\nmermaid:\nA["x"]\n-->\n\n'
                "![Shown](../03.diagrams/a.svg)\n\n<!-- DIAGRAM:END -->\n",
                f"{area}/03.diagrams/a.svg": f'<svg data-mermaid="sha256:{digest}">'
                "<text>x</text></svg>",
                f"{area}/README.md": f"| `a` | Shown | `{kind}` | {section} | `{doc}` |\n",
            }
            return gaps(set(files), files.__getitem__)

        good = (
            ("context", "제어 평면 및 시스템 경계"),
            ("architecture", "구성 요소와 인터페이스"),
            ("process", "실행·수명주기 관점"),
            ("recovery", "실행·수명주기 관점"),
        )
        for kind, section in good:
            self.assertEqual(check(kind, section), [])
            wrong = next(name for _, name in good if name != section)
            self.assertIn(
                f"{area}/01.descriptions/a.md: a ({kind}) belongs in {section}",
                check(kind, wrong),
            )
        for stage in ("docs/02.architecture/01.descriptions", "docs/03.specs/0001-x"):
            held = {
                f"{stage}/a.md": '<!-- DIAGRAM:START id="a" type="process"\nmermaid:\n'
                'A["x"]\n-->\n\n![Shown](./assets/a.svg)\n\n<!-- DIAGRAM:END -->\n'
            }
            self.assertIn(
                f"{stage}/a.md: a decision or a design holds no DIAGRAM block",
                gaps(set(held), held.__getitem__),
            )
        doc = f"{area}/01.descriptions/a.md"
        self.assertEqual(
            check("architecture", "실행·수명주기 관점"),
            [f"{doc}: a (architecture) belongs in 구성 요소와 인터페이스"],
        )
        self.assertEqual(
            check("process", "실행·수명주기 관점", "02.decisions"),
            [
                f"{area}/02.decisions/a.md: a decision or a design holds no DIAGRAM block"
            ],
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
            "infrastructure/verify/verify.sh",
            # Every single file that a label names.
            *re.findall(
                r'"([A-Za-z0-9._-]+)"', (ROOT / ".github/labeler.yml").read_text()
            ),
        }
        self.assertEqual(parity(labeler, codeowners, registry, tracked), [])

        for path in ("newdir/a.txt", "new.toml", "gitops.txt"):
            with self.subTest(without_area=path):
                self.assertEqual(
                    parity(labeler, codeowners, registry, {*tracked, path}),
                    [f".github/labeler.yml gives no area label to {path}"],
                )
        # A directory narrowed to a part leaves the rest without a label.
        narrowed = {
            **labeler,
            "area/gitops": [
                {"changed-files": [{"any-glob-to-any-file": ["gitops/apps/**"]}]}
            ],
        }
        self.assertIn(
            ".github/labeler.yml gives no area label to gitops/README.md",
            parity(narrowed, codeowners, registry, tracked),
        )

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

        hidden = "CODEOWNERS {} hides the earlier {}"
        absent = "CODEOWNERS {} matches no tracked file"
        refused = "CODEOWNERS {} is not '*' or a plain path from the root"
        for extra, expected in (
            ("/scripts/ @other\n", "repeats an earlier path: /scripts/"),
            ("* @other\n", "repeats an earlier path: *"),
            ("/docs/ @other\n", hidden.format("/docs/", "/docs/00.workspace/")),
            ("/scripts @other\n", hidden.format("/scripts", "/scripts/")),
            ("* @other\n", hidden.format("*", "/scripts/")),
            # A narrower rule for the only file must not cover up the repeat.
            (
                "/scripts @other\n/scripts/qa.py @third\n",
                hidden.format("/scripts", "/scripts/"),
            ),
            ("/scripts-old/ @other\n", absent.format("/scripts-old/")),
            ("/scripts/qa.py/ @other\n", absent.format("/scripts/qa.py/")),
            *(
                (f"{pattern} @other\n", refused.format(pattern))
                for pattern in (
                    "**",
                    "/",
                    "docs/",
                    "qa.py",
                    "*.py",
                    "/docs/*",
                    "/docs/**",
                    "/script[s]/",
                    "!/scripts/",
                    "/scripts/./",
                    "/scripts/../docs/",
                    "/scripts//",
                )
            ),
        ):
            with self.subTest(codeowners=extra):
                gaps = parity(labeler, codeowners + extra, registry, tracked)
                self.assertTrue(
                    any(item.endswith(expected) for item in gaps), (expected, gaps)
                )
        for extra in (
            # A narrower rule after a broader one is the normal order, even when
            # it covers the only file of a required directory.
            "/scripts/qa.py @other\n",
            "/scripts @first\n/scripts/qa.py @other\n",
        ):
            rules = codeowners.replace("/scripts/ @buenhyden\n", "")
            text = rules + extra if "@first" in extra else codeowners + extra
            with self.subTest(allowed=extra):
                self.assertEqual(
                    [
                        item
                        for item in parity(labeler, text, registry, tracked)
                        if "missing registry-aligned" not in item
                    ],
                    [],
                )

        for hidden_text in (
            "# note\u2028/scripts/ ",
            "/scripts/\u2028",
            "/scripts/\u00a0",
            "\u00a0/scripts/ ",
            "# note\r/scripts/ ",
            "/scripts/\x0c",
            *(
                f"/scripts/{chr(code)}"
                for code in range(0x10000)
                if chr(code).isspace() and chr(code) not in " \t\n"
            ),
            *(f"/scripts/{char} " for char in "\x00\x7f\u200b\ufeff"),
        ):
            with self.subTest(hidden_text=hidden_text):
                text = codeowners.replace("/scripts/ ", hidden_text)
                self.assertIn(
                    ".github/CODEOWNERS has a character other than ASCII text",
                    parity(labeler, text, registry, tracked),
                )

        def label(globs):
            return [{"changed-files": [{"any-glob-to-any-file": globs}]}]

        both = "labeler.yml gives {} both {}"
        for changed, expected in (
            (
                {"area/scripts": label(["scripts/**", "gone.toml"])},
                "area/scripts has an unused glob: gone.toml",
            ),
            (
                {"area/scripts": label(["scripts/**", "gone/**"])},
                "area/scripts has an unused glob: gone/**",
            ),
            (
                {"area/scripts": label(["scripts/**", "scripts/**"])},
                "area/scripts repeats a glob: scripts/**",
            ),
            (
                {"area/scripts": label(["scripts/**", "tests/**"])},
                both.format(
                    "tests/test_repository_quality_rules.py",
                    "area/scripts and area/tests",
                ),
            ),
            (
                {"area/scripts": label(["scripts/**", "docs/00.workspace/README.md"])},
                both.format(
                    "docs/00.workspace/README.md", "area/documentation and area/scripts"
                ),
            ),
            (
                {"area/scripts": label(["scripts/**", "infrastructure/verify/**"])},
                both.format(
                    "infrastructure/verify/verify.sh",
                    "area/infrastructure and area/scripts and area/tests",
                ),
            ),
            (
                {
                    "area/tests": label(
                        [
                            "tests/**",
                            "infrastructure/verify/**",
                            "infrastructure/README.md",
                        ]
                    )
                },
                both.format(
                    "infrastructure/README.md", "area/infrastructure and area/tests"
                ),
            ),
        ):
            with self.subTest(labeler=expected):
                gaps = parity(
                    {**labeler, **changed},
                    codeowners,
                    registry,
                    {*tracked, "infrastructure/verify/verify.sh"},
                )
                self.assertTrue(any(item.endswith(expected) for item in gaps), gaps)
        plain = label("scripts/**")
        for config in (
            [],
            None,
            [{"changed-files": []}],
            label([]),
            label([["scripts/**"]]),
            label(["scripts/**", 123]),
            [*plain, *plain],
            [{"all": plain}],
            [{"changed-files": [{"all-globs-to-all-files": "scripts/**"}]}],
            [{"changed-files": plain[0]["changed-files"], "base-branch": "main"}],
            *(
                label(["scripts/**", glob])
                for glob in (
                    "**",
                    "!tests/**",
                    "tests/test_*.py",
                    "{scripts}/**",
                    "tests/{s..u}est.py",
                    "infrastructure/@(vault|x)/**",
                    "scripts/./**",
                    "scripts/../tests/**",
                    "scripts//**",
                    "scripts/",
                    "/scripts/**",
                )
            ),
        ):
            with self.subTest(refused=config):
                gaps = parity(
                    {**labeler, "area/scripts": config}, codeowners, registry, tracked
                )
                self.assertTrue(
                    any("area/scripts is not one plain list" in item for item in gaps),
                    gaps,
                )
        # The verify scripts are infrastructure and tests on purpose, and a
        # label outside area/* may share a glob with an area.
        self.assertEqual(
            parity(
                {**labeler, "review/extra": label(["scripts/**"])},
                codeowners,
                registry,
                {*tracked, "infrastructure/verify/verify.sh"},
            ),
            [],
        )


if __name__ == "__main__":
    unittest.main()
