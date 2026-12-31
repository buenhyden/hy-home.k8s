from __future__ import annotations

import copy
import datetime as dt
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "dependency_release_age", ROOT / "scripts/validation/dependency_release_age.py"
)
AGE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AGE)
NOW = dt.datetime(2026, 12, 12, 12, tzinfo=dt.UTC)


def days_ago(days: float) -> dt.datetime:
    return NOW - dt.timedelta(days=days)


class DependencyReleaseAgeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = AGE.load_policy(ROOT)

    def earliest(
        self,
        bump="minor",
        released=7,
        security=False,
        name="pkg",
        severity=None,
        cvss=None,
        kev=False,
    ):
        return AGE.not_before(
            self.policy,
            ecosystem="pip",
            name=name,
            bump=bump,
            released_at=days_ago(released),
            security_fix=security,
            security_severity=severity,
            cvss=cvss,
            kev=kev,
            now=NOW,
        )

    def test_the_repository_policy_holds_the_agreed_waits(self) -> None:
        ages = self.policy["minimum_age_days"]
        self.assertEqual((ages["patch"], ages["minor"], ages["major"]), (7, 7, 14))
        self.assertEqual(ages["security"], 0)
        self.assertEqual(self.policy["security_bypass_min_severity"], "high")
        self.assertEqual(self.policy["security_bypass_min_cvss"], 7.0)
        self.assertEqual(self.policy["trusted"]["default_days"], 2)

    def test_ordinary_major_and_security_boundaries(self) -> None:
        self.assertEqual(self.earliest("patch", 7), NOW)
        self.assertGreater(self.earliest("minor", 6.9), NOW)
        self.assertEqual(self.earliest("major", 14), NOW)
        self.assertGreater(self.earliest("major", 13.9), NOW)
        # R1: Only High/Critical (CVSS >= 7.0 or KEV) security fixes bypass cooldown.
        self.assertEqual(
            self.earliest("major", 0, security=True, severity="high"), days_ago(0)
        )
        self.assertEqual(
            self.earliest("major", 0, security=True, severity="critical"), days_ago(0)
        )
        self.assertEqual(
            self.earliest("major", 0, security=True, cvss=7.0), days_ago(0)
        )
        self.assertEqual(
            self.earliest("major", 0, security=True, kev=True), days_ago(0)
        )
        # Low, moderate, CVSS < 7.0, or unspecified severity keep normal cooldown.
        for kwargs in (
            {"severity": "low"},
            {"severity": "moderate"},
            {"cvss": 6.9},
            {},
        ):
            with self.subTest(kwargs=kwargs):
                self.assertGreater(
                    self.earliest("patch", 6.9, security=True, **kwargs), NOW
                )
                self.assertEqual(
                    self.earliest("patch", 7, security=True, **kwargs), NOW
                )

    def test_a_trusted_package_shortens_only_a_minor_or_patch_wait(self) -> None:
        for days in (1, 2, 3):
            with self.subTest(days=days):
                self.policy["trusted"]["packages"] = [
                    {
                        "ecosystem": "pip",
                        "name": "Trusted",
                        "days": days,
                        "owner": "platform",
                        "reason": "fixture",
                        "expires": "2027-01-01",
                    }
                ]
                self.assertEqual(self.earliest("patch", days, name="trusted"), NOW)
                self.assertGreater(
                    self.earliest("patch", days - 0.1, name="trusted"), NOW
                )
                self.assertGreater(self.earliest("major", days, name="trusted"), NOW)
        self.policy["trusted"]["packages"][0]["expires"] = "2026-12-11"
        self.assertGreater(self.earliest("patch", 3, name="trusted"), NOW)

    def test_an_unknown_or_future_release_time_is_never_old(self) -> None:
        for released in (None, NOW + dt.timedelta(hours=1), dt.datetime(2026, 1, 1)):
            with self.subTest(released=released), self.assertRaises(AGE.UnknownAge):
                AGE.not_before(
                    self.policy,
                    ecosystem="pip",
                    name="pkg",
                    bump="patch",
                    released_at=released,
                    security_fix=False,
                    now=NOW,
                )

    def test_the_policy_refuses_a_weaker_value(self) -> None:
        source = json.loads((ROOT / AGE.POLICY_PATH).read_text())
        for path, value in (
            (("minimum_age_days", "patch"), 6),
            (("minimum_age_days", "major"), 13),
            (("minimum_age_days", "security"), 1),
            (("security_bypass_min_severity",), "moderate"),
            (("security_bypass_min_cvss",), 6.9),
            (("trusted", "default_days"), 4),
            (("trusted", "allowed_days"), [1, 2, 3, 7]),
        ):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as temp:
                data = copy.deepcopy(source)
                if len(path) == 1:
                    data[path[0]] = value
                else:
                    data[path[0]][path[1]] = value
                target = Path(temp) / AGE.POLICY_PATH
                target.parent.mkdir(parents=True)
                target.write_text(json.dumps(data))
                with self.assertRaises(AGE.PolicyError):
                    AGE.load_policy(Path(temp))

    def test_the_policy_refuses_a_package_trusted_twice(self) -> None:
        data = json.loads((ROOT / AGE.POLICY_PATH).read_text())
        entry = {
            "ecosystem": "pip",
            "name": "Trusted",
            "days": 2,
            "owner": "platform",
            "reason": "fixture",
            "expires": "2026-12-01",
        }
        for second, refused in (
            ({"name": "trusted", "expires": "2027-01-01"}, True),
            ({"name": "other"}, False),
            ({"ecosystem": "github-actions"}, False),
        ):
            with self.subTest(second=second), tempfile.TemporaryDirectory() as temp:
                data["trusted"]["packages"] = [entry, entry | second]
                target = Path(temp) / AGE.POLICY_PATH
                target.parent.mkdir(parents=True)
                target.write_text(json.dumps(data))
                if refused:
                    with self.assertRaisesRegex(AGE.PolicyError, "twice"):
                        AGE.load_policy(Path(temp))
                else:
                    AGE.load_policy(Path(temp))


if __name__ == "__main__":
    unittest.main()
