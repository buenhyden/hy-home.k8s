"""Check the governance ownership register: one owner per rule, real references.

The register maps each machine-consumed rule to its normative owner, an
optional value owner, its consumers and projections. It carries no policy text;
this check only proves that the references it names resolve.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

from json_schema_validation import schema_errors
from validation.repository.bounded_io import read_text

REGISTER = PurePosixPath("docs/99.templates/01.contracts/governance-ownership.json")
SCHEMA = PurePosixPath(
    "docs/99.templates/01.contracts/governance-ownership.schema.json"
)
MAX_BYTES = 1024 * 1024


@dataclass(frozen=True)
class OwnershipDiagnostic:
    rule_id: str
    path: PurePosixPath
    expected: str
    actual: str


def _load_json(root: Path, path: PurePosixPath) -> Any:
    return json.loads(read_text(root / path, max_bytes=MAX_BYTES))


def _heading_anchors(root: Path, text: str) -> frozenset[str]:
    """Reuse the link validator's anchor reader so slugs stay identical."""
    name = "governance_ownership_links"
    module = sys.modules.get(name)
    if module is None:
        spec = importlib.util.spec_from_file_location(
            name, root / "scripts/validate-links-and-owners.py"
        )
        if spec is None or spec.loader is None:
            raise ImportError("link validator is unavailable")
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return module._heading_anchors(text)


def _resolve_pointer(document: Any, pointer: str) -> bool:
    """RFC 6901: the empty pointer is the whole document."""
    if pointer == "":
        return True
    current = document
    for raw in pointer.split("/")[1:]:
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict) and token in current:
            current = current[token]
        elif (
            isinstance(current, list) and token.isdigit() and int(token) < len(current)
        ):
            current = current[int(token)]
        else:
            return False
    return True


def _contained(root: Path, relative: str) -> bool:
    """The resolved target, or its nearest existing parent, stays in root.

    Containment compares path components after symlinks resolve, never a
    string prefix; the schema has already refused absolute, drive, UNC, URI,
    parent and control-character forms.
    """
    base = root.resolve()
    candidate = root / relative
    while not candidate.exists() and candidate != root:
        candidate = candidate.parent
    try:
        candidate.resolve().relative_to(base)
    except ValueError:
        return False
    return True


def check(root: Path) -> list[OwnershipDiagnostic]:
    found: list[OwnershipDiagnostic] = []

    def fail(rule: str, expected: str, actual: str) -> None:
        found.append(OwnershipDiagnostic(rule, REGISTER, expected, actual))

    try:
        register = _load_json(root, REGISTER)
        schema = _load_json(root, SCHEMA)
    except (OSError, ValueError) as exc:
        fail("OWNERSHIP-SCHEMA", "a readable JSON register and schema", str(exc))
        return found
    if isinstance(register, dict) and register.get("version") == "1.0.0":
        fail(
            "OWNERSHIP-SCHEMA",
            "a 1.0.1 register",
            "1.0.0; migrate the instance to the 1.0.1 path contract",
        )
        return found
    errors = schema_errors(schema, register)
    if errors:
        fail(
            "OWNERSHIP-SCHEMA",
            "a register that matches its schema",
            "; ".join(str(getattr(error, "message", error)) for error in errors[:5]),
        )
        return found

    seen: set[str] = set()
    for entry in register["entries"]:
        rule = entry["rule_id"]
        active = entry["status"] == "active"
        if rule in seen:
            fail("OWNERSHIP-DUPLICATE", f"one entry for {rule}", "a second entry")
        seen.add(rule)
        if active and not entry["consumers"]:
            fail("OWNERSHIP-CONSUMER", f"{rule} active with a consumer", "none")
        sources = [("normative_owner", entry["normative_owner"])]
        if active:
            if "value_owner" in entry:
                sources.append(("value_owner", entry["value_owner"]))
            sources += [("consumer", item) for item in entry["consumers"]]
            for item in entry["projections"]:
                sources += [
                    ("projection", {"path": item["path"]}),
                    ("generated_from", item["generated_from"]),
                ]
                if "generator" in item:
                    sources.append(("generator", {"path": item["generator"]}))
        for role, source in sources:
            target = root / source["path"]
            if not _contained(root, source["path"]):
                fail("OWNERSHIP-PATH", f"{rule} {role} inside the root", source["path"])
                continue
            if not target.is_file():
                fail("OWNERSHIP-PATH", f"{rule} {role} exists", source["path"])
                continue
            if "anchor" in source:
                text = read_text(target, max_bytes=MAX_BYTES)
                if source["anchor"] not in _heading_anchors(root, text):
                    fail(
                        "OWNERSHIP-ANCHOR",
                        f"{rule} {role} anchor in {source['path']}",
                        f"#{source['anchor']}",
                    )
            if "pointer" in source:
                try:
                    document = _load_json(root, PurePosixPath(source["path"]))
                except (OSError, ValueError) as exc:
                    fail("OWNERSHIP-POINTER", f"{rule} {role} JSON", str(exc))
                    continue
                if not _resolve_pointer(document, source["pointer"]):
                    fail(
                        "OWNERSHIP-POINTER",
                        f"{rule} {role} pointer resolves in {source['path']}",
                        source["pointer"],
                    )
    return found
