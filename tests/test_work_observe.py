"""Regressions for the read-only run fact join."""

from __future__ import annotations

import contextlib
import datetime as dt
import importlib.util
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def _load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


OBSERVE = _load("work_observe", "scripts/work_observe.py")
FORECAST = _load("work_forecast_for_observe", "scripts/work_forecast.py")
ANALYSIS = _load("session_analysis_for_observe", "scripts/session_analysis.py")
CAPTURE = _load("session_capture_for_observe", "scripts/session_capture.py")
MEMORY = CAPTURE.memory
PARENT = "parent-1"
T0 = dt.datetime(2026, 11, 24, 3, 0, tzinfo=dt.UTC)


class ObserveTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="work-observe-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.store = self.root / ".workspace-memory"
        self.ticks = iter(T0 + dt.timedelta(minutes=m) for m in range(0, 600, 5))

    def forecast(self, task_ref: str) -> None:
        self.identity()
        store = FORECAST.Forecasts(
            self.store / "runtime" / "forecast.sqlite3",
            clock=lambda: next(self.ticks),
            identity_dir=self.store,
        )
        record = store.forecast(
            task_ref=task_ref,
            task_type="governance-prompt",
            time_basis="elapsed",
            unit="minutes",
            p30=10,
            p50=20,
            p80=30,
            start_def="start",
            end_def="merge",
            reference_class="fixture",
            assumptions="none",
            risks="none",
        )
        store.start(record["id"])
        store.finish(record["id"], "completed")

    def parallel(self, run: str, task_ref: str) -> None:
        directory = self.root / ".workspace-test" / "parallel" / run
        directory.mkdir(parents=True)
        unit = {
            "state": "promoted",
            "started": 0.5,
            "finished": 13.3,
            "command": ["never", "copied"],
        }
        (directory / "report.json").write_text(
            json.dumps(
                {
                    "run": run,
                    "task_ref": task_ref,
                    "state": "completed",
                    "units": {"router": unit},
                    "timing": {"elapsed": 49.0},
                }
            )
        )

    def identity(self) -> None:
        """The memory store names the workspace every other store must match."""
        self.store.mkdir(exist_ok=True)
        path = self.store / MEMORY.STORE_NAME
        if path.exists():
            return
        with contextlib.closing(sqlite3.connect(path)) as connection, connection:
            connection.executescript(MEMORY.SCHEMA)
            connection.executemany(
                "insert into meta values (?, ?)",
                [
                    ("schema_version", str(MEMORY.SCHEMA_VERSION)),
                    ("store_purpose", MEMORY.STORE_PURPOSE),
                    ("workspace_id", "workspace-1"),
                    ("generation", "1"),
                ],
            )
        MEMORY.write_identity(
            self.store,
            {
                "workspace_id": "workspace-1",
                "generation": 1,
                "contract_version": MEMORY.CONTRACT_VERSION,
                "state": "active",
                "started_at": "2026-12-11T00:00:00+00:00",
            },
        )

    def candidate(self, promoted_ref: str) -> None:
        self.identity()
        with (
            contextlib.closing(
                sqlite3.connect(self.store / "analysis.sqlite3")
            ) as connection,
            connection,
        ):
            connection.executescript(ANALYSIS.SCHEMA)
            local = {
                "window": "2026-11-18",
                "pattern": "repeated-tool-failure",
                "subject": "tools",
                "frequency": 3,
                "condition": "c",
                "decision": "accepted",
                "reviewer": "r",
                "promoted_to": "task",
                "promoted_ref": promoted_ref,
            }
            connection.execute(
                "insert into candidates (revision, source_refs, problem, proposal,"
                " risk, acceptance, created_at, decided_at, expires_at, extensions)"
                " values (2, '[]', 'p', 'x', 'r', 't', '2026-11-19T00:00:00+00:00',"
                " '2026-11-19T00:00:00+00:00', '2026-12-19T00:00:00+00:00', ?)",
                (json.dumps({"k8s": local}),),
            )
            connection.executemany(
                "insert or replace into meta values (?, ?)",
                [
                    ("schema_version", str(ANALYSIS.SCHEMA_VERSION)),
                    ("store_purpose", ANALYSIS.PURPOSE),
                    ("workspace_id", "workspace-1"),
                    ("generation", "1"),
                ],
            )

    def start(self, agent: str, when: str, parent: str = PARENT, size: int = 0) -> None:
        """One SubagentStart row, as the capture hook keeps it."""

        with (
            contextlib.closing(
                sqlite3.connect(self.store / "sessions.sqlite3")
            ) as connection,
            connection,
        ):
            connection.execute(
                "insert into events (event_id, provider, session_key, agent_id,"
                " native_kind, kind, parser_version, occurred_at, observed_at,"
                " field_observations) values (?, 'claude', ?, ?, 'SubagentStart',"
                " 'lifecycle', ?, ?, ?, '{}')",
                (
                    CAPTURE._digest("claude", parent, "SubagentStart", agent, size),
                    f"claude:{parent}",
                    agent,
                    CAPTURE.PARSER_VERSION,
                    when,
                    when,
                ),
            )

    def capture(self, children: dict[str, tuple[int, list[str]]]) -> None:
        """children: id -> (ended, record times); real session_capture schema."""

        self.identity()
        now = dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
        with (
            contextlib.closing(
                sqlite3.connect(self.store / "sessions.sqlite3")
            ) as connection,
            connection,
        ):
            connection.executescript(CAPTURE.SCHEMA)
            connection.executemany(
                "insert or replace into meta values (?, ?)",
                [
                    ("schema_version", str(CAPTURE.SCHEMA_VERSION)),
                    ("store_purpose", CAPTURE.CAPTURE_PURPOSE),
                    ("workspace_id", "workspace-1"),
                    ("generation", "1"),
                ],
            )
            expires = CAPTURE._iso_days(CAPTURE._utc(now), CAPTURE.METADATA_DAYS)

            def session(key: str, parent: str | None, path: str | None, ended: int):
                connection.execute(
                    "insert into sessions (session_key, provider, parser_version,"
                    " completeness, lineage_observations, field_observations,"
                    " metadata_expires_at, extensions) values (?, 'claude', ?,"
                    " 'partial', '{}', '{}', ?, ?)",
                    (
                        key,
                        CAPTURE.PARSER_VERSION,
                        expires,
                        json.dumps(
                            {
                                "k8s": {
                                    "transcript_path": path,
                                    "first_seen": now,
                                    "ended": ended,
                                    "parent_key": parent,
                                }
                            }
                        ),
                    ),
                )

            for child, (ended, times) in children.items():
                key = f"claude:{PARENT}/agent/{child}"
                session(key, f"claude:{PARENT}", "secret/path", ended)
                for offset, when in enumerate(times):
                    connection.execute(
                        "insert into events (event_id, provider, session_key,"
                        " native_kind, kind, parser_version, occurred_at, observed_at,"
                        " field_observations) values (?, 'claude', ?, 'k',"
                        " 'transcript_line', ?, ?, ?, '{}')",
                        (
                            CAPTURE._digest(key, offset),
                            key,
                            CAPTURE.PARSER_VERSION,
                            when,
                            now,
                        ),
                    )
            session("claude:other", "claude:someone", None, 0)

    def test_native_units_list_children_with_start_end_and_execution(self) -> None:
        self.capture(
            {
                "a1": (
                    1,
                    ["2026-12-01T01:00:00.500Z", "2026-12-01T01:00:09.000Z"],
                )
            }
        )
        result = OBSERVE.report(self.root, "SPEC-0235", session=PARENT)
        (unit,) = result["native_units"]
        self.assertEqual(unit["unit_id"], "a1")
        self.assertEqual(unit["run_id"], f"{PARENT}/agent/a1")
        self.assertEqual(unit["parent_run_id"], PARENT)
        self.assertEqual(unit["stage"], "native-delegation")
        self.assertEqual(unit["started_at"], "2026-12-01T01:00:00.500000+00:00")
        self.assertEqual(unit["ended_at"], "2026-12-01T01:00:09+00:00")
        self.assertEqual(unit["execution_ms"], 8500)
        self.assertEqual((unit["outcome"], unit["scanned"]), ("ended", True))
        self.assertIsNone(unit["queue_ms"])
        self.assertEqual(
            [item.split(":")[0] for item in unit["unmeasured"]], ["setup_ms"]
        )
        self.assertEqual(
            unit["not_applicable"],
            [
                "queue_ms: native delegation has no queue; a child starts "
                "directly in the parent session"
            ],
        )
        self.assertNotIn("transcript_path", unit)
        self.assertIn("no transcript is read", " ".join(result["limits"]))

    def test_native_unit_times_are_ordered_as_utc_instants(self) -> None:
        self.capture(
            {
                "a3": (
                    1,
                    [
                        "2026-12-01T10:00:00+09:00",
                        "2026-12-01T01:00:30Z",
                        "2026-12-01T01:00:00.500Z",
                        "2026-12-01T01:00:10",
                    ],
                )
            }
        )
        (unit,) = OBSERVE.report(self.root, "SPEC-0235", session=PARENT)["native_units"]
        self.assertEqual(unit["started_at"], "2026-12-01T01:00:00+00:00")
        self.assertEqual(unit["ended_at"], "2026-12-01T01:00:30+00:00")
        self.assertEqual(unit["execution_ms"], 30000)

    def test_setup_is_measured_from_the_subagent_start_row(self) -> None:
        self.capture({"a5": (1, ["2026-12-01T01:00:02.500Z", "2026-12-01T01:00:09Z"])})
        self.start("a5", "2026-12-01T01:00:00Z")
        self.start(
            "a5", "2026-12-01T01:00:01Z", size=9
        )  # repeated: the earliest counts
        self.start("a5", "2026-12-01T01:00:00Z", parent="someone-else")
        (unit,) = OBSERVE.report(self.root, "SPEC-0235", session=PARENT)["native_units"]
        self.assertEqual(unit["launched_at"], "2026-12-01T01:00:00+00:00")
        self.assertEqual(unit["setup_ms"], 2500)
        self.assertEqual(unit["unmeasured"], [])
        self.assertIn(
            "SubagentStart",
            " ".join(OBSERVE.report(self.root, "SPEC-0235", session=PARENT)["limits"]),
        )

    def test_setup_without_a_start_row_is_null_with_its_reason(self) -> None:
        self.capture({"a6": (1, ["2026-12-01T01:00:02Z"])})
        self.start("a6", "2026-12-01T01:00:00Z", parent="someone-else")
        (unit,) = OBSERVE.report(self.root, "SPEC-0235", session=PARENT)["native_units"]
        self.assertIsNone(unit["launched_at"])
        self.assertIsNone(unit["setup_ms"])
        self.assertEqual(
            unit["unmeasured"],
            [
                "setup_ms: no SubagentStart record (provider without the event,"
                " or before its registration)"
            ],
        )

    def test_a_start_without_a_scanned_record_has_no_setup_yet(self) -> None:
        self.capture({"a7": (0, [])})
        self.start("a7", "2026-12-01T01:00:00Z")
        (unit,) = OBSERVE.report(self.root, "SPEC-0235", session=PARENT)["native_units"]
        self.assertEqual(unit["launched_at"], "2026-12-01T01:00:00+00:00")
        self.assertIsNone(unit["setup_ms"])
        self.assertIn("setup_ms: child has no scanned record yet", unit["unmeasured"])

    def test_a_first_record_before_its_start_has_no_setup(self) -> None:
        self.capture({"a9": (1, ["2026-12-01T01:00:00Z"])})
        self.start("a9", "2026-12-01T01:00:01Z")
        (unit,) = OBSERVE.report(self.root, "SPEC-0235", session=PARENT)["native_units"]
        self.assertIsNone(unit["setup_ms"])
        self.assertIn(
            "setup_ms: first record precedes its SubagentStart", unit["unmeasured"]
        )

    def test_a_started_child_without_a_stop_is_still_a_unit(self) -> None:
        self.capture({"b1": (1, ["2026-12-01T01:00:00Z"])})
        launched = dt.datetime.now(dt.UTC).isoformat(timespec="milliseconds")
        self.start("b2", launched)
        units = OBSERVE.report(self.root, "SPEC-0235", session=PARENT)["native_units"]
        started = next(unit for unit in units if unit["unit_id"] == "b2")
        self.assertEqual(started["outcome"], "started")
        self.assertEqual(started["run_id"], f"{PARENT}/agent/b2")
        self.assertIsNotNone(started["launched_at"])
        self.assertFalse(started["scanned"])
        self.assertIsNone(started["setup_ms"])

    def test_setup_orders_mixed_time_formats_as_utc(self) -> None:
        self.capture({"a8": (1, ["2026-12-01T01:00:05Z"])})
        self.start("a8", "2026-12-01T10:00:03+09:00")
        (unit,) = OBSERVE.report(self.root, "SPEC-0235", session=PARENT)["native_units"]
        self.assertEqual(unit["setup_ms"], 2000)

    def test_an_expired_child_is_not_shown(self) -> None:
        self.capture({"a4": (1, ["2026-12-01T01:00:00Z"])})
        with (
            contextlib.closing(
                sqlite3.connect(self.store / "sessions.sqlite3")
            ) as connection,
            connection,
        ):
            connection.execute(
                "update sessions set metadata_expires_at = '2020-04-01T00:00:00+00:00'"
                " where session_key like '%/agent/a4'"
            )
        result = OBSERVE.report(self.root, "SPEC-0235", session=PARENT)
        self.assertIsNone(result["native_units"])

    def test_an_unscanned_child_has_null_times_and_scanned_false(self) -> None:
        self.capture({"a2": (0, [])})
        (unit,) = OBSERVE.report(self.root, "SPEC-0235", session=PARENT)["native_units"]
        self.assertEqual((unit["outcome"], unit["scanned"]), ("open", False))
        for name in ("started_at", "ended_at", "execution_ms"):
            self.assertIsNone(unit[name])
            self.assertTrue(any(i.startswith(name) for i in unit["unmeasured"]))

    def test_without_a_session_no_native_units_key_appears(self) -> None:
        self.capture({"a1": (1, ["2026-12-01T01:00:00Z"])})
        self.assertNotIn("native_units", OBSERVE.report(self.root, "SPEC-0235"))

    def test_a_capture_store_of_another_workspace_is_refused_unchanged(self) -> None:
        self.capture({"a": (1, [])})
        path = self.store / "sessions.sqlite3"
        with contextlib.closing(sqlite3.connect(path)) as connection, connection:
            connection.execute(
                "update meta set value = 'workspace-2' where key = 'workspace_id'"
            )
        before = path.read_bytes()
        with self.assertRaisesRegex(Exception, "CAPTURE_UNAVAILABLE"):
            OBSERVE._native_units(self.root, PARENT)
        self.assertEqual(path.read_bytes(), before)

    def test_native_units_missing_store_or_children_is_unobserved(self) -> None:
        result = OBSERVE.report(self.root, "SPEC-0235", session=PARENT)
        self.assertIsNone(result["native_units"])
        self.assertIn("no local store", result["unobserved"]["native_units"])
        self.assertFalse(self.store.exists(), "a read created a store")
        self.capture({"a1": (1, [])})
        result = OBSERVE.report(self.root, "SPEC-0235", session="no-such-parent")
        self.assertIsNone(result["native_units"])
        self.assertIn("no child", result["unobserved"]["native_units"])

    def test_parallel_runs_carry_normalized_events(self) -> None:
        self.parallel("aaaa1111", "SPEC-0235 WORK-001 request a")
        path = self.root / ".workspace-test/parallel/aaaa1111/report.json"
        body = json.loads(path.read_text())
        body["timing"] = {"setup": 1.25, "workers": 40.0, "integration_seconds": 7.5}
        path.write_text(json.dumps(body))
        (run,) = OBSERVE.report(self.root, "SPEC-0235")["parallel_runs"]
        events = run["events"]
        self.assertEqual(
            (events["queue_ms"], events["setup_ms"], events["execution_ms"]),
            (None, 1250, None),
        )
        self.assertEqual(events["worker_ms_total"], 40000)
        self.assertEqual(events["integration_seconds"], 7.5)
        self.assertEqual(
            events["units"],
            [{"unit_id": "router", "started_at": 0.5, "ended_at": 13.3}],
        )
        self.assertEqual(run["timing"]["setup"], 1.25, "existing fields unchanged")

    def test_facts_for_the_key_are_joined_and_others_are_not(self) -> None:
        self.forecast("SPEC-0235 WORK-001 request a")
        self.forecast("SPEC-02350 WORK-001 request b")
        self.parallel("aaaa1111", "SPEC-0235 WORK-001 request a")
        self.parallel("bbbb2222", "SPEC-0234 WORK-001 request c")
        self.candidate("SPEC-0235 TSK-0001 EVD-005")
        result = OBSERVE.report(self.root, "SPEC-0235")
        self.assertEqual(
            [f["task_ref"] for f in result["forecasts"]],
            ["SPEC-0235 WORK-001 request a"],
        )
        self.assertEqual(result["forecasts"][0]["outcome"], "completed")
        (run,) = result["parallel_runs"]
        self.assertEqual(run["run"], "aaaa1111")
        unit = run["units"]["router"]
        self.assertEqual((unit["state"], unit["started"]), ("promoted", 0.5))
        self.assertNotIn("command", unit, "only the listed facts are joined")
        (candidate,) = result["candidates"]
        self.assertEqual(candidate["effect"]["state"], "unobserved")
        self.assertEqual(result["unobserved"], {})

    def test_a_missing_source_is_null_with_a_reason_and_never_created(self) -> None:
        result = OBSERVE.report(self.root, "SPEC-0235")
        for name in ("forecasts", "parallel_runs", "candidates"):
            self.assertIsNone(result[name])
            self.assertIn("no local store", result["unobserved"][name])
        self.assertFalse(self.store.exists(), "a read created a store")
        self.forecast("SPEC-0234 WORK-001 request x")
        result = OBSERVE.report(self.root, "SPEC-0235")
        self.assertIsNone(result["forecasts"])
        self.assertIn("no record for this key", result["unobserved"]["forecasts"])

    def test_a_forecast_store_bound_elsewhere_is_refused(self) -> None:
        self.forecast("SPEC-0235 WORK-001 request x")
        identity = FORECAST.WORKSPACE.load_identity(self.store)
        FORECAST.WORKSPACE.write_identity(self.store, {**identity, "generation": 2})
        with self.assertRaisesRegex(ValueError, "FORECAST_UNAVAILABLE"):
            OBSERVE.report(self.root, "SPEC-0235")

    def test_a_blank_key_is_refused(self) -> None:
        for key in ("", " SPEC-0235", "SPEC-0235 "):
            with self.subTest(key=key), self.assertRaises(ValueError):
                OBSERVE.report(self.root, key)

    def test_the_cli_prints_the_join(self) -> None:
        self.parallel("aaaa1111", "SPEC-0235 WORK-001 request a")
        output = []
        original = sys.stdout.write
        sys.stdout.write = output.append  # type: ignore[assignment]
        try:
            code = OBSERVE.main(
                ["report", "--root", str(self.root), "--key", "SPEC-0235"]
                + ["--session", PARENT]
            )
        finally:
            sys.stdout.write = original  # type: ignore[assignment]
        self.assertEqual(code, 0)
        printed = json.loads("".join(output))
        self.assertEqual(printed["key"], "SPEC-0235")
        self.assertIn("native_units", printed)


