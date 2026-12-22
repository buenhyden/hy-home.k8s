#!/usr/bin/env python3
"""Join the run facts this workspace already keeps for one Task key (P13).

Read-only. Forecast records, parallel run reports and analysis candidates are
read where their owners keep them; nothing is copied into a new store, and no
transcript or prompt is read. A key is an artifact ID such as
`SPEC-0001`, optionally narrowed (`SPEC-0001 WORK-001`); a record matches when
its task reference equals the key or continues it after a space. A source with
nothing for the key is null with its reason, never zero. Hosted CI timing stays
in its run log, cited by run ID. With `--session <parent id>` the children the
session capture store lists for that parent join as `native_units`: only the
`sessions` and `events` metadata tables are read, through a read-only
connection; no transcript file and no `content` row is ever opened.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import importlib.util
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any

SCRIPTS = Path(__file__).resolve().parent
STORE_DIR = ".workspace-memory"
RUNTIME = ".workspace-test/parallel"
CAPTURE = "sessions.sqlite3"
EVENT_VERSION = 1
NATIVE_UNMEASURED = {
    "setup_ms": "no SubagentStart record (provider without the event, or before"
    " its registration)",
    "started_at": "child session has no scanned record with a time yet",
    "ended_at": "child session has no scanned record with a time yet",
    "execution_ms": "needs both a start and an end time",
}
NATIVE_NOT_APPLICABLE = {
    "queue_ms": "native delegation has no queue; a child starts directly in the"
    " parent session",
}
START_LIMIT = 10000
REPORT_LIMIT = 4 * 1024 * 1024
UNIT_FIELDS = (
    "state",
    "reason",
    "attempts",
    "started",
    "finished",
    "changed",
)
CANDIDATE_FIELDS = (
    "candidate_id",
    "window",
    "pattern",
    "subject",
    "frequency",
    "decision",
    "promoted_to",
    "promoted_ref",
    "acceptance_test",
    "rechecks",
    "effect",
)


def _load(name: str, file: str):
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / file)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def matches(ref: Any, key: str) -> bool:
    return isinstance(ref, str) and (ref == key or ref.startswith(key + " "))


def _forecasts(root: Path, key: str) -> list[dict[str, Any]] | None:
    path = root / STORE_DIR / "runtime" / "forecast.sqlite3"
    if path.is_symlink():
        raise ValueError("FORECAST_UNAVAILABLE: store path is linked")
    if not path.is_file():
        return None
    forecast = _load("_work_observe_forecast", "work_forecast.py")
    # Prove read-only that the file holds exactly the forecast tables; a
    # foreign file stays unchanged.
    tables = "select name from sqlite_master where type = 'table'"
    tables += " and name not like 'sqlite_%'"
    with contextlib.closing(sqlite3.connect(":memory:")) as model:
        model.executescript(forecast.SCHEMA)
        expected = {row[0] for row in model.execute(tables)}
    try:
        with contextlib.closing(
            sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        ) as reader:
            found = {row[0] for row in reader.execute(tables)}
    except sqlite3.Error as exc:
        raise ValueError(f"FORECAST_UNAVAILABLE: {exc}") from exc
    # A store not yet bound to the workspace has no meta table; a report never
    # adds it.
    if found not in (expected, expected - {"meta"}):
        raise ValueError("FORECAST_UNAVAILABLE: not a forecast store")
    if "meta" in found:
        # A store bound to another workspace or generation is not this one's.
        try:
            with contextlib.closing(
                sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
            ) as reader:
                binding = forecast.Forecasts._binding(reader)
            identity = forecast.WORKSPACE.load_identity(root / STORE_DIR)
        except (forecast.ForecastError, forecast.WORKSPACE.MemoryError_) as exc:
            raise ValueError(f"FORECAST_UNAVAILABLE: {exc}") from exc
        if binding is not None and binding != (
            identity["workspace_id"],
            identity["generation"],
        ):
            raise ValueError("FORECAST_UNAVAILABLE: the store belongs elsewhere")
    # records() recomputes every digest, so an edited row is refused, not shown.
    rows = forecast.Forecasts(
        path, identity_dir=root / STORE_DIR, create=False
    ).records()
    return [row for row in rows if matches(row["task_ref"], key)]


def _utc(value: Any) -> dt.datetime | None:
    """A capture time as UTC; naive is UTC, as the capture owner reads it."""

    if not isinstance(value, str):
        return None
    try:
        moment = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if moment.tzinfo is None:
        return moment.replace(tzinfo=dt.timezone.utc)
    return moment.astimezone(dt.timezone.utc)


def _seconds_ms(value: Any) -> int | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return round(value * 1000)


def _workspace_id(root: Path, code: str) -> tuple[str, int]:
    """The workspace identity and current generation, read-only from
    identity.json and proven on the memory store; a store that cannot name
    them makes the dependent source unavailable under `code`."""
    memory = _load("_work_observe_memory", "workspace_memory.py")
    try:
        identity = memory.load_identity(root / STORE_DIR)
        memory.verify_store(
            root / STORE_DIR / memory.STORE_NAME,
            purpose=memory.STORE_PURPOSE,
            tables=memory.MEMORY_TABLES,
            schema_version=memory.SCHEMA_VERSION,
            workspace_id=identity["workspace_id"],
            generation=identity["generation"],
        )
        return identity["workspace_id"], identity["generation"]
    except memory.MemoryError_ as exc:
        detail = str(exc).partition(": ")[2] or str(exc)
        raise ValueError(f"{code}: workspace identity: {detail}") from exc


def _native_units(root: Path, session: str) -> list[dict[str, Any]] | None:
    path = root / STORE_DIR / CAPTURE
    if not path.is_file():
        return None
    capture = _load("_work_observe_capture", "session_capture.py")
    # Prove read-only that this is this workspace's capture store before any
    # query; a foreign or unreadable file is refused, never opened read-write.
    workspace, generation = _workspace_id(root, "CAPTURE_UNAVAILABLE")
    try:
        capture.memory.verify_store(
            path,
            purpose=capture.CAPTURE_PURPOSE,
            tables=capture.CAPTURE_TABLES,
            schema_version=capture.SCHEMA_VERSION,
            workspace_id=workspace,
            generation=generation,
        )
    except capture.memory.MemoryError_ as exc:
        detail = str(exc).partition(": ")[2] or str(exc)
        raise ValueError(f"CAPTURE_UNAVAILABLE: {detail}") from exc
    # mode=ro: never creates, binds or writes; only metadata tables are named.
    connection = sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True, timeout=5)
    try:
        rows = connection.execute(
            "select s.provider, s.session_key,"
            " json_extract(s.extensions, '$.k8s.ended'), s.metadata_expires_at,"
            " e.occurred_at from sessions s left join events e"
            " on e.session_key = s.session_key and e.kind = 'transcript_line'"
            " where json_extract(s.extensions, '$.k8s.parent_key')"
            " = s.provider || ':' || ? order by s.session_key",
            (session,),
        ).fetchall()
        # The parent's SubagentStart rows: agent_id is the child's native agent id.
        starts = connection.execute(
            "select agent_id, occurred_at from events where provider = 'claude'"
            " and session_key = 'claude:' || ? and native_kind = 'SubagentStart'"
            " order by occurred_at limit ?",
            (session, START_LIMIT),
        ).fetchall()
    finally:
        connection.close()
    launches: dict[str, dt.datetime] = {}
    for agent, captured in starts:
        if (moment := _utc(captured)) is not None:
            launches[agent] = min(moment, launches.get(agent, moment))
    # Times are compared as parsed UTC instants, never as strings: the capture
    # keeps `Z`, offset, naive and varying fraction forms.
    children: dict[tuple[str, str], dict[str, Any]] = {}
    for provider, key, ended, expires, occurred in rows:
        child = key.partition(":")[2]
        entry = children.setdefault(
            (provider, child),
            {"ended": ended, "expires": expires, "count": 0, "times": []},
        )
        if occurred is not None:
            entry["count"] += 1
            if (moment := _utc(occurred)) is not None:
                entry["times"].append(moment)
    events = []
    for (provider, child), entry in children.items():
        if capture.expired(entry["expires"]):  # the owner's rule
            continue
        times = entry["times"]
        start, end = (min(times), max(times)) if times else (None, None)
        ended, count = entry["ended"], entry["count"]
        unit_id = child.rpartition("/agent/")[2]
        launched = launches.get(unit_id)
        first = start.isoformat() if start else None
        last = end.isoformat() if end else None
        event = {
            "event_version": EVENT_VERSION,
            "unit_id": unit_id,
            "run_id": child,
            "parent_run_id": session,
            "provider": provider,
            "stage": "native-delegation",
            "started_at": first,
            "ended_at": last,
            "launched_at": launched.isoformat() if launched else None,
            "queue_ms": None,
            "setup_ms": (
                round((start - launched).total_seconds() * 1000)
                if start and launched and start >= launched
                else None
            ),
            "execution_ms": (
                round((end - start).total_seconds() * 1000) if start and end else None
            ),
            "outcome": "ended" if ended else "open",
            "scanned": bool(count),
        }
        reasons = dict(NATIVE_UNMEASURED)
        if launched is not None:
            reasons["setup_ms"] = (
                "child has no scanned record yet"
                if start is None
                else "first record precedes its SubagentStart"
            )
        event["unmeasured"] = [
            f"{name}: {reason}"
            for name, reason in reasons.items()
            if event[name] is None
        ]
        event["not_applicable"] = [
            f"{name}: {reason}" for name, reason in NATIVE_NOT_APPLICABLE.items()
        ]
        events.append(event)
    # A child that started but has not stopped has no session row yet; it is
    # still a unit, with only its launch known.
    seen = {event["unit_id"] for event in events}
    for agent, launched in sorted(launches.items()):
        if agent in seen or capture.expired(
            capture._iso_days(launched, capture.METADATA_DAYS)
        ):  # the owner's rule: 90 days after the launch
            continue
        event = {
            "event_version": EVENT_VERSION,
            "unit_id": agent,
            "run_id": f"{session}/agent/{agent}",
            "parent_run_id": session,
            "provider": "claude",
            "stage": "native-delegation",
            "started_at": None,
            "ended_at": None,
            "launched_at": launched.isoformat(),
            "queue_ms": None,
            "setup_ms": None,
            "execution_ms": None,
            "outcome": "started",
            "scanned": False,
        }
        reasons = {
            **NATIVE_UNMEASURED,
            "setup_ms": "child has no scanned record yet",
        }
        event["unmeasured"] = [
            f"{name}: {reason}"
            for name, reason in reasons.items()
            if event[name] is None
        ]
        event["not_applicable"] = [
            f"{name}: {reason}" for name, reason in NATIVE_NOT_APPLICABLE.items()
        ]
        events.append(event)
    return events


def _parallel(root: Path, key: str) -> list[dict[str, Any]] | None:
    runtime = root / RUNTIME
    if not runtime.is_dir():
        return None
    found = []
    for report_path in sorted(runtime.glob("*/report.json")):
        try:
            with report_path.open("rb") as handle:
                report = json.loads(handle.read(REPORT_LIMIT))
        except (OSError, ValueError):
            continue  # unreadable or partial: not a fact
        if not isinstance(report, dict) or not matches(report.get("task_ref"), key):
            continue
        units = report.get("units")
        timing = report.get("timing") if isinstance(report.get("timing"), dict) else {}
        run_units = units if isinstance(units, dict) else {}
        found.append(
            {
                "run": report.get("run"),
                "task_ref": report.get("task_ref"),
                "base": report.get("base"),
                "state": report.get("state"),
                "integration": report.get("integration"),
                "timing": report.get("timing"),
                "units": {
                    uid: {k: unit.get(k) for k in UNIT_FIELDS}
                    for uid, unit in run_units.items()
                    if isinstance(unit, dict)
                },
                "events": {
                    "event_version": EVENT_VERSION,
                    "run_id": report.get("run"),
                    "stage": "parallel",
                    "queue_ms": None,  # not measured by the runner
                    "setup_ms": _seconds_ms(timing.get("setup")),
                    # The runner sums worker time across concurrent units, so it
                    # is not one execution span.
                    "execution_ms": None,
                    "worker_ms_total": _seconds_ms(timing.get("workers")),
                    "integration_seconds": timing.get("integration_seconds"),
                    "unit_clock": "seconds since run start, as the runner keeps them",
                    "units": [
                        {
                            "unit_id": uid,
                            "started_at": unit.get("started"),
                            "ended_at": unit.get("finished"),
                        }
                        for uid, unit in run_units.items()
                        if isinstance(unit, dict)
                    ],
                },
            }
        )
    return found


def _candidates(root: Path, key: str) -> list[dict[str, Any]] | None:
    path = root / STORE_DIR / "analysis.sqlite3"
    if path.is_symlink():
        raise ValueError("ANALYSIS_UNAVAILABLE: state path is linked")
    if not path.is_file():
        return None
    analysis = _load("_work_observe_analysis", "session_analysis.py")
    # D04A: prove the file is this workspace's analysis store, read-only,
    # and read it read-only; nothing here may change it.
    workspace, generation = _workspace_id(root, "ANALYSIS_UNAVAILABLE")
    try:
        analysis.memory.verify_store(
            path,
            purpose=analysis.PURPOSE,
            tables=analysis.ANALYSIS_TABLES,
            schema_version=analysis.SCHEMA_VERSION,
            workspace_id=workspace,
            generation=generation,
        )
    except analysis.memory.MemoryError_ as exc:
        detail = str(exc).partition(": ")[2] or str(exc)
        raise ValueError(f"ANALYSIS_UNAVAILABLE: {detail}") from exc
    return [
        {k: candidate[k] for k in CANDIDATE_FIELDS}
        for candidate in analysis.Analysis(path, root).candidates(read_only=True)
        if matches(candidate["promoted_ref"], key)
    ]


def report(root: Path, key: str, session: str | None = None) -> dict[str, Any]:
    if not key.strip() or key != key.strip():
        raise ValueError("OBSERVE_KEY: a key is a trimmed, non-empty task reference")
    sources = {
        "forecasts": (_forecasts, "work_forecast.py"),
        "parallel_runs": (_parallel, "work_parallel.py"),
        "candidates": (_candidates, "session_analysis.py"),
    }
    result: dict[str, Any] = {"key": key}
    unobserved: dict[str, str] = {}
    for name, (read, owner) in sources.items():
        rows = read(root, key)
        if rows is None:
            unobserved[name] = f"{owner} has no local store or runtime here"
        elif not rows:
            unobserved[name] = f"{owner} holds no record for this key"
        result[name] = rows or None
    if session is not None:
        if not session.strip() or session != session.strip():
            raise ValueError("OBSERVE_SESSION: a session is a trimmed, non-empty ID")
        units = _native_units(root, session)
        if units is None:
            unobserved["native_units"] = "session_capture.py has no local store here"
        elif not units:
            unobserved["native_units"] = (
                "session_capture.py lists no child of this session"
            )
        result["native_units"] = units or None
    result["unobserved"] = unobserved
    result["limits"] = [
        "Only facts already kept locally are joined; hosted CI timing stays in "
        "its run log and is cited by run ID.",
        "Counts are not summed across sources, and a missing source is not zero.",
        "Queue time is not applicable to native delegation (a child starts "
        "directly in the parent session); setup is measured from SubagentStart "
        "where the provider records it; no transcript is read, so an unscanned "
        "child has null times and scanned false, not zero.",
    ]
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    joined = commands.add_parser("report")
    joined.add_argument("--root", type=Path, default=Path("."))
    joined.add_argument("--key", required=True)
    joined.add_argument("--session", help="parent session ID for native_units")
    args = parser.parse_args(argv)
    try:
        output = report(args.root.resolve(), args.key, args.session)
    except Exception as exc:  # noqa: BLE001 - each owner's refusal, as one line
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(output, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
