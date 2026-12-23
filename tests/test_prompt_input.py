from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

from tests.form_headings import common_shell, form_body


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BUILDER_PATH = REPOSITORY_ROOT / "scripts" / "prompt-input.py"
PROMPT_ROOT = REPOSITORY_ROOT / ".agents" / "prompts"

FRONTMATTER = (
    "---\n"
    'title: "Sample Contract"\n'
    'version: "0.1.0"\n'
    'type: "governance/prompt"\n'
    'status: "active"\n'
    'owner: "platform"\n'
    'updated: "2026-09-07"\n'
    "---\n\n"
)


def load_builder():
    specification = importlib.util.spec_from_file_location(
        "prompt_input_test_target", BUILDER_PATH
    )
    if specification is None or specification.loader is None:
        raise AssertionError("prompt input builder could not be loaded")
    module = importlib.util.module_from_spec(specification)
    sys.modules[specification.name] = module
    specification.loader.exec_module(module)
    return module


def contract(command: str, subject: str = "Subject") -> str:
    sections = {
        "Overview": ["Identifier `sample`."],
        "Authority Boundary": ["It grants nothing."],
        "Inputs": [
            "| Input | Command | Why it is needed |\n"
            "| --- | --- | --- |\n"
            f"| {subject} | `{command}` | The subject |",
            f"The subject input is `{subject}`. When it is empty the contract refuses.",
        ],
        "Output": ["A draft."],
        "Validation": ["Reviewed."],
        "Refusal Conditions": ["Empty subject."],
    }
    return (
        FRONTMATTER
        + "# Sample Contract\n\n"
        + "\n\n".join(common_shell(form_body("prompt", sections)))
        + "\n"
    )