class ObserveAnalysisBindTest(unittest.TestCase):
    def test_a_foreign_forecast_file_is_refused_unchanged(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="work-observe-forecast-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        (root / ".workspace-memory" / "runtime").mkdir(parents=True)
        path = root / ".workspace-memory" / "runtime" / "forecast.sqlite3"
        with contextlib.closing(sqlite3.connect(path)) as foreign, foreign:
            foreign.execute("create table wiki_docs (body text)")
        before = path.read_bytes()
        with self.assertRaisesRegex(Exception, "FORECAST_UNAVAILABLE"):
            OBSERVE._forecasts(root, "SPEC-0001")
        self.assertEqual(path.read_bytes(), before)

    def test_a_foreign_analysis_file_is_refused_unchanged(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="work-observe-bind-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        store = root / ".workspace-memory"
        store.mkdir()
        path = store / "analysis.sqlite3"
        with contextlib.closing(sqlite3.connect(path)) as foreign, foreign:
            foreign.execute("pragma journal_mode=wal")
            foreign.execute("create table wiki_docs (body text)")
        before = path.read_bytes()
        with self.assertRaisesRegex(Exception, "ANALYSIS_UNAVAILABLE"):
            OBSERVE._candidates(root, "SPEC-0001")
        self.assertEqual(path.read_bytes(), before)
        with (
            contextlib.closing(
                sqlite3.connect(f"file:{path}?mode=ro", uri=True)
            ) as reader,
            reader,
        ):
            self.assertEqual(reader.execute("pragma journal_mode").fetchone()[0], "wal")


if __name__ == "__main__":
    unittest.main()
