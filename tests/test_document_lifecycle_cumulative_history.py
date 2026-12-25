"""Bounded first-parent admission for committed intermediate lifecycle states."""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path, PurePosixPath
from unittest import mock

from tests.git_fixture import GitFixture
from tests.lifecycle_history_support import LifecycleHistoryTestCase, ROOT, VALIDATOR

# The support module puts `scripts/` on the import path.
import document_authority as AUTHORITY
from document_contracts import heading_contract, load_registry
from document_lifecycle import LifecycleDiagnostic


class CumulativeLifecycleHistoryTest(LifecycleHistoryTestCase):
    def test_first_approved_receipt_has_same_staged_and_history_result(self) -> None:
        package = "docs/03.specs/9999-first-approved"
        parents: dict[str, bytes] = {}
        for name, profile_id, artifact_id in (
            ("spec.md", "sdlc/spec", "SPEC-9999"),
            ("plan.md", "sdlc/plan", "SPEC-9999-PLAN-0001"),
        ):
            template = next(
                profile.template
                for profile in self.registry.profiles
                if profile.profile_id == profile_id
            )
            text = (self.root / template).read_text()
            for placeholder, value in {
                "{{TITLE}}": "Synthetic first approved",
                "{{OWNER}}": "platform",
                "{{UPDATED}}": "2026-11-10",
                "{{ARTIFACT_ID}}": artifact_id,
                "{{PARENT_ID}}": "SPEC-9999",
                "{{SPEC_RELATIVE_PATH}}": "spec.md",
                "{{TASK_RELATIVE_PATH}}": "01.tasks/tsk-0001-work.md",
            }.items():
                text = text.replace(placeholder, value)
            text = text.replace(
                "| {{DURABLE_CONTRACT}} | [{{CURRENT_AUTHORITY_TITLE}}]"
                "({{CURRENT_AUTHORITY_PATH}}) | {{ACCEPTANCE_CONDITION}} "
                "| {{LOCATION_IN_OWNER}} |",
                "| none | none | none | No durable contract was introduced |",
            )
            if name == "plan.md":
                # Anchors into the registered template text, not a heading list.
                text = text.replace(
                    "##### Constraints\n",
                    "##### Constraints\nThe synthetic goal and its boundary.\n\n",
                    1,
                )
                text = text.replace(
                    "###### Global Constraints\n",
                    "###### Global Constraints\n"
                    "The approved [Spec](spec.md#scope) "
                    "defines this synthetic package's scope and review boundary.\n\n",
                    1,
                )
            self.assertNotIn("{{", text)
            parents[f"{package}/{name}"] = text.replace(
                'status: "draft"', 'status: "approved"', 1
            ).encode()

        spec_hash = hashlib.sha256(parents[f"{package}/spec.md"]).hexdigest()
        plan_hash = hashlib.sha256(parents[f"{package}/plan.md"]).hexdigest()
        review_input = json.dumps(
            {"spec_sha256": spec_hash, "plan_sha256": plan_hash},
            separators=(",", ":"),
        )
        approval_input = json.dumps(
            {
                "actor": "user",
                "approval_ref": "synthetic-fixture-approval",
                "review_ref": "EVD-002",
                "scope": ["SPEC-9999", "SPEC-9999-PLAN-0001"],
                "reviewed_spec_sha256": spec_hash,
                "reviewed_plan_sha256": plan_hash,
                "validity": "confirmed",
                "revocation": "none",
            },
            separators=(",", ":"),
        )
        task = self.registered_task_document().decode()
        task = task.replace(
            "| NOT_RUN | none | true | none |",
            "| NOT_RUN | none | true | none |\n"
            "| EVD-002 | [AC-0001](../spec.md#criteria) "
            f"| WORK-004 | review | {review_input} | none "
            "| Independent semantic review | none | PASS | "
            "Synthetic reviewer receipt | true | none |\n"
            "| EVD-003 | [AC-0001](../spec.md#criteria) "
            f"| WORK-004 | observation | {approval_input} | none "
            "| Spec/Plan first-record approval | none | PASS | "
            "Synthetic user approval receipt | true | none |",
            1,
        )
        files = parents | {f"{package}/01.tasks/tsk-0001-work.md": task.encode()}
        for relative, payload in files.items():
            target = self.root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
        self.git.run("add", "--", *files)
        staged_result, staged_output = self.invoke("staged")
        self.assertEqual(staged_result, 0, staged_output)
        self.git.run("commit", "--quiet", "-m", "first approved fixture")
        tip = self.oid("HEAD")
        history_cache = VALIDATOR._CumulativeHistoryCache(self.root, self.registry)
        task_path = PurePosixPath(f"{package}/01.tasks/tsk-0001-work.md")
        self.assertEqual(
            history_cache._snapshot(tip)[0][task_path].profile_id,
            "sdlc/task",
        )
        first_context = history_cache.evidence_context(self.base, tip)
        self.assertEqual(
            first_context.approved_initial_paths,
            frozenset(
                {
                    PurePosixPath(f"{package}/spec.md"),
                    PurePosixPath(f"{package}/plan.md"),
                }
            ),
        )
        spec_path = PurePosixPath(f"{package}/spec.md")
        unrelated_source = PurePosixPath(
            "docs/99.templates/02.templates/03.specs/plan.template.md"
        )
        unrelated_blob = VALIDATOR._tree_blob_oid(
            self.root, self.base, unrelated_source
        )
        self.assertIsNotNone(unrelated_blob)
        for provenance in (b"C095", b"R095"):
            with self.subTest(provenance=provenance):
                record = (
                    provenance
                    + b"\0"
                    + unrelated_source.as_posix().encode()
                    + b"\0"
                    + spec_path.as_posix().encode()
                    + b"\0"
                )
                with (
                    mock.patch.object(VALIDATOR, "_run_git", return_value=record),
                    mock.patch.object(
                        VALIDATOR, "_tree_blob_oid", return_value=unrelated_blob
                    ),
                ):
                    self.assertTrue(
                        VALIDATOR._history_rename_or_copy_into_path(
                            self.root,
                            self.base,
                            tip,
                            spec_path,
                            target_document=history_cache._snapshot(tip)[0][spec_path],
                            cache=history_cache,
                            allow_distinct_artifact_copy=False,
                        )
                    )
        # A staged merge may permit ordinary distinct-artifact copies. A new
        # approved Spec must still reject a copy from another package's Spec.
        other_spec = PurePosixPath("docs/03.specs/9998-other/spec.md")
        source_document = VALIDATOR.LifecycleDocument(
            other_spec, "sdlc/spec", "approved", artifact_id="SPEC-9998"
        )
        target_document = history_cache._snapshot(tip)[0][spec_path]
        staged_cache = mock.Mock()
        staged_cache.registry = self.registry
        staged_cache.registry_at.return_value = self.registry
        staged_cache._snapshot.side_effect = [
            ({other_spec: source_document}, {}),
            ({other_spec: source_document, spec_path: target_document}, {}),
        ]
        unrelated_copy = (
            b"C095\0"
            + other_spec.as_posix().encode()
            + b"\0"
            + spec_path.as_posix().encode()
            + b"\0"
        )
        with (
            mock.patch.object(VALIDATOR, "_run_git", return_value=unrelated_copy),
            mock.patch.object(VALIDATOR, "_tree_blob_oid", return_value="a" * 40),
        ):
            self.assertTrue(
                VALIDATOR._history_rename_or_copy_into_path(
                    self.root,
                    self.base,
                    tip,
                    spec_path,
                    target_document=target_document,
                    cache=staged_cache,
                    allow_distinct_artifact_copy=True,
                )
            )
        for mode in ("ci", "explicit-ref"):
            with self.subTest(mode=mode):
                result, output = (
                    self.invoke(mode, base_ref=self.base, to_ref=tip)
                    if mode == "ci"
                    else self.explicit(self.base, tip)
                )
                self.assertEqual(
                    "LIFECYCLE-CREATE" in output,
                    "LIFECYCLE-CREATE" in staged_output,
                )
                self.assertEqual(result, staged_result, output)

        # A later unrelated commit forces the cumulative first-appearance
        # proof to replay the originally approved package creation.
        self.git.commit(".agents/governance/other.md", self.document("draft"))
        later = self.oid("HEAD")
        for name in ("spec.md", "plan.md"):
            with self.subTest(name=name):
                self.assertTrue(
                    VALIDATOR._history_proves_cumulative_create(
                        self.root,
                        self.registry,
                        PurePosixPath(f"{package}/{name}"),
                        self.base,
                        later,
                    )
                )
        for mode in ("ci", "explicit-ref"):
            with self.subTest(mode=mode, later=True):
                result, output = (
                    self.invoke(mode, base_ref=self.base, to_ref=later)
                    if mode == "ci"
                    else self.explicit(self.base, later)
                )
                self.assertEqual(result, 0, output)

        changed_spec = parents[f"{package}/spec.md"].replace(
            b'status: "approved"', b'status: "in-review"', 1
        )
        changed_plan = parents[f"{package}/plan.md"].replace(
            b'status: "approved"', b'status: "in-review"', 1
        )
        self.git.commit_many(
            {
                f"{package}/spec.md": changed_spec,
                f"{package}/plan.md": changed_plan,
            }
        )
        revised = self.oid("HEAD")
        for name in ("spec.md", "plan.md"):
            with self.subTest(name=name, status_changed=True):
                self.assertTrue(
                    VALIDATOR._history_proves_cumulative_create(
                        self.root,
                        self.registry,
                        PurePosixPath(f"{package}/{name}"),
                        self.base,
                        revised,
                    )
                )
        for mode in ("ci", "explicit-ref"):
            with self.subTest(mode=mode, status_changed=True):
                _, output = (
                    self.invoke(mode, base_ref=self.base, to_ref=revised)
                    if mode == "ci"
                    else self.explicit(self.base, revised)
                )
                self.assertNotIn("LIFECYCLE-CREATE", output)

        # A recipient branch sees the approved package through a staged merge
        # candidate, whose first-parent source history must prove the same edge.
        self.git.run("checkout", "--quiet", "-b", "recipient", self.base)
        self.git.commit(".agents/governance/other.md", self.document("draft"))
        self.git.run("merge", "--no-commit", "--no-ff", tip)
        merge_result, merge_output = self.invoke("staged")
        self.assertEqual(merge_result, 0, merge_output)

    def test_explicit_ref_admits_absent_draft_active_chain(self) -> None:
        self.commit("draft")
        active = self.commit_reviewed_activation()

        result, output = self.explicit(self.base, active)

        self.assertEqual(result, 0, output)

    def test_ci_admits_same_chain_from_merge_base(self) -> None:
        self.commit("draft")
        active = self.commit_reviewed_activation()

        result, output = self.invoke("ci", base_ref=self.base, to_ref=active)

        self.assertEqual(result, 0, output)

    def test_same_status_body_change_is_a_valid_intermediate_event(self) -> None:
        self.commit("draft")
        self.commit("draft", "Reviewed policy with an intermediate revision.")
        active = self.commit_reviewed_activation()

        result, output = self.explicit(self.base, active)

        self.assertEqual(result, 0, output)

    def test_unchanged_large_context_is_charged_once_across_history(self) -> None:
        self.git.commit(
            ".agents/governance/other.md",
            self.document("draft", "Unchanged contextual evidence " + "x" * 105_000),
        )
        first = self.oid("HEAD")
        second = self.commit("draft")
        third = self.commit("in-review")
        cache = VALIDATOR._CumulativeHistoryCache(self.root, self.registry)
        with mock.patch.object(
            VALIDATOR, "CUMULATIVE_HISTORY_MAX_SNAPSHOT_WORK_BYTES", 1_200_000
        ):
            for commit in (first, second, third):
                snapshot, _ = cache._snapshot(commit)
                self.assertIn(PurePosixPath(".agents/governance/other.md"), snapshot)
        self.assertLessEqual(cache.snapshot_work_bytes, 1_200_000)

    def test_changed_large_context_still_exhausts_work_budget(self) -> None:
        other = ".agents/governance/other.md"
        self.git.commit(other, self.document("draft", "First context " + "x" * 105_000))
        first = self.oid("HEAD")
        self.git.commit(
            other, self.document("draft", "Changed context " + "y" * 105_000)
        )
        second = self.oid("HEAD")
        cache = VALIDATOR._CumulativeHistoryCache(self.root, self.registry)
        with mock.patch.object(
            VALIDATOR, "CUMULATIVE_HISTORY_MAX_SNAPSHOT_WORK_BYTES", 1_200_000
        ):
            cache._snapshot(first)
            with self.assertRaises(VALIDATOR._CumulativeHistoryBudgetExceeded):
                cache._snapshot(second)

    def test_registry_blob_change_reprojects_unchanged_document(self) -> None:
        first = self.commit("draft")
        cache = VALIDATOR._CumulativeHistoryCache(self.root, self.registry)
        path = PurePosixPath(self.path)
        self.assertEqual(cache._snapshot(first)[0][path].profile_id, "governance/rule")
        registry_path = "docs/99.templates/registry.json"
        registry_file = self.root / registry_path
        raw = json.loads(registry_file.read_text())
        next(p for p in raw["profiles"] if p["id"] == "governance/rule")[
            "path_pattern"
        ] = r"^\.agents/governance/other\.md$"
        registry_file.write_text(json.dumps(raw))
        self.git.run("add", "--", registry_path)
        self.git.run("commit", "--quiet", "-m", "change registry routing")
        second = self.oid("HEAD")
        self.assertEqual(
            VALIDATOR._tree_blob_oid(self.root, first, path),
            VALIDATOR._tree_blob_oid(self.root, second, path),
        )
        self.assertEqual(cache._snapshot(second)[0][path].profile_id, "unclassified")
        seed_documents, seed_texts = cache._snapshot(first)
        seeded = VALIDATOR._CumulativeHistoryCache(
            self.root,
            self.registry,
            seed_blobs=VALIDATOR._tree_blob_map(self.root, first),
            seed_documents=seed_documents,
            seed_texts=seed_texts,
            seed_registry_oid=VALIDATOR._tree_blob_oid(
                self.root, first, PurePosixPath(registry_path)
            ),
        )
        self.assertEqual(seeded._snapshot(second)[0][path].profile_id, "unclassified")

    def test_cross_registry_snapshots_share_raw_text_within_resident_cap(self) -> None:
        paths = (
            self.path,
            ".agents/governance/source.md",
            ".agents/governance/other.md",
            ".agents/governance/repeated.md",
        )
        for index, path in enumerate(paths):
            self.git.commit(
                path,
                self.document("draft", f"Context {index} " + "x" * 105_000),
            )
        first = self.oid("HEAD")
        cache = VALIDATOR._CumulativeHistoryCache(self.root, self.registry)
        first_documents, first_texts = cache._snapshot(first)
        registry_path = "docs/99.templates/registry.json"
        registry_file = self.root / registry_path
        raw = json.loads(registry_file.read_text())
        next(p for p in raw["profiles"] if p["id"] == "governance/rule")[
            "path_pattern"
        ] = r"^\.agents/governance/(?:cumulative-history|other|repeated)\.md$"
        registry_file.write_text(json.dumps(raw))
        self.git.run("add", "--", registry_path)
        self.git.run("commit", "--quiet", "-m", "change registry routing")
        second = self.oid("HEAD")
        with mock.patch.object(
            VALIDATOR, "CUMULATIVE_HISTORY_MAX_SNAPSHOT_BYTES", 2_800_000
        ):
            second_documents, second_texts = cache._snapshot(second)
        source = PurePosixPath(paths[1])
        self.assertEqual(first_documents[source].profile_id, "governance/rule")
        self.assertEqual(second_documents[source].profile_id, "unclassified")
        self.assertIs(first_texts[source], second_texts[source])
        self.assertEqual(len(cache.snapshots), 2)
        self.assertLess(cache.cached_snapshot_bytes, 2_800_000)
        self.assertGreater(cache.snapshot_work_bytes, cache.cached_snapshot_bytes)

    def test_opaque_sentinel_is_not_reused_as_raw_text(self) -> None:
        path = PurePosixPath(self.path)
        payload = self.document("draft")
        self.git.commit(path.as_posix(), payload)
        first = self.oid("HEAD")
        registry_path = "docs/99.templates/registry.json"
        registry_file = self.root / registry_path
        raw = json.loads(registry_file.read_text())
        next(p for p in raw["profiles"] if p["id"] == "governance/rule")[
            "path_pattern"
        ] = r"^\.agents/governance/other\.md$"
        registry_file.write_text(json.dumps(raw))
        self.git.run("add", "--", registry_path)
        self.git.run("commit", "--quiet", "-m", "change registry routing")
        second = self.oid("HEAD")
        original_opaque = VALIDATOR.is_opaque_evaluation_output

        def synthetic_opaque(registry, candidate):
            if candidate == path:
                profile = next(
                    p for p in registry.profiles if p.profile_id == "governance/rule"
                )
                return "cumulative-history" in profile.path_pattern
            return original_opaque(registry, candidate)

        with mock.patch.object(
            VALIDATOR, "is_opaque_evaluation_output", side_effect=synthetic_opaque
        ):
            cache = VALIDATOR._CumulativeHistoryCache(self.root, self.registry)
            first_documents, first_texts = cache._snapshot(first)
            self.assertEqual(first_texts[path], "")
            self.assertEqual(cache._snapshot(second)[1][path], payload.decode())
            seeded = VALIDATOR._CumulativeHistoryCache(
                self.root,
                self.registry,
                seed_blobs=VALIDATOR._tree_blob_map(self.root, first),
                seed_documents=first_documents,
                seed_texts=first_texts,
                seed_registry_oid=VALIDATOR._tree_blob_oid(
                    self.root, first, PurePosixPath(registry_path)
                ),
            )
            self.assertEqual(seeded._snapshot(second)[1][path], payload.decode())

    def test_union_over_path_limit_evicts_before_failing(self) -> None:
        count = VALIDATOR.CUMULATIVE_HISTORY_MAX_SNAPSHOT_PATHS
        old = {
            PurePosixPath(f"docs/old/{index}.md"): "a" * 40 for index in range(count)
        }
        new = dict(old)
        changed_path = next(iter(old))
        new[changed_path] = "b" * 40
        cache = VALIDATOR._CumulativeHistoryCache(self.root, self.registry)

        def bounded_size(_root, blobs):
            if len(blobs) > count:
                raise VALIDATOR._CumulativeHistoryBudgetExceeded
            return len(blobs)

        def synthetic_projection(_root, _registry, blobs, **_kwargs):
            return (
                {path: object() for path in blobs},
                {path: "synthetic" for path in blobs},
            )

        with (
            mock.patch.object(VALIDATOR, "_tree_blob_map", side_effect=(old, new)),
            mock.patch.object(VALIDATOR, "_tree_blob_oid", return_value=None),
            mock.patch.object(
                VALIDATOR, "_snapshot_blob_size", side_effect=bounded_size
            ),
            mock.patch.object(
                VALIDATOR, "_snapshot_projection", side_effect=synthetic_projection
            ),
            mock.patch.object(
                VALIDATOR, "CUMULATIVE_HISTORY_MAX_SNAPSHOT_BYTES", count
            ),
        ):
            cache._snapshot("first")
            cache._snapshot("second")
        self.assertEqual(tuple(cache.snapshots), ("second",))
        self.assertEqual(cache.cached_snapshot_bytes, count)

        over_limit = dict(old)
        over_limit[PurePosixPath("docs/old/extra.md")] = "c" * 40
        with mock.patch.object(VALIDATOR, "_tree_blob_map", return_value=over_limit):
            with self.assertRaises(VALIDATOR._CumulativeHistoryBudgetExceeded):
                VALIDATOR._CumulativeHistoryCache(self.root, self.registry)._snapshot(
                    "over-limit"
                )

    def test_seed_registry_identity_rejects_dirty_and_staged_registry(self) -> None:
        registry_path = "docs/99.templates/registry.json"
        original_oid = VALIDATOR._tree_blob_oid(
            self.root, self.base, PurePosixPath(registry_path)
        )
        self.assertEqual(
            VALIDATOR._matching_seed_registry_oid(self.root, self.base),
            original_oid,
        )
        registry_file = self.root / registry_path
        raw = json.loads(registry_file.read_text())
        next(p for p in raw["profiles"] if p["id"] == "governance/rule")[
            "path_pattern"
        ] = r"^\.agents/governance/other\.md$"
        registry_file.write_text(json.dumps(raw))
        self.assertIsNone(VALIDATOR._matching_seed_registry_oid(self.root, self.base))
        self.git.run("add", "--", registry_path)
        self.assertIsNone(VALIDATOR._matching_seed_registry_oid(self.root, self.base))
        registry_file.unlink()
        outside = self.root.parent / "external-registry.json"
        outside.write_bytes((self.seed_root / registry_path).read_bytes())
        registry_file.symlink_to(outside)
        self.assertIsNone(VALIDATOR._matching_seed_registry_oid(self.root, self.base))
        registry_file.unlink()
        registry_file.write_bytes(b"x" * (VALIDATOR.REGISTRY_MAX_BYTES + 1))
        self.assertIsNone(VALIDATOR._matching_seed_registry_oid(self.root, self.base))

    def test_committed_ref_blobs_ignore_dirty_checkout_and_index(self) -> None:
        self.commit("draft")
        active = self.commit_reviewed_activation()
        target = self.root / self.path
        target.write_bytes(self.document("retired"))
        self.git.run("add", "--", self.path)

        result, output = self.explicit(self.base, active)

        self.assertEqual(result, 0, output)

    def test_only_create_diagnostic_is_removed_for_a_proved_path(self) -> None:
        self.commit("draft")
        active = self.commit_reviewed_activation()
        path = PurePosixPath(self.path)
        create = LifecycleDiagnostic(
            "FAIL",
            "LIFECYCLE-CREATE",
            path,
            "governance/rule",
            "draft",
            "active",
            "explicit-ref",
            "",
        )
        duplicate = LifecycleDiagnostic(
            "FAIL",
            "LIFECYCLE-CREATE",
            path,
            "governance/rule",
            "draft",
            "active",
            "explicit-ref",
            "duplicate",
        )
        other = LifecycleDiagnostic(
            "FAIL",
            "LIFECYCLE-EVIDENCE",
            path,
            "governance/rule",
            "evidence",
            "missing",
            "explicit-ref",
            "missing",
        )

        actual = VALIDATOR._admit_cumulative_create_diagnostics(
            (create, duplicate, other),
            root=self.root,
            registry=self.registry,
            mode="explicit-ref",
            base_commit=self.base,
            proposed_commit=active,
            base_blobs={},
            proposed_blobs={path: VALIDATOR._tree_blob_oid(self.root, active, path)},
        )

        self.assertEqual(actual, (duplicate, other))

    def test_new_requirement_is_created_in_draft_only(self) -> None:
        path = "docs/01.requirements/0999-sample.md"

        def requirement(status: str) -> bytes:
            return (
                "---\n"
                'title: "Sample"\nversion: "0.1.0"\ntype: "sdlc/requirement"\n'
                f'status: "{status}"\nowner: "platform"\nupdated: "2026-11-14"\n'
                'artifact_id: "REQ-0999"\n---\n\n# Sample\n'
            ).encode()

        for status, refused in (
            ("draft", False),
            ("in-review", True),
            ("approved", True),
        ):
            with self.subTest(status=status):
                self.git.run("reset", "--hard", self.base)
                self.git.commit(path, requirement(status))
                _, output = self.explicit(self.base, self.oid("HEAD"))
                self.assertEqual("LIFECYCLE-CREATE" in output, refused, output)
                if refused:
                    self.assertIn("('draft',)", output)

    def test_direct_active_creation_remains_rejected(self) -> None:
        active = self.commit("active")

        result, output = self.explicit(self.base, active)

        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

    def test_requirement_transitions_follow_its_own_registry_domain(self) -> None:
        path = PurePosixPath("docs/01.requirements/0999-sample.md")
        for source, target, refused in (
            ("draft", "in-review", False),
            ("in-review", "draft", False),
            ("in-review", "approved", False),
            ("draft", "approved", True),
            ("approved", "draft", True),
        ):
            with self.subTest(source=source, target=target):
                base = VALIDATOR.LifecycleDocument(
                    path,
                    "sdlc/requirement",
                    source,
                    artifact_id="REQ-0999",
                    version="1.0.0",
                )
                proposed = VALIDATOR.LifecycleDocument(
                    path,
                    "sdlc/requirement",
                    target,
                    artifact_id="REQ-0999",
                    version="1.0.0",
                )
                findings = VALIDATOR.compare_lifecycle(
                    self.registry, {path: base}, {path: proposed}, base_mode="staged"
                )
                self.assertEqual(
                    [item.rule_id for item in findings],
                    ["LIFECYCLE-EDGE"] if refused else [],
                )

    def test_invalid_intermediate_edges_are_not_admitted(self) -> None:
        draft = self.commit("draft")
        retired = self.commit("retired")
        self.assertFalse(self.proved(self.base, retired))
        result, output = self.explicit(self.base, retired)
        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

        self.git.run("reset", "--hard", draft)
        self.commit_reviewed_activation()
        draft_again = self.commit("draft")
        self.assertFalse(self.proved(self.base, draft_again))

    def test_draft_to_active_without_review_remains_rejected(self) -> None:
        self.commit("draft")
        active = self.commit("active")

        result, output = self.explicit(self.base, active)

        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

    def test_deletion_recreation_and_exact_rename_are_not_admitted(self) -> None:
        self.commit("draft")
        self.git.run("rm", "--quiet", "--", self.path)
        self.git.run("commit", "--quiet", "-m", "delete")
        recreated = self.commit("active")
        self.assertFalse(self.proved(self.base, recreated))
        result, output = self.explicit(self.base, recreated)
        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

        self.git.run("reset", "--hard", self.base)
        source = ".agents/governance/source.md"
        self.git.commit(source, self.document("draft"))
        self.git.run("mv", source, self.path)
        self.git.run("commit", "--quiet", "-m", "rename")
        renamed = self.commit("active")
        self.assertFalse(self.proved(self.base, renamed))
        result, output = self.explicit(self.base, renamed)
        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

    def test_side_branch_merge_and_non_ancestral_refs_are_not_admitted(self) -> None:
        self.git.run("checkout", "--quiet", "-b", "side", self.base)
        self.commit("draft")
        side = self.oid("HEAD")
        self.git.run("checkout", "--quiet", self.primary_branch)
        self.git.commit(".agents/governance/other.md", self.document("draft"))
        self.git.run("merge", "--no-ff", "--no-edit", "side")
        merged = self.commit("active")
        self.assertFalse(self.proved(self.base, merged))
        self.assertFalse(self.proved(side, self.base))
        result, output = self.explicit(self.base, merged)
        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

    def test_malformed_missing_and_bounded_history_evidence_fails_closed(self) -> None:
        self.commit("draft")
        active = self.commit_reviewed_activation()
        with mock.patch.object(
            VALIDATOR, "_first_parent_history", return_value=("bad",)
        ):
            self.assertFalse(self.proved(self.base, active))
        with mock.patch.object(VALIDATOR, "CUMULATIVE_HISTORY_MAX_COMMITS", 1):
            self.assertFalse(self.proved(self.base, active))

    def test_staged_direct_active_creation_remains_rejected(self) -> None:
        self.git.commit(self.path, self.document("active"))
        self.git.run("reset", "--soft", "HEAD~1")

        result, output = self.invoke("staged")

        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

    def test_staged_merge_admits_only_exact_legal_side_parent_create(self) -> None:
        self.git.run("checkout", "--quiet", "-b", "side", self.base)
        self.commit("draft")
        self.commit_reviewed_activation()
        self.git.run("checkout", "--quiet", self.primary_branch)
        self.git.commit(".agents/governance/other.md", self.document("draft"))
        self.git.run("merge", "--no-commit", "--no-ff", "side")

        result, output = self.invoke("staged")
        self.assertEqual(result, 0, output)

        (self.root / self.path).write_bytes(self.document("active", "tampered"))
        self.git.run("add", "--", self.path)
        result, output = self.invoke("staged")
        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

    def test_staged_merge_admits_one_committed_merge_boundary(self) -> None:
        self.git.run("checkout", "--quiet", "-b", "side", self.base)
        self.commit("draft")
        self.commit_reviewed_activation()
        self.git.run("checkout", "--quiet", self.primary_branch)
        self.git.commit("notes/main.txt", b"unrelated main history")
        self.git.run("merge", "--no-ff", "--no-edit", "side")
        self.git.run("checkout", "--quiet", "-b", "feature", self.base)
        self.git.commit("notes/feature.txt", b"unrelated feature history")
        self.git.run("merge", "--no-commit", "--no-ff", self.primary_branch)

        result, output = self.invoke("staged")

        self.assertEqual(result, 0, output)

    def test_staged_merge_rejects_copied_document_without_distinct_identity(
        self,
    ) -> None:
        source = ".agents/governance/source.md"
        self.git.commit(source, self.document("draft"))
        self.base = self.oid("HEAD")
        self.git.run("checkout", "--quiet", "-b", "side", self.base)
        self.commit("draft")
        self.commit_reviewed_activation()
        self.git.run("checkout", "--quiet", self.primary_branch)
        self.git.commit("notes/feature.txt", b"unrelated feature history")
        self.git.run("merge", "--no-commit", "--no-ff", "side")

        result, output = self.invoke("staged")

        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

    def test_staged_merge_rejects_missing_malformed_and_fake_parent(self) -> None:
        self.git.run("checkout", "--quiet", "-b", "fake", self.base)
        fake = self.commit("active")
        self.git.run("checkout", "--quiet", "-b", "side", self.base)
        self.commit("draft")
        self.commit_reviewed_activation()
        self.git.run("checkout", "--quiet", self.primary_branch)
        self.git.commit(".agents/governance/other.md", self.document("draft"))
        self.git.run("merge", "--no-commit", "--no-ff", "side")
        merge_path = Path(
            self.git.run(
                "rev-parse", "--path-format=absolute", "--git-path", "MERGE_HEAD"
            )
            .decode()
            .strip()
        )
        actual = merge_path.read_bytes()
        for payload in (b"bad\n", actual + actual, fake.encode() + b"\n"):
            with self.subTest(payload=payload):
                merge_path.write_bytes(payload)
                result, output = self.invoke("staged")
                self.assertNotEqual(result, 0, output)
                self.assertIn("LIFECYCLE-CREATE", output)
        merge_path.unlink()
        result, output = self.invoke("staged")
        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

    def test_staged_merge_rejects_illegal_or_unavailable_side_history(self) -> None:
        self.git.run("checkout", "--quiet", "-b", "side", self.base)
        self.commit("draft")
        self.commit("retired")
        self.git.run("checkout", "--quiet", self.primary_branch)
        self.git.commit(".agents/governance/other.md", self.document("draft"))
        self.git.run("merge", "--no-commit", "--no-ff", "side")

        result, output = self.invoke("staged")
        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)
        with mock.patch.object(
            VALIDATOR,
            "_first_parent_history",
            side_effect=VALIDATOR.InvocationError("no history"),
        ):
            result, output = self.invoke("staged")
        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

    def test_staged_copy_signal_requires_distinct_canonical_unique_identity(
        self,
    ) -> None:
        source = PurePosixPath("docs/03.specs/0095-closed-package-retention/plan.md")
        target = PurePosixPath(
            "docs/03.specs/0099-workspace-engineering-research-refresh/plan.md"
        )
        source_document = VALIDATOR.LifecycleDocument(
            source, "sdlc/plan", "draft", artifact_id="SPEC-0095-PLAN-0001"
        )
        target_document = VALIDATOR.LifecycleDocument(
            target, "sdlc/plan", "draft", artifact_id="SPEC-0099-PLAN-0001"
        )
        raw = (
            b"C007\0"
            + source.as_posix().encode()
            + b"\0"
            + target.as_posix().encode()
            + b"\0"
        )
        cache = mock.Mock()
        cache.registry = self.registry
        cache._snapshot.side_effect = [
            ({source: source_document}, {}),
            ({target: target_document}, {}),
        ]
        with (
            mock.patch.object(VALIDATOR, "_run_git", return_value=raw),
            mock.patch.object(VALIDATOR, "_tree_blob_oid", return_value="a" * 40),
        ):
            self.assertFalse(
                VALIDATOR._history_rename_or_copy_into_path(
                    self.root,
                    self.base,
                    self.base,
                    target,
                    target_document=target_document,
                    cache=cache,
                )
            )
            for source_id, proposed in (
                (None, {target: target_document}),
                (target_document.artifact_id, {target: target_document}),
                (
                    source_document.artifact_id,
                    {target: target_document, source: target_document},
                ),
            ):
                with self.subTest(source_id=source_id, proposed=len(proposed)):
                    candidate = VALIDATOR.LifecycleDocument(
                        source, "sdlc/plan", "draft", artifact_id=source_id
                    )
                    cache._snapshot.side_effect = [
                        ({source: candidate}, {}),
                        (proposed, {}),
                    ]
                    self.assertTrue(
                        VALIDATOR._history_rename_or_copy_into_path(
                            self.root,
                            self.base,
                            self.base,
                            target,
                            target_document=target_document,
                            cache=cache,
                        )
                    )
            duplicate_source = PurePosixPath(
                "docs/03.specs/0095-closed-package-retention/spec.md"
            )
            wrong_profile = VALIDATOR.LifecycleDocument(
                source, "sdlc/spec", "draft", artifact_id=source_document.artifact_id
            )
            for base_documents in (
                {source: source_document, duplicate_source: source_document},
                {source: wrong_profile},
            ):
                cache._snapshot.side_effect = [
                    (base_documents, {}),
                    ({target: target_document}, {}),
                ]
                self.assertTrue(
                    VALIDATOR._history_rename_or_copy_into_path(
                        self.root,
                        self.base,
                        self.base,
                        target,
                        target_document=target_document,
                        cache=cache,
                    )
                )
            cache._snapshot.side_effect = [
                ({source: source_document}, {}),
                ({target: target_document}, {}),
            ]
            with mock.patch.object(
                VALIDATOR, "_run_git", return_value=raw.replace(b"C007", b"R007")
            ):
                self.assertTrue(
                    VALIDATOR._history_rename_or_copy_into_path(
                        self.root,
                        self.base,
                        self.base,
                        target,
                        target_document=target_document,
                        cache=cache,
                    )
                )

    def test_staged_seed_reuses_exact_blob_and_reparses_changed_blobs(
        self,
    ) -> None:
        draft = self.commit("draft")
        blobs = VALIDATOR._tree_blob_map(self.root, draft)
        documents, texts = VALIDATOR._snapshot_projection(
            self.root, self.registry, blobs
        )
        seed = dict(
            seed_blobs=blobs,
            seed_documents=documents,
            seed_texts=texts,
            seed_registry_oid=VALIDATOR._tree_blob_oid(
                self.root,
                draft,
                PurePosixPath("docs/99.templates/registry.json"),
            ),
        )
        cache = VALIDATOR._CumulativeHistoryCache(self.root, self.registry, **seed)
        with mock.patch.object(
            VALIDATOR, "_snapshot_projection", wraps=VALIDATOR._snapshot_projection
        ) as project:
            self.assertEqual(
                cache._snapshot(draft)[0][PurePosixPath(self.path)].status, "draft"
            )
            self.assertEqual(len(project.call_args.args[2]), 0)
            active = self.commit_reviewed_activation()
            self.assertEqual(
                cache._snapshot(active)[0][PurePosixPath(self.path)].status, "active"
            )
            self.assertEqual(len(project.call_args.args[2]), 1)

    def test_rename_rewrite_and_copy_into_target_remain_rejected(self) -> None:
        source = "notes/source.txt"
        self.git.commit(source, b"x" * 20_000)
        (self.root / self.path).parent.mkdir(parents=True, exist_ok=True)
        self.git.run("mv", source, self.path)
        self.git.commit(self.path, self.document("draft", "y" * 300))
        renamed = self.commit_reviewed_activation()
        result, output = self.explicit(self.base, renamed)
        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

        self.git.run("reset", "--hard", self.base)
        source = ".agents/governance/source.md"
        source_body = "\n".join(f"source-{index}" for index in range(100))
        target_body = "\n".join(
            f"source-{index}" if index < 40 else f"target-{index}"
            for index in range(100)
        )
        source_commit = self.commit_path(source, "draft", source_body)
        (self.root / self.path).write_bytes((self.root / source).read_bytes())
        (self.root / self.path).write_bytes(self.document("draft", target_body))
        self.git.run("add", "--", self.path)
        self.git.run("commit", "--quiet", "-m", "copy")
        copy_commit = self.oid("HEAD")
        self.assertIn(
            b"C",
            self.git.run(
                "diff",
                "--find-copies=1%",
                "--find-copies-harder",
                "--name-status",
                "-z",
                source_commit,
                copy_commit,
            ),
        )
        self.assertTrue(
            VALIDATOR._history_rename_or_copy_into_path(
                self.root, source_commit, copy_commit, PurePosixPath(self.path)
            )
        )
        copied = self.commit_reviewed_activation()
        self.assertFalse(self.proved(self.base, copied))
        result, output = self.explicit(self.base, copied)
        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

        self.git.run("reset", "--hard", self.base)
        self.git.commit("notes/unchanged-source.bin", b"\0" * 20_000)
        self.commit("draft")
        independent = self.commit_reviewed_activation()
        result, output = self.explicit(self.base, independent)
        self.assertEqual(result, 0, output)

    def test_missing_evidence_type_change_and_profile_change_retain_create(
        self,
    ) -> None:
        self.commit("draft")
        active = self.commit_reviewed_activation()
        missing = LifecycleDiagnostic(
            "FAIL",
            "LIFECYCLE-EVIDENCE",
            PurePosixPath(self.path),
            "governance/rule",
            "evidence",
            "missing",
            "explicit-ref",
            "missing",
        )
        with mock.patch.object(
            VALIDATOR, "_history_event_diagnostics", return_value=(missing,)
        ):
            result, output = self.explicit(self.base, active)
        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

        self.git.run("reset", "--hard", self.base)
        self.commit("draft")
        target = self.root / self.path
        target.unlink()
        target.symlink_to("non-regular-history-target")
        self.git.run("add", "--", self.path)
        self.git.run("commit", "--quiet", "-m", "type change")
        target.unlink()
        typed = self.commit("active")
        result, output = self.explicit(self.base, typed)
        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

        self.git.run("reset", "--hard", self.base)
        self.commit("draft")
        mismatched = self.document("draft").replace(
            b'type: "governance/rule"',
            b'type: "product/architecture-description"',
        )
        self.git.commit(self.path, mismatched)
        active = self.commit_reviewed_activation()
        result, output = self.explicit(self.base, active)
        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

    def test_base_side_removed_profile_type_reads_under_the_classified_profile(
        self,
    ) -> None:
        removed = self.document("draft").replace(
            b'type: "governance/rule"', b'type: "governance/removed"'
        )
        # The base was valid when committed under a profile the change removes.
        self.git.commit(self.path, removed)
        base = self.oid("HEAD")
        proposed = self.commit("draft", "changed content " + "y" * 4_096)
        result, output = self.explicit(base, proposed)
        self.assertEqual(result, 0, output)

        # Only the proposed side keeps the unknown-type issue.
        self.git.commit(self.path, removed.replace(b"unique", b"other"))
        unknown = self.oid("HEAD")
        result, output = self.explicit(base, unknown)
        self.assertNotEqual(result, 0, output)
        self.assertIn("frontmatter type is unknown", output)

        self.git.run("reset", "--hard", self.base)
        self.git.commit(self.path, removed)
        result, output = self.explicit(self.base, self.oid("HEAD"))
        self.assertNotEqual(result, 0, output)
        self.assertIn("frontmatter type is unknown", output)

    def test_aggregate_candidate_budget_fails_closed_before_proof_work(self) -> None:
        second = ".agents/governance/cumulative-history-second.md"
        self.commit_path(self.path, "draft")
        self.commit_path(second, "draft")
        self.commit_reviewed_activation(self.path)
        active = self.commit_reviewed_activation(second)
        candidates = (
            LifecycleDiagnostic(
                "FAIL",
                "LIFECYCLE-CREATE",
                PurePosixPath(self.path),
                "governance/rule",
                "draft",
                "active",
                "explicit-ref",
                "",
            ),
            LifecycleDiagnostic(
                "FAIL",
                "LIFECYCLE-CREATE",
                PurePosixPath(second),
                "governance/rule",
                "draft",
                "active",
                "explicit-ref",
                "",
            ),
        )
        blobs = {
            PurePosixPath(self.path): VALIDATOR._tree_blob_oid(
                self.root, active, PurePosixPath(self.path)
            ),
            PurePosixPath(second): VALIDATOR._tree_blob_oid(
                self.root, active, PurePosixPath(second)
            ),
        }
        with (
            mock.patch.object(VALIDATOR, "CUMULATIVE_HISTORY_MAX_CANDIDATES", 1),
            mock.patch.object(
                VALIDATOR, "_first_parent_history", side_effect=AssertionError
            ) as history,
            mock.patch.object(
                VALIDATOR,
                "_history_proves_cumulative_create",
                side_effect=AssertionError,
            ) as proof,
        ):
            actual = VALIDATOR._admit_cumulative_create_diagnostics(
                candidates,
                root=self.root,
                registry=self.registry,
                mode="explicit-ref",
                base_commit=self.base,
                proposed_commit=active,
                base_blobs={},
                proposed_blobs=blobs,
            )
        self.assertEqual(actual, candidates)
        history.assert_not_called()
        proof.assert_not_called()

        with (
            mock.patch.object(VALIDATOR, "CUMULATIVE_HISTORY_MAX_CANDIDATES", 2),
            mock.patch.object(VALIDATOR, "CUMULATIVE_HISTORY_MAX_CANDIDATE_EVENTS", 1),
            mock.patch.object(
                VALIDATOR,
                "_first_parent_history",
                wraps=VALIDATOR._first_parent_history,
            ) as history,
            mock.patch.object(
                VALIDATOR, "_tree_blob_map", wraps=VALIDATOR._tree_blob_map
            ) as snapshots,
            mock.patch.object(
                VALIDATOR,
                "_history_proves_cumulative_create",
                side_effect=AssertionError,
            ) as proof,
        ):
            actual = VALIDATOR._admit_cumulative_create_diagnostics(
                candidates,
                root=self.root,
                registry=self.registry,
                mode="explicit-ref",
                base_commit=self.base,
                proposed_commit=active,
                base_blobs={},
                proposed_blobs=blobs,
            )
        self.assertEqual(actual, candidates)
        history.assert_called_once_with(self.root, self.base, active)
        snapshots.assert_not_called()
        proof.assert_not_called()

        cache = VALIDATOR._CumulativeHistoryCache(self.root, self.registry)
        with mock.patch.object(VALIDATOR, "CUMULATIVE_HISTORY_CACHE_MAX_SNAPSHOTS", 1):
            cache._snapshot(self.base)
            cache._snapshot(active)
        self.assertEqual(len(cache.snapshots), 1)

        with (
            mock.patch.object(
                VALIDATOR, "CUMULATIVE_HISTORY_MAX_SNAPSHOT_WORK_BYTES", 1
            ),
            mock.patch.object(
                VALIDATOR, "_snapshot_projection", side_effect=AssertionError
            ) as projection,
        ):
            actual = VALIDATOR._admit_cumulative_create_diagnostics(
                candidates,
                root=self.root,
                registry=self.registry,
                mode="explicit-ref",
                base_commit=self.base,
                proposed_commit=active,
                base_blobs={},
                proposed_blobs=blobs,
            )
        self.assertEqual(actual, candidates)
        projection.assert_not_called()

        repeated = {
            PurePosixPath(self.path): blobs[PurePosixPath(self.path)],
            PurePosixPath(".agents/governance/repeated.md"): blobs[
                PurePosixPath(self.path)
            ],
        }
        cache = VALIDATOR._CumulativeHistoryCache(self.root, self.registry)
        with (
            mock.patch.object(VALIDATOR, "CUMULATIVE_HISTORY_MAX_SNAPSHOT_PATHS", 1),
            mock.patch.object(VALIDATOR, "_tree_blob_map", return_value=repeated),
            mock.patch.object(
                VALIDATOR, "_run_git", side_effect=AssertionError
            ) as batch,
            mock.patch.object(
                VALIDATOR, "_snapshot_projection", side_effect=AssertionError
            ) as projection,
            self.assertRaises(VALIDATOR._CumulativeHistoryBudgetExceeded),
        ):
            cache._snapshot(self.base)
        batch.assert_not_called()
        projection.assert_not_called()

        with (
            mock.patch.object(VALIDATOR, "CUMULATIVE_HISTORY_MAX_SNAPSHOT_PATHS", 1),
            mock.patch.object(
                VALIDATOR, "_snapshot_projection", side_effect=AssertionError
            ) as projection,
        ):
            actual = VALIDATOR._admit_cumulative_create_diagnostics(
                candidates,
                root=self.root,
                registry=self.registry,
                mode="explicit-ref",
                base_commit=self.base,
                proposed_commit=active,
                base_blobs={},
                proposed_blobs=blobs,
            )
        self.assertEqual(actual, candidates)
        projection.assert_not_called()

        with (
            mock.patch.object(VALIDATOR, "_run_git", return_value=b"malformed\n"),
            self.assertRaises(VALIDATOR._CumulativeHistoryBudgetExceeded),
        ):
            VALIDATOR._snapshot_blob_size(
                self.root,
                {PurePosixPath(self.path): blobs[PurePosixPath(self.path)]},
            )

        with mock.patch.object(
            VALIDATOR,
            "_history_proves_cumulative_create",
            side_effect=(True, VALIDATOR._CumulativeHistoryBudgetExceeded()),
        ):
            actual = VALIDATOR._admit_cumulative_create_diagnostics(
                candidates,
                root=self.root,
                registry=self.registry,
                mode="explicit-ref",
                base_commit=self.base,
                proposed_commit=active,
                base_blobs={},
                proposed_blobs=blobs,
            )
        self.assertEqual(actual, candidates)


