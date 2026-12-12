"""Request intake, brief record and first-change admission (SPEC-0231)."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/request_brief.py"
spec = importlib.util.spec_from_file_location("request_brief", SCRIPT)
brief_module = importlib.util.module_from_spec(spec)
sys.modules["request_brief"] = brief_module
spec.loader.exec_module(brief_module)

BRIEF = {
    "goal": "Fix the link",
    "scope": ["docs/a.md"],
    "keep": [],
    "change": ["one link"],
    "questions": [],
    "checks": ["links"],
}


def _git(root: Path, *arguments: str) -> None:
    subprocess.run(
        ["git", "-C", str(root), *arguments], check=True, capture_output=True
    )


class RequestBriefTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        base = Path(self.temporary.name)
        self.root = base / "repo"
        self.root.mkdir()
        _git(self.root, "init", "-q", "-b", "main")
        (self.root / "AGENTS.md").write_text("policy\n")
        _git(self.root, "add", "AGENTS.md")
        _git(
            self.root,
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.invalid",
            "commit",
            "-qm",
            "init",
        )
        self.other = base / "other"
        self.other.mkdir()
        _git(self.other, "init", "-q")
        self.root_text = str(self.root.resolve())
        environment = {
            key: value
            for key, value in os.environ.items()
            if key != brief_module.STATE_ENV
        }
        self.environment = mock.patch.dict(os.environ, environment, clear=True)
        self.environment.start()

    def tearDown(self):
        self.environment.stop()
        self.temporary.cleanup()

    def intake(self, prompt="fix it", session="s1", turn=None):
        payload = {"session_id": session, "prompt": prompt}
        if turn:
            payload["turn_id"] = turn
        return brief_module.intake(payload, "claude", self.root_text)

    def refused(self, code, call, *arguments):
        with self.assertRaises(brief_module.Refusal) as caught:
            call(*arguments)
        self.assertEqual(caught.exception.code, code)

    def test_read_only_intake_then_shown_brief_admits_the_first_change(self):
        receipt = self.intake()
        stored = brief_module.state_dir(self.root_text)
        text = "".join(path.read_text() for path in stored.glob("*.json"))
        self.assertNotIn("fix it", text, "the prompt text is never kept")
        self.refused(
            "BRIEF-NOT-SHOWN",
            brief_module.admit,
            {"session_id": "s1"},
            "claude",
            self.root_text,
        )
        brief_module.record(receipt["request_id"], BRIEF, self.root_text)
        shown = brief_module.admit({"session_id": "s1"}, "claude", self.root_text)
        self.assertIn(receipt["request_id"], shown)
        self.assertIn("Fix the link", shown)
        self.assertIsNone(
            brief_module.admit({"session_id": "s1"}, "claude", self.root_text),
            "later changes of the same request pass without a second display",
        )

    def test_missing_receipt_or_session_is_refused(self):
        self.refused(
            "BRIEF-MISSING",
            brief_module.admit,
            {"session_id": "s1"},
            "claude",
            self.root_text,
        )
        self.refused("BRIEF-MISSING", brief_module.admit, {}, "claude", self.root_text)

    def test_a_new_request_makes_the_earlier_brief_stale(self):
        first = self.intake("first")
        brief_module.record(first["request_id"], BRIEF, self.root_text)
        brief_module.admit({"session_id": "s1"}, "claude", self.root_text)
        second = self.intake("changed request")
        self.assertEqual(second["generation"], 2)
        self.refused(
            "BRIEF-NOT-SHOWN",
            brief_module.admit,
            {"session_id": "s1"},
            "claude",
            self.root_text,
        )
        self.refused(
            "BRIEF-STALE",
            brief_module.record,
            first["request_id"],
            BRIEF,
            self.root_text,
        )

    def test_policy_or_branch_change_before_the_first_change_is_stale(self):
        receipt = self.intake()
        brief_module.record(receipt["request_id"], BRIEF, self.root_text)
        (self.root / "AGENTS.md").write_text("changed policy\n")
        self.refused(
            "BRIEF-STALE",
            brief_module.admit,
            {"session_id": "s1"},
            "claude",
            self.root_text,
        )
        receipt = self.intake()
        _git(self.root, "switch", "-qc", "other")
        self.refused(
            "BRIEF-STALE",
            brief_module.record,
            receipt["request_id"],
            BRIEF,
            self.root_text,
        )

    def test_another_workspace_or_turn_is_refused(self):
        receipt = self.intake(turn="t1")
        brief_module.record(receipt["request_id"], BRIEF, self.root_text)
        with mock.patch.dict(
            os.environ,
            {brief_module.STATE_ENV: str(brief_module.state_dir(self.root_text))},
        ):
            self.refused(
                "BRIEF-WORKSPACE",
                brief_module.admit,
                {"session_id": "s1"},
                "claude",
                str(self.other.resolve()),
            )
        self.refused(
            "BRIEF-STALE",
            brief_module.admit,
            {"session_id": "s1", "turn_id": "t2"},
            "claude",
            self.root_text,
        )
        self.assertIsNotNone(
            brief_module.admit(
                {"session_id": "s1", "turn_id": "t1"}, "claude", self.root_text
            )
        )

    def test_a_receipt_store_write_failure_is_not_called_invalid_json(self):
        # SPEC-0252: Codex workspace-write leaves the store under .git
        # read-only; the operator must see a storage failure, not a JSON one.
        import io

        failure = PermissionError(30, "Read-only file system")
        stdin = mock.Mock(buffer=io.BytesIO(json.dumps(BRIEF).encode()))
        stderr = io.StringIO()
        with (
            mock.patch.object(brief_module, "record", side_effect=failure),
            mock.patch.object(brief_module.sys, "stdin", stdin),
            mock.patch.object(brief_module.sys, "stderr", stderr),
        ):
            code = brief_module.main(
                ["record", "--request", "r1", "--root", self.root_text]
            )
        self.assertEqual(code, 1)
        self.assertIn("BRIEF-STORE", stderr.getvalue())
        self.assertIn("Read-only file system", stderr.getvalue())
        self.assertNotIn("not valid JSON", stderr.getvalue())

    def test_an_incomplete_brief_is_refused(self):
        receipt = self.intake()
        for broken in (
            {**BRIEF, "goal": " "},
            {**BRIEF, "change": []},
            {key: value for key, value in BRIEF.items() if key != "checks"},
            {**BRIEF, "scope": [3]},
        ):
            self.refused(
                "BRIEF-SHAPE",
                brief_module.record,
                receipt["request_id"],
                broken,
                self.root_text,
            )

    def test_hook_intake_never_blocks_and_tells_the_model(self):
        environment = {**os.environ, "CLAUDE_PROJECT_DIR": self.root_text}
        run = subprocess.run(
            [sys.executable, str(SCRIPT), "intake", "--provider", "claude"],
            input=json.dumps({"session_id": "s9", "prompt": "do it"}),
            capture_output=True,
            text=True,
            env=environment,
            timeout=30,
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        context = json.loads(run.stdout)["hookSpecificOutput"]
        self.assertEqual(context["hookEventName"], "UserPromptSubmit")
        self.assertIn("record --request", context["additionalContext"])
        broken = subprocess.run(
            [sys.executable, str(SCRIPT), "intake", "--provider", "claude"],
            input="{not json",
            capture_output=True,
            text=True,
            env=environment,
            timeout=30,
        )
        self.assertEqual((broken.returncode, broken.stdout), (0, ""))


class SameRequestHandoffTest(RequestBriefTest):
    """A normal move to an owned task worktree keeps the request (A03)."""

    def worktree(self, name="task", branch="claude/task"):
        target = self.root.parent / name
        _git(self.root, "worktree", "add", "-q", "-b", branch, str(target))
        return str(target.resolve())

    def moved(self, brief=BRIEF):
        receipt = self.intake()
        brief_module.record(receipt["request_id"], brief, self.root_text)
        target = self.worktree()
        moved = brief_module.handoff(receipt["request_id"], target, self.root_text)
        return receipt["request_id"], target, moved["handoff_nonce"]

    def test_handoff_rebinds_the_request_and_confines_its_writes(self):
        request, target, nonce = self.moved()
        # The origin may move on; the request now follows the destination.
        (self.root / "AGENTS.md").write_text("policy merged on main\n")
        self.refused(
            "BRIEF-NOT-SHOWN",
            brief_module.admit,
            {"session_id": "s1"},
            "claude",
            target,
        )
        self.refused(
            "BRIEF-HANDOFF", brief_module.record, request, BRIEF, target, "wrong"
        )
        brief_module.record(request, BRIEF, target, nonce)
        self.refused(
            "BRIEF-WORKSPACE",
            brief_module.admit,
            {"session_id": "s1"},
            "claude",
            self.root_text,
        )
        shown = brief_module.admit({"session_id": "s1"}, "claude", target)
        self.assertIn(request, shown)
        # Admission stays confined after the first change too.
        self.refused(
            "BRIEF-WORKSPACE",
            brief_module.admit,
            {"session_id": "s1"},
            "claude",
            self.root_text,
        )

    def test_handoff_refuses_foreign_trunk_untagged_or_detached_destinations(self):
        receipt = self.intake()
        request = receipt["request_id"]
        brief_module.record(request, BRIEF, self.root_text)
        for destination, code in (
            (str(self.other.resolve()), "BRIEF-WORKSPACE"),
            (self.root_text, "BRIEF-HANDOFF"),
            (self.worktree("plain", "feature"), "BRIEF-HANDOFF"),
        ):
            with self.subTest(destination=destination):
                self.refused(
                    code, brief_module.handoff, request, destination, self.root_text
                )
        target = self.worktree()
        _git(Path(target), "switch", "-q", "--detach")
        self.refused(
            "BRIEF-HANDOFF", brief_module.handoff, request, target, self.root_text
        )

    def test_a_task_branch_tracking_the_trunk_is_accepted(self):
        receipt = self.intake()
        brief_module.record(receipt["request_id"], BRIEF, self.root_text)
        target = self.worktree()
        _git(self.root, "remote", "add", "origin", self.root_text)
        _git(self.root, "fetch", "-q", "origin", "main")
        _git(Path(target), "branch", "--set-upstream-to=origin/main")
        moved = brief_module.handoff(receipt["request_id"], target, self.root_text)
        self.assertEqual(moved["branch"], "claude/task")

    def test_handoff_refuses_a_superseded_admitted_or_stale_request(self):
        first = self.intake("first")
        self.intake("second")
        target = self.worktree()
        self.refused(
            "BRIEF-STALE",
            brief_module.handoff,
            first["request_id"],
            target,
            self.root_text,
        )
        current = self.intake("third")
        brief_module.record(current["request_id"], BRIEF, self.root_text)
        (self.root / "AGENTS.md").write_text("changed before the move\n")
        self.refused(
            "BRIEF-STALE",
            brief_module.handoff,
            current["request_id"],
            target,
            self.root_text,
        )
        (self.root / "AGENTS.md").write_text("policy\n")
        brief_module.admit({"session_id": "s1"}, "claude", self.root_text)
        self.refused(
            "BRIEF-STALE",
            brief_module.handoff,
            current["request_id"],
            target,
            self.root_text,
        )

    def test_a_handoff_never_widens_scope_change_or_keep(self):
        request, target, nonce = self.moved()
        for key, value in (
            ("scope", ["docs/a.md", "scripts/b.py"]),
            ("change", ["one link", "a new script"]),
        ):
            with self.subTest(key=key):
                self.refused(
                    "BRIEF-SCOPE-WIDENED",
                    brief_module.record,
                    request,
                    dict(BRIEF, **{key: value}),
                    target,
                    nonce,
                )
        brief_module.record(request, BRIEF, target, nonce)

    def test_an_unreadable_receipt_is_never_reset(self):
        self.intake()
        stored = brief_module.state_dir(self.root_text)
        next(iter(stored.glob("*.json"))).write_text("{broken")
        self.refused("BRIEF-STORE", self.intake)

    def test_the_lock_adapter_works_without_fcntl(self):
        directory = Path(self.temporary.name) / "locks"
        directory.mkdir()
        calls = []
        fake = mock.Mock(LK_NBLCK=2, LK_UNLCK=0)
        fake.locking.side_effect = lambda _fd, mode, _size: calls.append(mode)
        with (
            mock.patch.object(brief_module, "fcntl", None),
            mock.patch.dict(sys.modules, {"msvcrt": fake}),
        ):
            with brief_module._locked(directory):
                self.assertEqual(calls, [2])
        self.assertEqual(calls, [2, 0])

    def test_a_busy_msvcrt_lock_is_a_refusal_not_a_crash(self):
        directory = Path(self.temporary.name) / "busy"
        directory.mkdir()
        fake = mock.Mock(LK_NBLCK=2, LK_UNLCK=0)
        fake.locking.side_effect = OSError("busy")
        with (
            mock.patch.object(brief_module, "fcntl", None),
            mock.patch.dict(sys.modules, {"msvcrt": fake}),
            mock.patch.object(brief_module, "LOCK_SECONDS", 0),
        ):
            with self.assertRaises(brief_module.Refusal):
                with brief_module._locked(directory):
                    pass


class QuestionBudgetTest(RequestBriefTest):
    """Policy 2.0.0: five question items per task, reserved atomically (A03)."""

    def setUp(self):
        super().setUp()
        self.policy(5)

    def policy(self, ceiling, **changes):
        config = self.root / ".agents/config"
        config.mkdir(parents=True, exist_ok=True)
        rule = {
            "max_questions_per_task": ceiling,
            "budget_scope": "task",
            "include_delegated_questions": True,
            "do_not_repeat_answered": True,
            "on_exhausted": "block_affected_mutations",
            "count_question_items_not_tool_calls": True,
            "ledger_scope": ["workspace_id", "generation", "task_id"],
            "atomic_reservation_required": True,
            "plain_text_bypass": False,
        }
        rule.update(changes)
        (config / "interaction-policy.json").write_text(
            json.dumps({"schema_version": "2.0.0", "clarification": rule})
        )

    def ask(self, *keys, session="s1", parent=None):
        return brief_module.question_reserve(
            self.root_text,
            self.current[session],
            list(keys),
            ["docs/a.md"],
            parent=parent,
        )

    def start(self, session="s1", prompt="fix it"):
        receipt = self.intake(prompt, session=session)
        self.current = getattr(self, "current", {})
        self.current[session] = receipt["request_id"]
        return receipt

    def test_five_items_then_the_sixth_is_refused(self):
        self.start()
        for index in range(5):
            self.assertEqual(self.ask(f"q{index}")["counted"], index + 1)
        self.refused("BRIEF-QUESTIONS-EXHAUSTED", self.ask, "q5")
        ledger = brief_module.question_status(self.root_text, self.current["s1"])
        task = ledger["task_id"]
        self.assertEqual(ledger["blocked"], [[["q5"], ["docs/a.md"], task]])

    def test_items_of_one_call_count_each_and_reserve_all_or_none(self):
        self.start()
        self.assertEqual(self.ask("a", "b", "c")["counted"], 3)
        self.refused("BRIEF-QUESTIONS-EXHAUSTED", self.ask, "d", "e", "f")
        self.assertEqual(self.ask("d", "e")["counted"], 5)

    def test_emit_retry_release_and_lost_emission(self):
        self.start()
        request = self.current["s1"]
        self.ask("shown", "dropped", "lost")
        brief_module.question_emit(self.root_text, request, ["shown"])
        brief_module.question_emit(self.root_text, request, ["shown"])
        brief_module.question_release(self.root_text, request, ["dropped"])
        self.refused(
            "BRIEF-QUESTION-STATE",
            brief_module.question_release,
            self.root_text,
            request,
            ["shown"],
        )
        ledger = brief_module.question_status(self.root_text, request)
        states = {item["key"]: item["state"] for item in ledger["questions"].values()}
        # A reservation whose emission was never confirmed stays counted.
        self.assertEqual(states, {"shown": "issued", "lost": "reserved"})

    def test_an_unasked_question_blocks_its_affected_paths(self):
        receipt = self.start()
        brief_module.record(receipt["request_id"], BRIEF, self.root_text)
        self.ask("q0", "q1", "q2", "q3", "q4")
        self.refused("BRIEF-QUESTIONS-EXHAUSTED", self.ask, "q5")

        def admit(targets):
            return brief_module.admit(
                {"session_id": "s1"}, "claude", self.root_text, targets
            )

        self.refused("BRIEF-QUESTIONS-BLOCKED", admit, ["docs/a.md"])
        absolute = str(Path(self.root_text) / "docs" / "a.md")
        self.refused("BRIEF-QUESTIONS-BLOCKED", admit, [absolute])
        # A symlinked directory is resolved, so its alias of docs is blocked too.
        (Path(self.root_text) / "docs").mkdir(exist_ok=True)
        (Path(self.root_text) / "alias").symlink_to("docs")
        self.refused("BRIEF-QUESTIONS-BLOCKED", admit, ["alias/a.md"])
        self.assertIsNotNone(admit(["docs/b.md"]), "an unaffected path passes")
        self.assertIsNone(admit(["docs/a.mdx"]), "a prefix is a whole path part")
        self.refused("BRIEF-QUESTIONS-BLOCKED", admit, ["src/../docs/a.md"])
        stored = brief_module.state_dir(self.root_text) / "tasks"
        next(iter(stored.glob("*.json"))).write_text("{broken")
        self.refused("BRIEF-STORE", admit, ["docs/b.md"])

    def test_a_blocked_path_is_normalized_and_lifts_once_asked(self):
        receipt = self.start()
        brief_module.record(receipt["request_id"], BRIEF, self.root_text)
        self.ask("q0", "q1", "q2", "q3")

        def admit(targets):
            return brief_module.admit(
                {"session_id": "s1"}, "claude", self.root_text, targets
            )

        for affected, blocked, free in (
            ("./docs", "docs/x.md", "src/x.py"),
            ("docs/*", "docs/a/b.md", "src/x.py"),
            (".", "src/x.py", None),
            ("/", "README.md", None),
        ):
            with self.subTest(affected):
                self.refused(
                    "BRIEF-QUESTIONS-EXHAUSTED",
                    lambda: brief_module.question_reserve(
                        self.root_text,
                        receipt["request_id"],
                        ["big1", "big2"],
                        [affected],
                    ),
                )
                self.refused("BRIEF-QUESTIONS-BLOCKED", admit, [blocked])
                if free:
                    admit([free])
                path = brief_module.state_dir(self.root_text) / "tasks"
                ledger_file = next(iter(path.glob("*.json")))
                ledger = json.loads(ledger_file.read_text())
                ledger["blocked"] = []
                ledger_file.write_text(json.dumps(ledger))
        # Once the blocked question is asked within the budget, the block lifts.
        self.refused(
            "BRIEF-QUESTIONS-EXHAUSTED",
            lambda: brief_module.question_reserve(
                self.root_text, receipt["request_id"], ["big1", "big2"], ["docs"]
            ),
        )
        self.refused("BRIEF-QUESTIONS-BLOCKED", admit, ["docs/x.md"])
        brief_module.question_release(self.root_text, receipt["request_id"], ["q3"])
        brief_module.question_reserve(
            self.root_text, receipt["request_id"], ["big1"], ["docs"]
        )
        self.refused("BRIEF-QUESTIONS-BLOCKED", admit, ["docs/x.md"])
        brief_module.question_reserve(
            self.root_text, receipt["request_id"], ["big2"], ["docs"]
        )
        # A reservation alone is not a shown question: the block holds.
        self.refused("BRIEF-QUESTIONS-BLOCKED", admit, ["docs/x.md"])
        brief_module.question_emit(self.root_text, receipt["request_id"], ["big1"])
        self.refused("BRIEF-QUESTIONS-BLOCKED", admit, ["docs/x.md"])
        brief_module.question_emit(self.root_text, receipt["request_id"], ["big2"])
        admit(["docs/x.md"])

    def test_affected_paths_are_bounded_and_a_full_block_list_blocks_all(self):
        receipt = self.start()
        brief_module.record(receipt["request_id"], BRIEF, self.root_text)
        request = receipt["request_id"]
        self.ask("q0", "q1", "q2", "q3", "q4")
        for outside in ("/etc/passwd", "../other", ""):
            with self.subTest(outside):
                self.refused(
                    "BRIEF-QUESTION-SHAPE",
                    brief_module.question_reserve,
                    self.root_text,
                    request,
                    ["late"],
                    [outside],
                )

        def exhaust(key, path):
            self.refused(
                "BRIEF-QUESTIONS-EXHAUSTED",
                brief_module.question_reserve,
                self.root_text,
                request,
                [key],
                [path],
            )

        def admit(targets):
            return brief_module.admit(
                {"session_id": "s1"}, "claude", self.root_text, targets
            )

        absolute = str(Path(self.root_text) / "docs")
        exhaust("abs", absolute)
        self.refused("BRIEF-QUESTIONS-BLOCKED", admit, ["docs/x.md"])
        stored = brief_module.state_dir(self.root_text) / "tasks"
        ledger_file = next(iter(stored.glob("*.json")))
        for _ in range(3):
            exhaust("abs", absolute)
        self.assertEqual(len(json.loads(ledger_file.read_text())["blocked"]), 1)
        for index in range(brief_module.MAX_BLOCKED + 2):
            exhaust(f"k{index}", f"area{index}")
        blocked = json.loads(ledger_file.read_text())["blocked"]
        self.assertEqual(len(blocked), brief_module.MAX_BLOCKED)
        self.assertEqual(blocked[-1][1], ["."])
        self.refused("BRIEF-QUESTIONS-BLOCKED", admit, ["src/unrelated.py"])

    def test_a_block_holds_without_paths_for_a_child_and_against_reparenting(self):
        def admit(session, targets):
            return brief_module.admit(
                {"session_id": session}, "claude", self.root_text, targets
            )

        parent = self.start()
        brief_module.record(parent["request_id"], BRIEF, self.root_text)
        self.ask("p0", "p1", "p2", "p3", "p4")
        # A refused question that names no path blocks the whole workspace.
        self.refused(
            "BRIEF-QUESTIONS-EXHAUSTED",
            brief_module.question_reserve,
            self.root_text,
            parent["request_id"],
            ["unnamed"],
            [],
        )
        self.refused("BRIEF-QUESTIONS-BLOCKED", admit, "s1", ["src/any.py"])
        # A child's first, refused question still blocks the child.
        child = self.start(session="child", prompt="child work")
        brief_module.record(child["request_id"], BRIEF, self.root_text)
        self.refused(
            "BRIEF-QUESTIONS-EXHAUSTED",
            lambda: self.ask("c0", session="child", parent=parent["task_id"]),
        )
        self.refused("BRIEF-QUESTIONS-BLOCKED", admit, "child", ["docs/a.md"])
        # A task that holds blocks cannot move under another parent.
        other = self.start(session="other", prompt="other work")
        self.refused(
            "BRIEF-QUESTIONS-EXHAUSTED",
            lambda: self.ask("o0", "o1", "o2", "o3", "o4", "o5", session="other"),
        )
        self.refused(
            "BRIEF-QUESTION-PARENT",
            lambda: self.ask("o6", session="other", parent=parent["task_id"]),
        )
        self.assertNotEqual(other["task_id"], parent["task_id"])

    def test_a_resend_is_free_and_an_answered_question_is_not_asked_again(self):
        self.start()
        self.ask("q0")
        self.assertEqual(self.ask("q0")["counted"], 1)
        brief_module.question_answer(self.root_text, self.current["s1"], "q0", "user")
        self.refused("BRIEF-QUESTION-ANSWERED", self.ask, "q0")

    def test_a_resume_and_a_child_spend_the_same_budget(self):
        parent = self.start()
        self.ask("p0", "p1", "p2")
        self.start(prompt="resumed request")
        self.ask("p3")
        self.start(session="child", prompt="child work")
        self.ask("c0", session="child", parent=parent["task_id"])
        self.refused("BRIEF-QUESTIONS-EXHAUSTED", self.ask, "p4")

    def test_re_parenting_and_cycles_never_open_a_new_budget(self):
        first = self.start()
        self.start(session="s2", prompt="other")
        self.ask("q0", session="s2")
        with self.assertRaises(brief_module.Refusal) as caught:
            self.ask("q1", session="s2", parent=first["task_id"])
        self.assertEqual(caught.exception.code, "BRIEF-QUESTION-PARENT")
        third = self.start(session="s3", prompt="third")
        self.ask("x", session="s3", parent=first["task_id"])
        with self.assertRaises(brief_module.Refusal) as caught:
            self.ask("y", parent=third["task_id"])
        self.assertEqual(caught.exception.code, "BRIEF-QUESTION-PARENT")

    def test_a_raised_ceiling_or_a_corrupt_ledger_grants_nothing(self):
        self.start()
        self.ask("q0", "q1", "q2", "q3", "q4")
        self.policy(9)
        self.refused("BRIEF-POLICY", self.ask, "q5")
        self.policy(5)
        self.refused("BRIEF-QUESTIONS-EXHAUSTED", self.ask, "q5")
        stored = brief_module.state_dir(self.root_text) / "tasks"
        next(iter(stored.glob("*.json"))).write_text("{broken")
        self.refused("BRIEF-STORE", self.ask, "q6")

    def test_questions_bind_to_the_request_root_and_its_policy(self):
        self.start()
        other = self.root.parent / "sibling"
        _git(self.root, "worktree", "add", "-q", "-b", "claude/sibling", str(other))
        with self.assertRaises(brief_module.Refusal) as caught:
            brief_module.question_reserve(
                str(other.resolve()), self.current["s1"], ["q0"], []
            )
        self.assertEqual(caught.exception.code, "BRIEF-WORKSPACE")
        self.policy(500)
        self.refused("BRIEF-POLICY", self.ask, "q0")

    def test_release_is_capped_and_a_refused_reserve_saves_no_parent(self):
        parent = self.start()
        request = self.current["s1"]
        self.ask("a", "b", "c")
        brief_module.question_release(self.root_text, request, ["a", "b"])
        self.refused(
            "BRIEF-QUESTION-STATE",
            brief_module.question_release,
            self.root_text,
            request,
            ["c"],
        )
        self.start(session="child", prompt="child work")
        self.ask("x", "y", "z", "w", session="child", parent=parent["task_id"])
        with self.assertRaises(brief_module.Refusal):
            self.ask("x", "y", "z", "w", "v", session="child", parent="ghost")
        status = brief_module.question_status(self.root_text, self.current["child"])
        self.assertEqual(status["task_id"], parent["task_id"])

    def test_an_oversized_or_repeated_key_is_refused(self):
        self.start()
        self.refused("BRIEF-QUESTION-SHAPE", self.ask, "k" * 300)
        self.refused("BRIEF-QUESTION-SHAPE", self.ask, "k", "k")

    def test_an_old_or_permissive_policy_is_an_error_not_unlimited(self):
        self.start()
        for changes in ({"plain_text_bypass": True}, {"budget_scope": "request"}):
            with self.subTest(changes=changes):
                self.policy(5, **changes)
                self.refused("BRIEF-POLICY", self.ask, "q0")
        path = self.root / ".agents/config/interaction-policy.json"
        path.write_text('{"schema_version": "1.0.0", "clarification": {}}')
        self.refused("BRIEF-POLICY", self.ask, "q0")


if __name__ == "__main__":
    unittest.main()
