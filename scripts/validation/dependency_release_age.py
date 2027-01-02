#!/usr/bin/env python3
"""Earliest adoption time of a dependency update under the waiting policy.

`.github/dependency-policy.json` owns the values: an ordinary patch or minor
update waits 7 days after its release, a major update at least 14, a fix for
an actual security advisory 0, and a package with an unexpired trusted entry 1 to 3 days
(2 by default) unless the update is major. The release time is the artifact's
own publication; a tag that now names a different artifact counts from the
new artifact. An unknown or future release time is never treated as old.
A wait that has passed exempts no update from QA or review.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

POLICY_PATH = Path(".github/dependency-policy.json")
BUMPS = ("patch", "minor", "major")
SEVERITIES = ("low", "moderate", "high", "critical")
HIGH_SEVERITIES = frozenset({"high", "critical"})
ENTRY_KEYS = {"ecosystem", "name", "days", "owner", "reason", "expires"}


class PolicyError(ValueError):
    """The policy file breaks its own contract."""


class UnknownAge(ValueError):
    """The release time cannot place the update in time."""


def _whole_days(value: object, low: int, high: int | None = None) -> int:
    if type(value) is not int or value < low or (high is not None and value > high):
        raise PolicyError(f"expected whole days from {low}, got {value!r}")
    return value


def load_policy(root: Path) -> dict:
    data = json.loads((root / POLICY_PATH).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise PolicyError("schema_version must be 1")
    ages = data.get("minimum_age_days")
    if not isinstance(ages, dict) or set(ages) != {*BUMPS, "security"}:
        raise PolicyError("minimum_age_days needs patch, minor, major and security")
    _whole_days(ages["patch"], 7)
    _whole_days(ages["minor"], 7)
    _whole_days(ages["major"], 14)
    if ages["security"] != 0:
        raise PolicyError("an actual security fix waits 0 days")
    min_severity = data.get("security_bypass_min_severity")
    if min_severity not in HIGH_SEVERITIES:
        raise PolicyError("security_bypass_min_severity must be 'high' or 'critical'")
    min_cvss = data.get("security_bypass_min_cvss")
    if (
        isinstance(min_cvss, bool)
        or not isinstance(min_cvss, (int, float))
        or min_cvss < 7.0
        or min_cvss > 10.0
    ):
        raise PolicyError("security_bypass_min_cvss must be between 7.0 and 10.0")
    min_severities = data.get("security_min_severities")
    if min_severities is not None and (
        not isinstance(min_severities, list)
        or not min_severities
        or any(s not in HIGH_SEVERITIES for s in min_severities)
    ):
        raise PolicyError(
            "security_min_severities must be a non-empty subset of ['high', 'critical']"
        )
    if data.get("security_automerge") not in (None, False):
        raise PolicyError("security_automerge must be false")
    trusted = data.get("trusted")
    if not isinstance(trusted, dict) or trusted.get("allowed_days") != [1, 2, 3]:
        raise PolicyError("trusted allowed_days must be [1, 2, 3]")
    _whole_days(trusted.get("default_days"), 1, 3)
    if not isinstance(trusted.get("packages"), list):
        raise PolicyError("trusted packages must be a list")
    seen = set()
    for entry in trusted["packages"]:
        if not isinstance(entry, dict) or set(entry) != ENTRY_KEYS:
            raise PolicyError(f"a trusted entry needs exactly {sorted(ENTRY_KEYS)}")
        _whole_days(entry["days"], 1, 3)
        dt.date.fromisoformat(entry["expires"])
        if not all(
            isinstance(entry[key], str) and entry[key] for key in ENTRY_KEYS - {"days"}
        ):
            raise PolicyError("a trusted entry needs a name, owner, reason and expiry")
        # An expired copy would hide a renewed one, so renew the entry in place.
        package = (entry["ecosystem"], entry["name"].lower())
        if package in seen:
            raise PolicyError(f"{package[0]} package {package[1]} is trusted twice")
        seen.add(package)
    return data


def _trusted_days(
    policy: dict, ecosystem: str, name: str, now: dt.datetime
) -> int | None:
    for entry in policy["trusted"]["packages"]:
        if (entry["ecosystem"], entry["name"].lower()) != (ecosystem, name.lower()):
            continue
        if dt.date.fromisoformat(entry["expires"]) < now.date():
            return None
        return entry["days"]
    return None


def _qualifies_for_security_bypass(
    policy: dict,
    *,
    security_fix: bool,
    security_severity: str | None,
    cvss: float | None,
    kev: bool,
) -> bool:
    """Only High/Critical (CVSS >= policy threshold or KEV) bypass cooldown (R1)."""
    if not security_fix:
        return False
    if kev:
        return True
    if security_severity is not None:
        normalized = security_severity.strip().lower()
        if normalized not in SEVERITIES:
            raise PolicyError(f"security_severity must be one of {SEVERITIES}")
        min_sev = policy.get("security_bypass_min_severity", "high")
        if SEVERITIES.index(normalized) >= SEVERITIES.index(min_sev):
            return True
    if cvss is not None:
        if isinstance(cvss, bool) or not (0.0 <= cvss <= 10.0):
            raise PolicyError("cvss must be between 0.0 and 10.0")
        if cvss >= float(policy.get("security_bypass_min_cvss", 7.0)):
            return True
    return False


def not_before(
    policy: dict,
    *,
    ecosystem: str,
    name: str,
    bump: str,
    released_at: dt.datetime | None,
    security_fix: bool,
    now: dt.datetime,
    security_severity: str | None = None,
    cvss: float | None = None,
    kev: bool = False,
) -> dt.datetime:
    """The earliest time the update may be adopted."""
    if bump not in BUMPS:
        raise PolicyError(f"bump must be one of {BUMPS}")
    if released_at is None:
        raise UnknownAge("UNKNOWN: the release time is not known")
    if released_at.tzinfo is None or now.tzinfo is None:
        raise UnknownAge("UNKNOWN: a time without a zone cannot be compared")
    if released_at > now:
        raise UnknownAge("UNKNOWN: the release time is in the future")
    ages = policy["minimum_age_days"]
    if _qualifies_for_security_bypass(
        policy,
        security_fix=security_fix,
        security_severity=security_severity,
        cvss=cvss,
        kev=kev,
    ):
        days = ages["security"]
    else:
        days = ages[bump]
        trusted = _trusted_days(policy, ecosystem, name, now)
        # A trusted package shortens only a patch or minor wait, never a major one.
        if trusted is not None and bump != "major":
            days = min(days, trusted)
    return released_at + dt.timedelta(days=days)


def _time(text: str | None) -> dt.datetime | None:
    if not text:
        return None
    return dt.datetime.fromisoformat(text.replace("Z", "+00:00"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--ecosystem", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--bump", required=True, choices=BUMPS)
    parser.add_argument(
        "--released-at", help="the artifact's own release time (ISO 8601)"
    )
    parser.add_argument(
        "--security-advisory",
        default="",
        help="the advisory ID this version fixes; 0-day bypass applies only with High/Critical severity, CVSS >= 7.0, or --kev",
    )
    parser.add_argument(
        "--security-severity",
        choices=SEVERITIES,
        default=None,
        help="advisory severity (low, moderate, high, critical)",
    )
    parser.add_argument(
        "--cvss",
        type=float,
        default=None,
        help="advisory CVSS base score (0.0 to 10.0)",
    )
    parser.add_argument(
        "--kev",
        action="store_true",
        help="advisory is listed in CISA KEV (immediate 0-day bypass)",
    )
    arguments = parser.parse_args(argv)
    # The clock is never a caller input, so no argument can make an update ready.
    now = dt.datetime.now(dt.UTC)
    try:
        earliest = not_before(
            load_policy(arguments.root),
            ecosystem=arguments.ecosystem,
            name=arguments.name,
            bump=arguments.bump,
            released_at=_time(arguments.released_at),
            security_fix=bool(arguments.security_advisory.strip()),
            security_severity=arguments.security_severity,
            cvss=arguments.cvss,
            kev=arguments.kev,
            now=now,
        )
    except (PolicyError, UnknownAge, OSError, ValueError) as error:
        print(f"[FAIL] {error}", file=sys.stderr)
        return 1
    if arguments.security_advisory.strip():
        print(f"[INFO] security advisory {arguments.security_advisory.strip()}")
    state = "ready" if earliest <= now else "wait"
    print(
        f"[{'PASS' if state == 'ready' else 'WAIT'}] not_before={earliest.isoformat()}"
    )
    return 0 if state == "ready" else 3


if __name__ == "__main__":
    raise SystemExit(main())
