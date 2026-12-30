#!/usr/bin/env python3
"""Type-check the repository scripts with the ty of this Python environment.

ty comes from the hashed lock (.github/requirements/ci-validation.txt) and its
scope from ty.toml. It only reports; every finding, warnings included, fails.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tomllib
from pathlib import Path

MAX_OUTPUT = 20_000


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("paths", nargs="*", type=Path, help="check only these files")
    options = parser.parse_args(argv)
    root = options.root.resolve()
    if not (root / "ty.toml").is_file():
        print("[FAIL] python-types: ty.toml is missing", file=sys.stderr)
        return 1
    scope = tomllib.loads((root / "ty.toml").read_text())["src"]["include"]
    paths = [
        str(path.resolve())
        for path in options.paths
        if any(path.resolve().is_relative_to(root / folder) for folder in scope)
    ]
    if options.paths and not paths:
        print("[PASS] python-types: no given file is in the scope of ty.toml")
        return 0
    # -I keeps a ty.py of the checked tree from replacing ty.
    command = [sys.executable, "-I", "-m", "ty", "check", "--error-on-warning"]
    command += ["--output-format", "concise", "--no-progress"]
    command += ["--project", str(root), "--python", sys.prefix, "--", *paths]
    try:
        result = subprocess.run(
            command,
            cwd=root,
            # Only ty.toml counts: no TY_* variable and no user-level settings.
            env={"XDG_CONFIG_HOME": os.devnull},
            capture_output=True,
            text=True,
            timeout=120,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"[FAIL] python-types: {type(error).__name__}", file=sys.stderr)
        return 1
    output = result.stdout + result.stderr
    # ty exits 0 with a warning when its scope holds no file.
    if result.returncode or "No python files found" in output:
        print(output[:MAX_OUTPUT], file=sys.stderr)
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
