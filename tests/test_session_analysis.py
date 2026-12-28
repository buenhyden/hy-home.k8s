"""Scheduled session analysis contract (W08-ANALYSIS): deterministic and bounded."""

from __future__ import annotations

import contextlib
import datetime as dt
import importlib.util
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


MEMORY = _load("workspace_memory", "scripts/workspace_memory.py")
CAPTURE = _load("session_capture", "scripts/session_capture.py")
ANALYSIS = _load("session_analysis", "scripts/session_analysis.py")
SEOUL = dt.timezone(dt.timedelta(hours=9))
PRIVATE_TEXT = "private words that must never reach a candidate"
UTC = dt.UTC
# A fixed clock for the fixtures, so no test depends on the date it runs.
CLOCK = dt.datetime(2026, 11, 18, 5, 0, tzinfo=SEOUL)
# D10 boundary tests: the Seoul day is 2026-12-01, so the 90-day limit is 2026-09-02.
NOW = dt.datetime(2026, 12, 1, 12, 0, tzinfo=SEOUL)
REVIEWED = dt.datetime(2026, 11, 20, 12, 0, tzinfo=UTC)
DEADLINE = REVIEWED + dt.timedelta(days=30)
SECOND = dt.timedelta(seconds=1)


def at(day: int, hour: int = 3) -> dt.datetime:
    return dt.datetime(2026, 11, day, hour, 0, tzinfo=SEOUL)


class SessionAnalysisTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="session-analysis-")
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.root = self.base / "repo"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        MEMORY.Store.init(self.root)
        self.home = self.base / "claude-home"
        environment = mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": str(self.home)})
        environment.start()
        self.addCleanup(environment.stop)
        clock = mock.patch.object(ANALYSIS, "_now", return_value=CLOCK)
        clock.start()
        self.addCleanup(clock.stop)
        self.capture = CAPTURE.Capture.open(self.root)
        self.analysis = ANALYSIS.Analysis.open(self.root)
        # Tests never reach the host's systemd; status() gets an absent one.
        systemd = mock.patch.object(
            ANALYSIS, "_systemctl", side_effect=FileNotFoundError("systemctl")
        )
        systemd.start()
        self.addCleanup(systemd.stop)

    def test_no_analysis_store_is_created_while_fenced(self) -> None:
        self.analysis.path.unlink()
        MEMORY.move_state(self.analysis.path.parent, "maintenance")
        with self.assertRaisesRegex(ANALYSIS.AnalysisError, "WRITE_FENCED"):
            ANALYSIS.Analysis.open(self.root)
        self.assertFalse(os.path.lexists(self.analysis.path))

    def test_analysis_writes_wait_while_the_store_is_fenced(self) -> None:
        MEMORY.move_state(self.analysis.path.parent, "maintenance")
        before = self.analysis.path.read_bytes()
        with self.assertRaisesRegex(ANALYSIS.AnalysisError, "WRITE_FENCED"):
            self.analysis.acquire("holder", now=at(18))
        self.assertEqual(self.analysis.path.read_bytes(), before)

    def session(self, session_id: str, day: int, failures: int = 0, end: bool = True):
        path = self.home / "projects" / "repo" / f"{session_id}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [{"type": "user", "message": {"content": PRIVATE_TEXT}}]
        lines += [
            {
                "type": "user",
                "message": {
                    "content": [
                        {
                            "type": "tool_result",
                            "is_error": True,
                            "content": PRIVATE_TEXT,
                        }
                    ]
                },
            }
            for _ in range(failures)
        ]
        lines += [
            {
                "type": "assistant",
                "message": {"content": [{"type": "tool_use", "name": "Bash"}]},
            }
            for _ in range(failures)
        ]
        path.write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")
        events = ["SessionStart", "Stop"] + (["SessionEnd"] if end else [])
        stamp = at(day, 12).astimezone(dt.UTC).isoformat(timespec="seconds")
        with mock.patch.object(CAPTURE, "_now", return_value=stamp):
            for event in events:
                self.capture.hook(
                    "claude",
                    {
                        "hook_event_name": event,
                        "session_id": session_id,
                        "transcript_path": str(path),
                        "cwd": str(self.root),
                    },
                )

    def run_at(self, now: dt.datetime, trigger: str = "scheduled"):
        return self.analysis.run(trigger=trigger, now=now)

    def candidates(self):
        return self.analysis.candidates()

    def test_a_scheduled_run_analyzes_the_previous_day_from_capture(self) -> None:
        self.session("s-1", 17, failures=3)
        result = self.run_at(at(18))
        self.assertEqual(result["state"], "completed")
        self.assertEqual(result["windows"], ["2026-11-17"])
        self.assertEqual(result["cost_usd"], 0)
        patterns = {c["pattern"]: c for c in self.candidates()}
        failure = patterns["repeated-tool-failure"]
        self.assertEqual(failure["frequency"], 3)
        self.assertEqual(failure["decision"], "proposed")
        self.assertTrue(failure["source_refs"])
        for field in ("problem", "condition", "proposal", "risk", "acceptance_test"):
            self.assertTrue(failure[field])
        stored = (
            self.analysis.path.read_bytes() + json.dumps(self.candidates()).encode()
        )
        self.assertNotIn(PRIVATE_TEXT.encode(), stored)

    def test_an_unchanged_window_is_not_analyzed_twice(self) -> None:
        self.session("s-1", 17, failures=3)
        self.run_at(at(18))
        again = self.run_at(at(18, 4))
        self.assertEqual((again["state"], again["windows"]), ("completed", []))
        self.assertEqual(len(self.candidates()), 1)

    def test_late_input_reanalyzes_its_window_without_duplicates(self) -> None:
        self.session("s-1", 17, failures=3)
        self.run_at(at(18))
        self.session("s-2", 17, failures=3)
        result = self.run_at(at(18, 5))
        self.assertEqual(result["windows"], ["2026-11-17"])
        (failure,) = [
            c for c in self.candidates() if c["pattern"] == "repeated-tool-failure"
        ]
        self.assertEqual(failure["frequency"], 6)

    def test_missed_windows_are_caught_up_in_order(self) -> None:
        self.session("s-1", 14, failures=3)
        self.session("s-2", 16, failures=3)
        self.run_at(at(14, 4), trigger="manual")
        result = self.run_at(at(18))
        self.assertEqual(
            result["windows"], ["2026-11-14", "2026-11-15", "2026-11-16", "2026-11-17"]
        )
        self.assertEqual(
            sorted(c["window"] for c in self.candidates()), ["2026-11-14", "2026-11-16"]
        )

    def test_a_held_lease_refuses_a_second_run(self) -> None:
        self.session("s-1", 17, failures=3)
        token = self.analysis.acquire("other-holder", now=at(18))
        self.assertIsNotNone(token)
        self.assertEqual(self.run_at(at(18))["state"], "busy")
        self.assertEqual(self.candidates(), [])

    def test_an_expired_lease_is_taken_over_and_the_old_holder_is_fenced(self) -> None:
        self.session("s-1", 17, failures=3)
        stale = self.analysis.acquire("crashed-holder", now=at(18))
        later = at(18) + ANALYSIS.LEASE_TTL + dt.timedelta(seconds=1)
        self.assertEqual(self.run_at(later)["state"], "completed")
        with self.assertRaisesRegex(ANALYSIS.AnalysisError, "ANALYSIS_FENCED"):
            self.analysis.check_token(stale)

    def test_a_busy_store_is_retried_a_bounded_number_of_times(self) -> None:
        self.session("s-1", 17, failures=3)
        original = ANALYSIS.Analysis._analyze_window
        calls = []

        def flaky(self, *args, **kwargs):
            calls.append(1)
            if len(calls) < 3:
                raise sqlite3.OperationalError("database is locked")
            return original(self, *args, **kwargs)

        with (
            mock.patch.object(ANALYSIS.Analysis, "_analyze_window", flaky),
            mock.patch.object(ANALYSIS.time, "sleep"),
        ):
            self.assertEqual(self.run_at(at(18))["state"], "completed")
        self.assertEqual(len(calls), 3)

    def test_a_persistent_failure_ends_failed_and_releases_the_lease(self) -> None:
        self.session("s-1", 17, failures=3)
        with (
            mock.patch.object(
                ANALYSIS.Analysis,
                "_analyze_window",
                side_effect=sqlite3.OperationalError("database is locked"),
            ),
            mock.patch.object(ANALYSIS.time, "sleep"),
        ):
            result = self.run_at(at(18))
        self.assertEqual((result["state"], result["attempts"]), ("failed", 3))
        self.assertEqual(self.analysis.status()["last_run"]["state"], "failed")
        self.assertIsNotNone(self.analysis.acquire("next", now=at(18)))

    def test_cancellation_is_recorded_and_releases_the_lease(self) -> None:
        self.session("s-1", 17, failures=3)
        with mock.patch.object(
            ANALYSIS.Analysis, "_analyze_window", side_effect=ANALYSIS.Cancelled()
        ):
            result = self.run_at(at(18))
        self.assertEqual((result["state"], result["windows"]), ("cancelled", []))
        self.assertEqual(self.candidates(), [])
        self.assertIsNotNone(self.analysis.acquire("next", now=at(18)))

    def test_a_signal_only_requests_cancellation_at_a_safe_point(self) -> None:
        self.session("s-1", 17, failures=3)
        ANALYSIS.request_cancel(15, None)
        self.addCleanup(ANALYSIS.CANCEL.clear)
        result = self.run_at(at(18))
        self.assertEqual((result["state"], result["windows"]), ("cancelled", []))
        self.assertEqual(self.analysis.status()["last_run"]["state"], "cancelled")
        self.assertIsNotNone(self.analysis.acquire("next", now=at(18)))

    def test_a_cancelled_run_reports_the_windows_it_committed(self) -> None:
        self.session("s-1", 15, failures=3)
        self.session("s-2", 17, failures=3)
        original = ANALYSIS.Analysis._analyze_window
        calls = []

        def stop_on_second(self, *args, **kwargs):
            calls.append(1)
            if len(calls) == 2:
                raise ANALYSIS.Cancelled()
            return original(self, *args, **kwargs)

        with mock.patch.object(ANALYSIS.Analysis, "_analyze_window", stop_on_second):
            result = self.run_at(at(18))
        self.assertEqual(
            (result["state"], result["windows"]), ("cancelled", ["2026-11-15"])
        )
        resumed = self.run_at(at(18, 4))
        self.assertEqual(resumed["windows"], ["2026-11-16", "2026-11-17"])

    def test_a_killed_run_is_marked_abandoned_by_the_next_holder(self) -> None:
        self.session("s-1", 17, failures=3)
        token = self.analysis.acquire("killed", now=at(18))
        with self.analysis._write() as connection:
            connection.execute(
                "insert into analysis_runs (policy_version, started_at, state,"
                " extensions) values ('2', ?, 'running', ?)",
                (
                    at(18).isoformat(),
                    json.dumps(
                        {
                            "k8s": {
                                "trigger": "scheduled",
                                "attempts": 1,
                                "windows": [],
                                "token": token,
                                "backend": "deterministic",
                                "cost_usd": 0,
                            }
                        }
                    ),
                ),
            )
        later = at(18) + ANALYSIS.LEASE_TTL + dt.timedelta(seconds=1)
        self.assertEqual(self.run_at(later)["state"], "completed")
        with self.analysis._connect() as connection:
            states = [
                r[0]
                for r in connection.execute(
                    "select state from analysis_runs order by id"
                )
            ]
        self.assertEqual(states, ["abandoned", "completed"])

    def test_tokens_stay_monotonic_after_release(self) -> None:
        first = self.analysis.acquire("a", now=at(18))
        self.analysis.release(first)
        second = self.analysis.acquire("b", now=at(18))
        self.assertGreater(second, first)
        with self.assertRaisesRegex(ANALYSIS.AnalysisError, "ANALYSIS_FENCED"):
            self.analysis.check_token(first)

    def test_an_unexpected_error_ends_failed_and_is_recorded(self) -> None:
        self.session("s-1", 17, failures=3)
        with mock.patch.object(
            ANALYSIS.Analysis, "_analyze_window", side_effect=ValueError("bad shape")
        ):
            result = self.run_at(at(18))
        self.assertEqual(result["state"], "failed")
        self.assertIn("ValueError", result["error"])
        with self.analysis._connect() as connection:
            states = [
                r[0] for r in connection.execute("select state from analysis_runs")
            ]
        self.assertEqual(states, ["failed"])
        self.assertIsNotNone(self.analysis.acquire("next", now=at(18)))

    def test_a_reanalyzed_day_withdraws_unreviewed_candidates(self) -> None:
        self.session("s-1", 17, end=False)
        self.run_at(at(18))
        self.assertEqual(
            [c["pattern"] for c in self.candidates()], ["session-without-end"]
        )
        self.capture.hook(
            "claude",
            {
                "hook_event_name": "SessionEnd",
                "session_id": "s-1",
                "transcript_path": str(self.home / "projects" / "repo" / "s-1.jsonl"),
                "cwd": str(self.root),
            },
        )
        self.assertEqual(self.run_at(at(18, 4))["windows"], ["2026-11-17"])
        self.assertEqual(self.candidates(), [])

    def test_a_forgotten_session_leaves_no_pointer_in_the_analysis(self) -> None:
        self.session("s-1", 17, failures=3)
        self.run_at(at(18))
        (candidate,) = self.candidates()
        self.analysis.review(candidate["candidate_id"], decision="accepted", owner="r")
        self.capture.forget("claude", "s-1", owner="platform", approval_ref="user")
        self.assertEqual(self.run_at(at(18, 4))["windows"], ["2026-11-17"])
        self.assertNotIn(b"s-1", self.analysis.path.read_bytes())
        (kept,) = self.candidates()
        self.assertEqual((kept["decision"], kept["source_refs"]), ("accepted", []))

    def test_a_candidate_citing_a_forgotten_session_is_refused_before_a_run(
        self,
    ) -> None:
        self.session("s-1", 17, failures=3)
        self.run_at(at(18))
        (candidate,) = self.candidates()
        identifier = candidate["candidate_id"]
        self.capture.forget("claude", "s-1", owner="platform", approval_ref="user")
        with self.assertRaisesRegex(
            ANALYSIS.AnalysisError, "ANALYSIS_SOURCE_FORGOTTEN"
        ):
            self.analysis.review(identifier, decision="accepted", owner="r")
        self.session("s-2", 17, failures=3)
        self.run_at(at(18, 2))
        (fresh,) = [c for c in self.candidates() if c["source_refs"]]
        self.analysis.review(fresh["candidate_id"], decision="accepted", owner="r")
        self.capture.forget("claude", "s-2", owner="platform", approval_ref="user")
        with self.assertRaisesRegex(
            ANALYSIS.AnalysisError, "ANALYSIS_SOURCE_FORGOTTEN"
        ):
            self.analysis.promote(
                fresh["candidate_id"], to="task", owner="p", ref="tsk#EVD-9"
            )

    def test_promotion_happens_once_and_review_is_then_fixed(self) -> None:
        self.session("s-1", 17, failures=3)
        self.run_at(at(18))
        (candidate,) = self.candidates()
        identifier = candidate["candidate_id"]
        self.analysis.review(identifier, decision="accepted", owner="r")
        self.analysis.promote(identifier, to="task", owner="p", ref="tsk#EVD-1")
        with self.assertRaisesRegex(ANALYSIS.AnalysisError, "ANALYSIS_PROMOTED"):
            self.analysis.promote(identifier, to="task", owner="p", ref="tsk#EVD-2")
        with self.assertRaisesRegex(ANALYSIS.AnalysisError, "ANALYSIS_PROMOTED"):
            self.analysis.review(identifier, decision="rejected", owner="r")

    def test_an_accepted_candidate_is_rechecked_on_later_days(self) -> None:
        self.session("s-1", 17, failures=3)
        self.run_at(at(18))
        (candidate,) = self.candidates()
        self.assertEqual(
            candidate["effect"],
            {"state": "not-tracked", "reason": "the candidate is not reviewed"},
        )
        self.analysis.review(
            candidate["candidate_id"], decision="accepted", owner="r", now=at(18, 5)
        )
        self.session("s-2", 19, failures=1)  # below the threshold: met
        # The review day itself is mixed, so day 19 is the first later day.
        self.run_at(at(20))
        (kept,) = [c for c in self.candidates() if c["decision"] == "accepted"]
        self.assertEqual(kept["effect"], {"state": "met", "reason": None})
        self.assertEqual(
            [(r["window"], r["outcome"], r["frequency"]) for r in kept["rechecks"]],
            [("2026-11-19", "met", 1)],
        )
        self.session("s-3", 20, failures=4)  # recurred
        self.run_at(at(21))
        (kept,) = [c for c in self.candidates() if c["decision"] == "accepted"]
        self.assertEqual(kept["effect"]["state"], "recurred")
        self.assertEqual(kept["rechecks"][-1]["frequency"], 4)

    def test_a_day_without_sessions_or_before_review_is_not_a_recheck(self) -> None:
        self.session("s-1", 17, failures=3)
        self.run_at(at(18))
        (candidate,) = self.candidates()
        self.session("s-2", 18, failures=0)
        self.run_at(at(19))  # day 18 is analyzed before the review
        self.analysis.review(
            candidate["candidate_id"], decision="accepted", owner="r", now=at(19, 5)
        )
        self.run_at(at(21))  # day 20 has no session
        (kept,) = [c for c in self.candidates() if c["decision"] == "accepted"]
        self.assertEqual(kept["rechecks"], [])
        self.assertEqual(
            kept["effect"],
            {"state": "unobserved", "reason": "no later day with sessions is analyzed"},
        )
        rejected = self.candidates()[0]
        self.assertNotIn("met", json.dumps(rejected["rechecks"]))

    def test_a_thin_day_is_inconclusive_and_a_recurrence_is_kept(self) -> None:
        self.session("s-1", 17, failures=2)
        self.session("s-2", 17, failures=2)
        self.run_at(at(18))
        (candidate,) = self.candidates()
        self.analysis.review(
            candidate["candidate_id"], decision="accepted", owner="r", now=at(18, 5)
        )
        self.session("s-3", 19, failures=0)  # one session against two: too thin
        self.run_at(at(20))
        (kept,) = [c for c in self.candidates() if c["decision"] == "accepted"]
        self.assertEqual(kept["rechecks"][-1]["outcome"], "inconclusive")
        self.assertEqual(kept["rechecks"][-1]["sessions"], 1)
        self.assertEqual(
            kept["effect"],
            {
                "state": "unobserved",
                "reason": "later days had fewer sessions than the candidate's evidence",
            },
        )
        for name in ("s-4", "s-5"):
            self.session(name, 20, failures=2)  # four failures: recurred
        self.run_at(at(21))
        for name in ("s-6", "s-7"):
            self.session(name, 21, failures=0)
        self.run_at(at(22))
        (kept,) = [c for c in self.candidates() if c["decision"] == "accepted"]
        self.assertEqual(
            [r["outcome"] for r in kept["rechecks"]],
            ["inconclusive", "recurred", "met"],
        )
        # A later met day never hides an earlier recurrence.
        self.assertEqual(kept["effect"]["state"], "recurred")

    def test_a_day_that_loses_its_sessions_loses_its_recheck(self) -> None:
        self.session("s-1", 17, failures=3)
        self.run_at(at(18))
        (candidate,) = self.candidates()
        self.analysis.review(
            candidate["candidate_id"], decision="accepted", owner="r", now=at(18, 5)
        )
        self.session("s-2", 19, failures=0)
        self.run_at(at(20))
        self.assertEqual(self.candidates()[0]["effect"]["state"], "met")
        self.capture.forget("claude", "s-2", owner="platform", approval_ref="user")
        self.run_at(at(20, 4))
        (kept,) = self.candidates()
        self.assertEqual(kept["rechecks"], [])
        self.assertEqual(
            kept["effect"],
            {"state": "unobserved", "reason": "no later day with sessions is analyzed"},
        )

    def test_capture_quality_and_missing_end_are_candidates(self) -> None:
        self.session("s-1", 17, end=False)
        self.run_at(at(18))
        patterns = {c["pattern"] for c in self.candidates()}
        self.assertIn("session-without-end", patterns)

    def test_promotion_needs_review_and_never_makes_a_current_memory(self) -> None:
        self.session("s-1", 17, failures=3)
        self.run_at(at(18))
        (candidate,) = self.candidates()
        with self.assertRaisesRegex(ANALYSIS.AnalysisError, "ANALYSIS_NOT_ACCEPTED"):
            self.analysis.promote(
                candidate["candidate_id"], to="memory", owner="platform"
            )
        self.analysis.review(
            candidate["candidate_id"], decision="accepted", owner="reviewer"
        )
        promoted = self.analysis.promote(
            candidate["candidate_id"], to="memory", owner="platform"
        )
        memory = MEMORY.Store.open(self.root).get(promoted["memory_id"])
        self.assertEqual(memory["eligibility"], "candidate")
        self.assertNotIn(PRIVATE_TEXT, json.dumps(memory))

    def accepted(self):
        self.session("s-1", 17, failures=3)
        self.run_at(at(18))
        (candidate,) = self.candidates()
        identifier = candidate["candidate_id"]
        self.analysis.review(identifier, decision="accepted", owner="reviewer")
        return identifier

    def memories(self):
        with (
            contextlib.closing(
                sqlite3.connect(MEMORY.Store.open(self.root).path)
            ) as connection,
            connection,
        ):
            return connection.execute("select count(*) from memory_records").fetchone()[
                0
            ]

    def test_promotion_needs_the_content_that_was_reviewed(self) -> None:
        identifier = self.accepted()
        self.session("s-2", 17, failures=2)  # the same day now counts five
        self.run_at(at(18, 6))
        with self.assertRaisesRegex(ANALYSIS.AnalysisError, "ANALYSIS_REVIEW_STALE"):
            self.analysis.promote(identifier, to="memory", owner="platform")
        self.assertEqual(self.memories(), 0)

    def test_an_interrupted_promotion_finishes_once(self) -> None:
        identifier = self.accepted()
        real = ANALYSIS.Analysis._finish_promotion
        with mock.patch.object(
            ANALYSIS.Analysis, "_finish_promotion", side_effect=OSError("crash")
        ):
            with self.assertRaises(OSError):
                self.analysis.promote(identifier, to="memory", owner="platform")
        self.assertEqual(self.memories(), 1)
        with self.assertRaisesRegex(ANALYSIS.AnalysisError, "ANALYSIS_PROMOTING"):
            self.analysis.review(identifier, decision="rejected", owner="reviewer")
        self.assertIs(ANALYSIS.Analysis._finish_promotion, real)
        first = self.analysis.promote(identifier, to="memory", owner="platform")
        self.assertEqual(self.memories(), 1)
        with self.assertRaisesRegex(ANALYSIS.AnalysisError, "ANALYSIS_PROMOTED"):
            self.analysis.promote(identifier, to="memory", owner="platform")
        self.assertTrue(first["memory_id"].startswith("mem-"))

    def test_an_erased_memory_is_not_promoted_again(self) -> None:
        identifier = self.accepted()
        with mock.patch.object(
            ANALYSIS.Analysis, "_finish_promotion", side_effect=OSError("crash")
        ):
            with self.assertRaises(OSError):
                self.analysis.promote(identifier, to="memory", owner="platform")
        store = MEMORY.Store.open(self.root)
        with contextlib.closing(sqlite3.connect(store.path)) as connection, connection:
            (memory_id,) = connection.execute(
                "select id from memory_records"
            ).fetchone()
        store.erase(memory_id, owner="platform", approval_ref="user:test")
        for _ in range(2):
            with self.assertRaisesRegex(
                ANALYSIS.AnalysisError, "ANALYSIS_PROMOTION_ERASED"
            ):
                self.analysis.promote(identifier, to="memory", owner="platform")
        self.assertEqual(self.memories(), 0)
        (candidate,) = self.candidates()
        self.assertIsNone(candidate["promoted_to"])

    def refusals(self, session_id: str, day: int, text: str, count: int):
        path = self.home / "projects" / "repo" / f"{session_id}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        line = {
            "type": "user",
            "message": {
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": "t",
                        "is_error": True,
                        "content": text,
                    }
                ]
            },
        }
        path.write_text(
            "".join(json.dumps(line) + "\n" for _ in range(count)), encoding="utf-8"
        )
        stamp = at(day, 12).astimezone(dt.UTC).isoformat(timespec="seconds")
        with mock.patch.object(CAPTURE, "_now", return_value=stamp):
            for event in ("SessionStart", "Stop", "SessionEnd"):
                self.capture.hook(
                    "claude",
                    {
                        "hook_event_name": event,
                        "session_id": session_id,
                        "transcript_path": str(path),
                        "cwd": str(self.root),
                    },
                )

    def test_permission_and_hook_refusals_become_harness_candidates(self) -> None:
        self.refusals(
            "s-p", 17, "Permission to use Bash with command x has been denied.", 3
        )
        self.refusals("s-h", 17, "PreToolUse:Edit hook error: [FAIL] BRIEF-MISSING", 3)
        self.run_at(at(18))
        found = {(c["pattern"], c["subject"]) for c in self.candidates()}
        self.assertIn(("repeated-permission-denial", "harness"), found)
        self.assertIn(("repeated-hook-rejection", "harness"), found)
        for candidate in self.candidates():
            self.assertNotIn("has been denied", candidate["problem"])

    def test_unpromoted_candidates_expire(self) -> None:
        self.session("s-1", 17, failures=3)
        self.run_at(at(18))
        (candidate,) = self.candidates()
        self.analysis.review(
            candidate["candidate_id"], decision="rejected", owner="r", now=at(18, 5)
        )
        self.run_at(at(18, 6) + dt.timedelta(days=29))
        self.assertEqual(len(self.candidates()), 1)
        self.run_at(at(18, 6) + dt.timedelta(days=31))
        self.assertEqual(self.candidates(), [])

    def plant(self, window: str, pattern: str = "planted") -> int:
        """A proposed candidate of any window, as an earlier run would have left it."""
        with self.analysis._write() as connection:
            created = ANALYSIS._iso(
                dt.datetime.combine(dt.date.fromisoformat(window), dt.time(), SEOUL)
            )
            local = {
                "window": window,
                "pattern": pattern,
                "subject": "sessions",
                "frequency": 1,
                "condition": "c",
                "decision": "proposed",
                "reviewer": None,
                "promoted_to": None,
                "promoted_ref": None,
            }
            return connection.execute(
                "insert into candidates (revision, source_refs, problem, proposal,"
                " risk, acceptance, created_at, expires_at, extensions)"
                " values (1, '[]', 'p', 'q', 'r', 'a', ?, ?, ?)",
                (
                    created,
                    ANALYSIS.candidate_expiry(window, created, None),
                    json.dumps({"k8s": local}),
                ),
            ).lastrowid

    def count(self, table: str) -> int:
        with self.analysis._connect() as connection:
            return connection.execute(f"select count(*) from {table}").fetchone()[0]

    def pending(self, window: str = "2026-11-18") -> int:
        """An accepted candidate whose memory is written but whose intent is pending."""
        identifier = self.plant(window)
        self.analysis.review(identifier, decision="accepted", owner="r", now=REVIEWED)
        with mock.patch.object(
            ANALYSIS.Analysis, "_finish_promotion", side_effect=OSError("crash")
        ):
            with self.assertRaises(OSError):
                self.analysis.promote(
                    identifier, to="memory", owner="p", now=REVIEWED + SECOND
                )
        return identifier

    def test_an_expired_candidate_is_refused_when_no_sweep_ran(self) -> None:
        identifier = self.plant("2025-08-01")
        self.assertEqual(self.analysis.candidates(now=NOW), [])
        with self.assertRaisesRegex(ANALYSIS.AnalysisError, "CANDIDATE_EXPIRED"):
            self.analysis.review(identifier, decision="accepted", owner="r", now=NOW)
        self.assertEqual(self.count("candidate_reviews"), 0)
        with self.analysis._connect() as connection:
            row = connection.execute(
                "select json_extract(extensions, '$.k8s.decision'), decided_at"
                " from candidates"
            )
            self.assertEqual(row.fetchone(), ("proposed", None))

    def test_a_candidate_reviewed_in_time_is_not_promoted_after_its_window_ends(
        self,
    ) -> None:
        identifier = self.plant("2025-08-01")
        in_time = dt.datetime(2025, 9, 1, 12, 0, tzinfo=SEOUL)
        self.analysis.review(identifier, decision="accepted", owner="r", now=in_time)
        with self.assertRaisesRegex(ANALYSIS.AnalysisError, "CANDIDATE_EXPIRED"):
            self.analysis.promote(identifier, to="memory", owner="p", now=NOW)
        self.assertEqual((self.count("promotion_outbox"), self.memories()), (0, 0))

    def test_the_ninety_day_window_limit_is_inclusive(self) -> None:
        windows = ("2026-09-03", "2026-09-02", "2026-09-01")
        ids = {w: self.plant(w, pattern=w) for w in windows}
        self.assertEqual(
            [c["window"] for c in self.analysis.candidates(now=NOW)], ["2026-09-03"]
        )
        self.analysis.review(ids["2026-09-03"], decision="accepted", owner="r", now=NOW)
        for window in windows[1:]:
            with self.assertRaisesRegex(ANALYSIS.AnalysisError, "CANDIDATE_EXPIRED"):
                self.analysis.review(
                    ids[window], decision="accepted", owner="r", now=NOW
                )

    def test_the_thirty_day_decision_limit_is_inclusive(self) -> None:
        ids = [self.plant("2026-11-18", pattern=f"p{n}") for n in range(3)]
        for identifier in ids:
            self.analysis.review(
                identifier, decision="accepted", owner="r", now=REVIEWED
            )
        self.assertEqual(len(self.analysis.candidates(now=DEADLINE - SECOND)), 3)
        self.assertEqual(self.analysis.candidates(now=DEADLINE), [])
        before, at, after = ids
        done = self.analysis.promote(
            before, to="task", owner="p", ref="t#1", now=DEADLINE - SECOND
        )
        self.assertEqual(done["promoted_to"], "task")
        for identifier, moment in ((at, DEADLINE), (after, DEADLINE + SECOND)):
            with self.assertRaisesRegex(ANALYSIS.AnalysisError, "CANDIDATE_EXPIRED"):
                self.analysis.promote(
                    identifier, to="task", owner="p", ref="t#1", now=moment
                )

    def test_a_candidate_that_expires_before_promotion_is_refused(self) -> None:
        identifier = self.plant("2026-11-18")
        self.analysis.review(identifier, decision="accepted", owner="r", now=REVIEWED)
        with self.assertRaisesRegex(ANALYSIS.AnalysisError, "CANDIDATE_EXPIRED"):
            self.analysis.promote(identifier, to="memory", owner="p", now=DEADLINE)
        self.assertEqual((self.count("promotion_outbox"), self.memories()), (0, 0))

    def test_a_pending_promotion_retried_after_expiry_is_cancelled(self) -> None:
        identifier = self.pending()
        self.assertEqual(self.memories(), 1)
        for moment in (DEADLINE, DEADLINE + dt.timedelta(days=5)):
            with self.assertRaisesRegex(ANALYSIS.AnalysisError, "CANDIDATE_EXPIRED"):
                self.analysis.promote(identifier, to="memory", owner="p", now=moment)
        with self.analysis._connect() as connection:
            states = connection.execute("select state from promotion_outbox").fetchall()
            promoted = connection.execute(
                "select json_extract(extensions, '$.k8s.promoted_to') from candidates"
            )
            self.assertEqual((states, promoted.fetchone()), ([("cancelled",)], (None,)))
        self.assertEqual(self.memories(), 1)  # the written memory follows its own store

    def test_a_pending_promotion_does_not_hold_the_candidate_past_its_deadline(
        self,
    ) -> None:
        self.pending()
        self.assertEqual(self.run_at(DEADLINE)["state"], "completed")
        self.assertEqual(
            (self.count("candidates"), self.count("promotion_outbox")), (0, 0)
        )
        self.assertEqual(self.count("candidate_reviews"), 0)
        self.assertEqual(self.memories(), 1)

    def test_a_pending_promotion_retried_before_the_deadline_finishes_once(
        self,
    ) -> None:
        identifier = self.pending()
        done = self.analysis.promote(
            identifier, to="memory", owner="p", now=DEADLINE - SECOND
        )
        self.assertEqual(done["promoted_to"], "memory")
        self.assertEqual(self.memories(), 1)
        self.assertEqual(
            self.analysis.candidates(now=DEADLINE + SECOND)[0]["promoted_to"], "memory"
        )

    def test_a_sweep_during_the_memory_write_ends_as_expired(self) -> None:
        identifier = self.plant("2026-11-18")
        self.analysis.review(identifier, decision="accepted", owner="r", now=REVIEWED)
        real = ANALYSIS.Analysis._finish_promotion

        def swept(analysis, *args):
            self.run_at(DEADLINE)
            return real(analysis, *args)

        with mock.patch.object(ANALYSIS.Analysis, "_finish_promotion", swept):
            with self.assertRaisesRegex(ANALYSIS.AnalysisError, "CANDIDATE_EXPIRED"):
                self.analysis.promote(
                    identifier, to="memory", owner="p", now=REVIEWED + SECOND
                )
        self.assertEqual(self.count("candidates"), 0)

    def foreign(self, tables: str, meta: dict[str, str] | None = None) -> bytes:
        """Replace the analysis file with another shape; return its bytes."""
        self.analysis.path.unlink()
        with (
            contextlib.closing(sqlite3.connect(self.analysis.path)) as connection,
            connection,
        ):
            connection.executescript(tables)
            for item in (meta or {}).items():
                connection.execute("insert into meta values (?, ?)", item)
        return self.analysis.path.read_bytes()

    def tables(self) -> set[str]:
        with (
            contextlib.closing(sqlite3.connect(self.analysis.path)) as connection,
            connection,
        ):
            return {
                r[0]
                for r in connection.execute(
                    "select name from sqlite_master where type = 'table'"
                )
            }

    def test_an_analysis_store_that_does_not_bind_is_refused_unchanged(self) -> None:
        workspace = MEMORY.Store.open(self.root).workspace_id
        cases = {
            "foreign sqlite": ("create table notes (body text);", None),
            "other purpose": (
                ANALYSIS.SCHEMA,
                {
                    "schema_version": str(ANALYSIS.SCHEMA_VERSION),
                    "store_purpose": "workspace-memory",
                    "workspace_id": workspace,
                },
            ),
            "other workspace": (
                ANALYSIS.SCHEMA,
                {
                    "schema_version": str(ANALYSIS.SCHEMA_VERSION),
                    "store_purpose": "session-analysis",
                    "workspace_id": "another-workspace",
                },
            ),
        }
        for name, (tables, meta) in cases.items():
            with self.subTest(name):
                before = self.foreign(tables, meta)
                names = self.tables()
                with self.assertRaisesRegex(
                    ANALYSIS.AnalysisError, "ANALYSIS_UNAVAILABLE"
                ):
                    ANALYSIS.Analysis.open(self.root)
                self.assertEqual(self.analysis.path.read_bytes(), before)
                self.assertEqual(self.tables(), names)

    def test_a_new_analysis_store_is_private_and_bound_to_the_workspace(self) -> None:
        self.assertEqual(self.analysis.path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.tables(), set(ANALYSIS.ANALYSIS_TABLES))
        with (
            contextlib.closing(sqlite3.connect(self.analysis.path)) as connection,
            connection,
        ):
            meta = dict(connection.execute("select key, value from meta"))
        self.assertEqual(meta["store_purpose"], "session-analysis")
        self.assertEqual(
            meta["workspace_id"], MEMORY.Store.open(self.root).workspace_id
        )

    def test_an_empty_file_left_by_a_killed_creation_is_initialized(self) -> None:
        # A run killed between creating the file and committing its schema
        # leaves an empty file; the next open initializes it under a lock.
        self.analysis.path.unlink()
        self.analysis.path.write_bytes(b"")
        ANALYSIS.Analysis.open(self.root)
        self.assertEqual(self.tables(), set(ANALYSIS.ANALYSIS_TABLES))
        with (
            contextlib.closing(sqlite3.connect(self.analysis.path)) as connection,
            connection,
        ):
            meta = dict(connection.execute("select key, value from meta"))
        self.assertEqual(meta["store_purpose"], "session-analysis")

    def test_a_linked_analysis_path_is_refused(self) -> None:
        target = self.base / "elsewhere.sqlite3"
        self.analysis.path.rename(target)
        self.analysis.path.symlink_to(target)
        with self.assertRaisesRegex(ANALYSIS.AnalysisError, "ANALYSIS_UNAVAILABLE"):
            ANALYSIS.Analysis.open(self.root)

    def test_unit_name_carries_the_workspace_identity(self) -> None:
        workspace = MEMORY.Store.open(self.root).workspace_id
        name = ANALYSIS.unit_name(workspace)
        self.assertEqual(name, f"hy-home-k8s-session-analysis-{workspace[:8]}")
        self.assertNotEqual(name, ANALYSIS.unit_name("00000000-other"))

    def test_install_writes_and_enables_only_this_clones_named_timer(self) -> None:
        home = self.base / "home"
        units = home / ".config" / "systemd" / "user"
        units.mkdir(parents=True)
        timer, service = ANALYSIS.unit_text(self.root)
        # Any other unit, even an unnamed one running this checkout, is not ours.
        (units / "hy-home-k8s-session-analysis.service").write_text(service)
        calls = []
        with (
            mock.patch.object(ANALYSIS.Path, "home", return_value=home),
            mock.patch.object(
                ANALYSIS.subprocess, "run", side_effect=lambda c, **k: calls.append(c)
            ),
        ):
            result = ANALYSIS.install_timer(self.root, "abcdef12-0000")
        name = "hy-home-k8s-session-analysis-abcdef12"
        self.assertEqual(result, {"timer": f"{name}.timer", "directory": str(units)})
        self.assertEqual((units / f"{name}.timer").read_text(), timer)
        self.assertEqual((units / f"{name}.service").read_text(), service)
        self.assertTrue((units / "hy-home-k8s-session-analysis.service").exists())
        self.assertEqual(
            calls,
            [
                ["systemctl", "--user", "daemon-reload"],
                ["systemctl", "--user", "enable", "--now", f"{name}.timer"],
            ],
        )

    def test_timer_units_schedule_daily_with_catch_up(self) -> None:
        timer, service = ANALYSIS.unit_text(self.root)
        self.assertIn("OnCalendar=*-*-* 03:00:00 Asia/Seoul", timer)
        self.assertIn("Persistent=true", timer)
        self.assertIn("Type=oneshot", service)
        self.assertIn("run --trigger scheduled", service)
        self.assertIn('"', service.split("ExecStart=", 1)[1].splitlines()[0])
        odd = self.base / "a b%c"
        _, quoted = ANALYSIS.unit_text(odd)
        self.assertIn("a b%%c", quoted)
        self.assertIn("TimeoutStartSec=", service)
        self.assertNotIn("claude", service + timer)

    def run_row(self, trigger: str, state: str, error: str | None = None) -> None:
        with self.analysis._write() as connection:
            connection.execute(
                "insert into analysis_runs (policy_version, started_at, finished_at,"
                " state, unobserved_reason, extensions)"
                " values ('2', ?, ?, ?, ?, ?)",
                (
                    "2026-12-01T18:00:00+00:00",
                    "2026-12-01T18:00:05+00:00",
                    state,
                    error,
                    json.dumps(
                        {
                            "k8s": {
                                "trigger": trigger,
                                "attempts": 1,
                                "windows": [],
                                "token": None,
                                "backend": "local",
                                "cost_usd": None,
                            }
                        }
                    ),
                ),
            )

    def test_status_separates_scheduled_from_manual_runs(self) -> None:
        self.run_row("scheduled", "completed")
        self.run_row("manual", "failed", "boom")
        runs = self.analysis.status(now=NOW)["runs"]
        self.assertEqual(runs["last_scheduled"]["state"], "completed")
        self.assertEqual(runs["last_manual"]["state"], "failed")
        self.assertEqual(runs["last_manual"]["error"], "boom")
        self.run_row("manual", "completed")
        runs = self.analysis.status(now=NOW)["runs"]
        self.assertEqual(runs["last_scheduled"]["state"], "completed")
        self.assertEqual(runs["last_manual"]["state"], "completed")

    def test_status_counts_failures_after_the_last_success(self) -> None:
        self.run_row("scheduled", "failed")
        self.assertEqual(
            self.analysis.status(now=NOW)["runs"]["failed_since_last_success"], 1
        )
        self.run_row("scheduled", "completed")
        self.assertEqual(
            self.analysis.status(now=NOW)["runs"]["failed_since_last_success"], 0
        )
        for state in ("failed", "cancelled", "abandoned", "busy"):
            self.run_row("scheduled", state)
        self.assertEqual(
            self.analysis.status(now=NOW)["runs"]["failed_since_last_success"], 3
        )

    def test_status_backlog_counts_only_what_awaits_review(self) -> None:
        self.plant("2026-11-30", "fresh")
        self.plant("2025-08-01", "old")
        self.pending()
        rejected = self.plant("2026-11-29", "rejected")
        self.analysis.review(rejected, decision="rejected", owner="r", now=REVIEWED)
        backlog = self.analysis.status(now=NOW)["backlog"]
        self.assertEqual(backlog["awaiting_review"], 1)
        self.assertEqual(backlog["expired_not_removed"], 1)
        self.assertEqual(backlog["promotions_pending"], 1)

    def test_status_reads_the_timer_through_the_runner(self) -> None:
        calls = []

        def runner(argv):
            calls.append(argv)
            if argv[3].endswith(".timer"):
                out = (
                    "LoadState=loaded\nActiveState=active\n"
                    "LastTriggerUSec=Wed 2026-12-02 03:00:01 KST\n"
                    "NextElapseUSecRealtime=Thu 2026-12-03 03:00:00 KST\n"
                )
            else:
                out = (
                    "Result=success\nExecMainStatus=0\n"
                    "ExecMainExitTimestamp=Wed 2026-12-02 03:00:16 KST\n"
                )
            return subprocess.CompletedProcess(argv, 0, out, "")

        timer = self.analysis.status(now=NOW, runner=runner)["timer"]
        self.assertTrue(timer["observed"])
        self.assertEqual(timer["service_result"], "success")
        self.assertEqual(timer["next_elapse"], "Thu 2026-12-03 03:00:00 KST")
        self.assertEqual(
            [call[:3] for call in calls], [["systemctl", "--user", "show"]] * 2
        )
        self.assertTrue(calls[0][3].endswith(".timer"))
        self.assertTrue(calls[1][3].endswith(".service"))

    def test_status_never_reports_success_for_a_service_that_never_ran(self) -> None:
        def runner(argv):
            if argv[3].endswith(".timer"):
                out = "LoadState=loaded\nActiveState=active\nLastTriggerUSec=n/a\n"
            else:
                out = "Result=success\nExecMainStatus=0\nExecMainExitTimestamp=\n"
            return subprocess.CompletedProcess(argv, 0, out, "")

        timer = self.analysis.status(now=NOW, runner=runner)["timer"]
        self.assertTrue(timer["observed"])
        self.assertFalse(timer["ran"])
        self.assertIsNone(timer["service_result"])
        self.assertIsNone(timer["last_trigger"])

    def test_status_degrades_when_the_workspace_identity_is_unreadable(self) -> None:
        with mock.patch.object(
            ANALYSIS.memory.Store, "open", side_effect=ANALYSIS.memory.MemoryError_("x")
        ):
            status = self.analysis.status(now=NOW)
        self.assertFalse(status["timer"]["observed"])
        self.assertIn("runs", status)

    def test_status_marks_an_unreadable_timer_unobserved(self) -> None:
        def failing(argv):
            return subprocess.CompletedProcess(argv, 1, "", "no bus")

        def missing(argv):
            raise FileNotFoundError("systemctl")

        def slow(argv):
            raise subprocess.TimeoutExpired(argv, 5)

        def not_found(argv):
            return subprocess.CompletedProcess(argv, 0, "LoadState=not-found\n", "")

        for name, runner in (
            ("failing", failing),
            ("missing", missing),
            ("slow", slow),
            ("not-found", not_found),
        ):
            with self.subTest(runner=name):
                timer = self.analysis.status(now=NOW, runner=runner)["timer"]
                self.assertFalse(timer["observed"])
                self.assertIn("reason", timer)
        self.assertFalse(self.analysis.status(now=NOW)["timer"]["observed"])

    def rows(self, sql: str, *args) -> list[dict]:
        with self.analysis._connect() as connection:
            connection.row_factory = sqlite3.Row
            return [dict(row) for row in connection.execute(sql, args)]

    def test_candidate_expiry_is_the_earliest_of_its_three_limits(self) -> None:
        expiry = ANALYSIS.candidate_expiry
        day = dt.timedelta(days=1)
        created = dt.datetime(2026, 11, 18, 12, 0, tzinfo=UTC)
        window = "2026-11-18"
        source = dt.datetime(2026, 11, 18, tzinfo=SEOUL) + 90 * day
        stamp = ANALYSIS._iso(created)
        # The evidence ends first for a candidate made a day after its window.
        self.assertEqual(expiry(window, stamp, None), ANALYSIS._iso(source))
        # Created 90 days after its own start binds when the window is later.
        later = "2026-12-30"
        self.assertEqual(expiry(later, stamp, None), ANALYSIS._iso(created + 90 * day))
        # A decision binds at decided + 30 days, whichever is earliest.
        decided = ANALYSIS._iso(created + 10 * day)
        self.assertEqual(
            expiry(later, stamp, decided), ANALYSIS._iso(created + 40 * day)
        )
        self.assertEqual(
            expiry(later, stamp, ANALYSIS._iso(created + 80 * day)),
            ANALYSIS._iso(created + 90 * day),
        )

    def test_a_review_that_changes_the_decision_is_a_new_revision(self) -> None:
        identifier = self.plant("2026-11-18")
        (before,) = self.rows("select * from candidates")
        self.assertEqual((before["revision"], before["decided_at"]), (1, None))
        self.assertEqual(self.rows("select * from candidate_reviews"), [])
        self.analysis.review(identifier, decision="accepted", owner="r", now=REVIEWED)
        self.analysis.review(
            identifier, decision="accepted", owner="s", now=REVIEWED + SECOND
        )
        (accepted,) = self.rows("select * from candidates")
        self.assertEqual(accepted["revision"], 2)  # the same decision twice
        self.assertEqual(
            accepted["expires_at"],
            ANALYSIS.candidate_expiry(
                "2026-11-18", accepted["created_at"], ANALYSIS._iso(REVIEWED + SECOND)
            ),
        )
        self.analysis.review(
            identifier, decision="rejected", owner="r", now=REVIEWED + 2 * SECOND
        )
        reviews = self.rows(
            "select revision, decision, reviewer, source_digest from candidate_reviews"
            " order by revision"
        )
        self.assertEqual(
            [(r["revision"], r["decision"], r["reviewer"]) for r in reviews],
            [(2, "accepted", "s"), (3, "rejected", "r")],
        )
        self.assertEqual(self.rows("select revision from candidates")[0]["revision"], 3)
        self.assertEqual(len({r["source_digest"] for r in reviews}), 1)

    def test_a_review_of_changed_content_is_a_new_revision_and_keeps_the_old_row(
        self,
    ) -> None:
        identifier = self.plant("2026-11-18")
        self.analysis.review(identifier, decision="accepted", owner="r", now=REVIEWED)
        (first,) = self.rows("select * from candidate_reviews")
        with self.analysis._write() as connection:
            connection.execute("update candidates set problem = 'a changed problem'")
        self.analysis.review(
            identifier, decision="accepted", owner="s", now=REVIEWED + SECOND
        )
        reviews = self.rows("select * from candidate_reviews order by revision")
        self.assertEqual([r["revision"] for r in reviews], [2, 3])
        self.assertEqual(reviews[0], first)  # the earlier review is untouched
        self.assertNotEqual(reviews[0]["source_digest"], reviews[1]["source_digest"])
        self.assertEqual(self.rows("select revision from candidates")[0]["revision"], 3)
        # A repeat of the same content under the same decision stays one revision.
        self.analysis.review(
            identifier, decision="accepted", owner="t", now=REVIEWED + 2 * SECOND
        )
        self.assertEqual(len(self.rows("select * from candidate_reviews")), 2)

    def test_the_promotion_outbox_is_idempotent_and_records_what_was_reviewed(
        self,
    ) -> None:
        identifier = self.accepted()
        (review,) = self.rows("select * from candidate_reviews")
        for _ in range(2):
            with mock.patch.object(
                ANALYSIS.Analysis, "_finish_promotion", side_effect=OSError("crash")
            ):
                with self.assertRaises(OSError):
                    self.analysis.promote(identifier, to="memory", owner="platform")
        (entry,) = self.rows("select * from promotion_outbox")
        self.assertEqual(
            (
                entry["generation"],
                entry["reviewed_revision"],
                entry["source_digest"],
                entry["state"],
                entry["attempts"],
                entry["target_revision"],
            ),
            (
                self.analysis.generation,
                review["revision"],
                review["source_digest"],
                "pending",
                2,
                None,
            ),
        )
        self.assertEqual(self.memories(), 1)  # the same key wrote once
        done = self.analysis.promote(identifier, to="memory", owner="platform")
        (entry,) = self.rows("select * from promotion_outbox")
        self.assertEqual(
            (entry["state"], entry["target_revision"]), ("done", done["memory_id"])
        )
        self.assertEqual(self.memories(), 1)
        self.assertEqual(json.loads(entry["extensions"])["k8s"]["owner"], "platform")

    def test_a_pending_outbox_never_extends_the_candidate_deadline(self) -> None:
        identifier = self.pending()
        (candidate,) = self.rows("select expires_at from candidates")
        (entry,) = self.rows("select expires_at, state from promotion_outbox")
        self.assertEqual(entry["state"], "pending")
        self.assertEqual(entry["expires_at"], candidate["expires_at"])
        # Retrying a pending promotion does not move the deadline either.
        with mock.patch.object(
            ANALYSIS.Analysis, "_finish_promotion", side_effect=OSError("crash")
        ):
            with self.assertRaises(OSError):
                self.analysis.promote(
                    identifier, to="memory", owner="p", now=REVIEWED + 2 * SECOND
                )
        self.assertEqual(
            self.rows("select expires_at from candidates"),
            [{"expires_at": candidate["expires_at"]}],
        )
        self.assertEqual(self.analysis.candidates(now=DEADLINE), [])

    def test_a_run_records_its_window_range_watermark_and_policy(self) -> None:
        self.session("s-1", 17, failures=3)
        done = self.run_at(at(18))
        (run,) = self.rows("select * from analysis_runs")
        (cursor,) = self.rows("select * from analysis_cursors")
        self.assertEqual(
            (run["id"], run["state"], run["window_start"], run["window_end"]),
            (done["run_id"], "completed", "2026-11-17", "2026-11-17"),
        )
        self.assertEqual(
            (run["policy_version"], run["unobserved_reason"]),
            (str(ANALYSIS.RULES_EDITION), None),
        )
        self.assertEqual(run["input_high_watermark"], cursor["high_watermark"])
        self.assertEqual(
            (cursor["source"], cursor["observed_generation"]),
            ("2026-11-17", self.analysis.generation),
        )
        self.assertEqual(json.loads(run["extensions"])["k8s"]["trigger"], "scheduled")
        self.assertEqual(
            json.loads(cursor["extensions"])["k8s"],
            {"rules_edition": ANALYSIS.RULES_EDITION, "run_id": done["run_id"]},
        )
        # A run that analyzes nothing leaves its watermark unobserved, with a reason.
        self.run_at(at(18, 4))
        empty = self.rows("select * from analysis_runs order by id desc limit 1")[0]
        self.assertEqual(
            (empty["input_high_watermark"], empty["window_start"]), (None, None)
        )
        self.assertEqual(empty["unobserved_reason"], "no_window_analyzed")

    def test_a_failed_run_keeps_its_error_as_the_unobserved_reason(self) -> None:
        self.session("s-1", 17, failures=3)
        with mock.patch.object(
            ANALYSIS.Analysis, "_analyze_window", side_effect=ValueError("bad shape")
        ):
            result = self.run_at(at(18))
        (run,) = self.rows("select * from analysis_runs")
        self.assertEqual(run["state"], "failed")
        self.assertEqual(run["unobserved_reason"], result["error"])
        self.assertIn("ValueError", run["unobserved_reason"])
        self.assertEqual(
            self.analysis.status(now=NOW)["runs"]["last_scheduled"]["error"],
            result["error"],
        )

    def test_a_reanalyzed_candidate_keeps_its_creation_time(self) -> None:
        self.session("s-1", 17, failures=3)
        self.run_at(at(18))
        (first,) = self.rows("select created_at, expires_at from candidates")
        self.session("s-2", 17, failures=3)
        self.run_at(at(18, 5))
        (again,) = self.rows("select created_at, expires_at, revision from candidates")
        self.assertEqual(
            (again["created_at"], again["expires_at"]),
            (first["created_at"], first["expires_at"]),
        )
        self.assertEqual(again["revision"], 1)


if __name__ == "__main__":
    unittest.main()
