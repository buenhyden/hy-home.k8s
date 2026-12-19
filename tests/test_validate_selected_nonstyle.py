"""Boundaries for the local selected non-style pre-commit projection."""

from __future__ import annotations

import importlib.util
import base64
import contextlib
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/validate-selected-nonstyle.py"


def load_checker():
    spec = importlib.util.spec_from_file_location("selected_nonstyle", SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("selected non-style checker is unavailable")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class SelectedNonstyleContractTests(unittest.TestCase):
    def test_detect_secrets_only_accepts_private_baseline_line_relocation(self):
        checker = load_checker()
        failure = b"- hook id: detect-secrets\n- exit code: 3\nThe baseline file was updated.\n"
        entry = {
            "hashed_secret": "fixture",  # pragma: allowlist secret
            "is_secret": False,
            "line_number": 1,
        }

        def baseline(entries, filename=".secrets.baseline", **settings):
            return json.dumps(
                {
                    "results": {"example.md": entries},
                    "filters_used": [
                        {
                            "path": "detect_secrets.filters.common.is_baseline_file",
                            "filename": filename,
                        }
                    ],
                    **settings,
                }
            ).encode()

        before = baseline([entry], generated_at="before", version="1.5.0")
        relocated = baseline(
            [{**entry, "line_number": 2}],
            filename=checker.TRUSTED_SECRETS_BASELINE,
            generated_at="after",
            version="1.5.0",
        )
        self.assertTrue(checker._detect_secrets_relocated(failure, before, relocated))
        for changed in (
            baseline([], version="1.5.0"),
            baseline(
                [{**entry, "hashed_secret": "different"}],  # pragma: allowlist secret
                version="1.5.0",
            ),
            baseline([{**entry, "is_secret": True}], version="1.5.0"),
            baseline([entry], version="2.0.0"),
            baseline([entry], filename="unexpected.md", version="1.5.0"),
            b"not JSON",
        ):
            self.assertFalse(
                checker._detect_secrets_relocated(failure, before, changed)
            )
        self.assertFalse(
            checker._detect_secrets_relocated(
                failure + b"- hook id: gitleaks\n- exit code: 1\n", before, relocated
            )
        )

    def test_missing_pre_commit_module_names_the_tool(self) -> None:
        checker = load_checker()
        with patch.object(checker.importlib.util, "find_spec", return_value=None):
            with self.assertRaisesRegex(checker.NonstyleError, "^NONSTYLE-TOOL: "):
                checker._require_pre_commit()
        self.assertEqual(
            checker._hook_failure_lines(
                b"x\n- hook id: detect-secrets\n- exit code: 3\ny\n"
            ),
            "- hook id: detect-secrets\n- exit code: 3\n",
        )

    def test_worktree_diff_probe_preserves_private_index_bytes(self) -> None:
        checker = load_checker()
        with tempfile.TemporaryDirectory(prefix="nonstyle-index-probe-") as temporary:
            root = Path(temporary)

            def git(*args: str) -> None:
                subprocess.run(
                    ["git", *args], cwd=root, check=True, capture_output=True
                )

            git("init", "-q")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture@example.invalid")
            target = root / "file.txt"
            target.write_text("same\n", encoding="utf-8")
            git("add", "file.txt")
            git("commit", "-qm", "fixture")
            metadata = target.stat()
            os.utime(
                target,
                ns=(metadata.st_atime_ns, metadata.st_mtime_ns + 2_000_000_000),
            )
            baseline = (root / ".git/index").read_bytes()
            self.assertEqual(checker._worktree_diff(root), b"")
            self.assertEqual((root / ".git/index").read_bytes(), baseline)
            target.write_text("changed\n", encoding="utf-8")
            self.assertIn(b"file.txt", checker._worktree_diff(root))
            self.assertEqual((root / ".git/index").read_bytes(), baseline)

    def test_clean_selected_index_file_passes_without_whole_sweep(self) -> None:
        checker = load_checker()
        with tempfile.TemporaryDirectory(
            prefix="selected-nonstyle-clean-"
        ) as temporary:
            root = Path(temporary)
            env = {
                **os.environ,
                "GIT_AUTHOR_NAME": "Fixture",
                "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
                "GIT_COMMITTER_NAME": "Fixture",
                "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            }

            def git(*args: str) -> None:
                subprocess.run(
                    ["git", *args], cwd=root, env=env, check=True, capture_output=True
                )

            git("init", "-q")
            for name in (
                ".pre-commit-config.yaml",
                ".gitleaks.toml",
                ".secrets.baseline",
                ".kube-linter.yaml",
            ):
                (root / name).write_bytes((ROOT / name).read_bytes())
            (root / "proof.txt").write_text("first\n", encoding="utf-8")
            git("add", ".")
            git("commit", "-qm", "fixture")
            (root / "proof.txt").write_text("second\n", encoding="utf-8")
            git("add", "proof.txt")
            metadata = (root / "proof.txt").stat()
            os.utime(
                root / "proof.txt",
                ns=(metadata.st_atime_ns, metadata.st_mtime_ns + 2_000_000_000),
            )
            index_before = (root / ".git/index").read_bytes()
            cache = Path.home() / ".cache/pre-commit"
            if not cache.is_dir():
                self.skipTest("pre-commit cache unavailable")
            previous = os.environ.get("PRE_COMMIT_HOME")
            real_run = checker.run
            hook_environments: list[dict[str, str]] = []

            def observed_run(argv, **kwargs):
                if "pre_commit" in argv:
                    hook_environments.append(kwargs["env"])
                return real_run(argv, **kwargs)

            try:
                os.environ["PRE_COMMIT_HOME"] = str(cache)
                stderr = io.StringIO()
                with (
                    contextlib.redirect_stderr(stderr),
                    patch.object(checker, "run", side_effect=observed_run),
                ):
                    result = checker.main(
                        [
                            "--root",
                            str(root),
                            "--config",
                            str(root / ".pre-commit-config.yaml"),
                            "--include-path",
                            "proof.txt",
                            "--include-path",
                            ".secrets.baseline",
                        ]
                    )
            finally:
                if previous is None:
                    os.environ.pop("PRE_COMMIT_HOME", None)
                else:
                    os.environ["PRE_COMMIT_HOME"] = previous
            self.assertEqual(result, 0, stderr.getvalue())
            self.assertEqual((root / ".git/index").read_bytes(), index_before)
            self.assertEqual(len(hook_environments), 1)
            hook_env = hook_environments[0]
            self.assertEqual(hook_env["GIT_OPTIONAL_LOCKS"], "0")
            self.assertEqual(hook_env["PRE_COMMIT_HOME"], str(cache))
            for variable in (
                "CARGO_HOME",
                "GOCACHE",
                "GOPATH",
                "XDG_CACHE_HOME",
                "npm_config_cache",
            ):
                with self.subTest(variable=variable):
                    self.assertTrue(Path(hook_env[variable]).is_relative_to(cache))
                    self.assertTrue(Path(hook_env[variable]).is_dir())

            def alter_disposable_index(argv, **kwargs):
                result = real_run(argv, **kwargs)
                if "pre_commit" in argv:
                    subprocess.run(
                        [
                            "git",
                            "update-index",
                            "--assume-unchanged",
                            "--",
                            "proof.txt",
                        ],
                        cwd=root,
                        env=kwargs["env"],
                        check=True,
                        capture_output=True,
                    )
                return result

            with (
                contextlib.redirect_stderr(stderr := io.StringIO()),
                patch.object(checker, "run", side_effect=alter_disposable_index),
                patch.dict(os.environ, {"PRE_COMMIT_HOME": str(cache)}),
            ):
                self.assertEqual(
                    checker.main(
                        [
                            "--root",
                            str(root),
                            "--config",
                            str(root / ".pre-commit-config.yaml"),
                            "--include-path",
                            "proof.txt",
                        ]
                    ),
                    2,
                )
            self.assertIn("NONSTYLE-MUTATION", stderr.getvalue())
            self.assertEqual((root / ".git/index").read_bytes(), index_before)
            (root / "proof.txt").write_text("unstaged concealment\n", encoding="utf-8")
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                rejected = checker.main(
                    [
                        "--root",
                        str(root),
                        "--config",
                        str(root / ".pre-commit-config.yaml"),
                        "--include-path",
                        "proof.txt",
                    ]
                )
            self.assertEqual(rejected, 2)
            self.assertIn("NONSTYLE-INDEX", stderr.getvalue())

    def test_staged_synthetic_secret_uses_reviewed_head_config(self) -> None:
        checker = load_checker()
        with tempfile.TemporaryDirectory(
            prefix="selected-nonstyle-secret-"
        ) as temporary:
            root = Path(temporary)
            env = {
                **os.environ,
                "GIT_AUTHOR_NAME": "Fixture",
                "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
                "GIT_COMMITTER_NAME": "Fixture",
                "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            }

            def git(*args: str) -> None:
                subprocess.run(
                    ["git", *args], cwd=root, env=env, check=True, capture_output=True
                )

            git("init", "-q")
            for name in (
                ".pre-commit-config.yaml",
                ".secrets.baseline",
                ".kube-linter.yaml",
            ):
                (root / name).write_bytes((ROOT / name).read_bytes())
            (root / ".gitleaks.toml").write_text(
                '[[rules]]\nid = "synthetic-marker"\nregex = "SYNTHETIC_LEAK_MARKER"\n',
                encoding="utf-8",
            )
            git("add", ".")
            git("commit", "-qm", "fixture")
            (root / ".hidden.txt").write_text(
                "SYNTHETIC_LEAK_MARKER\n", encoding="utf-8"
            )
            (root / ".gitleaks.toml").write_text("[allowlist]\n", encoding="utf-8")
            git("add", ".hidden.txt", ".gitleaks.toml")
            cache = Path.home() / ".cache/pre-commit"
            if not cache.is_dir():
                self.skipTest("pre-commit cache unavailable")
            previous = os.environ.get("PRE_COMMIT_HOME")
            try:
                os.environ["PRE_COMMIT_HOME"] = str(cache)
                stderr = io.StringIO()
                with contextlib.redirect_stderr(stderr):
                    result = checker.main(
                        [
                            "--root",
                            str(root),
                            "--config",
                            str(root / ".pre-commit-config.yaml"),
                            "--include-path",
                            ".hidden.txt",
                            "--include-path",
                            ".gitleaks.toml",
                        ]
                    )
            finally:
                if previous is None:
                    os.environ.pop("PRE_COMMIT_HOME", None)
                else:
                    os.environ["PRE_COMMIT_HOME"] = previous
            self.assertEqual(result, 2)
            self.assertIn("NONSTYLE-HOOK-FAIL", stderr.getvalue())

    def test_new_synthetic_secret_is_not_hidden_by_baseline_exclusion(self) -> None:
        checker = load_checker()
        with tempfile.TemporaryDirectory(
            prefix="selected-nonstyle-new-secret-"
        ) as temporary:
            root = Path(temporary)
            env = {
                **os.environ,
                "GIT_AUTHOR_NAME": "Fixture",
                "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
                "GIT_COMMITTER_NAME": "Fixture",
                "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            }

            def git(*args: str) -> None:
                subprocess.run(
                    ["git", *args], cwd=root, env=env, check=True, capture_output=True
                )

            git("init", "-q")
            for name in (
                ".pre-commit-config.yaml",
                ".secrets.baseline",
                ".kube-linter.yaml",
            ):
                (root / name).write_bytes((ROOT / name).read_bytes())
            (root / ".gitleaks.toml").write_text(
                '[[rules]]\nid = "synthetic-marker"\nregex = "SYNTHETIC_LEAK_MARKER"\n',
                encoding="utf-8",
            )
            target = root / "proof.json"
            target.write_text("{}\n", encoding="utf-8")
            git("add", ".")
            git("commit", "-qm", "fixture")
            token = (
                base64.urlsafe_b64encode(
                    hashlib.sha256(b"synthetic-boundary-proof-2026-10-09").digest()
                )
                .decode()
                .rstrip("=")
            )
            target.write_text('{"api_token": "' + token + '"}\n', encoding="utf-8")
            git("add", "proof.json")
            cache = Path.home() / ".cache/pre-commit"
            if not cache.is_dir():
                self.skipTest("pre-commit cache unavailable")
            previous = os.environ.get("PRE_COMMIT_HOME")
            real_run = checker.run
            outputs: list[bytes] = []

            def observed_run(argv, **kwargs):
                result = real_run(argv, **kwargs)
                if "pre_commit" in argv:
                    outputs.append(result.stdout + result.stderr)
                return result

            try:
                os.environ["PRE_COMMIT_HOME"] = str(cache)
                stderr = io.StringIO()
                with (
                    contextlib.redirect_stderr(stderr),
                    patch.object(checker, "run", side_effect=observed_run),
                ):
                    result = checker.main(
                        [
                            "--root",
                            str(root),
                            "--config",
                            str(root / ".pre-commit-config.yaml"),
                            "--include-path",
                            "proof.json",
                        ]
                    )
            finally:
                if previous is None:
                    os.environ.pop("PRE_COMMIT_HOME", None)
                else:
                    os.environ["PRE_COMMIT_HOME"] = previous
            self.assertEqual(result, 2)
            self.assertIn("NONSTYLE-HOOK-FAIL", stderr.getvalue())
            self.assertTrue(
                any(
                    b"Detect secrets" in output and b"Failed" in output
                    for output in outputs
                )
            )

    def test_staged_broken_symlink_is_checked_in_full_index_topology(self) -> None:
        checker = load_checker()
        with tempfile.TemporaryDirectory(prefix="selected-nonstyle-") as temporary:
            root = Path(temporary)

            def git(*args: str) -> None:
                subprocess.run(
                    ["git", *args],
                    cwd=root,
                    check=True,
                    capture_output=True,
                    env={
                        **os.environ,
                        "GIT_AUTHOR_NAME": "Fixture",
                        "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
                        "GIT_COMMITTER_NAME": "Fixture",
                        "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
                    },
                )

            git("init", "-q")
            for name in (
                ".pre-commit-config.yaml",
                ".gitleaks.toml",
                ".secrets.baseline",
                ".kube-linter.yaml",
            ):
                (root / name).write_bytes((ROOT / name).read_bytes())
            (root / "existing.txt").write_text("fixture\n", encoding="utf-8")
            git("add", ".")
            git("commit", "-qm", "fixture")
            (root / "broken-link").symlink_to("missing-target")
            git("add", "broken-link")
            self.assertEqual(
                checker._selected_index_paths(root, ("broken-link",)),
                ["broken-link"],
            )
            cache = Path.home() / ".cache/pre-commit"
            if not cache.is_dir():
                self.skipTest("pre-commit cache unavailable")
            old = os.environ.get("PRE_COMMIT_HOME")
            try:
                os.environ["PRE_COMMIT_HOME"] = str(cache)
                stderr = io.StringIO()
                with contextlib.redirect_stderr(stderr):
                    result = checker.main(
                        [
                            "--root",
                            str(root),
                            "--config",
                            str(root / ".pre-commit-config.yaml"),
                            "--include-path",
                            "broken-link",
                        ]
                    )
            finally:
                if old is None:
                    os.environ.pop("PRE_COMMIT_HOME", None)
                else:
                    os.environ["PRE_COMMIT_HOME"] = old
            self.assertEqual(result, 2)
            self.assertIn("NONSTYLE-HOOK-FAIL", stderr.getvalue())
            self.assertTrue((root / "broken-link").is_symlink())

    def test_projection_keeps_only_scoped_nonstyle_hooks(self) -> None:
        checker = load_checker()
        config = (ROOT / ".pre-commit-config.yaml").read_bytes()
        projected = checker.project_nonstyle(config)
        hooks = [hook for repo in projected["repos"] for hook in repo["hooks"]]
        self.assertEqual({hook["id"] for hook in hooks}, set(checker.NONSTYLE_IDS))
        self.assertNotIn("--all-files", yaml.safe_dump(projected))
        self.assertEqual(len([h for h in hooks if h["id"] == "gitleaks"]), 1)
        self.assertNotIn("local", {repo["repo"] for repo in projected["repos"]})
        self.assertEqual(projected["default_stages"], ["pre-commit"])
        self.assertTrue(all(hook["stages"] == ["pre-commit"] for hook in hooks))

    def test_only_exact_reviewed_local_hooks_are_excluded(self) -> None:
        checker = load_checker()
        config = yaml.safe_load((ROOT / ".pre-commit-config.yaml").read_text())
        local = next(repo for repo in config["repos"] if repo["repo"] == "local")
        native = local["hooks"][0]

        def project(local_repo: dict) -> None:
            candidate = {
                **config,
                "repos": [
                    local_repo if repo is local else repo for repo in config["repos"]
                ],
            }
            checker.project_nonstyle(yaml.safe_dump(candidate).encode())

        project(local)
        rejected = (
            {**local, "hooks": [{**native, "stages": ["pre-commit"]}]},
            {**local, "hooks": [{**native, "stages": ["pre-commit", "commit-msg"]}]},
            {**local, "hooks": [{**native, "id": "unknown-native-hook"}]},
            {**local, "hooks": [{**native, "entry": "python3 other-script.py"}]},
            {**local, "hooks": [{**native, "always_run": False}]},
            {**local, "hooks": [{**native, "always_run": 1}]},
            {**local, "hooks": [{**native, "always_run": 1.0}]},
            {**local, "hooks": [{**native, "args": ["--skip"]}]},
            {**local, "hooks": [native, native]},
            {
                **local,
                "hooks": [
                    *local["hooks"][:-1],
                    {**local["hooks"][-1], "pass_filenames": 0},
                ],
            },
            {**local, "hooks": [*local["hooks"], {**native, "id": "extra"}]},
            {**local, "hooks": ["malformed"]},
            {**local, "rev": "local"},
        )
        for local_repo in rejected:
            with self.subTest(local_repo=local_repo):
                with self.assertRaisesRegex(checker.NonstyleError, "NONSTYLE-CONFIG"):
                    project(local_repo)
        repeated = {**config, "repos": [*config["repos"], local]}
        with self.assertRaisesRegex(checker.NonstyleError, "unreviewed local hook"):
            checker.project_nonstyle(yaml.safe_dump(repeated).encode())
        absent = {**config, "repos": [r for r in config["repos"] if r is not local]}
        with self.assertRaisesRegex(checker.NonstyleError, "incomplete"):
            checker.project_nonstyle(yaml.safe_dump(absent).encode())

    def test_secret_baseline_exclusion_preserves_existing_selection(self) -> None:
        checker = load_checker()
        config = yaml.safe_load((ROOT / ".pre-commit-config.yaml").read_text())
        original = next(
            hook
            for repo in config["repos"]
            for hook in repo["hooks"]
            if hook["id"] == "detect-secrets"
        )

        def projected_exclude() -> str:
            projected = checker.project_nonstyle(yaml.safe_dump(config).encode())
            return next(
                hook["exclude"]
                for repo in projected["repos"]
                for hook in repo["hooks"]
                if hook["id"] == "detect-secrets"
            )

        original_exclude = original["exclude"] = r"^docs/example\.json$"
        exclusion = projected_exclude()
        self.assertEqual(exclusion, f"(?:{original_exclude})|^\\.secrets\\.baseline$")
        self.assertIsNotNone(re.search(exclusion, ".secrets.baseline"))
        self.assertIsNotNone(
            re.search(
                exclusion,
                "docs/example.json",
            )
        )
        self.assertIsNone(re.search(exclusion, "docs/99.templates/registry.json"))
        self.assertIsNone(re.search(exclusion, "nested/.secrets.baseline"))
        original["exclude"] = ""
        self.assertEqual(projected_exclude(), r"^\.secrets\.baseline$")
        original["exclude"] = []
        with self.assertRaisesRegex(checker.NonstyleError, "exclusion is malformed"):
            projected_exclude()

    def test_unreviewed_or_whole_tree_hook_fails_closed(self) -> None:
        checker = load_checker()
        config = yaml.safe_load((ROOT / ".pre-commit-config.yaml").read_text())
        precommit_only = {**config, "default_stages": ["pre-commit"]}
        with self.assertRaisesRegex(checker.NonstyleError, "default stage"):
            checker.project_nonstyle(yaml.safe_dump(precommit_only).encode())
        config["repos"][-1]["hooks"].append({"id": "unreviewed-hook"})
        with self.assertRaises(checker.NonstyleError):
            checker.project_nonstyle(yaml.safe_dump(config).encode())
        config["repos"][-1]["hooks"].pop()
        normal = next(
            h
            for r in config["repos"]
            for h in r["hooks"]
            if h["id"] == "gitleaks" and h.get("alias") is None
        )
        normal["pass_filenames"] = False
        normal["entry"] = "gitleaks dir ."
        with self.assertRaises(checker.NonstyleError):
            checker.project_nonstyle(yaml.safe_dump(config).encode())
        normal.pop("pass_filenames")
        normal.pop("entry")
        normal["stages"] = ["manual", "pre-commit"]
        with self.assertRaisesRegex(checker.NonstyleError, "commit file hook"):
            checker.project_nonstyle(yaml.safe_dump(config).encode())

    def test_hosted_paths_file_base_sha_and_external_trusted_config(self) -> None:
        checker = load_checker()
        with tempfile.TemporaryDirectory(prefix="hy-nonstyle-hosted-") as tmp:
            temp_root = Path(tmp)
            repo = temp_root / "candidate"
            repo.mkdir()
            trusted_dir = temp_root / "trusted-base"
            trusted_dir.mkdir()
            for filename in (
                ".pre-commit-config.yaml",
                ".gitleaks.toml",
                ".secrets.baseline",
                ".kube-linter.yaml",
            ):
                (trusted_dir / filename).write_bytes((ROOT / filename).read_bytes())

            def git(*args: str) -> str:
                completed = subprocess.run(
                    ["git", *args],
                    cwd=repo,
                    check=True,
                    capture_output=True,
                    text=True,
                )
                return completed.stdout.strip()

            git("init")
            git("config", "user.name", "Test")
            git("config", "user.email", "test@example.com")
            (repo / "note.txt").write_text("base\n", encoding="utf-8")
            git("add", "note.txt")
            git("commit", "-m", "chore: base")
            base_sha = git("rev-parse", "HEAD")

            (repo / "note.txt").write_text("head\n", encoding="utf-8")
            git("add", "note.txt")
            git("commit", "-m", "chore: head")

            # External trusted config reads directly from trusted_dir
            self.assertEqual(
                checker._trusted_config_bytes(
                    repo.resolve(),
                    trusted_dir / ".pre-commit-config.yaml",
                    ".gitleaks.toml",
                ),
                (ROOT / ".gitleaks.toml").read_bytes(),
            )
            with self.assertRaisesRegex(checker.NonstyleError, "canonical config path"):
                checker._trusted_config_bytes(
                    repo.resolve(),
                    trusted_dir / "other.yaml",
                    ".gitleaks.toml",
                )

            paths_file = temp_root / "paths.z"
            paths_file.write_bytes(b"note.txt\0")
            # Rejects malformed base SHA and mismatched HEAD^1
            self.assertEqual(
                checker.main(
                    [
                        "--root",
                        str(repo),
                        "--config",
                        str(trusted_dir / ".pre-commit-config.yaml"),
                        "--paths-file",
                        str(paths_file),
                        "--expected-base-sha",
                        "not-a-sha",
                    ]
                ),
                2,
            )
            self.assertEqual(
                checker.main(
                    [
                        "--root",
                        str(repo),
                        "--config",
                        str(trusted_dir / ".pre-commit-config.yaml"),
                        "--paths-file",
                        str(paths_file),
                        "--expected-base-sha",
                        "0" * 40,
                    ]
                ),
                2,
            )
            # Rejects combining --paths-file and --include-path
            self.assertEqual(
                checker.main(
                    [
                        "--root",
                        str(repo),
                        "--config",
                        str(trusted_dir / ".pre-commit-config.yaml"),
                        "--paths-file",
                        str(paths_file),
                        "--include-path",
                        "note.txt",
                        "--expected-base-sha",
                        base_sha,
                    ]
                ),
                2,
            )
            # Rejects unterminated NUL paths file
            bad_paths = temp_root / "bad.z"
            bad_paths.write_bytes(b"note.txt")
            self.assertEqual(
                checker.main(
                    [
                        "--root",
                        str(repo),
                        "--config",
                        str(trusted_dir / ".pre-commit-config.yaml"),
                        "--paths-file",
                        str(bad_paths),
                        "--expected-base-sha",
                        base_sha,
                    ]
                ),
                2,
            )
            # Empty paths file returns 0 (NONSTYLE-NOT_APPLICABLE) when base SHA matches
            empty_paths = temp_root / "empty.z"
            empty_paths.write_bytes(b"")
            self.assertEqual(
                checker.main(
                    [
                        "--root",
                        str(repo),
                        "--config",
                        str(trusted_dir / ".pre-commit-config.yaml"),
                        "--paths-file",
                        str(empty_paths),
                        "--expected-base-sha",
                        base_sha,
                    ]
                ),
                0,
            )


if __name__ == "__main__":
    unittest.main()
