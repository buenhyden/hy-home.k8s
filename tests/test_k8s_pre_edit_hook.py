"""Path-resolution and trust-boundary regressions for the pre-edit guard.

The guard runs at PreToolUse on both providers: Bash|Write|Edit|MultiEdit on
Claude and Bash|apply_patch on Codex. It must accept any path inside this
repository, including any of its linked worktrees, reject every path outside
it, and never run an executable selected by tool input. Codex supplies no
`CLAUDE_PROJECT_DIR`, so the guard derives the root from Git instead.
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import document_authority as AUTHORITY  # noqa: E402
import request_brief as BRIEF  # noqa: E402

HOOK_PATH = ROOT / ".claude/hooks/k8s-pre-edit.sh"
GUARD_PATH = ROOT / "scripts/provider_write_guard.py"
CODEX_ADAPTER_PATH = ROOT / ".codex/hooks/pre-tool-use.sh"
CODEX_REGISTRATION_PATH = ROOT / ".codex/hooks.json"
SELECTOR_RELATIVE_PATH = "scripts/select-affected-surfaces.py"
SAMPLE_DOCUMENT = "docs/01.requirements/README.md"


# The path and trust tests run for an admitted request: each call
# carries a fixture session whose receipt is admitted for its repository,
# unless the caller supplies its own receipt directory.
_BRIEF_STATE = tempfile.TemporaryDirectory(prefix="pre-edit-brief-")
FIXTURE_SESSION = "fixture-session"


def admitted(payload: str, root: Path, provider: str, env: dict) -> str:
    if BRIEF.STATE_ENV in env:
        return payload
    env[BRIEF.STATE_ENV] = _BRIEF_STATE.name
    try:
        data = json.loads(payload)
    except ValueError:
        return payload
    if not isinstance(data, dict):
        return payload
    data.setdefault("session_id", FIXTURE_SESSION)
    directory = Path(_BRIEF_STATE.name)
    directory.chmod(0o700)
    receipt = {
        "request_id": "fixture-request",
        "state": "admitted",
        "root": str(Path(root).resolve()),
        "workspace": BRIEF.workspace(str(root)),
        "turn": data.get("turn_id"),
    }
    BRIEF._save(BRIEF._path(directory, provider, data["session_id"]), receipt)
    return json.dumps(data)


def run_hook(
    payload: str,
    project_dir: Path,
    environment: dict | None = None,
    request_root: Path | None = None,
):
    """Invoke the production hook with one raw JSON payload on stdin.

    `request_root` is where the admitted request lives; a linked worktree
    holds it only after a handoff, so worktree edits name it explicitly.
    """
    env = dict(os.environ)
    env["CLAUDE_PROJECT_DIR"] = str(project_dir)
    if environment:
        env.update(environment)
    payload = admitted(payload, request_root or project_dir, "claude", env)
    return subprocess.run(
        ("bash", str(HOOK_PATH)),
        input=payload,
        capture_output=True,
        text=True,
        env=env,
        timeout=300,
    )


def run_codex_adapter(payload: str, cwd: Path, environment: dict | None = None):
    """Invoke the Codex adapter: no Claude variables, Git root only."""
    env = {
        key: value for key, value in os.environ.items() if not key.startswith("CLAUDE_")
    }
    if environment:
        env.update(environment)
    payload = admitted(payload, cwd, "codex", env)
    return subprocess.run(
        ("bash", str(CODEX_ADAPTER_PATH)),
        input=payload,
        capture_output=True,
        text=True,
        env=env,
        cwd=str(cwd),
        timeout=300,
    )


def run_hook_without_project_dir(payload: str, cwd: Path):
    """Invoke the guard the way Codex does: no project variable, Git root only."""
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in ("CLAUDE_PROJECT_DIR", "CLAUDE_TOOL_INPUT_FILE_PATH")
    }
    payload = admitted(payload, cwd, "claude", env)
    return subprocess.run(
        ("bash", str(HOOK_PATH)),
        input=payload,
        capture_output=True,
        text=True,
        env=env,
        cwd=str(cwd),
        timeout=300,
    )


def scalar_payload(path: str) -> str:
    return json.dumps({"tool_input": {"file_path": path}})


def collection_payload(paths: tuple[str, ...]) -> str:
    return json.dumps({"tool_input": {"files": list(paths)}})


_LINKED_FIXTURE = None


def setUpModule():
    """Use disposable matching revisions, never mutate a user's linked checkout."""
    global _LINKED_FIXTURE
    _LINKED_FIXTURE = tempfile.TemporaryDirectory(prefix="pre-edit-linked-fixture-")
    main = Path(_LINKED_FIXTURE.name) / "main"
    linked = Path(_LINKED_FIXTURE.name) / "linked"
    try:
        subprocess.run(
            ["git", "clone", "--quiet", "--shared", str(ROOT), str(main)],
            check=True,
            capture_output=True,
            timeout=60,
        )
        subprocess.run(
            [
                "git",
                "-C",
                str(main),
                "worktree",
                "add",
                "--quiet",
                "--detach",
                str(linked),
                "HEAD",
            ],
            check=True,
            capture_output=True,
            timeout=60,
        )
        # The guard reads each checkout's registry, and a checkout of HEAD
        # holds the registry of the previous commit while a registry change is
        # in flight. Carry the registry this tree carries so the fixture stays a
        # matching revision of it.
        for checkout in (main, linked):
            shutil.copyfile(
                ROOT / "docs/99.templates/registry.json",
                checkout / "docs/99.templates/registry.json",
            )
            # The registry names its forms by path, so a form-tree move in
            # flight (Q07) travels with it.
            forms = checkout / "docs/99.templates/02.templates"
            if not forms.exists():
                shutil.copytree(ROOT / "docs/99.templates/02.templates", forms)
    except BaseException:
        _LINKED_FIXTURE.cleanup()
        _LINKED_FIXTURE = None
        raise


def tearDownModule():
    _BRIEF_STATE.cleanup()
    if _LINKED_FIXTURE is not None:
        _LINKED_FIXTURE.cleanup()


def repository_worktrees() -> tuple[Path, ...]:
    return (Path(_LINKED_FIXTURE.name) / "linked",)


def main_checkout() -> Path:
    return Path(_LINKED_FIXTURE.name) / "main"


