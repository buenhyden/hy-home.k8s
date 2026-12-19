#!/usr/bin/env python3
"""Run one named suite of contract regressions as a purpose gate.

Each registered gate runs one suite, so a test module runs when its product or
its own file changes instead of waiting for a blanket unit run that no lane
executes. A suite is one file under `validation/contract-suites/` plus one
registry validator; the affected-surface tests require every test module to
belong to exactly one gate.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import io
import json
import multiprocessing
import os
import re
import sys
import unittest
from pathlib import Path


SUITE_DIR = Path(__file__).resolve().parent / "validation/contract-suites"
SUITE_LIMIT = 64 * 1024
MODULE = re.compile(r"tests\.test_[a-z0-9_]+\Z")
MAX_AUTO_WORKERS = 4


def _run_module(
    root_str: str, module_name: str
) -> tuple[str, int, int, int, str, str | None]:
    """Execute one unittest module in an isolated process and return its summary."""
    if root_str not in sys.path:
        sys.path.insert(0, root_str)
    buffer = io.StringIO()
    try:
        suite = unittest.defaultTestLoader.loadTestsFromName(module_name)
    except Exception as error:  # noqa: BLE001 - any load failure is a gate failure
        return (module_name, 0, 0, 0, "", str(error))
    result = unittest.TextTestRunner(stream=buffer, verbosity=1).run(suite)
    return (
        module_name,
        result.testsRun,
        len(result.failures),
        len(result.errors),
        buffer.getvalue(),
        None,
    )


def _resolve_workers(raw: str, module_count: int) -> int:
    if module_count <= 1:
        return 1
    if raw == "auto":
        return min(module_count, os.cpu_count() or 1, MAX_AUTO_WORKERS)
    try:
        parsed = int(raw)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "--workers must be 'auto' or a positive integer"
        ) from exc
    if parsed < 1:
        raise argparse.ArgumentTypeError("--workers must be at least 1")
    return min(parsed, module_count)


def load_suites(directory: Path = SUITE_DIR) -> dict[str, tuple[str, ...]]:
    """Read each suite's module list from its own registration file.

    Registration data lives outside this engine so that adding a module to one
    suite selects that suite and the registration checks, not every suite.
    """
    suites: dict[str, tuple[str, ...]] = {}
    for path in sorted(directory.glob("*.json")):
        if path.is_symlink() or path.stat().st_size > SUITE_LIMIT:
            raise ValueError(f"{path.name}: suite registration is not a bounded file")
        modules = json.loads(path.read_text(encoding="utf-8"))
        if (
            not isinstance(modules, list)
            or not modules
            or len(set(modules)) != len(modules)
            or not all(isinstance(m, str) and MODULE.fullmatch(m) for m in modules)
        ):
            raise ValueError(
                f"{path.name}: suite must list unique tests.test_* modules"
            )
        suites[path.stem] = tuple(modules)
    if not suites:
        raise ValueError("no contract suite is registered")
    return suites


SUITES = load_suites()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--suite", required=True, choices=sorted(SUITES))
    parser.add_argument(
        "--workers",
        default="auto",
        help="Parallel worker processes ('auto' or positive integer; default: auto)",
    )
    arguments = parser.parse_args()

    root = arguments.root.resolve()
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    modules = SUITES[arguments.suite]
    label = f"{arguments.suite} contract regressions"
    try:
        workers = _resolve_workers(arguments.workers, len(modules))
    except argparse.ArgumentTypeError as error:
        parser.error(str(error))

    if workers <= 1:
        try:
            suite = unittest.defaultTestLoader.loadTestsFromNames(modules)
        except Exception as error:  # noqa: BLE001 - any load failure is a gate failure
            print(f"[FAIL] {label} are unavailable: {error}")
            return 1
        result = unittest.TextTestRunner(stream=sys.stderr, verbosity=1).run(suite)
        if not result.wasSuccessful():
            print(
                f"[FAIL] {label} failed: "
                f"tests={result.testsRun} failures={len(result.failures)} "
                f"errors={len(result.errors)}"
            )
            return 1
        print(f"[PASS] {label} passed: modules={len(modules)} tests={result.testsRun}")
        return 0

    root_str = str(root)
    context = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(max_workers=workers, mp_context=context) as executor:
        outcomes = list(executor.map(_run_module, [root_str] * len(modules), modules))

    total_tests = 0
    total_failures = 0
    total_errors = 0
    for module_name, tests_run, failures, errors, output, load_error in outcomes:
        if load_error is not None:
            print(f"[FAIL] {label} are unavailable ({module_name}): {load_error}")
            return 1
        total_tests += tests_run
        total_failures += failures
        total_errors += errors
        if failures or errors:
            sys.stderr.write(f"=== {module_name} ===\n{output}")
            if not output.endswith("\n"):
                sys.stderr.write("\n")
    if total_failures or total_errors:
        print(
            f"[FAIL] {label} failed: "
            f"tests={total_tests} failures={total_failures} "
            f"errors={total_errors}"
        )
        return 1
    print(
        f"[PASS] {label} passed: modules={len(modules)} tests={total_tests} "
        f"workers={workers}"
    )
    return 0


if __name__ == "__main__":  # pragma: no cover - module entry guard
    raise SystemExit(main())
