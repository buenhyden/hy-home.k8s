#!/usr/bin/env python3
"""Type-check the repository scripts with the ty of this Python environment.

ty comes from the hashed lock (.github/requirements/ci-validation.txt) and its
scope from ty.toml. It only reports; every finding, warnings included, fails.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

MAX_OUTPUT = 20_000


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    root = parser.parse_args(argv).root.resolve()
    if not (root / "ty.toml").is_file():
        print("[FAIL] python-types: ty.toml is missing", file=sys.stderr)
        return 1
    command = [sys.executable, "-m", "ty", "check", "--error-on-warning"]
    command += ["--output-format", "concise", "--no-progress"]
    command += ["--project", str(root), "--python", sys.prefix]
    try:
        result = subprocess.run(
            command, cwd=root, capture_output=True, text=True, timeout=120
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"[FAIL] python-types: {type(error).__name__}", file=sys.stderr)
        return 1
    if result.returncode:
        print((result.stdout + result.stderr)[:MAX_OUTPUT], file=sys.stderr)
        print(
            "[FAIL] python-types: fix the findings, or install the lock when ty"
            " is missing",
            file=sys.stderr,
        )
        return 1
    print("[PASS] python-types: ty reports no finding")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