class PromptInputBuilderTests(unittest.TestCase):
    def test_current_contract_projects_inputs_and_refuses_a_broken_shell(self) -> None:
        current = contract("git diff")
        role = self.module.body(current)
        self.assertIn("## Inputs\n", role)
        self.assertNotIn("## 문서 개요\n", role)
        with self.assertRaises(self.module.PromptInputError) as caught:
            self.module.body(current.replace("## 문서 개요", "## Missing", 1))
        self.assertEqual(caught.exception.code, "PROMPT-CONTRACT-ENVELOPE")

    def setUp(self) -> None:
        self.module = load_builder()
        self._directory = tempfile.TemporaryDirectory(prefix="prompt-input-")
        self.addCleanup(self._directory.cleanup)
        self.root = Path(self._directory.name)
        (self.root / ".agents" / "prompts").mkdir(parents=True)
        subprocess.run(["git", "init", "--quiet"], cwd=self.root, check=True)
        subprocess.run(
            ["git", "config", "user.email", "t@example.invalid"],
            cwd=self.root,
            check=True,
        )
        subprocess.run(
            ["git", "config", "user.name", "Test"], cwd=self.root, check=True
        )

    def write(self, identifier: str, text: str) -> None:
        (self.root / ".agents" / "prompts" / f"{identifier}.md").write_text(
            text, encoding="utf-8"
        )

    def stage(self, name: str, content: str) -> None:
        (self.root / name).write_text(content, encoding="utf-8")
        subprocess.run(["git", "add", name], cwd=self.root, check=True)

    def install_repository_contract(self, identifier: str) -> None:
        self.write(
            identifier,
            (PROMPT_ROOT / f"{identifier}.md").read_text(encoding="utf-8"),
        )

    def commit(self, name: str, content: str) -> None:
        self.stage(name, content)
        subprocess.run(
            ["git", "commit", "--quiet", "-m", "fixture"],
            cwd=self.root,
            check=True,
        )

    def test_oversized_input_refuses_instead_of_assembling_a_partial_draft(self):
        self.write("sample", contract("git diff --cached"))
        self.stage("large.txt", "bounded output\n" * 100)
        with mock.patch.object(self.module, "MAX_INPUT_CHARACTERS", 64):
            with self.assertRaises(self.module.PromptInputError) as raised:
                self.module.assemble(self.root, "sample")
        self.assertEqual(raised.exception.code, "PROMPT-OUTPUT-LIMIT")

    def test_timeout_does_not_echo_partial_output_or_stderr(self):
        with mock.patch.object(
            self.module,
            "run_bounded_process",
            side_effect=subprocess.TimeoutExpired(
                ["git"], 1, output=b"private-output", stderr=b"private-stderr"
            ),
        ):
            with self.assertRaises(self.module.PromptInputError) as raised:
                self.module.run_input(
                    self.root, "Subject", ["git", "status", "--porcelain"]
                )
        self.assertEqual(raised.exception.code, "PROMPT-INPUT-TIMEOUT")
        self.assertNotIn("private", str(raised.exception))

    def test_failed_or_non_utf8_input_produces_no_draft_and_no_payload(self):
        self.write("sample", contract("git status --porcelain"))
        for result, code in (
            (
                subprocess.CompletedProcess(
                    ["git"], 1, b"private-output", b"private-error"
                ),
                "PROMPT-INPUT-FAILED",
            ),
            (
                subprocess.CompletedProcess(["git"], 0, b"\xff", b""),
                "PROMPT-INPUT-ENCODING",
            ),
        ):
            with (
                self.subTest(code=code),
                mock.patch.object(
                    self.module, "run_bounded_process", return_value=result
                ),
            ):
                with self.assertRaises(self.module.PromptInputError) as raised:
                    self.module.assemble(self.root, "sample")
                self.assertEqual(raised.exception.code, code)
                self.assertNotIn("private", str(raised.exception))

    def test_unknown_identifier_exits_non_zero(self) -> None:
        with self.assertRaises(self.module.PromptInputError) as raised:
            self.module.assemble(self.root, "absent")
        self.assertEqual(raised.exception.code, "PROMPT-UNKNOWN")
        self.assertEqual(raised.exception.status, self.module.EXIT_CONTRACT)

    def test_empty_staged_difference_refuses_without_a_draft(self) -> None:
        self.write("sample", contract("git diff --cached", "Staged difference"))
        with self.assertRaises(self.module.PromptInputError) as raised:
            self.module.assemble(self.root, "sample")
        self.assertEqual(raised.exception.code, "PROMPT-REFUSED")
        self.assertEqual(raised.exception.status, self.module.EXIT_REFUSED)

    def test_empty_singular_subject_refuses_before_a_later_input_fails(self) -> None:
        text = contract("git diff").replace(
            "| Subject | `git diff` | The subject |",
            "| Subject | `git diff` | The subject |\n"
            "| Revision | `git rev-parse HEAD` | A later input |",
        )
        self.write("sample", text)
        with self.assertRaises(self.module.PromptInputError) as raised:
            self.module.assemble(self.root, "sample")
        self.assertEqual(raised.exception.code, "PROMPT-REFUSED")
        self.assertEqual(raised.exception.status, self.module.EXIT_REFUSED)

    def test_staged_difference_is_read_and_the_working_tree_is_not(self) -> None:
        self.write("sample", contract("git diff --cached", "Staged difference"))
        self.stage("staged.txt", "staged marker\n")
        (self.root / "unstaged.txt").write_text("unstaged marker\n", encoding="utf-8")
        assembled = self.module.assemble(self.root, "sample")
        self.assertIn("staged marker", assembled)
        self.assertNotIn("unstaged marker", assembled)

    def test_change_review_accepts_a_staged_only_difference(self) -> None:
        self.install_repository_contract("change-review")
        self.stage("review.txt", "staged marker\n")

        assembled = self.module.assemble(self.root, "change-review")

        self.assertIn("staged marker", assembled)
        self.assertIn("Command: `git diff --cached`", assembled)

    def test_change_review_accepts_an_unstaged_only_difference(self) -> None:
        self.install_repository_contract("change-review")
        self.commit("review.txt", "original\n")
        (self.root / "review.txt").write_text("unstaged marker\n", encoding="utf-8")

        assembled = self.module.assemble(self.root, "change-review")

        self.assertIn("unstaged marker", assembled)
        self.assertIn("Command: `git diff`", assembled)

    def test_change_review_reports_whitespace_errors_instead_of_aborting(self) -> None:
        self.install_repository_contract("change-review")
        self.commit("review.txt", "original\n")
        (self.root / "review.txt").write_text("trailing   \n", encoding="utf-8")

        assembled = self.module.assemble(self.root, "change-review")

        self.assertIn("Command: `git diff --check`", assembled)
        self.assertIn("trailing whitespace", assembled)

    def test_doc_update_owner_candidates_include_the_root_routers(self) -> None:
        self.install_repository_contract("doc-update")
        for name in (
            "docs/README.md",
            "docs/01.requirements/README.md",
            ".agents/README.md",
        ):
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            self.stage(name, "router\n")

        assembled = self.module.assemble(self.root, "doc-update")
        listing = assembled.split("### Owner candidates", 1)[1]

        for name in (
            "docs/README.md",
            "docs/01.requirements/README.md",
            ".agents/README.md",
        ):
            self.assertIn(f"\n{name}\n", listing)

    def test_doc_update_shows_a_staged_only_difference(self) -> None:
        # The path set alone is non-empty here, so the request is assembled; it
        # must also carry the text that shows which statement became untrue.
        self.install_repository_contract("doc-update")
        self.stage("owner.md", "staged marker\n")

        assembled = self.module.assemble(self.root, "doc-update")

        self.assertIn("staged marker", assembled)

    def test_change_review_keeps_cancelling_staged_and_unstaged_differences(
        self,
    ) -> None:
        self.install_repository_contract("change-review")
        self.commit("review.txt", "original\n")
        self.stage("review.txt", "staged marker\n")
        (self.root / "review.txt").write_text("original\n", encoding="utf-8")

        assembled = self.module.assemble(self.root, "change-review")

        self.assertEqual(assembled.count("staged marker"), 2)
        self.assertIn("Command: `git diff`", assembled)
        self.assertIn("Command: `git diff --cached`", assembled)

    def test_change_review_refuses_an_empty_difference(self) -> None:
        self.install_repository_contract("change-review")
        with self.assertRaises(self.module.PromptInputError) as raised:
            self.module.assemble(self.root, "change-review")
        self.assertEqual(raised.exception.code, "PROMPT-REFUSED")

    def test_change_review_refuses_an_untracked_only_path_set(self) -> None:
        self.install_repository_contract("change-review")
        (self.root / "untracked.txt").write_text("not a diff\n", encoding="utf-8")
        with self.assertRaises(self.module.PromptInputError) as raised:
            self.module.assemble(self.root, "change-review")
        self.assertEqual(raised.exception.code, "PROMPT-REFUSED")

    def test_plural_subject_rejects_an_unknown_input_name(self) -> None:
        text = contract("git diff").replace(
            "The subject input is `Subject`.",
            "The subject inputs are `Subject` and `Absent`.",
        )
        self.write("sample", text)
        with self.assertRaises(self.module.PromptInputError) as raised:
            self.module.assemble(self.root, "sample")
        self.assertEqual(raised.exception.code, "PROMPT-SUBJECT")

    def test_undeclared_command_is_rejected(self) -> None:
        self.write("sample", contract("git push origin main"))
        with self.assertRaises(self.module.PromptInputError) as raised:
            self.module.assemble(self.root, "sample")
        self.assertEqual(raised.exception.code, "PROMPT-INPUT-FORBIDDEN")

    def test_no_allowed_command_writes_to_the_repository_or_git_state(self) -> None:
        write_verbs = {
            "add",
            "commit",
            "push",
            "checkout",
            "reset",
            "restore",
            "clean",
            "rebase",
            "merge",
            "stash",
            "tag",
            "branch",
            "apply",
            "mv",
            "rm",
        }
        for argv in self.module.ALLOWED_COMMANDS:
            self.assertEqual(argv[0], "git", argv)
            self.assertNotIn(argv[1], write_verbs, argv)

    def test_assembly_leaves_git_state_unchanged(self) -> None:
        self.write("sample", contract("git diff --cached", "Staged difference"))
        self.stage("staged.txt", "staged marker\n")
        before = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=self.root,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        self.module.assemble(self.root, "sample")
        after = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=self.root,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        self.assertEqual(before, after)

    def test_builder_opens_no_network_connection(self) -> None:
        source = BUILDER_PATH.read_text(encoding="utf-8")
        for forbidden in ("socket", "urllib", "http.client", "requests", "urlopen"):
            self.assertNotIn(forbidden, source)


