"""Each gate is selected when a file it loads changes.

These cases read every script of the repository, so any script can break them.
They belong to the `tooling-ownership` suite, which every script selects; the
cases that read only the registry stay in `test_validate_affected_surfaces.py`.
"""

from __future__ import annotations

import ast
import importlib.util
import json
import posixpath
import re
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = ROOT / "tests/fixtures/validation-surfaces.json"
REGISTER_PATH = "docs/99.templates/01.contracts/governance-ownership.json"
SUITE_FOLDER = "scripts/validation/contract-suites"
TRACED_FOLDERS = (
    "scripts",
    "tests",
    ".agents/skills",
    ".claude/hooks",
    ".codex/hooks",
)


def load_validator():
    spec = importlib.util.spec_from_file_location(
        "gate_load_routes", ROOT / "scripts/validate-affected-surfaces.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _traced_sources() -> dict[str, str]:
    """Every script the trace reads, by path."""
    return {
        path.relative_to(ROOT).as_posix(): path.read_text(encoding="utf-8")
        for base in TRACED_FOLDERS
        for path in (ROOT / base).rglob("*")
        if path.suffix in {".py", ".sh"}
        # A package marker that is empty or one docstring cannot break a reader.
        and not (
            path.name == "__init__.py"
            and all(
                isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
                for node in ast.parse(path.read_text(encoding="utf-8")).body
            )
        )
    }


def _loaded_files(path: str, sources: dict[str, str]) -> set[str]:
    """Files one program loads, read from its text.

    Traced in Python: `import` statements at any depth, the positional module
    name of `import_module`, and a literal script path that is itself a call
    argument, a list item, an assigned value or the right side of `/`. Traced in
    shell: a script path as written, without a leading `./`, `$DIR/` or `${DIR}/`,
    read from the root, from `scripts/` or from the program's own folder.

    Any other form is not traced, and neither is a file that is not `.py` or `.sh`.
    """

    def known(name: str) -> set[str]:
        beside = posixpath.normpath(f"{posixpath.dirname(path)}/{name}")
        return {item for item in (name, f"scripts/{name}", beside) if item in sources}

    if path.endswith(".sh"):
        code = re.sub(r"(?m)^\s*#.*$", "", sources[path])
        return {
            item
            for name in re.findall(
                r"(?:\$\{?\w+\}?/|\./)?([\w./-]+\.(?:py|sh))\b", code
            )
            for item in known(name)
        } - {path}

    def module(name: str) -> set[str]:
        parts = name.replace(".", "/").split("/")
        found = known("/".join(parts) + ".py")
        for end in range(1, len(parts) + 1):
            found |= known("/".join(parts[:end]) + "/__init__.py")
        return found

    found: set[str] = set()
    for node in ast.walk(ast.parse(sources[path])):
        values: list[ast.expr | None] = []
        if isinstance(node, ast.Import):
            for alias in node.names:
                found |= module(alias.name)
        elif isinstance(node, ast.ImportFrom):
            package = path.split("/")[: -node.level] if node.level else []
            base = "/".join([*package, *([node.module] if node.module else [])])
            for name in (base, *(f"{base}/{alias.name}" for alias in node.names)):
                found |= module(name)
        elif isinstance(node, ast.Call):
            values = [*node.args, *(keyword.value for keyword in node.keywords)]
            if ast.unparse(node.func).endswith("import_module"):
                for value in node.args:
                    if isinstance(value, ast.Constant) and isinstance(value.value, str):
                        found |= module(value.value)
        elif isinstance(node, ast.BinOp):
            values = [node.right]
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            values = [node.value]
        elif isinstance(node, ast.List):
            values = list(node.elts)
        for value in values:
            if (
                isinstance(value, ast.Constant)
                and isinstance(value.value, str)
                and value.value.endswith((".py", ".sh"))
            ):
                found |= known(value.value)
    return found - {path}


class GateLoadRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.validator = load_validator()
        cls.contract = cls.validator.validate_contract(ROOT)
        cls.fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))

    def test_every_input_of_these_cases_selects_their_suite(self) -> None:
        # Otherwise a change could break a case here that no selected gate runs.
        inputs = {
            *_traced_sources(),
            *(
                path.relative_to(ROOT).as_posix()
                for path in (ROOT / SUITE_FOLDER).glob("*.json")
            ),
            FIXTURE_PATH.relative_to(ROOT).as_posix(),
            REGISTER_PATH,
            "scripts/validation/registry.json",
            # A script that does not exist yet must be covered as well.
            "scripts/new-tool.py",
            "scripts/validation/new_reader.py",
            ".agents/skills/new-skill/scripts/check.py",
            ".claude/hooks/new-hook.sh",
            ".codex/hooks/new-hook.sh",
        }
        for path in sorted(inputs):
            with self.subTest(path=path):
                self.assertTrue(self.selects(path, "tooling-ownership-tests"))

    # Both run in the staged lane only, where they are selected for every path.
    STAGED_ONLY_GATES = {"selected-style", "selected-nonstyle"}

    # A load that runs in one mode of the loader, and the gates that use the mode.
    # Other readers of the loader do not depend on the module through it.
    CONDITIONAL_LOADS = {
        # Only the recovery command reads the owner of another store.
        ("scripts/workspace_memory.py", "scripts/session_analysis.py"): {
            "workspace-memory-regressions"
        },
        ("scripts/workspace_memory.py", "scripts/session_capture.py"): {
            "workspace-memory-regressions"
        },
        # `--manifest-paths`, the mode of k8s-manifests and policy-gates, returns
        # before the schema evaluation.
        (
            "scripts/validation/platform/assurance.py",
            "scripts/json_schema_validation.py",
        ): {"platform-assurance", "cluster-gate-tests"},
    }

    def selects(self, path: str, gate: str) -> bool:
        selected = self.validator.select_paths(self.contract, [path], "affected", ROOT)
        return gate in selected["validators"]

    def gate_programs(self, gate: dict) -> set[str]:
        """The gate's own program, or the test modules of its contract suite."""
        argv = gate["argv"]
        if argv[1] != "scripts/run-contract-tests.py":
            return {argv[1]}
        suite = argv[argv.index("--suite") + 1]
        modules = json.loads(
            (ROOT / f"scripts/validation/contract-suites/{suite}.json").read_text(
                encoding="utf-8"
            )
        )
        return {f"{module.replace('.', '/')}.py" for module in modules}

    def test_a_gate_runs_when_a_file_its_program_loads_changes(self) -> None:
        """A traced load that does not select its gate stands in `knownRouteGaps`
        under that gate, with the reason, after `CONDITIONAL_LOADS` are left out.

        A gate with its own program is traced to the end. A contract suite is
        focused, so it is traced only to the files that its test modules, or a
        helper under `tests/` they use, load themselves. What those files load in
        turn is not required to select the suite, even where a test reaches it.

        A new gap fails here until it is routed or listed, and an entry fails once
        it is routed or no longer loaded. Review decides whether the reason of an
        entry holds; this test cannot. `_loaded_files` states what the trace does
        not read.
        """
        sources = _traced_sources()
        loads = {path: _loaded_files(path, sources) for path in sources}
        for (loader, module), gates in self.CONDITIONAL_LOADS.items():
            self.assertIn(module, loads[loader])
            loads[loader].remove(module)
            for gate in gates:
                with self.subTest(gate=gate, path=module):
                    self.assertTrue(self.selects(module, gate))
        staged_only = set()
        gaps: dict[str, set[str]] = {}
        for gate in self.contract["validators"]:
            if "affected" not in gate["lanes"]:
                staged_only.add(gate["id"])
                continue
            readers = self.gate_programs(gate)
            self.assertLessEqual(readers, set(sources), gate["id"])
            suite = gate["argv"][1] == "scripts/run-contract-tests.py"
            pending = list(readers)
            while pending:
                new = loads[pending.pop()] - readers
                readers |= new
                pending.extend(
                    path for path in new if not suite or path.startswith("tests/")
                )
            missed = {path for path in readers if not self.selects(path, gate["id"])}
            if missed:
                gaps[gate["id"]] = missed
        self.assertEqual(staged_only, self.STAGED_ONLY_GATES)
        listed = self.fixture["knownRouteGaps"]
        self.assertEqual(gaps, {gate: set(paths) for gate, paths in listed.items()})
        for gate, paths in listed.items():
            for path, reason in paths.items():
                with self.subTest(gate=gate, path=path):
                    self.assertTrue(reason.strip())

    def test_the_dependency_trace_reads_each_supported_load(self) -> None:
        body = "x = 1\n"
        sources = {
            "scripts/a.py": body,
            "scripts/b-c.py": body,
            "scripts/pkg/__init__.py": body,
            "scripts/pkg/d.py": body,
            "scripts/pkg/e.py": "from .d import x\nfrom . import f\n",
            "scripts/pkg/f.py": body,
            "scripts/g.sh": "python3 scripts/a.py\n",
        }
        for text, expected in (
            ("import a\n", {"scripts/a.py"}),
            ("def late():\n    from a import x\n", {"scripts/a.py"}),
            ("from pkg import d\n", {"scripts/pkg/__init__.py", "scripts/pkg/d.py"}),
            ("import_module('b-c')\n", {"scripts/b-c.py"}),
            ("load('n', 'scripts/a.py')\n", {"scripts/a.py"}),
            ("p = ROOT / 'scripts' / 'b-c.py'\n", {"scripts/b-c.py"}),
            ("load(path='scripts/a.py')\n", {"scripts/a.py"}),
            ("run(['bash', 'scripts/g.sh'])\n", {"scripts/g.sh"}),
            ("SELECTOR = 'scripts/a.py'\n", {"scripts/a.py"}),
            ("NAMES = {'scripts/a.py'}\n", set()),
            ("for name in ('scripts/a.py',):\n    pass\n", set()),
        ):
            with self.subTest(text=text):
                self.assertEqual(
                    _loaded_files("scripts/t.py", {**sources, "scripts/t.py": text}),
                    expected,
                )
        self.assertEqual(
            _loaded_files("scripts/pkg/e.py", sources),
            {"scripts/pkg/__init__.py", "scripts/pkg/d.py", "scripts/pkg/f.py"},
        )
        for command in (
            "python3 scripts/a.py",
            "python3 ./scripts/a.py",
            '"$PY" "$PROJECT_DIR/scripts/a.py" --root .',
            '"$PY" "${SCRIPT_DIR}/a.py"',
            'GUARD="$DIR/../scripts/a.py"',
        ):
            with self.subTest(command=command):
                self.assertEqual(
                    _loaded_files("scripts/g.sh", {**sources, "scripts/g.sh": command}),
                    {"scripts/a.py"},
                )

    def test_a_module_other_scripts_import_selects_a_regression_suite(self) -> None:
        # A shared helper on the catch-all route would reach its readers without
        # one regression, so a defect there could pass every selected gate.
        sources = {
            path.relative_to(ROOT).as_posix(): path.read_text(encoding="utf-8")
            for path in sorted((ROOT / "scripts").rglob("*.py"))
        }
        imported = {
            name.rpartition(".")[2]
            for text in sources.values()
            for name in re.findall(r"(?m)^[ \t]*(?:from|import)[ \t]+([\w.]+)", text)
        }
        shared = [path for path in sources if Path(path).stem in imported]
        self.assertIn("scripts/json_schema_validation.py", shared)
        for path in shared:
            with self.subTest(path=path):
                selected = self.validator.select_paths(
                    self.contract, [path], "affected", ROOT
                )
                self.assertTrue(
                    [
                        gate
                        for gate in selected["validators"]
                        if gate.endswith(("-tests", "-regressions"))
                        and gate != "tooling-ownership-tests"
                    ],
                    selected["validators"],
                )

    def test_a_path_the_ownership_register_names_selects_its_gate(self) -> None:
        # A rename or removal of such a path breaks the register, so the gate
        # that reads the register must run even when nothing else changes.
        register = json.loads((ROOT / REGISTER_PATH).read_text(encoding="utf-8"))

        def named(value: object) -> set[str]:
            if isinstance(value, dict):
                return set().union(*map(named, value.values()))
            if isinstance(value, list):
                return set().union(*map(named, value))
            return {value} if isinstance(value, str) and "/" in value else set()

        paths = {path for path in named(register) if (ROOT / path).is_file()}
        self.assertIn("scripts/request_brief.py", paths)
        for path in sorted(paths):
            with self.subTest(path=path):
                selected = self.validator.select_paths(
                    self.contract, [path], "affected", ROOT
                )
                self.assertIn("document-contract-registry", selected["validators"])

    def test_guides_named_by_the_document_suite_keep_its_regression(self) -> None:
        spec = importlib.util.spec_from_file_location(
            "run_contract_tests", ROOT / "scripts/run-contract-tests.py"
        )
        runner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runner)
        # A governance document counts as read by name when a suite module
        # opens it: its path is named within three lines of a file read. A
        # path that only names a classification case is not a read.
        guide = re.compile(
            r"(?:docs/00\.workspace/(?:[0-9a-z.]+/)*[a-z0-9-]+\.md"
            r"|\.agents/(?:governance|workflows|knowledge|prompts)/[a-z0-9-]+\.md)"
        )
        suite_gates = (
            ("document", "document-contract-tests"),
            ("document-forms", "document-forms-tests"),
            ("document-readers", "document-readers-tests"),
            ("document-tasks", "document-tasks-tests"),
        )
        found_any = False
        for suite_name, gate_id in suite_gates:
            named = set()
            for module in runner.SUITES[suite_name]:
                lines = (
                    (ROOT / f"{module.replace('.', '/')}.py")
                    .read_text(encoding="utf-8")
                    .splitlines()
                )
                for index, line in enumerate(lines):
                    window = "\n".join(lines[index : index + 4])
                    if "read_text(" in window or "open(" in window:
                        named.update(guide.findall(line))
            for path in sorted(named):
                if (ROOT / path).is_file():
                    found_any = True
                    with self.subTest(suite=suite_name, path=path):
                        selected = self.validator.select_paths(
                            self.contract, [path], "affected", ROOT
                        )["validators"]
                        self.assertIn(gate_id, selected)
        self.assertTrue(found_any)


if __name__ == "__main__":
    unittest.main()