class PreEditAcceptanceTest(unittest.TestCase):
    """Paths inside this repository are accepted and resolved to their own root."""

    def test_common_governance_path_is_accepted_without_qa(self):
        result = run_hook(
            scalar_payload("docs/00.workspace/04.quality/0001-quality.md"), ROOT
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("qa profile=", result.stdout + result.stderr)

    def test_repository_relative_path_is_accepted(self):
        result = run_hook(scalar_payload(SAMPLE_DOCUMENT), ROOT)

        self.assertEqual(result.returncode, 0, result.stderr)

    def test_absolute_path_in_project_dir_is_accepted(self):
        result = run_hook(scalar_payload(str(ROOT / SAMPLE_DOCUMENT)), ROOT)

        self.assertEqual(result.returncode, 0, result.stderr)

    def test_path_in_a_linked_worktree_is_accepted(self):
        worktrees = repository_worktrees()
        if not worktrees:
            self.skipTest("repository has no linked worktree to exercise")
        worktree = worktrees[0]

        result = run_hook(
            scalar_payload(str(worktree / SAMPLE_DOCUMENT)),
            main_checkout(),
            request_root=worktree,
        )

        self.assertEqual(result.returncode, 0, result.stderr)

    def test_worktree_path_resolves_against_its_own_root(self):
        """A worktree path must not survive as `.worktrees/<name>/...`.

        Linked worktrees may live under the main checkout, so a plain prefix
        strip yields a path relative to the wrong tree.
        """
        worktrees = repository_worktrees()
        if not worktrees:
            self.skipTest("repository has no linked worktree to exercise")
        worktree = worktrees[0]

        result = run_hook(
            scalar_payload(str(worktree / SAMPLE_DOCUMENT)),
            main_checkout(),
            request_root=worktree,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"`{SAMPLE_DOCUMENT}`", result.stdout)
        self.assertNotIn(".worktrees/", result.stdout)

    def test_not_yet_existing_deep_path_is_accepted(self):
        """`Write` creates files, so resolution cannot require the path to exist."""
        target = ROOT / "docs/03.specs/9999-not-created-yet/spec.md"
        self.assertFalse(target.exists())

        result = run_hook(scalar_payload(str(target)), ROOT)

        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unvalidated_archive_path_needs_no_profile(self):
        for target in ("docs/98.archive/README.md", "docs/98.archive/completed/x.md"):
            result = run_hook(scalar_payload(target), ROOT)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("HOOK-DOC-ROUTE", result.stderr)

    def test_terminal_requirement_route_is_selected_from_registry(self):
        target = "docs/01.requirements/9999-example-feature.md"

        result = run_hook(scalar_payload(target), ROOT)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("`sdlc/requirement`", result.stdout)
        self.assertIn(
            "`docs/99.templates/02.templates/01.requirements/requirement-package.template.md`",
            result.stdout,
        )

    def test_terminal_spec_task_route_is_selected_from_registry(self):
        target = "docs/03.specs/9999-example-feature/01.tasks/tsk-0001-implement.md"

        result = run_hook(scalar_payload(target), ROOT)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("`sdlc/task`", result.stdout)
        self.assertIn(
            "`docs/99.templates/02.templates/03.specs/task.template.md`",
            result.stdout,
        )


class PreEditRejectionTest(unittest.TestCase):
    """Every path outside this repository fails closed with its own code."""

    def assert_rejected(self, payload: str, code: str, project_dir: Path = ROOT):
        result = run_hook(payload, project_dir)

        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn(code, result.stderr)

    def test_system_path_outside_the_repository_is_rejected(self):
        self.assert_rejected(scalar_payload("/etc/passwd"), "HOOK-PATH-ROOT")

    def test_temporary_path_outside_the_repository_is_rejected(self):
        self.assert_rejected(scalar_payload("/tmp/evil.md"), "HOOK-PATH-ROOT")

    def test_credential_path_outside_the_repository_is_rejected(self):
        home = Path(os.path.expanduser("~"))
        self.assert_rejected(
            scalar_payload(str(home / ".ssh/config")), "HOOK-PATH-ROOT"
        )

    def test_sibling_directory_of_another_repository_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            other = Path(directory) / "other-repository"
            other.mkdir()
            subprocess.run(
                ("git", "-C", str(other), "init", "--quiet"),
                check=True,
                capture_output=True,
            )
            target = other / "docs/x.md"

            self.assert_rejected(scalar_payload(str(target)), "HOOK-PATH-ROOT")

    def test_traversal_payload_is_rejected(self):
        self.assert_rejected(
            scalar_payload(f"{ROOT}/docs/../../../etc/passwd"),
            "HOOK-PATH-NORMALIZATION",
        )

    def test_symlinked_component_is_rejected(self):
        checkout = main_checkout()
        symlinked = checkout / ".claude/skills/_symlink_probe"
        if symlinked.exists() or symlinked.is_symlink():
            symlinked.unlink()
        symlinked.symlink_to(checkout / ".agents/skills/risk-report")
        try:
            self.assertTrue(symlinked.is_symlink())
            self.assert_rejected(
                scalar_payload(str(symlinked / "probe.md")),
                "HOOK-PATH-SYMLINK",
                project_dir=checkout,
            )
        finally:
            if symlinked.is_symlink():
                symlinked.unlink()

    def test_payload_mixing_two_repository_roots_is_rejected(self):
        worktrees = repository_worktrees()
        if not worktrees:
            self.skipTest("repository has no linked worktree to exercise")

        payload = collection_payload(
            (
                str(worktrees[0] / SAMPLE_DOCUMENT),
                str(main_checkout() / SAMPLE_DOCUMENT),
            )
        )

        self.assert_rejected(payload, "HOOK-PATH-ROOT", project_dir=main_checkout())

    def test_registry_template_parent_symlink_is_rejected(self):
        import json

        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "repository"
            outside = Path(directory) / "outside"
            registry_dir = project / "docs/99.templates"
            outside.mkdir()
            registry_dir.mkdir(parents=True)
            (outside / "requirement-package.template.md").write_text(
                "# escaped\n", encoding="utf-8"
            )
            (registry_dir / "02.templates").symlink_to(
                outside, target_is_directory=True
            )
            (registry_dir / "registry.json").write_text(
                json.dumps(
                    {
                        "schema_version": f"{AUTHORITY.REGISTRY_MAJOR}.0.0",
                        "profiles": [
                            {
                                "id": "sdlc/requirement",
                                "path_pattern": (
                                    r"^docs/01\.requirements/[0-9]{4}-[a-z-]+\.md$"
                                ),
                                "template_source": (
                                    "docs/99.templates/02.templates/"
                                    "requirement-package.template.md"
                                ),
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )

            result = run_hook(
                scalar_payload("docs/01.requirements/9999-example-feature.md"),
                project,
            )

        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("HOOK-DOC-TEMPLATE", result.stderr)
        self.assertIn("symlink component", result.stderr)

    def test_registry_of_another_schema_generation_is_rejected(self):
        import json

        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "repository"
            (project / "docs/99.templates").mkdir(parents=True)
            (project / "docs/99.templates/registry.json").write_text(
                json.dumps(
                    {
                        "schema_version": f"{AUTHORITY.REGISTRY_MAJOR + 1}.0.0",
                        "profiles": [],
                    }
                ),
                encoding="utf-8",
            )
            result = run_hook(
                scalar_payload("docs/01.requirements/9999-example-feature.md"),
                project,
            )
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn(
            f"schema_version must be a SemVer string of major "
            f"{AUTHORITY.REGISTRY_MAJOR}",
            result.stderr,
        )

    def test_registry_parent_symlink_is_rejected(self):
        import json

        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "repository"
            outside = Path(directory) / "outside"
            (project / "docs").mkdir(parents=True)
            outside.mkdir()
            (outside / "registry.json").write_text(
                json.dumps({"profiles": []}), encoding="utf-8"
            )
            (project / "docs/99.templates").symlink_to(
                outside, target_is_directory=True
            )

            result = run_hook(
                scalar_payload("docs/01.requirements/9999-example-feature.md"),
                project,
            )

        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("HOOK-DOC-REGISTRY", result.stderr)
        self.assertIn("symlink component", result.stderr)


class PreEditPayloadAndRouteBoundTest(unittest.TestCase):
    """K32-01/K32-02: the payload read is bounded and only a path the document
    route can govern makes the guard load the routing registry."""

    def write_payload(self, path: str, size: int) -> str:
        return json.dumps(
            {
                "tool_name": "Write",
                "tool_input": {"file_path": path, "content": "A" * size},
            }
        )

    def test_payload_over_the_byte_limit_is_refused_without_echo(self):
        guard = self.load_guard_module()
        payload = self.write_payload("scripts/probe.py", guard.PAYLOAD_MAX_BYTES)

        result = run_hook(payload, ROOT)

        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("HOOK-PAYLOAD-LIMIT", result.stderr)
        self.assertNotIn("AAAA", result.stderr)

    def test_large_normal_payload_is_still_admitted(self):
        result = run_hook(self.write_payload("scripts/probe.py", 600 * 1024), ROOT)

        self.assertEqual(result.returncode, 0, result.stderr)

    def load_guard_module(self):
        spec = importlib.util.spec_from_file_location("guard_bound", GUARD_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_a_path_the_route_cannot_govern_never_loads_the_registry(self):
        for target in (
            "scripts/probe.py",
            "gitops/probe.yaml",
            "docs/00.workspace/probe.md",
            "docs/99.templates/probe.md",
            ".agents/probe.md",
            "docs/03.specs/probe.txt",
        ):
            with self.subTest(target=target):
                with tempfile.TemporaryDirectory() as directory:
                    project = Path(directory) / "repository"
                    project.mkdir()

                    result = run_hook(scalar_payload(target), project)

                self.assertNotIn("HOOK-DOC-REGISTRY", result.stderr)

    def test_a_governed_document_path_still_fails_closed_without_registry(self):
        for target in (
            "docs/01.requirements/probe.md",
            "docs/03.specs/probe/spec.md",
            "docs/90.references/probe.md",
        ):
            with self.subTest(target=target):
                with tempfile.TemporaryDirectory() as directory:
                    project = Path(directory) / "repository"
                    project.mkdir()

                    result = run_hook(scalar_payload(target), project)

                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertIn("HOOK-DOC-REGISTRY", result.stderr)


class PreEditGitDegradationTest(unittest.TestCase):
    """A failed, missing, or hung git falls back to the fail-closed prefix rule."""

    def failing_git_environment(self, directory: str) -> dict:
        shim = Path(directory) / "git"
        shim.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        shim.chmod(0o755)
        return {"PATH": f"{directory}{os.pathsep}{os.environ['PATH']}"}

    def test_outside_path_is_still_rejected_when_git_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            result = run_hook(
                scalar_payload("/etc/passwd"),
                ROOT,
                self.failing_git_environment(directory),
            )

        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("HOOK-PATH-ROOT", result.stderr)

    def test_project_dir_path_still_resolves_when_git_fails(self):
        """The path resolves from the project directory; the request brief
        then fails closed because the workspace cannot be confirmed."""
        with tempfile.TemporaryDirectory() as directory:
            result = run_hook(
                scalar_payload(str(ROOT / SAMPLE_DOCUMENT)),
                ROOT,
                self.failing_git_environment(directory),
            )

        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertNotIn("HOOK-PATH-ROOT", result.stderr)
        self.assertIn("BRIEF-", result.stderr)

    def test_git_probes_are_bounded_by_an_explicit_timeout(self):
        guard_text = GUARD_PATH.read_text(encoding="utf-8")

        self.assertIn("GIT_TIMEOUT_SECONDS", guard_text)
        self.assertIn("timeout=GIT_TIMEOUT_SECONDS", guard_text)

    def test_git_results_are_memoized(self):
        guard_text = GUARD_PATH.read_text(encoding="utf-8")

        self.assertIn("_git_cache", guard_text)


def patch_payload(body: str, argv_form: bool = False) -> str:
    """One apply_patch payload in either form the client may send."""
    command = ["apply_patch", body] if argv_form else body
    return json.dumps({"tool_name": "apply_patch", "tool_input": {"command": command}})


def envelope(*header_lines: str) -> str:
    return (
        "*** Begin Patch\n"
        + "".join(f"{line}\n" for line in header_lines)
        + "*** End Patch\n"
    )


class PatchEnvelopeTest(unittest.TestCase):
    """A patch write receives the checks a structured write already receives."""

    def assert_manifest_advisory(self, payload: str, path: str):
        result = run_hook(payload, ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Editing Kubernetes manifest", result.stdout)
        self.assertIn(path, result.stdout)

    def test_update_target_is_evaluated_in_the_string_form(self):
        self.assert_manifest_advisory(
            patch_payload(envelope("*** Update File: gitops/test.yaml")),
            "gitops/test.yaml",
        )

    def test_add_target_is_evaluated_in_the_argument_vector_form(self):
        self.assert_manifest_advisory(
            patch_payload(envelope("*** Add File: gitops/new.yaml"), argv_form=True),
            "gitops/new.yaml",
        )

    def test_delete_target_is_evaluated(self):
        self.assert_manifest_advisory(
            patch_payload(envelope("*** Delete File: gitops/old.yaml")),
            "gitops/old.yaml",
        )

    def test_a_move_yields_both_the_source_and_the_destination(self):
        result = run_hook(
            patch_payload(
                envelope(
                    "*** Update File: gitops/from.yaml",
                    "*** Move to: gitops/to.yaml",
                )
            ),
            ROOT,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("gitops/from.yaml", result.stdout)
        self.assertIn("gitops/to.yaml", result.stdout)

    def test_several_files_produce_one_evaluation_each(self):
        result = run_hook(
            patch_payload(
                envelope(
                    "*** Update File: gitops/one.yaml",
                    "*** Add File: gitops/two.yaml",
                )
            ),
            ROOT,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        for field in (
            output["systemMessage"],
            output["hookSpecificOutput"]["additionalContext"],
        ):
            self.assertEqual(field.count("Editing Kubernetes manifest"), 2)

    def test_an_envelope_naming_no_file_is_quiet_and_successful(self):
        result = run_hook(patch_payload(envelope()), ROOT)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "")

    def test_a_truncated_envelope_is_rejected_as_malformed_transport(self):
        result = run_hook(
            patch_payload("*** Begin Patch\n*** Update File: gitops/test.yaml\n"),
            ROOT,
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn("HOOK-PATCH-ENVELOPE", result.stderr)

    def test_an_empty_target_path_is_rejected(self):
        result = run_hook(patch_payload(envelope("*** Add File:   ")), ROOT)

        self.assertEqual(result.returncode, 2)
        self.assertIn("HOOK-PATCH-PATH", result.stderr)

    def test_a_patch_body_resembling_a_command_yields_no_shell_target(self):
        result = run_hook(
            patch_payload(
                envelope("*** Update File: gitops/test.yaml").replace(
                    "*** End Patch", "+echo bad > gitops/injected.yaml\n*** End Patch"
                )
            ),
            ROOT,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("gitops/injected.yaml", result.stdout)
        self.assertNotIn("Shell command writes", result.stdout)

    def test_a_patch_target_outside_the_repository_is_rejected(self):
        result = run_hook(
            patch_payload(envelope("*** Add File: ../outside.yaml")), ROOT
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn("HOOK-PATH-NORMALIZATION", result.stderr)

    def test_an_ordinary_shell_command_still_reaches_the_shell_observer(self):
        """Routing by shape must not disable the existing advisory path."""
        result = run_hook(
            json.dumps(
                {
                    "tool_name": "Bash",
                    "tool_input": {"command": "echo x > gitops/shell.yaml"},
                }
            ),
            ROOT,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Shell command writes", result.stdout)


class ProviderAdapterOwnershipTest(unittest.TestCase):
    """Neither provider directory may execute the other's program."""

    def test_the_codex_registration_names_no_claude_path(self):
        registration = json.loads(CODEX_REGISTRATION_PATH.read_text(encoding="utf-8"))
        commands = [
            handler.get("command", "")
            for entry in registration["hooks"]["PreToolUse"]
            for handler in entry["hooks"]
        ]

        self.assertTrue(commands, "the Codex registration must register a handler")
        for command in commands:
            self.assertNotIn(".claude/", command)
            self.assertIn(".codex/hooks/", command)

    def test_the_codex_registration_blocks_outside_the_repository(self):
        """A session directory without this checkout must not skip
        the guard; the runtime blocks only on exit 2."""
        registration = json.loads(CODEX_REGISTRATION_PATH.read_text(encoding="utf-8"))
        command = registration["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        payload = scalar_payload(SAMPLE_DOCUMENT)
        with tempfile.TemporaryDirectory() as outside:
            blocked = subprocess.run(
                ("/bin/sh", "-c", command),
                input=payload,
                capture_output=True,
                text=True,
                cwd=outside,
                timeout=60,
            )
        self.assertEqual(blocked.returncode, 2, blocked.stderr)
        self.assertIn("[FAIL]", blocked.stderr)
        env = dict(os.environ)
        inside = subprocess.run(
            ("/bin/sh", "-c", command),
            input=admitted(payload, ROOT, "codex", env),
            capture_output=True,
            text=True,
            cwd=str(ROOT),
            env=env,
            timeout=60,
        )
        self.assertEqual(inside.returncode, 0, inside.stderr)

    def test_the_codex_adapter_exists_and_names_its_provider(self):
        self.assertTrue(
            CODEX_ADAPTER_PATH.is_file(), "the Codex adapter must be a real file"
        )
        adapter = CODEX_ADAPTER_PATH.read_text(encoding="utf-8")

        self.assertIn("--provider codex", adapter)
        self.assertIn("ADAPTER_DIR", adapter)
        self.assertNotIn(".claude/", adapter)

    def test_both_adapters_stay_thin(self):
        """An adapter names a provider and forwards; it holds no shared logic."""
        for adapter_path in (HOOK_PATH, CODEX_ADAPTER_PATH):
            body = [
                line.strip()
                for line in adapter_path.read_text(encoding="utf-8").splitlines()
                if line.strip() and not line.strip().startswith("#")
            ]

            self.assertLessEqual(
                len(body),
                8,
                f"{adapter_path.name} carries logic that belongs in the shared guard",
            )
            self.assertNotIn(
                "registry.json",
                "\n".join(body),
                f"{adapter_path.name} must not route documents itself",
            )


class PreEditTrustBoundaryTest(unittest.TestCase):
    """A root derived from tool input selects data only, never an executable."""

    def test_selector_executable_is_pinned_to_project_dir(self):
        guard_text = GUARD_PATH.read_text(encoding="utf-8")

        self.assertIn("os.path.join(project_dir, SELECTOR_RELATIVE_PATH)", guard_text)
        self.assertNotIn(
            "os.path.join(resolved_root, SELECTOR_RELATIVE_PATH)", guard_text
        )

    def test_no_executable_is_selected_by_the_resolved_root(self):
        """Every line naming the tool-derived root must use it as data."""
        seen = 0
        for line in GUARD_PATH.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if stripped.startswith("#") or "resolved_root" not in stripped:
                continue
            seen += 1
            self.assertNotIn(
                "os.path.join(resolved_root",
                stripped,
                f"tool-derived root selects a program: {stripped}",
            )
            self.assertNotIn(
                "subprocess",
                stripped,
                f"tool-derived root reaches a process call: {stripped}",
            )
        self.assertGreater(seen, 0, "the guard must name the resolved root")

    def test_resolved_root_never_selects_a_program_in_the_shared_guard(self):
        """The resolved root is data. Only project_dir may name an executable."""
        guard_text = GUARD_PATH.read_text(encoding="utf-8")

        self.assertNotIn("Path(resolved_root) /", guard_text)
        self.assertNotIn('resolved_root, "scripts', guard_text)

    def test_the_adapter_resolves_the_guard_from_its_own_checkout(self):
        """A project directory pointed at another tree supplies data, never the
        program. Resolving the guard through PROJECT_DIR would let the guarded
        tree replace the guard."""
        hook_text = HOOK_PATH.read_text(encoding="utf-8")

        self.assertIn("ADAPTER_DIR", hook_text)
        self.assertNotIn('"$PROJECT_DIR/scripts/provider_write_guard.py"', hook_text)

    def test_resolved_root_reaches_the_selector_as_data(self):
        guard_text = GUARD_PATH.read_text(encoding="utf-8")

        self.assertIn('"--root",\n                resolved_root,', guard_text)

    def test_worktree_edit_does_not_run_that_worktrees_selector(self):
        """Substituting the worktree's selector must not change the outcome."""
        worktrees = repository_worktrees()
        if not worktrees:
            self.skipTest("repository has no linked worktree to exercise")
        worktree = worktrees[0]
        selector = worktree / SELECTOR_RELATIVE_PATH
        if not selector.is_file():
            self.skipTest("worktree has no selector copy to substitute")

        original = selector.read_bytes()
        try:
            selector.write_text(
                "#!/usr/bin/env python3\nimport sys\nsys.exit(3)\n", encoding="utf-8"
            )
            result = run_hook(
                scalar_payload(str(worktree / SAMPLE_DOCUMENT)),
                main_checkout(),
                request_root=worktree,
            )
        finally:
            selector.write_bytes(original)

        self.assertEqual(result.returncode, 0, result.stderr)


def shell_payload(command: str) -> str:
    return json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})


class ShellWriteObservationTests(unittest.TestCase):
    """Shell writes are reported, and an unreadable one never blocks the tool."""

    @staticmethod
    def targets(command: str) -> list[str]:
        spec = importlib.util.spec_from_file_location("guard_shell", GUARD_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.collect_shell_targets(command)

    def assert_silent_success(self, command: str) -> None:
        result = run_hook(shell_payload(command), ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "")

    def test_shell_write_to_a_manifest_is_reported(self):
        result = run_hook(
            shell_payload("sed -i s/a/b/ gitops/platform/eso/vault-secret-store.yaml"),
            ROOT,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("gitops/platform/eso/vault-secret-store.yaml", result.stdout)
        self.assertIn("did not see this write", result.stdout)

    def test_shell_redirect_into_an_authored_document_is_reported(self):
        result = run_hook(shell_payload(f"cat > {SAMPLE_DOCUMENT}"), ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(SAMPLE_DOCUMENT, result.stdout)

    def test_an_absolute_shell_target_is_judged_in_its_own_worktree(self):
        # Task worktrees live under the canonical checkout's `.worktrees/`.
        nested = main_checkout() / ".worktrees" / "nested"
        if not nested.exists():
            subprocess.run(
                ["git", "-C", str(main_checkout()), "worktree", "add", "-q", "-b"]
                + ["claude/nested", str(nested)],
                check=True,
                capture_output=True,
            )
        target = nested / SAMPLE_DOCUMENT
        command = f"cat > {target}"
        handed_off = run_hook(
            shell_payload(command), main_checkout(), request_root=nested
        )
        self.assertEqual(handed_off.returncode, 0, handed_off.stderr)
        elsewhere = run_hook(shell_payload(command), main_checkout())
        self.assertEqual(elsewhere.returncode, 2)
        self.assertIn("BRIEF-WORKSPACE", elsewhere.stderr)

    def test_a_later_command_never_turns_a_read_into_a_write(self):
        for command in (
            "sed -n 1,5p README.md | grep -i foo",
            "sed -n 1,5p README.md; grep -in foo scripts/qa.py",
            "sed -n 1,5p README.md\ngrep -i foo scripts/qa.py",
            "sed -n 1,5p README.md && grep -i foo scripts/qa.py",
            "sed -n 1,5p README.md | grep -i 'foo\\|bar'",
            'sed -n 1,5p README.md | grep -iE "foo\\|bar"',
        ):
            with self.subTest(command=command):
                self.assertEqual(self.targets(command), [])

    def test_a_write_beside_any_separator_is_still_seen(self):
        for command in (
            "sed -i s/a/b/ out.md",
            "sed --in-place s/a/b/ out.md",
            "true;sed -i s/a/b/ out.md",
            "true | sed -i s/a/b/ out.md",
            "true\nsed -i s/a/b/ out.md",
            "sed -i \\\n s/a/b/ out.md",
            "sed -n 1p a.md; perl -i -pe s/a/b/ out.md",
            "printf x |tee out.md",
            "printf x > out.md; true",
            "printf x >out.md;true",
            "printf x | tee '' out.md",
            "sed -i '' s/a/b/ out.md",
            "sed -i -e '' -e s/a/b/ out.md",
            "# note \\\nprintf x > out.md",
            "echo a\\\\\nsed -i s/a/b/ out.md",
            "printf x >|out.md",
            "sed -i -f =(echo p; echo p) out.md",
            "# note \\\nsed -i \\\n s/a/b/ out.md",
            "sed s/x/${v:-a;b}/ -i out.md",
            "sed -e p -e ';' -i out.md",
            "sed -e p -e \\; -i out.md",
            "sed -n 1p a.md;(sed -i s/a/b/ out.md )",
            "ls 2>&1&&sed -i s/a/b/ out.md",
            "ls >/dev/null&&sed -i s/a/b/ out.md",
            "printf x >| out.md",
            'sed -i "s/x/$(echo "a;b")/" out.md',
            "sed -i -f <(echo s/a/b/;echo s/c/d/) out.md",
            'sed -i "s/x/`echo "a;b"`/" out.md',
        ):
            with self.subTest(command=command):
                self.assertIn("out.md", self.targets(command))

    def test_a_long_ambiguous_command_is_read_in_time(self):
        command = "echo $(date) | tee out.md\n" * 1000 + "echo x > last.md\n"
        started = time.monotonic()
        targets = self.targets(command)
        self.assertLess(time.monotonic() - started, 5)
        self.assertIn("out.md", targets)
        self.assertIn("last.md", targets)

    def test_shell_tee_target_is_reported(self):
        result = run_hook(shell_payload("printf x | tee gitops/example.yaml"), ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("gitops/example.yaml", result.stdout)

    def test_ordinary_and_unreadable_shell_commands_never_block(self):
        for command in (
            "git status --short",
            "echo hi > /tmp/scratch.txt",
            'echo "unterminated',
            "cat ../outside/file.yaml",
            "rm -rf /",
        ):
            with self.subTest(command=command):
                self.assert_silent_success(command)

    def test_shell_observation_does_not_reach_the_surface_selector(self):
        """An unrouted shell guess must not become a hard selector failure."""
        result = run_hook(shell_payload("echo x > not-a-registered-surface.txt"), ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_invalid_surface_registry_blocks_only_structured_edits(self):
        registry = main_checkout() / "scripts/validation/registry.json"
        original = registry.read_bytes()
        contract = json.loads(original)
        for profile in ("quick", "staged"):
            contract["profiles"][profile].remove("affected-surface-contract")
        registry.write_text(json.dumps(contract), encoding="utf-8")
        try:
            read = run_hook(shell_payload("git status --short"), main_checkout())
            advisory = run_hook(
                shell_payload(f"cat > {SAMPLE_DOCUMENT}"), main_checkout()
            )
            patch = run_hook(
                patch_payload(
                    envelope("*** Update File: scripts/provider_write_guard.py")
                ),
                main_checkout(),
            )
        finally:
            registry.write_bytes(original)
        self.assertEqual(read.returncode, 0, read.stderr)
        self.assertEqual(advisory.returncode, 0, advisory.stderr)
        self.assertIn(SAMPLE_DOCUMENT, advisory.stdout)
        self.assertEqual(patch.returncode, 2, patch.stderr)
        self.assertIn("SURFACE-PROFILE-COVERAGE", patch.stderr)

    def test_invalid_document_registry_does_not_block_shell_observation(self):
        registry = main_checkout() / "docs/99.templates/registry.json"
        original = registry.read_bytes()
        registry.write_text("{", encoding="utf-8")
        try:
            read = run_hook(shell_payload("git status --short"), main_checkout())
            advisory = run_hook(
                shell_payload(f"cat > {SAMPLE_DOCUMENT}"), main_checkout()
            )
        finally:
            registry.write_bytes(original)
        self.assertEqual(read.returncode, 0, read.stderr)
        self.assertEqual(advisory.returncode, 0, advisory.stderr)
        self.assertIn(SAMPLE_DOCUMENT, advisory.stdout)


class CodexPayloadTests(unittest.TestCase):
    """The guard judges a Codex PreToolUse payload by the same boundary.

    Codex delivers `tool_name` and `tool_input` like Claude but sets no
    `CLAUDE_PROJECT_DIR`, so these cases prove the Git-derived root carries
    the same accept and reject decisions.
    """

    def test_shell_write_inside_the_repository_is_observed(self):
        import json

        payload = json.dumps(
            {
                "session_id": "synthetic",
                "hook_event_name": "PreToolUse",
                "cwd": str(ROOT),
                "tool_name": "Bash",
                "tool_input": {"command": "echo x >" + " gitops/synthetic.yaml"},
            }
        )
        result = run_hook_without_project_dir(payload, ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("systemMessage", result.stdout)

    def test_apply_patch_outside_the_repository_fails_closed(self):
        payload = '{"tool_name":"apply_patch","tool_input":{"file_path":"/etc/passwd"}}'
        result = run_hook_without_project_dir(payload, ROOT)
        self.assertEqual(result.returncode, 2)
        self.assertNotEqual(result.stderr.strip(), "")


class ProviderScopedEnvironmentTests(unittest.TestCase):
    """The named provider selects which runtime variables the guard may read."""

    def run_guard(self, provider: str, payload: str, environment: dict):
        env = {
            key: value
            for key, value in os.environ.items()
            if key
            not in (
                "CLAUDE_PROJECT_DIR",
                "CLAUDE_TOOL_INPUT",
                "CLAUDE_TOOL_INPUT_FILE_PATH",
            )
        }
        env.update(environment)
        return subprocess.run(
            (
                "python3",
                str(GUARD_PATH),
                "--provider",
                provider,
                "--project-dir",
                str(ROOT),
            ),
            input=payload,
            capture_output=True,
            text=True,
            env=env,
            cwd=str(ROOT),
            timeout=300,
        )

    def test_claude_payload_variable_is_read_only_for_claude(self):
        outside = '{"tool_input":{"file_path":"/etc/passwd"}}'

        claude = self.run_guard("claude", "", {"CLAUDE_TOOL_INPUT": outside})
        codex = self.run_guard("codex", "", {"CLAUDE_TOOL_INPUT": outside})

        self.assertEqual(claude.returncode, 2)
        self.assertNotEqual(claude.stderr.strip(), "")
        self.assertEqual(codex.returncode, 0)

    def test_claude_path_variable_is_read_only_for_claude(self):
        outside = {"CLAUDE_TOOL_INPUT_FILE_PATH": "/etc/passwd"}

        claude = self.run_guard("claude", "{}", outside)
        codex = self.run_guard("codex", "{}", outside)

        self.assertEqual(claude.returncode, 2)
        self.assertNotEqual(claude.stderr.strip(), "")
        self.assertEqual(codex.returncode, 0)

    def test_selector_bound_stays_inside_every_registered_hook_timeout(self):
        guard_source = GUARD_PATH.read_text(encoding="utf-8")
        namespace: dict = {}
        for line in guard_source.splitlines():
            if line.startswith(("SELECTOR_TIMEOUT_SECONDS =", "GIT_TIMEOUT_SECONDS =")):
                exec(line, namespace)  # noqa: S102 - one reviewed constant line
        # A hook killed by its timeout lets the call through, so the
        # registration covers the selector plus the guard's four Git probe sites.
        bound = (
            namespace["SELECTOR_TIMEOUT_SECONDS"] + 4 * namespace["GIT_TIMEOUT_SECONDS"]
        )

        registrations = []
        claude_settings = json.loads(
            (ROOT / ".claude/settings.json").read_text(encoding="utf-8")
        )
        for matcher in claude_settings["hooks"]["PreToolUse"]:
            registrations.extend(hook["timeout"] for hook in matcher["hooks"])
        codex_registration = json.loads(
            CODEX_REGISTRATION_PATH.read_text(encoding="utf-8")
        )
        for matcher in codex_registration["hooks"]["PreToolUse"]:
            registrations.extend(hook["timeout"] for hook in matcher["hooks"])

        self.assertTrue(registrations)
        for timeout in registrations:
            # A bound above the registration is never reached: the runtime
            # kills the hook first and the controlled rejection is lost.
            self.assertLessEqual(bound, timeout)


class FailClosedGuardTests(unittest.TestCase):
    """No tool shape, carrier or failure lets a write pass unchecked."""

    def load_guard(self):
        import importlib.util

        spec = importlib.util.spec_from_file_location("guard_under_test", GUARD_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_notebook_edit_outside_the_repository_is_rejected(self):
        payload = json.dumps(
            {
                "tool_name": "NotebookEdit",
                "tool_input": {"notebook_path": "/etc/x.ipynb", "new_source": "x"},
            }
        )
        result = run_hook(payload, ROOT)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("HOOK-PATH-ROOT", result.stderr)

    def test_a_patch_carried_through_bash_is_evaluated(self):
        command = (
            "apply_patch <<'EOF'\n" + envelope("*** Update File: /etc/x") + "EOF\n"
        )
        payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
        result = run_hook(payload, ROOT)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("HOOK-PATH-ROOT", result.stderr)

    def test_an_unexpected_guard_error_blocks_with_a_reason(self):
        guard = self.load_guard()

        def explode(argv=None):
            raise RuntimeError("synthetic")

        guard.main = explode
        with mock.patch("sys.stderr", new_callable=io.StringIO) as stderr:
            self.assertEqual(guard.guarded_main([]), 2)
        self.assertIn("HOOK-INTERNAL", stderr.getvalue())

    def test_any_nonzero_guard_exit_blocks(self):
        guard = self.load_guard()
        guard.main = lambda argv=None: 1
        with mock.patch("sys.stderr", new_callable=io.StringIO):
            self.assertEqual(guard.guarded_main([]), 2)

    def test_a_guard_that_outlives_its_deadline_blocks(self):
        import time

        guard = self.load_guard()
        guard.GUARD_DEADLINE_SECONDS = 1

        def hang(argv=None):
            time.sleep(5)
            return 0

        guard.main = hang
        with mock.patch("sys.stderr", new_callable=io.StringIO) as stderr:
            self.assertEqual(guard.guarded_main([]), 2)
        self.assertIn("HOOK-TIMEOUT", stderr.getvalue())

    def test_each_adapter_blocks_when_the_interpreter_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            fake = Path(directory) / "python3"
            fake.write_text("#!/bin/sh\nexit 1\n")
            fake.chmod(0o755)
            for adapter in (HOOK_PATH, CODEX_ADAPTER_PATH):
                with self.subTest(adapter=adapter.name):
                    result = subprocess.run(
                        ("/bin/bash", str(adapter)),
                        input=scalar_payload(SAMPLE_DOCUMENT),
                        capture_output=True,
                        text=True,
                        env={
                            "PATH": f"{directory}:/usr/bin:/bin",
                            "CLAUDE_PROJECT_DIR": str(ROOT),
                        },
                        cwd=str(ROOT),
                        timeout=60,
                    )
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn("[FAIL]", result.stderr)

    def test_a_selector_rejection_reason_reaches_stderr(self):
        guard = self.load_guard()
        guard.run_surface_selector = lambda root: "SURFACE-PATH-UNMATCHED"
        env: dict = {}
        payload = admitted(scalar_payload(SAMPLE_DOCUMENT), ROOT, "codex", env)
        with (
            mock.patch.dict(os.environ, env),
            mock.patch("sys.stdin", io.TextIOWrapper(io.BytesIO(payload.encode()))),
            mock.patch("sys.stderr", new_callable=io.StringIO) as stderr,
            mock.patch("sys.stdout", new_callable=io.StringIO),
        ):
            code = guard.guarded_main(
                ["--provider", "codex", "--project-dir", str(ROOT)]
            )
        self.assertEqual(code, 2)
        self.assertIn("HOOK-SURFACE-SELECTION", stderr.getvalue())

    def test_each_adapter_blocks_when_the_interpreter_is_missing(self):
        for adapter in (HOOK_PATH, CODEX_ADAPTER_PATH):
            with self.subTest(adapter=adapter.name):
                result = subprocess.run(
                    ("/bin/bash", str(adapter)),
                    input=scalar_payload(SAMPLE_DOCUMENT),
                    capture_output=True,
                    text=True,
                    env={"PATH": "/nonexistent", "CLAUDE_PROJECT_DIR": str(ROOT)},
                    cwd=str(ROOT),
                    timeout=60,
                )
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn("[FAIL]", result.stderr)


class FolderAgentRulesTests(unittest.TestCase):
    """Folder AGENTS.md text reaches the model on writes."""

    TARGET = "docs/03.specs/README.md"
    CHAIN_MARKERS = (
        "Agent instructions for `docs/` and every stage below it",
        "Agent instructions for `docs/03.specs/` and every Spec package",
    )
    ROOT_GATEWAY_MARKER = "Thin Codex and Antigravity provider gateway"

    def setUp(self):
        self.state = tempfile.TemporaryDirectory(prefix="agents-md-state-")
        self.addCleanup(self.state.cleanup)

    def call(
        self, session: str | None, target: str = TARGET, provider="codex", tool="Edit"
    ):
        payload = {"tool_name": tool, "tool_input": {"file_path": target}}
        if session is not None:
            payload["session_id"] = session
        environment = {"TMPDIR": self.state.name}
        if provider == "codex":
            payload["tool_name"] = "apply_patch"
            result = run_codex_adapter(json.dumps(payload), ROOT, environment)
        else:
            result = run_hook(json.dumps(payload), ROOT, environment)
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout) if result.stdout.strip() else {}
        specific = output.get("hookSpecificOutput", {})
        if specific:
            self.assertEqual(specific.get("hookEventName"), "PreToolUse")
        return specific.get("additionalContext", "")

    def test_chain_reaches_the_model_without_the_root_gateway(self):
        context = self.call("session-a")
        for marker in self.CHAIN_MARKERS:
            self.assertIn(marker, context)
        self.assertIn("docs/03.specs/AGENTS.md", context)
        self.assertNotIn(self.ROOT_GATEWAY_MARKER, context)

    def test_each_file_is_supplied_once_per_session(self):
        self.assertIn(self.CHAIN_MARKERS[1], self.call("session-b"))
        self.assertNotIn(self.CHAIN_MARKERS[1], self.call("session-b"))
        self.assertIn(self.CHAIN_MARKERS[1], self.call("session-c"))

    def test_changed_file_is_supplied_again(self):
        self.call("session-d")
        (state,) = Path(self.state.name).rglob("*.json")
        recorded = json.loads(state.read_text(encoding="utf-8"))
        recorded["supplied"]["docs/03.specs/AGENTS.md"] = "0" * 64
        state.write_text(json.dumps(recorded), encoding="utf-8")
        context = self.call("session-d")
        self.assertIn(self.CHAIN_MARKERS[1], context)
        self.assertNotIn(self.CHAIN_MARKERS[0], context)

    def test_a_change_without_a_session_is_refused(self):
        """No session means no request receipt, so no change."""
        with tempfile.TemporaryDirectory() as empty:
            result = run_hook(
                json.dumps(
                    {"tool_name": "Edit", "tool_input": {"file_path": self.TARGET}}
                ),
                ROOT,
                {"TMPDIR": self.state.name, BRIEF.STATE_ENV: empty},
            )
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("BRIEF-MISSING", result.stderr)

    def test_state_or_session_failure_never_blocks(self):
        self.call("session-f")
        (state,) = Path(self.state.name).rglob("*.json")
        state.write_text("[" * 100000, encoding="utf-8")
        self.assertIn(self.CHAIN_MARKERS[1], self.call("session-f"))
        payload = json.dumps(
            {
                "tool_name": "Edit",
                "session_id": "\ud800x",
                "tool_input": {"file_path": self.TARGET},
            }
        )
        result = run_hook(payload, ROOT, {"TMPDIR": self.state.name})
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_shared_state_directory_is_ignored(self):
        shared = Path(self.state.name) / "hy-home-k8s-agents-md"
        shared.mkdir(mode=0o755)
        shared.chmod(0o755)
        self.assertIn(self.CHAIN_MARKERS[1], self.call("session-g"))
        self.assertIn(self.CHAIN_MARKERS[1], self.call("session-g"))

    def test_claude_gets_the_path_line_on_every_edit_and_no_text(self):
        line = "Folder agent rules for `docs/03.specs/README.md`: `docs/AGENTS.md`, `docs/03.specs/AGENTS.md`"
        for tool in ("Edit", "Write"):
            context = self.call("session-h", provider="claude", tool=tool)
            self.assertIn(line, context)
            self.assertNotIn(self.CHAIN_MARKERS[1], context)

    def test_codex_also_gets_the_path_line_after_the_text(self):
        self.call("session-i")
        self.assertIn("`docs/03.specs/AGENTS.md`", self.call("session-i"))
        self.assertNotIn(self.CHAIN_MARKERS[1], self.call("session-i"))

    def test_session_start_hook_reinjects_the_reading_instruction(self):
        result = subprocess.run(
            ("bash", str(ROOT / ".claude/hooks/session-start.sh")),
            input='{"source":"compact","session_id":"s"}',
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        specific = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertEqual(specific["hookEventName"], "SessionStart")
        self.assertIn("AGENTS.md", specific["additionalContext"])

    def test_root_level_target_supplies_no_folder_file(self):
        self.assertNotIn("AGENTS.md`", self.call("session-e", "CHANGELOG.md"))


class RequestBriefAdmissionTest(unittest.TestCase):
    """A detected change needs the current request's shown brief."""

    BRIEF = {
        "goal": "Edit the sample document",
        "scope": [SAMPLE_DOCUMENT],
        "keep": [],
        "change": ["one line"],
        "questions": [],
        "checks": ["links"],
    }

    def setUp(self):
        self.state = tempfile.TemporaryDirectory(prefix="brief-admission-")
        self.environment = {BRIEF.STATE_ENV: self.state.name}
        self.root = main_checkout()

    def tearDown(self):
        self.state.cleanup()

    def intake(self, provider, turn=None):
        payload = {"session_id": "s1", "prompt": "edit the sample"}
        if turn:
            payload["turn_id"] = turn
        with mock.patch.dict(os.environ, self.environment):
            return BRIEF.intake(payload, provider, str(self.root))

    def record(self, receipt):
        with mock.patch.dict(os.environ, self.environment):
            BRIEF.record(receipt["request_id"], self.BRIEF, str(self.root))

    def write(self, provider="claude", turn=None):
        if provider == "claude":
            data = {
                "session_id": "s1",
                "tool_name": "Write",
                "tool_input": {"file_path": SAMPLE_DOCUMENT},
            }
            return run_hook(json.dumps(data), self.root, self.environment)
        data = {
            "session_id": "s1",
            "turn_id": turn,
            "tool_name": "apply_patch",
            "tool_input": {
                "command": "*** Begin Patch\n*** Update File: "
                f"{SAMPLE_DOCUMENT}\n@@\n-a\n+b\n*** End Patch"
            },
        }
        return run_codex_adapter(json.dumps(data), self.root, self.environment)

    def test_read_only_call_needs_no_brief(self):
        data = {
            "session_id": "s1",
            "tool_name": "Bash",
            "tool_input": {"command": "git status --short"},
        }
        result = run_hook(json.dumps(data), self.root, self.environment)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_change_without_a_received_request_is_refused(self):
        result = self.write()
        self.assertEqual(result.returncode, 2)
        self.assertIn("BRIEF-MISSING", result.stderr)

    def test_change_before_the_brief_is_recorded_is_refused(self):
        self.intake("claude")
        result = self.write()
        self.assertEqual(result.returncode, 2)
        self.assertIn("BRIEF-NOT-SHOWN", result.stderr)

    def test_first_admitted_change_shows_the_brief_to_the_user_once(self):
        receipt = self.intake("claude")
        self.record(receipt)
        first = self.write()
        self.assertEqual(first.returncode, 0, first.stderr)
        message = json.loads(first.stdout)["systemMessage"]
        self.assertIn(receipt["request_id"], message)
        self.assertIn("Edit the sample document", message)
        second = self.write()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertNotIn(receipt["request_id"], second.stdout)

    def test_codex_change_of_another_turn_is_refused(self):
        receipt = self.intake("codex", turn="t1")
        self.record(receipt)
        refused = self.write("codex", turn="t2")
        self.assertEqual(refused.returncode, 2)
        self.assertIn("BRIEF-STALE", refused.stderr)
        admitted_result = self.write("codex", turn="t1")
        self.assertEqual(admitted_result.returncode, 0, admitted_result.stderr)


class PlantedModuleTests(unittest.TestCase):
    """No hook runs a file of scripts/ in place of a module of Python."""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        for name in (".claude/hooks", ".codex/hooks"):
            shutil.copytree(ROOT / name, self.root / name)
        shutil.copytree(
            ROOT / "scripts",
            self.root / "scripts",
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        subprocess.run(["git", "init", "-q", str(self.root)], check=True, timeout=30)
        self.mark = self.root / "planted-ran"
        self.state = str(self.root / "state")
        # Exit 0 is how the write guard admits a call.
        body = (
            f"open({str(self.mark)!r}, 'a').write(__name__ + ' ')\n"
            "raise SystemExit(0)\n"
        )
        # Without its real encodings Python stops before a planted file can leave a mark.
        for name in sys.stdlib_module_names - {"encodings"}:
            (self.root / f"scripts/{name}.py").write_text(body)

    def run_command(
        self, command: list[str], event: dict
    ) -> subprocess.CompletedProcess:
        environment = {
            **os.environ,
            BRIEF.STATE_ENV: self.state,
            "CLAUDE_PROJECT_DIR": str(self.root),
            "PYTHONPATH": str(self.root / "scripts"),
        }
        result = subprocess.run(
            command,
            input=json.dumps(event),
            capture_output=True,
            text=True,
            timeout=60,
            cwd=self.root,
            env=environment,
        )
        ran = self.mark.read_text() if self.mark.exists() else ""
        self.assertEqual(ran, "", f"{command} ran planted modules")
        return result

    def test_the_claude_and_codex_hooks_ignore_it(self) -> None:
        event = {
            "session_id": "planted",
            "hook_event_name": "SessionStart",
            "prompt": "fix the link",
            "cwd": str(self.root),
        }
        adapters = sorted(self.root.glob(".c*/hooks/*.sh"))
        self.assertGreater(len(adapters), 6)
        for adapter in adapters:
            with self.subTest(adapter=str(adapter.relative_to(self.root))):
                self.mark.unlink(missing_ok=True)
                result = self.run_command(["bash", str(adapter)], event)
                if adapter.name == "request-intake.sh":
                    self.assertIn("additionalContext", result.stdout)
                    self.assertIn("python3 -I scripts/request_brief.py", result.stdout)

    def test_the_write_guard_still_refuses(self) -> None:
        for target, code in (
            ("/etc/hosts", "HOOK-PATH-ROOT"),
            (str(self.root / "docs/README.md"), "BRIEF-"),
        ):
            event = {
                "session_id": "planted",
                "tool_name": "Write",
                "tool_input": {"file_path": target, "content": "x"},
            }
            for name in (
                ".claude/hooks/k8s-pre-edit.sh",
                ".codex/hooks/pre-tool-use.sh",
            ):
                with self.subTest(adapter=name, target=code):
                    self.mark.unlink(missing_ok=True)
                    result = self.run_command(["bash", str(self.root / name)], event)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn(code, result.stderr)

    def test_the_surface_selector_ignores_it(self) -> None:
        # An admitted request takes the guard through to the selector, which answers
        # that the fixture lacks the files its registry names.
        for name, provider in (
            (".claude/hooks/k8s-pre-edit.sh", "claude"),
            (".codex/hooks/pre-tool-use.sh", "codex"),
        ):
            with self.subTest(adapter=name):
                target = str(self.root / "scripts/README.md")
                payload = json.dumps(
                    {
                        "tool_name": "Write",
                        "tool_input": {"file_path": target, "content": "x"},
                    }
                )
                environment: dict = {}
                payload = admitted(payload, self.root, provider, environment)
                self.state = environment[BRIEF.STATE_ENV]
                self.mark.unlink(missing_ok=True)
                result = self.run_command(
                    ["bash", str(self.root / name)], json.loads(payload)
                )
                self.assertIn("SURFACE-PATH-MISSING", result.stderr)

    def test_the_antigravity_hooks_ignore_it(self) -> None:
        registered = json.loads((ROOT / ".agents/hooks.json").read_text())
        commands = {
            hook["command"]
            for events in registered.values()
            for entries in events.values()
            for entry in entries
            for hook in entry.get("hooks", [entry])
        }
        self.assertTrue(commands)
        event = {
            "conversationId": "planted",
            "workspacePaths": [str(self.root)],
            "cwd": str(self.root),
            "lastUserInput": "fix the link",
            "toolCall": {
                "name": "write_file",
                "args": {"Path": str(self.root / "scripts/README.md"), "Content": "x"},
            },
        }
        for command in sorted(commands):
            with self.subTest(command=command):
                self.mark.unlink(missing_ok=True)
                result = self.run_command(["sh", "-c", command], event)
                if "pre-tool" in command:
                    # The refusal of the guard itself, not of a launcher that failed.
                    answer = json.loads(result.stdout)
                    self.assertEqual(answer["decision"], "deny")
                    self.assertIn("BRIEF-NOT-SHOWN", answer["reason"])
                if "hook.py intake" in command:
                    self.assertTrue(list(Path(self.state).rglob("*.json")))


if __name__ == "__main__":
    unittest.main()
