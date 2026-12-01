"""Durability regressions for P07 native cleanup."""

from __future__ import annotations

import importlib
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


class ClusterDurabilityTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="p07-cluster-durability-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        subprocess.run(
            ["/usr/bin/git", "init", "--quiet", str(self.root)],
            check=True,
            capture_output=True,
            timeout=10,
        )
        self.cluster = importlib.import_module("test_cluster")
        admission_type = importlib.import_module("environment_admission").Admission
        self.admission = admission_type(self.root, state_dir=self.root / "ledger")

    def state(self, run_id: str, record: dict) -> Path:
        directory = self.cluster._state_dir(self.root, run_id)
        directory.mkdir(parents=True, mode=0o700)
        state = directory / "state.json"
        state.write_text(json.dumps({"run_id": run_id} | record))
        state.chmod(0o600)
        return state

    def test_run_phase_replacement_syncs_state_and_parent_directory(self):
        run_id = "phase001"
        directory = self.cluster._state_dir(self.root, run_id)
        directory.mkdir(parents=True, mode=0o700)
        events = []
        real_fsync, real_replace = os.fsync, os.replace

        def observed_fsync(fd):
            events.append(("fsync", stat.S_ISDIR(os.fstat(fd).st_mode)))
            return real_fsync(fd)

        def observed_replace(source, target, **kwargs):
            events.append(("replace", Path(target).name))
            return real_replace(source, target, **kwargs)

        with (
            mock.patch.object(self.cluster.os, "fsync", side_effect=observed_fsync),
            mock.patch.object(self.cluster.os, "replace", side_effect=observed_replace),
        ):
            self.cluster._write_state(
                self.root, run_id, {"run_id": run_id, "status": "leases-released"}
            )
        replace_at = events.index(("replace", "state.json"))
        self.assertIn(("fsync", False), events[:replace_at])
        self.assertIn(("fsync", True), events[replace_at + 1 :])
        self.assertEqual(
            self.cluster._read_state(self.root, run_id)["status"], "leases-released"
        )

    def test_state_write_rejects_oversize_before_creating_temp_file(self):
        directory = self.cluster._state_dir(self.root, "overs001")
        directory.mkdir(parents=True, mode=0o700)
        with self.cluster.CLUSTER_ENV.locked_run_dir(directory) as descriptor:
            with self.assertRaises(ValueError):
                self.cluster.CLUSTER_ENV.write_state_locked(
                    descriptor, {"padding": "x" * 5000}
                )
        self.assertEqual(list(directory.iterdir()), [])

    def test_native_sweep_refuses_state_cluster_or_run_identity_mismatch(self):
        for case, run_id in (("cluster", "state001"), ("run", "state002")):
            with self.subTest(case=case):
                token = self.admission.reserve(
                    run_id,
                    "cluster",
                    ["selected"],
                    {
                        "cpu": 1,
                        "memory_mib": 512,
                        "disk_mib": 512,
                        "seconds": 60,
                        "instances": 1,
                    },
                    {
                        "cluster": f"hyk8s-test-{run_id}",
                        "pid": 99999999,
                        "start_ticks": 1,
                    },
                )
                mismatch = (
                    {"cluster": "hyk8s-test-other001"}
                    if case == "cluster"
                    else {"run_id": "other001"}
                )
                state = self.state(
                    run_id,
                    {
                        "cluster": f"hyk8s-test-{run_id}",
                        "admission_token": token,
                        "status": "failed",
                        "pid": 99999999,
                        "pid_start_ticks": 1,
                    }
                    | mismatch,
                )
                with (
                    mock.patch.object(self.cluster, "list_clusters", return_value=[]),
                    mock.patch.object(self.cluster, "labelled_runs", return_value={}),
                    mock.patch.object(
                        self.cluster.CLUSTER_ENV, "create_inflight", return_value=False
                    ),
                    mock.patch.object(
                        self.cluster, "_cleanup_owned", return_value=True
                    ) as cleanup,
                    mock.patch.object(
                        self.cluster, "_resources_absent", return_value=True
                    ),
                ):
                    self.cluster.sweep(self.root, admission=self.admission)
                self.assertEqual(cleanup.call_count, 0)
                self.assertTrue(state.exists())
                self.assertEqual(
                    [row["token"] for row in self.admission.active_for_run(run_id)],
                    [token],
                )

    def test_native_sweep_rechecks_state_identity_after_lease_release(self):
        run_id = "state003"
        token = self.admission.reserve(
            run_id,
            "cluster",
            ["selected"],
            {
                "cpu": 1,
                "memory_mib": 512,
                "disk_mib": 512,
                "seconds": 60,
                "instances": 1,
            },
            {"cluster": f"hyk8s-test-{run_id}", "pid": 99999999, "start_ticks": 1},
        )
        state = self.state(
            run_id,
            {
                "cluster": f"hyk8s-test-{run_id}",
                "admission_token": token,
                "status": "failed",
                "pid": 99999999,
                "pid_start_ticks": 1,
            },
        )
        real_recover = self.admission.recover

        def replace_state_after_release(absent):
            released = real_recover(absent)
            if token in released:
                state.write_text(
                    json.dumps(
                        json.loads(state.read_text())
                        | {"cluster": "hyk8s-test-other001"}
                    )
                )
            return released

        with (
            mock.patch.object(self.cluster, "list_clusters", return_value=[]),
            mock.patch.object(self.cluster, "labelled_runs", return_value={}),
            mock.patch.object(
                self.cluster.CLUSTER_ENV, "create_inflight", return_value=False
            ),
            mock.patch.object(self.cluster, "_cleanup_owned", return_value=True),
            mock.patch.object(self.cluster, "_resources_absent", return_value=True),
            mock.patch.object(
                self.admission, "recover", side_effect=replace_state_after_release
            ),
        ):
            self.cluster.sweep(self.root, admission=self.admission)
        self.assertTrue(state.exists())
        self.assertEqual(
            json.loads(state.read_text())["cluster"], "hyk8s-test-other001"
        )

    def test_native_expire_refuses_foreign_state_identity_before_cleanup(self):
        for case, run_id in (("cluster", "expira01"), ("run", "expira02")):
            with self.subTest(case=case):
                token = self.admission.reserve(
                    run_id,
                    "cluster",
                    ["selected"],
                    {
                        "cpu": 1,
                        "memory_mib": 512,
                        "disk_mib": 512,
                        "seconds": 60,
                        "instances": 1,
                    },
                    {
                        "cluster": f"hyk8s-test-{run_id}",
                        "pid": 99999999,
                        "start_ticks": 1,
                    },
                )
                mismatch = (
                    {"cluster": "hyk8s-test-other001"}
                    if case == "cluster"
                    else {"run_id": "other001"}
                )
                state = self.state(
                    run_id,
                    {
                        "cluster": f"hyk8s-test-{run_id}",
                        "admission_token": token,
                        "status": "up",
                        "expires_at": 0,
                    }
                    | mismatch,
                )
                created = self.admission.active_for_run(run_id)[0]["created_at"]
                with (
                    mock.patch.object(
                        self.cluster.time, "time", return_value=created + 120
                    ),
                    mock.patch.object(
                        self.cluster, "_cleanup_owned", return_value=True
                    ) as cleanup,
                    mock.patch.object(
                        self.cluster, "_resources_absent", return_value=True
                    ),
                    mock.patch.object(
                        self.cluster.CLUSTER_ENV, "create_inflight", return_value=False
                    ),
                ):
                    result = self.cluster.expire(
                        self.root, run_id, token, admission=self.admission
                    )
                self.assertEqual(result, {"kept": run_id})
                self.assertEqual(cleanup.call_count, 0)
                self.assertTrue(state.exists())
                self.assertEqual(
                    [row["token"] for row in self.admission.active_for_run(run_id)],
                    [token],
                )

    def test_native_down_rechecks_state_after_cleanup_before_lease_release(self):
        run_id = "downswap"
        token = self.admission.reserve(
            run_id,
            "cluster",
            ["selected"],
            {
                "cpu": 1,
                "memory_mib": 512,
                "disk_mib": 512,
                "seconds": 60,
                "instances": 1,
            },
            {"cluster": f"hyk8s-test-{run_id}", "pid": 99999999, "start_ticks": 1},
        )
        state = self.state(
            run_id,
            {
                "cluster": f"hyk8s-test-{run_id}",
                "admission_token": token,
                "status": "up",
            },
        )

        def replace_state(_run_id, _env):
            state.write_text(
                json.dumps(
                    json.loads(state.read_text()) | {"cluster": "hyk8s-test-other001"}
                )
            )
            return True

        with (
            mock.patch.object(self.cluster, "list_clusters", return_value=[]),
            mock.patch.object(
                self.cluster, "_cleanup_owned", side_effect=replace_state
            ),
            mock.patch.object(self.cluster, "_resources_absent", return_value=True),
            mock.patch.object(
                self.cluster.CLUSTER_ENV, "await_create_quiescent", return_value=True
            ),
            mock.patch.object(
                self.cluster.CLUSTER_ENV, "create_inflight", return_value=False
            ),
            mock.patch.object(self.cluster.CLUSTER_ENV, "disarm_expiry_timer"),
        ):
            with self.assertRaisesRegex(
                self.cluster.ClusterError, "CLUSTER_NOT_OWNED|ENV_STATE"
            ):
                self.cluster.down(self.root, run_id, admission=self.admission)
        self.assertTrue(state.exists())
        self.assertEqual(
            [row["token"] for row in self.admission.active_for_run(run_id)], [token]
        )

    def test_native_direct_cleanup_rechecks_state_after_lease_release(self):
        for operation, run_id in (("expire", "postexp1"), ("down", "postdown")):
            with self.subTest(operation=operation):
                token = self.admission.reserve(
                    run_id,
                    "cluster",
                    ["selected"],
                    {
                        "cpu": 1,
                        "memory_mib": 512,
                        "disk_mib": 512,
                        "seconds": 60,
                        "instances": 1,
                    },
                    {
                        "cluster": f"hyk8s-test-{run_id}",
                        "pid": 99999999,
                        "start_ticks": 1,
                    },
                )
                state = self.state(
                    run_id,
                    {
                        "cluster": f"hyk8s-test-{run_id}",
                        "admission_token": token,
                        "status": "up",
                        "expires_at": 0,
                    },
                )
                real_release = self.admission.release

                def release_then_replace(release_token, absent):
                    real_release(release_token, absent)
                    state.write_text(
                        json.dumps(
                            json.loads(state.read_text())
                            | {"cluster": "hyk8s-test-other001"}
                        )
                    )

                with (
                    mock.patch.object(self.cluster, "list_clusters", return_value=[]),
                    mock.patch.object(
                        self.cluster, "_cleanup_owned", return_value=True
                    ),
                    mock.patch.object(
                        self.cluster, "_resources_absent", return_value=True
                    ),
                    mock.patch.object(
                        self.cluster.CLUSTER_ENV,
                        "await_create_quiescent",
                        return_value=True,
                    ),
                    mock.patch.object(
                        self.cluster.CLUSTER_ENV, "create_inflight", return_value=False
                    ),
                    mock.patch.object(self.cluster.CLUSTER_ENV, "disarm_expiry_timer"),
                    mock.patch.object(
                        self.admission, "release", side_effect=release_then_replace
                    ),
                ):
                    if operation == "expire":
                        self.cluster.expire(
                            self.root, run_id, token, admission=self.admission
                        )
                    else:
                        self.cluster.down(self.root, run_id, admission=self.admission)
                self.assertTrue(state.exists())
                self.assertEqual(
                    json.loads(state.read_text())["cluster"], "hyk8s-test-other001"
                )
                self.assertEqual(self.admission.active_for_run(run_id), [])


if __name__ == "__main__":
    unittest.main()