class RegistryBlobBudgetTest(unittest.TestCase):
    """The registry has its own byte budget; a document blob keeps the smaller one."""

    def test_a_registry_larger_than_a_document_is_read_with_its_own_budget(
        self,
    ) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="registry-budget-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name) / "repository"
        root.mkdir()
        git = GitFixture(root)
        padding = " " * (VALIDATOR.DOCUMENT_BLOB_MAX_BYTES + 1)
        raw = json.dumps({"schema_version": "1.0.0", "padding": padding}).encode()
        oid = git.run("hash-object", "-w", "--stdin", input_bytes=raw).decode().strip()
        with self.assertRaises(VALIDATOR.InvocationError):
            VALIDATOR._blob_bytes(root, oid)
        self.assertEqual(VALIDATOR._registry_blob(root, oid)["padding"], padding)


class RegistryHistoryHeadingTest(unittest.TestCase):
    """The replay reads only the current MAJOR; a blob of an
    older generation is classified with the current registry, and no H2 list is
    built for any registry."""

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="registry-history-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / "repository"
        self.root.mkdir()
        self.git = GitFixture(self.root)
        self.current = load_registry(ROOT)

    def registry_at(self, schema_version: object) -> object:
        raw = json.loads((ROOT / "docs/99.templates/registry.json").read_text())
        raw["schema_version"] = schema_version
        for profile in raw["profiles"]:
            profile["sections"] = {"required": [], "optional": [], "forbidden": []}
            if profile["id"] == "governance/provider":
                profile.pop("document_role")
                profile["sections"]["required"] = ["Overview", "Scope"]
        commit, _ = self.git.commit(
            "docs/99.templates/registry.json", json.dumps(raw).encode()
        )
        cache = VALIDATOR._CumulativeHistoryCache(self.root, self.current)
        return cache.registry_at(commit)

    def listed(self, registry: object) -> tuple[str, ...]:
        profile = next(
            item
            for item in registry.profiles
            if item.profile_id == "governance/provider"
        )
        return heading_contract(profile).required

    def test_an_older_generation_falls_back_to_the_current_registry(self) -> None:
        for value in (10, f"{AUTHORITY.REGISTRY_MAJOR - 1}.0.0"):
            with self.subTest(schema_version=value):
                self.assertIs(self.registry_at(value), self.current)

    def test_a_registry_of_the_current_major_builds_no_list(self) -> None:
        result = self.registry_at(f"{AUTHORITY.REGISTRY_MAJOR}.0.0")
        self.assertIsNot(result, self.current)
        self.assertEqual(self.listed(result), ())


