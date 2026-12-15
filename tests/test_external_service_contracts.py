"""Static joins preserve external-service backend contracts without live access."""

from __future__ import annotations

import copy
import importlib.util
from pathlib import Path
import tempfile
import subprocess
import sys
from unittest import mock
from contextlib import redirect_stdout
from io import StringIO
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
CHECKER = (
    ROOT
    / ".agents/skills/external-service-contract-audit/scripts/validate-service-endpoints.py"
)
PREFIX = Path("gitops/platform/external-services")


class ExternalServiceContractsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location(
            "external_contract_checker", CHECKER
        )
        cls.checker = importlib.util.module_from_spec(spec)
        with mock.patch.object(sys, "dont_write_bytecode", True):
            spec.loader.exec_module(cls.checker)

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / PREFIX).mkdir(parents=True)
        self.documents = list(
            yaml.safe_load_all((ROOT / PREFIX / "valkey-external.yaml").read_text())
        )

    def check(self, documents=None):
        path = self.root / PREFIX / "contract.yaml"
        path.write_text(
            yaml.safe_dump_all(self.documents if documents is None else documents)
        )
        return self.checker.validate_documents(self.root, [path])

    def test_backend_port_may_differ_from_frontend(self):
        self.assertEqual(self.check(), [])

    def test_externalname_cannot_claim_selectorless_endpoint_route(self):
        docs = copy.deepcopy(self.documents)
        docs[0]["spec"]["type"] = "ExternalName"
        self.assertTrue(self.check(docs))

    def test_nodeport_remains_valid_for_generic_selectorless_join(self):
        docs = copy.deepcopy(self.documents)
        docs[0]["spec"]["type"] = "NodePort"
        self.assertEqual(self.check(docs), [])

    def test_headless_service_requires_same_frontend_and_backend_port(self):
        docs = copy.deepcopy(self.documents)
        docs[0]["spec"]["clusterIP"] = "None"
        self.assertTrue(self.check(docs))

        alloy = list(
            yaml.safe_load_all((ROOT / PREFIX / "alloy-external.yaml").read_text())
        )
        alloy[0]["spec"]["clusterIP"] = "None"
        self.assertEqual(self.check(alloy), [])

    def test_identical_endpoints_and_split_ports_across_slices(self):
        service, first = list(
            yaml.safe_load_all((ROOT / PREFIX / "alloy-external.yaml").read_text())
        )
        # The live route has one port; a synthetic second port gives the
        # split-across-slices case its subject.
        service["spec"]["ports"].append(
            {"name": "http-extra", "port": 4400, "targetPort": 4400}
        )
        first["ports"].append({"name": "http-extra", "protocol": "TCP", "port": 4400})
        second = copy.deepcopy(first)
        second["metadata"]["name"] = "alloy-external-2"
        first["ports"] = first["ports"][:1]
        second["ports"] = second["ports"][1:]
        self.assertEqual(self.check([service, first, second]), [])

    def test_missing_or_mismatched_backend_rejects(self):
        for field, value in (("port", 6379), ("protocol", "UDP"), ("name", "wrong")):
            with self.subTest(field=field):
                docs = copy.deepcopy(self.documents)
                docs[1]["ports"][0][field] = value
                self.assertTrue(self.check(docs))
        self.assertTrue(self.check(self.documents[:1]))

    def test_namespace_and_address_family_must_match(self):
        docs = copy.deepcopy(self.documents)
        docs[1]["metadata"]["namespace"] = "wrong"
        self.assertTrue(self.check(docs))
        docs = copy.deepcopy(self.documents)
        docs[1]["addressType"] = "IPv6"
        self.assertTrue(self.check(docs))

    def test_malformed_documents_are_bounded_redacted_findings(self):
        for document in (
            "private-payload",
            {"kind": "Service", "metadata": []},
            {
                "kind": "EndpointSlice",
                "metadata": {"name": "x"},
                "ports": "private-payload",
            },
        ):
            with self.subTest(document=document):
                errors = self.check([document])
                self.assertTrue(errors)
                self.assertNotIn("private-payload", str(errors))

    def test_unroutable_endpoint_addresses_reject(self):
        for address in ("127.0.0.1", "0.0.0.0", "224.0.0.1", "169.254.0.1"):
            with self.subTest(address=address):
                docs = copy.deepcopy(self.documents)
                docs[1]["endpoints"][0]["addresses"] = [address]
                self.assertTrue(self.check(docs))

    def test_fqdn_requires_valid_bounded_dns_labels(self):
        for address, valid in (
            ("db.example", True),
            ("db-1.Example", True),
            ("a" * 63 + ".example", True),
            ("a..b", False),
            ("a.-b", False),
            ("a.b-", False),
            ("a" * 64 + ".example", False),
        ):
            with self.subTest(address=address):
                docs = copy.deepcopy(self.documents)
                docs[1]["addressType"] = "FQDN"
                docs[1]["endpoints"][0]["addresses"] = [address]
                self.assertEqual(not self.check(docs), valid)

    def test_malformed_selector_cannot_be_classified_as_selectorless(self):
        for selector in ([], "", 0):
            with self.subTest(selector=selector):
                docs = copy.deepcopy(self.documents)
                docs[0]["spec"]["selector"] = selector
                self.assertTrue(self.check(docs))

    def test_selector_services_do_not_need_manual_slices(self):
        service = copy.deepcopy(self.documents[0])
        service["spec"]["selector"] = {"app": "managed"}
        self.assertEqual(self.check([service]), [])

    def test_retired_postgres_route_cannot_return(self):
        # PROD-ADR-0017 retired the postgres-ha/pg-router 15432/15433 route.
        for name in ("pg-router", "postgres-ha", "postgres-write-external"):
            with self.subTest(name=name):
                docs = copy.deepcopy(self.documents)
                docs[0]["metadata"]["name"] = name
                docs[1]["metadata"]["labels"]["kubernetes.io/service-name"] = name
                self.assertIn("retired", str(self.check(docs)))
        docs = copy.deepcopy(self.documents)
        docs[0]["spec"]["ports"][0]["targetPort"] = 15433
        docs[1]["ports"][0]["port"] = 15433
        self.assertIn("retired", str(self.check(docs)))
        service = copy.deepcopy(self.documents[0])
        service["metadata"]["name"] = "pg-router"
        service["spec"]["selector"] = {"app": "pg-router"}
        self.assertIn("retired", str(self.check([service])))

    def test_paths_cannot_escape_or_follow_links(self):
        outside = self.root / "outside.yaml"
        outside.write_text("private-payload")
        self.assertTrue(self.checker.validate_documents(self.root, [outside]))
        link = self.root / PREFIX / "link.yaml"
        link.symlink_to(outside)
        errors = self.checker.validate_documents(self.root, [link])
        self.assertTrue(errors)
        self.assertNotIn("private-payload", str(errors))

    def test_cli_includes_new_nonignored_manifest_and_redacts_failure(self):
        subprocess.run(
            ["git", "init", "-q", str(self.root)], check=True, capture_output=True
        )
        self.assertEqual(self.check(), [])
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(self.checker.main(["--root", str(self.root)]), 0)
        (self.root / PREFIX / "new.yaml").write_text("private-payload")
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(self.checker.main(["--root", str(self.root)]), 1)
        self.assertNotIn("private-payload", output.getvalue())
