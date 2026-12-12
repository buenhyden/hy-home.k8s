"""Synthetic ownership and recovery regressions for the P07 cluster lifecycle."""

from __future__ import annotations

import importlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


class ClusterLifecycleTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="p07-cluster-lifecycle-")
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

    def reserve_cluster(self, run_id: str) -> str:
        return self.admission.reserve(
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
                "pid": os.getpid(),
                "start_ticks": self.cluster._process_start(os.getpid()),
            },
        )

    def state(self, run_id: str, record: dict) -> Path:
        directory = self.cluster._state_dir(self.root, run_id)
        directory.mkdir(parents=True, mode=0o700)
        state = directory / "state.json"
        state.write_text(json.dumps({"run_id": run_id} | record))
        state.chmod(0o600)
        return state

    def test_direct_down_keeps_inflight_create_then_cancels_exact_finished_owner(self):
        run_id = "direct01"
        token = self.reserve_cluster(run_id)
        state = self.state(
            run_id,
            {
                "cluster": f"hyk8s-test-{run_id}",
                "admission_token": token,
                "status": "creating",
            },
        )
        with (
            mock.patch.object(self.cluster, "list_clusters", return_value=[]),
            mock.patch.object(self.cluster, "_cleanup_owned", return_value=True),
            mock.patch.object(self.cluster, "_resources_absent", return_value=True),
            mock.patch.object(
                self.cluster.CLUSTER_ENV, "create_inflight", return_value=True
            ),
        ):
            with self.assertRaisesRegex(
                self.cluster.ClusterError, "CLUSTER_CLEANUP|ENV_STATE"
            ):
                self.cluster.down(self.root, run_id, admission=self.admission)
        self.assertTrue(state.exists())
        self.assertEqual(
            [row["token"] for row in self.admission.active_for_run(run_id)], [token]
        )
        with (
            mock.patch.object(self.cluster, "list_clusters", return_value=[]),
            mock.patch.object(self.cluster, "_cleanup_owned", return_value=True),
            mock.patch.object(self.cluster, "_resources_absent", return_value=True),
            mock.patch.object(
                self.cluster.CLUSTER_ENV, "create_inflight", return_value=False
            ),
            mock.patch.object(self.cluster.CLUSTER_ENV, "disarm_expiry_timer"),
        ):
            self.assertEqual(
                self.cluster.down(self.root, run_id, admission=self.admission),
                {"deleted": f"hyk8s-test-{run_id}"},
            )
        self.assertEqual(self.admission.active_for_run(run_id), [])

    def test_expire_refuses_foreign_workspace_before_any_cleanup(self):
        run_id = "expire02"
        token = self.reserve_cluster(run_id)
        state = self.state(
            run_id,
            {
                "cluster": f"hyk8s-test-{run_id}",
                "admission_token": token,
                "status": "up",
                "expires_at": 0,
            },
        )
        with (
            mock.patch.object(self.admission, "workspace_id", "different-common-dir"),
            mock.patch.object(
                self.cluster, "_cleanup_owned", return_value=True
            ) as cleanup,
            mock.patch.object(self.cluster, "_resources_absent", return_value=True),
        ):
            self.assertEqual(
                self.cluster.expire(self.root, run_id, token, admission=self.admission),
                {"kept": run_id},
            )
        self.assertEqual(cleanup.call_count, 0)
        self.assertTrue(state.exists())
        self.assertEqual(
            [row["token"] for row in self.admission.active_for_run(run_id)], [token]
        )

    def test_completed_cluster_expires_even_when_original_caller_is_alive(self):
        run_id = "finish01"
        token = self.reserve_cluster(run_id)
        self.state(
            run_id,
            {
                "cluster": f"hyk8s-test-{run_id}",
                "admission_token": token,
                "status": "up",
                "expires_at": 0,
            },
        )
        with (
            mock.patch.object(self.cluster, "_cleanup_owned", return_value=True),
            mock.patch.object(self.cluster, "_resources_absent", return_value=True),
            mock.patch.object(self.cluster.CLUSTER_ENV, "disarm_expiry_timer"),
        ):
            self.assertEqual(
                self.cluster.expire(self.root, run_id, token, admission=self.admission),
                {"deleted": f"hyk8s-test-{run_id}"},
            )
        self.assertEqual(self.admission.active_for_run(run_id), [])

    def test_sweep_refuses_foreign_workspace_or_wrong_cluster_intent_before_cleanup(
        self,
    ):
        admission_type = importlib.import_module("environment_admission").Admission
        for case, run_id in (("workspace", "sweep001"), ("cluster", "sweep002")):
            with self.subTest(case=case):
                admission = admission_type(
                    self.root, state_dir=self.root / f"ledger-{case}"
                )
                name = (
                    f"hyk8s-test-{run_id}"
                    if case == "workspace"
                    else "hyk8s-test-other001"
                )
                token = admission.reserve(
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
                    {"cluster": name, "pid": 99999999, "start_ticks": 1},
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
                if case == "workspace":
                    admission.workspace_id = "different-common-dir"
                with (
                    mock.patch.object(self.cluster, "list_clusters", return_value=[]),
                    mock.patch.object(self.cluster, "labelled_runs", return_value={}),
                    mock.patch.object(
                        self.cluster, "_cleanup_owned", return_value=True
                    ) as cleanup,
                    mock.patch.object(
                        self.cluster, "_resources_absent", return_value=True
                    ),
                ):
                    self.cluster.sweep(self.root, admission=admission)
                self.assertEqual(cleanup.call_count, 0)
                self.assertTrue(state.exists())
                self.assertEqual(
                    [row["token"] for row in admission.active_for_run(run_id)], [token]
                )

    def test_docker_network_creation_has_the_same_child_receipt_as_k3d_create(self):
        captured = {}

        def run(command, **kwargs):
            if command[:3] == ["docker", "network", "create"]:
                captured.update(kwargs)
                raise self.cluster.ClusterError(
                    "CLUSTER_STEP_FAILED: synthetic network create"
                )
            return ""

        with (
            mock.patch.object(
                self.cluster, "catalog", return_value={"selected": {"path": "selected"}}
            ),
            mock.patch.object(self.cluster, "plan", return_value=["selected"]),
            mock.patch.object(
                self.cluster, "render", return_value=[{"kind": "Namespace"}]
            ),
            mock.patch.object(self.cluster.CLUSTER_ENV, "arm_expiry_timer"),
            mock.patch.object(
                self.cluster.CLUSTER_ENV,
                "host_pause_tar",
                return_value="/r/.workspace-test/network1/pause.tar",
            ),
            mock.patch.object(self.cluster.CLUSTER_ENV, "disarm_expiry_timer"),
            mock.patch.object(self.cluster, "list_clusters", return_value=[]),
            mock.patch.object(self.cluster, "_cleanup_owned", return_value=True),
            mock.patch.object(self.cluster, "_resources_absent", return_value=True),
            mock.patch.object(self.cluster, "_run", side_effect=run),
        ):
            with self.assertRaisesRegex(
                self.cluster.ClusterError, "synthetic network create"
            ):
                self.cluster.up(
                    self.root,
                    ["selected"],
                    authority="synthetic",
                    run_id="network1",
                    admission=self.admission,
                )
        self.assertTrue(callable(captured.get("preexec_fn")))

    def test_native_sweep_preserves_state_until_cleanup_and_lease_release_succeed(self):
        for case, run_id in (("network", "retain01"), ("release", "retain02")):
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

                def refused_release(absent):
                    lease = self.admission.active_for_run(run_id)[0]
                    decision = absent(lease)
                    if decision is None:
                        return []
                    self.assertTrue(decision)
                    raise ValueError("ENV_STATE: synthetic lease release failed")

                cleanup_result = case != "network"
                with (
                    mock.patch.object(self.cluster, "list_clusters", return_value=[]),
                    mock.patch.object(self.cluster, "labelled_runs", return_value={}),
                    mock.patch.object(
                        self.cluster.CLUSTER_ENV, "create_inflight", return_value=False
                    ),
                    mock.patch.object(
                        self.cluster, "_cleanup_owned", return_value=cleanup_result
                    ),
                    mock.patch.object(
                        self.cluster, "_resources_absent", return_value=True
                    ),
                ):
                    if case == "release":
                        with mock.patch.object(
                            self.admission, "recover", side_effect=refused_release
                        ):
                            with self.assertRaisesRegex(ValueError, "ENV_STATE"):
                                self.cluster.sweep(self.root, admission=self.admission)
                    else:
                        self.cluster.sweep(self.root, admission=self.admission)
                self.assertTrue(state.exists())
                self.assertEqual(
                    [row["token"] for row in self.admission.active_for_run(run_id)],
                    [token],
                )

    def test_admission_inventory_includes_only_current_workspace_binding(self):
        admission_type = importlib.import_module("environment_admission").Admission
        budget = {
            "cpu": 1,
            "memory_mib": 512,
            "disk_mib": 512,
            "seconds": 60,
            "instances": 0,
        }
        own_token = self.admission.reserve(
            "invent01", "worker", [], budget, {"purpose": "owned"}
        )
        with tempfile.TemporaryDirectory(prefix="p07-foreign-binding-") as temporary:
            foreign_root = Path(temporary)
            subprocess.run(
                ["/usr/bin/git", "init", "--quiet", str(foreign_root)],
                check=True,
                capture_output=True,
                timeout=10,
            )
            foreign = admission_type(foreign_root, state_dir=self.root / "ledger")
            foreign_token = foreign.reserve(
                "invent02", "worker", [], budget, {"purpose": "foreign"}
            )
            self.assertEqual(
                {row["token"] for row in self.admission.active_for_binding()},
                {own_token},
            )
            self.assertEqual(
                {row["token"] for row in foreign.active_for_binding()}, {foreign_token}
            )


if __name__ == "__main__":
    unittest.main()