class RelocationGuardTest(unittest.TestCase):
    """Q07 review findings: the relocation helpers stay narrow."""

    def test_a_folder_maps_only_when_every_base_file_moved_with_it(self) -> None:
        old = PurePosixPath("docs/x/descriptions/0001-a.md")
        new = PurePosixPath("docs/x/01.descriptions/0001-a.md")
        sibling = PurePosixPath("docs/x/descriptions/0002-b.md")
        whole = VALIDATOR._relocated_folders(
            {old: new, sibling: new.parent / sibling.name},
            frozenset({old, sibling}),
        )
        self.assertEqual(
            whole[PurePosixPath("docs/x/descriptions")],
            PurePosixPath("docs/x/01.descriptions"),
        )
        partial = VALIDATOR._relocated_folders({old: new}, frozenset({old, sibling}))
        self.assertNotIn(PurePosixPath("docs/x/descriptions"), partial)

    def test_a_split_half_inherits_only_a_registered_original(self) -> None:
        original = PurePosixPath("docs/w/safety.md")
        half = PurePosixPath(".agents/safety.md")

        def registry(*records):
            return {"policy_rule_ids": {"codes": list(records)}}

        proposed = registry(
            {"path": original.as_posix(), "code": "SAFE", "rules": ["SAFE-R001"]},
            {"path": half.as_posix(), "code": "SAFE", "rules": ["SAFE-R002"]},
        )
        base = registry({"path": original.as_posix(), "code": "SAFE"})
        rules = {original: frozenset({"SAFE-R001", "SAFE-R002"})}
        blobs = {original: "oid"}

        def origins(base_blob, base_rules=rules):
            return VALIDATOR._split_origins(
                proposed,
                blobs,
                base_blob,
                lambda path: base_rules.get(path, frozenset()),
            )

        self.assertEqual(origins(base), {half: original})
        self.assertEqual(origins(None), {})
        self.assertEqual(origins(registry()), {})
        self.assertEqual(origins(base, {original: frozenset({"SAFE-R001"})}), {})

    def test_an_id_less_pair_needs_the_same_file_name(self) -> None:
        registry = load_registry(ROOT)
        old = PurePosixPath(".agents/governance/agent-execution.md")
        same = PurePosixPath("docs/00.workspace/03.process/0001-sdlc.md")
        found = VALIDATOR._relocations(
            ((PurePosixPath(".agents/governance/sdlc.md"), same), (old, same)),
            registry,
            registry,
        )
        self.assertNotIn(old, found)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
