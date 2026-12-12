#!/usr/bin/env python3
"""Build the P17 final-baseline candidate in a worktree and write its cutover record.

Repository tooling, not a gate. In the worktree `--root` it removes every Stage 03
Spec package, renumbers each remaining top-level kind continuously from 1 (AD and
ADR as one sequence, as `top_level_identity` defines), renames the files, rewrites
identifiers and paths in every tracked text file exactly as `cutover_expected_text`
maps them, sets the reference contract to phase `current`, and writes the record
`validate-document-lifecycle.py --cutover-candidate` reads. Nothing is written
until every refusal has been checked, and no record is written while the work
residue ledger holds an entry unless `--simulate-empty-ledger` (rehearsal only)
empties the copy's ledger. It stages and commits nothing.

Equal numbers of AD and ADR are ordered AD before ADR (the identity prefix), as the
operator confirmed. An identifier that no document holds is kept as written; the tool
refuses, naming file and token, when such an orphan outside an Archived Lineage
section and outside `docs/03.specs/` would read as a document of the new numbering.
`CHANGELOG.md` and a published `docs/90.references/` member are exempt and never
rewritten: the release producer compares the released sections with their tags and a
published member may change only its status, version, updated and links; the tool
still warns about their orphans. A token right after `hy-home.docker ` names the other
repository's document and is neither rewritten nor an orphan.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from document_lifecycle import (  # noqa: E402
    CUTOVER_LEDGER_PATH,
    cutover_expected_text,
    top_level_identity,
)
from validation.repository.bounded_io import (  # noqa: E402
    BoundedInputError,
    read_bytes,
    run,
)

MAX_FILE_BYTES = 16 * 1024 * 1024
GIT_TIMEOUT = 120.0
LEDGER = CUTOVER_LEDGER_PATH.as_posix()
REGISTRY = "docs/99.templates/registry.json"
README = "docs/03.specs/README.md"
CHANGELOG = "CHANGELOG.md"
REFERENCES = "docs/90.references/"
PUBLISHED = re.compile(r'^status:\s*"?published"?\s*$', re.M)
OTHER_REPOSITORY = re.compile(r"hy-home\.docker[ \n]\Z")
PACKAGE = re.compile(r"docs/03\.specs/(\d{4}-[^/]+)/")
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)
ARTIFACT = re.compile(r'^artifact_id:\s*"?([^"\s]+)"?\s*$', re.M)
KINDS = r"(?:WS-PRJ|WS-ADR|WS-AD|WS-PRC|WS-QUA|WS-ENV|WS-MNT|PROD-ADR|PROD-AD|REQ|ADR|AD|SPEC|GDE|POL|RUN|AUD|RES|DATA|inc-[0-9]{4})"
IDENTITY = re.compile(rf"(?P<top>{KINDS}-[0-9]{{4}})(?P<rest>-.+)?")
TOKEN = re.compile(rf"(?<![A-Za-z0-9])({KINDS}-[0-9]{{4}})(?![0-9])", re.I)
SEGMENT = re.compile(r"(?P<pre>inc-)?(?P<number>[0-9]{4})-(?P<tail>.+)")
TREE_LINE = re.compile(r"\s*[├└]── (\d{4}-[^/\s]+)/\s*$")
HEADING = re.compile(r"^(#{1,6})[ \t]+(.*?)[ \t]*$", re.M)
ROW_LINK = re.compile(r"\]\(\./(\d{4}-[^/)]+)/\)")


class Refusal(Exception):
    """The candidate cannot be built deterministically."""


def git(root: Path, *args: str) -> bytes:
    done = run(
        ["git", *args],
        cwd=root,
        timeout=GIT_TIMEOUT,
        stdout_limit=64 * 1024 * 1024,
        stderr_limit=1024 * 1024,
    )
    if done.returncode != 0:
        raise Refusal(f"git {args[0]} failed: {done.stderr.decode(errors='replace')}")
    return done.stdout


def path_keys(renamed: dict[str, str]) -> dict[str, str]:
    """The path forms `cutover_expected_text` maps; one form may map one way only."""

    keys: dict[str, str] = {}

    def add(before: str, after: str, origin: str) -> None:
        if keys.setdefault(before, after) != after:
            raise Refusal(
                f"ambiguous path form {before!r} maps to both {keys[before]!r} "
                f"and {after!r} ({origin})"
            )

    for old, new in sorted(renamed.items()):
        b, a = PurePosixPath(old).parts, PurePosixPath(new).parts
        add(old, new, old)
        for count in range(1, min(len(b), len(a)) + 1):
            if b[-count:] != a[-count:]:
                add("/".join(b[-count:]), "/".join(a[-count:]), old)
        for count in range(1, min(len(b), len(a))):
            if b[:-1][-count:] != a[:-1][-count:]:
                add("/".join(b[:-1][-count:]), "/".join(a[:-1][-count:]), old)
    return keys


def contains_run(parts: tuple[str, ...], wanted: tuple[str, ...]) -> bool:
    size = len(wanted)
    return any(parts[i : i + size] == wanted for i in range(len(parts) - size + 1))


def top_of(identity: str) -> str:
    match = IDENTITY.fullmatch(identity)
    assert match is not None
    return match["top"]


def number_of(top: str) -> int:
    parsed = top_level_identity(top)
    assert parsed is not None
    return parsed[1]


def lineage_spans(text: str) -> list[tuple[int, int]]:
    """Character spans of the Archived Lineage sections, each to the next heading
    of its own or a higher level."""

    spans: list[tuple[int, int]] = []
    start, level = -1, 0
    for heading in HEADING.finditer(text):
        if start >= 0 and len(heading[1]) <= level:
            spans.append((start, heading.start()))
            start = -1
        if start < 0 and heading[2] == "Archived Lineage":
            start, level = heading.start(), len(heading[1])
    return [*spans, (start, len(text))] if start >= 0 else spans


def cannot_be_reworded(path: str, text: str) -> bool:
    """A file the tool never rewrites and whose orphans it never refuses."""

    if path == CHANGELOG:
        return True
    front = FRONTMATTER.match(text)
    return (
        path.startswith(REFERENCES)
        and front is not None
        and PUBLISHED.search(front.group(1)) is not None
    )


def strip_package_lines(text: str, packages: set[str]) -> str:
    """Drop the README tree lines and table rows of the removed packages."""

    def listed(line: str) -> bool:
        tree = TREE_LINE.match(line)
        if tree:
            return tree.group(1) in packages
        return line.startswith("|") and bool(set(ROW_LINK.findall(line)) & packages)

    return "\n".join(line for line in text.split("\n") if not listed(line))


def registry_current(text: str) -> str:
    """Set the reference contract to phase `current` with no pending entry."""

    start = text.find('"reference_contract"')
    phase = (
        re.compile(r'"phase":\s*"precutover"').search(text, start)
        if start >= 0
        else None
    )
    if phase is None:
        raise Refusal(f"{REGISTRY} has no precutover reference contract")
    text = text[: phase.start()] + '"phase": "current"' + text[phase.end() :]
    pending = text.find('"pending_disposition"', start)
    opening = text.find("[", pending) if pending >= 0 else -1
    if opening < 0:
        raise Refusal(f"{REGISTRY} has no pending_disposition list")
    _, closing = json.JSONDecoder().raw_decode(text, opening)
    return text[:opening] + "[]" + text[closing:]


def build(args: argparse.Namespace) -> list[str]:
    root = Path(args.root).resolve()
    record_path = Path(args.record).resolve()
    if not args.approved_by.strip() or not args.approval_ref.strip():
        raise Refusal("--approved-by and --approval-ref must be nonempty")
    if root == record_path or root in record_path.parents:
        raise Refusal("the record must be written outside the worktree")
    if git(root, "status", "--porcelain", "-z").strip(b"\0"):
        raise Refusal("the worktree must be clean before the candidate is built")
    snapshot = git(root, "rev-parse", "HEAD").decode().strip()
    modes: dict[str, str] = {}
    for record in git(root, "ls-files", "-z", "-s").split(b"\0"):
        if record:
            head, path = record.split(b"\t", 1)
            modes[path.decode()] = head.split()[0].decode()

    contents: dict[str, bytes] = {}
    texts: dict[str, str] = {}
    for path, mode in modes.items():
        if mode not in ("100644", "100755"):
            continue
        try:
            contents[path] = read_bytes(root / path, max_bytes=MAX_FILE_BYTES)
        except BoundedInputError as error:
            raise Refusal(f"cannot read {path}: {error}") from error
        try:
            texts[path] = contents[path].decode("utf-8")
        except UnicodeDecodeError:
            pass

    lines: list[str] = []
    try:
        ledger = json.loads(texts[LEDGER])
        open_entries = ledger["entries"]
    except (KeyError, ValueError, TypeError) as error:
        raise Refusal(f"the work residue ledger is unreadable: {error!r}") from error
    if open_entries and not args.simulate_empty_ledger:
        listed = ", ".join(str(item.get("id", "?")) for item in open_entries)
        raise Refusal(
            f"{len(open_entries)} work residue ledger entries remain and this tool "
            f"invents no closure: {listed}"
        )
    if open_entries:
        lines.append(
            f"SIMULATED: the copy's ledger is emptied ({len(open_entries)} open "
            "entries); this candidate is a rehearsal and not admissible"
        )

    # Spec packages leave; their Markdown is the record's deleted list.
    gone = {p for p in modes if PACKAGE.match(p)}
    packages = {PACKAGE.match(p).group(1) for p in gone}  # type: ignore[union-attr]
    deleted = sorted(p for p in gone if p.endswith(".md"))

    # Top-level identities, one sequence per kind.
    documents: dict[str, str] = {}
    held: dict[str, str] = {}
    for path, text in texts.items():
        if path in gone or not path.endswith(".md"):
            continue
        front = FRONTMATTER.match(text)
        found = ARTIFACT.search(front.group(1)) if front else None
        if found is None or "{{" in found.group(1):
            continue
        identity = found.group(1)
        match = IDENTITY.fullmatch(identity)
        if match is None or match["top"].startswith("SPEC-"):
            raise Refusal(f"{path}: artifact_id {identity!r} has no known form")
        if identity in held:
            raise Refusal(f"{identity} is held by {held[identity]} and {path}")
        held[identity] = path
        documents[path] = identity
    sequences: dict[str, set[str]] = defaultdict(set)
    for identity in documents.values():
        top = top_of(identity)
        sequences[top_level_identity(top)[0]].add(top)  # type: ignore[index]
    changed: dict[str, str] = {}
    for kind, tops in sorted(sequences.items()):
        ordered = sorted(tops, key=lambda top: (number_of(top), top))
        numbers = [number_of(top) for top in ordered]
        if len(set(numbers)) != len(numbers):
            lines.append(f"NOTE {kind}: equal numbers are ordered by identity prefix")
        for index, top in enumerate(ordered, 1):
            if f"{top[:-4]}{index:04d}" != top:
                changed[top] = f"{top[:-4]}{index:04d}"
        lines.append(f"COUNT {kind}: {numbers} -> 1..{len(ordered)}")

    # Identities and the path of each renumbered document.
    identities: dict[str, str] = {}
    file_moves: dict[str, str] = {}
    dir_moves: dict[tuple[str, ...], str] = {}
    for path, identity in sorted(documents.items()):
        top = top_of(identity)
        if top not in changed:
            continue
        identities[identity] = changed[top] + identity[len(top) :]
        parts = PurePosixPath(path).parts
        found_at = [
            i
            for i, part in enumerate(parts)
            if (s := SEGMENT.fullmatch(part)) and int(s["number"]) == number_of(top)
        ]
        if len(found_at) != 1:
            raise Refusal(
                f"{path}: no single path segment carries number {number_of(top):04d}"
            )
        at = found_at[0]
        segment = SEGMENT.fullmatch(parts[at])
        assert segment is not None
        renamed_segment = (
            f"{segment['pre'] or ''}{number_of(changed[top]):04d}-{segment['tail']}"
        )
        if at == len(parts) - 1:
            file_moves[path] = "/".join((*parts[:at], renamed_segment))
        else:
            dir_moves[parts[: at + 1]] = renamed_segment

    def moved(path: str) -> str:
        if path in file_moves:
            return file_moves[path]
        parts = PurePosixPath(path).parts
        return "/".join(
            dir_moves.get(parts[: i + 1], part) for i, part in enumerate(parts)
        )

    kept = sorted(p for p in modes if p not in gone)
    targets: dict[str, str] = {}
    for path in kept:
        if targets.setdefault(moved(path), path) != path:
            raise Refusal(
                f"{path} and {targets[moved(path)]} both become {moved(path)}"
            )
    renamed: dict[str, str] = {}
    for path in kept:
        if moved(path) == path:
            continue
        if modes[path] not in ("100644", "100755"):
            raise Refusal(f"{path}: a link or submodule cannot be moved")
        if path.endswith(".md"):
            if path not in documents:
                raise Refusal(f"{path}: moved Markdown without an artifact_id")
            renamed[path] = moved(path)
    for key in path_keys(renamed):
        for path in kept:
            if moved(path) == path and contains_run(
                PurePosixPath(path).parts, tuple(key.split("/"))
            ):
                raise Refusal(f"ambiguous path form {key!r} also occurs in {path}")

    # Forms the mapping cannot rewrite, and references it cannot keep.
    stale: list[str] = []
    orphans: dict[str, set[str]] = defaultdict(set)
    loose: dict[str, set[str]] = defaultdict(set)
    removed: dict[str, set[str]] = defaultdict(set)
    survivors = {top_of(identity) for identity in documents.values()}
    for path in kept:
        text = texts.get(path, "")
        spans = lineage_spans(text)
        frozen = path.startswith("docs/03.specs/") or cannot_be_reworded(path, text)
        for match in TOKEN.finditer(text):
            if OTHER_REPOSITORY.search(
                text[max(0, match.start() - 16) : match.start()]
            ):
                continue
            token = match.group(1)
            exact = token if token.startswith("inc-") else token.upper()
            if token in changed or token in survivors:
                continue
            if exact in changed:
                stale.append(f"{path}: {token!r} is a form of {exact} not rewritten")
            elif exact.startswith("SPEC-"):
                removed[token].add(path)
            elif token == exact and top_level_identity(token)[0] in sequences:  # type: ignore[index]
                orphans[token].add(path)
                if not frozen and not any(a <= match.start() < b for a, b in spans):
                    loose[token].add(path)
        for package in packages:
            if package in text:
                removed[package].add(path)

    def collides(token: str) -> bool:
        kind = top_level_identity(token)[0]  # type: ignore[index]
        return number_of(token) <= len(sequences[kind])

    clash = [
        f"{path}: {token}"
        for token, where in sorted(loose.items())
        if collides(token)
        for path in sorted(where)
    ]
    if clash:
        extra = f" (+{len(clash) - 10} more)" if len(clash) > 10 else ""
        raise Refusal(
            "an orphan identifier would name a document of the new numbering: "
            + "; ".join(clash[:10])
            + extra
        )
    if stale:
        extra = f" (+{len(stale) - 10} more)" if len(stale) > 10 else ""
        raise Refusal("; ".join(stale[:10]) + extra)

    # Build every new text before the first write.
    new_text: dict[str, str] = {}
    for path in kept:
        if path not in texts:
            continue
        text = texts[path]
        if cannot_be_reworded(path, text):
            continue
        if path == README:
            text = strip_package_lines(text, packages)
        text = cutover_expected_text(text, identities, renamed)
        if path == REGISTRY:
            text = registry_current(text)
        if path == LEDGER and open_entries:
            text = json.dumps({**ledger, "entries": []}, indent=2, ensure_ascii=False)
            text += "\n"
        new_text[path] = text

    for path in sorted(gone) + [p for p in kept if moved(p) != p]:
        (root / path).unlink()
    for path in kept:
        data = new_text[path].encode() if path in new_text else contents.get(path)
        if data is None or (moved(path) == path and data == contents.get(path)):
            continue
        destination = root / moved(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
        if modes[path] == "100755":
            destination.chmod(0o755)
    for path in [*gone, *(p for p in kept if moved(p) != p)]:
        parent = (root / path).parent
        while parent != root:
            try:
                parent.rmdir()
            except OSError:
                break
            parent = parent.parent

    record = {
        "snapshot": snapshot,
        "deleted": deleted,
        "renamed": renamed,
        "identities": identities,
        "approved_by": args.approved_by,
        "approval_ref": args.approval_ref,
    }
    record_path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    lines.append(
        f"RECORD {record_path}: {len(deleted)} deleted, {len(renamed)} renamed, "
        f"{len(identities)} identities, base {snapshot}"
    )

    lines += [
        f"WARN orphan reference {token} in {len(where)} files: no document holds it"
        + (", and the new number names another document" if collides(token) else "")
        for token, where in sorted(orphans.items())
    ]
    lines += [
        f"WARN removed Spec reference {token} remains in {len(where)} files"
        for token, where in sorted(removed.items())
    ]
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="a clean worktree to rewrite")
    parser.add_argument("--record", required=True, help="record file, outside --root")
    parser.add_argument("--approved-by", required=True)
    parser.add_argument("--approval-ref", required=True)
    parser.add_argument(
        "--simulate-empty-ledger",
        action="store_true",
        help="rehearsal only: empty the copy's work residue ledger",
    )
    args = parser.parse_args(argv)
    try:
        for line in build(args):
            print(line)
    except Refusal as error:
        print(f"REFUSED: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
