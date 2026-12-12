"""Required metadata of an archived record under docs/98.archive."""

from __future__ import annotations

import re
from collections.abc import Iterable
from pathlib import Path, PurePosixPath

from frontmatter_yaml import load_frontmatter

ARCHIVE_ROOT = PurePosixPath("docs/98.archive")
ROUTERS = frozenset({"README.md", "AGENTS.md", "CLAUDE.md"})
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def archive_metadata_diagnostics(root: Path, tracked: Iterable[str]) -> list[str]:
    """Each archived Markdown record states why, when and by what it left."""

    found: list[str] = []
    for name in sorted(tracked):
        path = PurePosixPath(name)
        if not path.is_relative_to(ARCHIVE_ROOT) or path.suffix != ".md":
            continue
        if path.name in ROUTERS:
            continue
        text = (root / path).read_text(encoding="utf-8")
        match = FRONTMATTER.match(text)
        data = (load_frontmatter(match.group(1)) or {}) if match else {}
        missing = []
        if data.get("status") != "deprecated":
            missing.append("status: deprecated")
        if not DATE.fullmatch(str(data.get("archived_at", ""))):
            missing.append("archived_at (YYYY-MM-DD)")
        for key in ("archive_reason", "superseded_by"):
            if not str(data.get(key, "")).strip():
                missing.append(key)
        if missing:
            found.append(f"ARCHIVE-METADATA {name}: missing {', '.join(missing)}")
    return found
