"""The cluster creation step of bootstrap-local.sh with fake host commands."""

import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = "infrastructure/k3d/k3d-cluster.yaml"
FAKES = {
    "k3d": """echo "$*" >> "$FAKE_DIR/k3d.log"
if [ "$1 $2" = "cluster list" ]; then
  [ -z "$FAKE_LIST_FAILS" ] || exit 1
  echo NAME
  [ -z "$FAKE_CLUSTER" ] || echo "$FAKE_CLUSTER"
fi
""",
    "ip": "echo '2: eth0 inet 192.168.0.14/24'\n",
    "ss": "",
    "docker": 'echo "$FAKE_SUBNET"\n',
    "sudo": '[ -z "$FAKE_SUDO_FAILS" ] || exit 1\nexec "$@"\n',
}


def creation_step() -> str:
    """The helpers and the [1/11] block, cut from the real script."""
    script = (ROOT / "infrastructure/bootstrap-local.sh").read_text(encoding="utf-8")
    helpers = script[
        script.index("router_port_in_use() {") : script.index("for cmd in k3d")
    ]
    block = script[script.index("if ! k3d cluster list") : script.index('echo "[2/11]')]
    return (
        "set -euo pipefail\nCLUSTER_NAME=hyhome\nK8S_ROUTER_IP=192.168.0.14\n"
        "cleanup_sensitive() { :; }\n" + helpers + block
    )


class ClusterCreationTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = pathlib.Path(temporary.name)
        self.datastore = self.root / "server-db"
        config = self.root / CONFIG
        config.parent.mkdir(parents=True)
        real = (ROOT / CONFIG).read_text(encoding="utf-8")
        self.assertEqual(real.count("/srv/k3d-hyhome/server-db:"), 1)
        config.write_text(
            real.replace("/srv/k3d-hyhome/server-db:", f"{self.datastore}:"),
            encoding="utf-8",
        )
        fakes = self.root / "bin"
        fakes.mkdir()
        for name, body in FAKES.items():
            (fakes / name).write_text("#!/bin/sh\n" + body, encoding="utf-8")
            (fakes / name).chmod(0o755)

    def run_step(self, **fake: str) -> tuple[subprocess.CompletedProcess[str], bool]:
        result = subprocess.run(
            ["bash", "-c", creation_step()],
            env={
                "PATH": f"{self.root / 'bin'}{os.pathsep}/usr/bin{os.pathsep}/bin",
                "ROOT_DIR": str(self.root),
                "TMPDIR": str(self.root),
                "FAKE_DIR": str(self.root),
                "FAKE_CLUSTER": "",
                "FAKE_SUBNET": "",
                "FAKE_SUDO_FAILS": "",
                "FAKE_LIST_FAILS": "",
                **fake,
            },
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        created = "cluster create" in (self.root / "k3d.log").read_text()
        return result, created

    def test_an_empty_datastore_lets_the_cluster_be_created(self) -> None:
        self.datastore.mkdir()
        result, created = self.run_step()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(created)

    def test_an_old_datastore_stops_before_creation(self) -> None:
        self.datastore.mkdir()
        (self.datastore / "state.db").touch()
        result, created = self.run_step()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(created)
        self.assertIn("RUN-0011", result.stderr)
        self.assertTrue((self.datastore / "state.db").exists())

    def test_a_datastore_that_cannot_be_read_stops_before_creation(self) -> None:
        for name in ("missing", "sudo refused", "no mount in the configuration"):
            with self.subTest(name):
                fake = {}
                if name != "missing":
                    self.datastore.mkdir(exist_ok=True)
                if name == "sudo refused":
                    fake["FAKE_SUDO_FAILS"] = "1"
                if name.startswith("no mount"):
                    (self.root / CONFIG).write_text("servers: 1\n", encoding="utf-8")
                result, created = self.run_step(**fake)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(created)
                expected = (
                    "no k3s datastore mount"
                    if name.startswith("no mount")
                    else "cannot read"
                )
                self.assertIn(expected, result.stderr)

    def test_a_failed_cluster_list_is_not_called_an_old_datastore(self) -> None:
        self.datastore.mkdir()
        (self.datastore / "state.db").touch()
        result, created = self.run_step(FAKE_LIST_FAILS="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(created)
        self.assertIn("check Docker", result.stderr)
        self.assertNotIn("RUN-0011", result.stderr)

    def test_an_existing_cluster_is_reused_with_its_datastore(self) -> None:
        self.datastore.mkdir()
        (self.datastore / "state.db").touch()
        result, created = self.run_step(
            FAKE_CLUSTER="hyhome", FAKE_SUBNET="10.250.0.0/24", FAKE_SUDO_FAILS="1"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(created)

    def test_a_wrong_subnet_points_to_the_rebuild_procedure(self) -> None:
        result, created = self.run_step(
            FAKE_CLUSTER="hyhome", FAKE_SUBNET="172.23.0.0/16"
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(created)
        self.assertIn("RUN-0011", result.stderr)


if __name__ == "__main__":
    unittest.main()