class PromptContractRepositoryTests(unittest.TestCase):
    def test_every_contract_declares_only_allowed_commands(self) -> None:
        module = load_builder()
        contracts = sorted(p for p in PROMPT_ROOT.glob("*.md") if p.name != "README.md")
        self.assertTrue(contracts, "the prompt surface declares no contract")
        for path in contracts:
            text = module.body(path.read_text(encoding="utf-8"))
            declared = module.declared_inputs(text)
            self.assertTrue(declared, path.name)
            subjects = module.subject_names(text)
            self.assertTrue(set(subjects) <= {name for name, _ in declared}, path.name)

    def test_identifiers_do_not_collide_with_skill_identifiers(self) -> None:
        skills = {
            p.name
            for p in (REPOSITORY_ROOT / ".agents" / "skills").iterdir()
            if p.is_dir()
        }
        identifiers = {
            p.stem for p in PROMPT_ROOT.glob("*.md") if p.name != "README.md"
        }
        self.assertEqual(skills & identifiers, set())

    def test_no_contract_assumes_a_named_base_ref_exists(self) -> None:
        """A base ref is a property of the checkout, not of a contract.

        The isolated snapshot the quality profile builds carries only the
        working branch, so a contract that declared `main..HEAD` failed there
        while passing in the repository. Assert the absence of that assumption
        rather than the symptom."""
        module = load_builder()
        for argv in module.ALLOWED_COMMANDS:
            joined = " ".join(argv)
            for ref in ("main", "master", "origin/"):
                self.assertNotIn(ref, joined, joined)

    def test_builder_runs_in_a_checkout_without_the_default_branch(self) -> None:
        with tempfile.TemporaryDirectory(prefix="prompt-input-noref-") as directory:
            root = Path(directory)
            (root / ".agents" / "prompts").mkdir(parents=True)
            for path in PROMPT_ROOT.glob("*.md"):
                (root / ".agents" / "prompts" / path.name).write_text(
                    path.read_text(encoding="utf-8"), encoding="utf-8"
                )
            subprocess.run(["git", "init", "--quiet"], cwd=root, check=True)
            subprocess.run(
                ["git", "config", "user.email", "t@example.invalid"],
                cwd=root,
                check=True,
            )
            subprocess.run(["git", "config", "user.name", "Test"], cwd=root, check=True)
            subprocess.run(
                ["git", "checkout", "--quiet", "-b", "work"], cwd=root, check=False
            )
            (root / "seed.txt").write_text("seed\n", encoding="utf-8")
            subprocess.run(["git", "add", "seed.txt"], cwd=root, check=True)
            subprocess.run(
                ["git", "commit", "--quiet", "-m", "seed"], cwd=root, check=True
            )
            self.assertNotEqual(
                subprocess.run(
                    ["git", "rev-parse", "--verify", "-q", "main"],
                    cwd=root,
                    capture_output=True,
                ).returncode,
                0,
                "fixture must have no main ref",
            )
            result = subprocess.run(
                [sys.executable, str(BUILDER_PATH), "handoff", "--root", str(root)],
                capture_output=True,
                text=True,
                timeout=120,
            )
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_builder_runs_for_a_known_identifier(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                str(BUILDER_PATH),
                "handoff",
                "--root",
                str(REPOSITORY_ROOT),
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("# Prompt request: handoff", result.stdout)


if __name__ == "__main__":
    unittest.main()
