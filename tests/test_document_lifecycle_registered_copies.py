"""Admission of registered Task and ADR copies across committed history."""

from __future__ import annotations

import json
import unittest
from pathlib import PurePosixPath
from unittest import mock

from tests.lifecycle_history_support import LifecycleHistoryTestCase, VALIDATOR


class RegisteredCopyHistoryTest(LifecycleHistoryTestCase):
    def test_real_registered_task_template_first_draft_copy_is_admitted(self) -> None:
        target = PurePosixPath(
            "docs/03.specs/9999-template-history/01.tasks/tsk-0001-copy.md"
        )
        self.git.commit(target.as_posix(), self.registered_task_document())
        created = self.oid("HEAD")
        records = self.git.run(
            "diff",
            "--name-status",
            "-z",
            "--find-copies=1%",
            "--find-copies-harder",
            "-l0",
            self.base,
            created,
            "--",
        ).split(b"\0")
        destination = records.index(target.as_posix().encode())
        self.assertTrue(records[destination - 2].startswith(b"C"))
        self.assertEqual(
            records[destination - 1],
            b"docs/99.templates/02.templates/03.specs/task.template.md",
        )
        cache = VALIDATOR._CumulativeHistoryCache(self.root, self.registry)
        document = cache._snapshot(created)[0][target]
        self.assertIsNone(document.state_issue)
        self.assertFalse(
            VALIDATOR._history_rename_or_copy_into_path(
                self.root,
                self.base,
                created,
                target,
                target_document=document,
                cache=cache,
            )
        )

    def test_registered_task_first_in_progress_copy_then_completed(self) -> None:
        package = "docs/03.specs/9999-template-history"
        self.registered_task_history()
        approved_parents = self.base
        target = PurePosixPath(f"{package}/01.tasks/tsk-0001-copy.md")
        self.git.run("reset", "--hard", approved_parents)
        self.git.commit(target.as_posix(), self.registered_task_document("in-progress"))
        first = self.oid("HEAD")
        records = self.git.run(
            "diff",
            "--name-status",
            "-z",
            "--find-copies=1%",
            "--find-copies-harder",
            "-l0",
            approved_parents,
            first,
            "--",
        ).split(b"\0")
        destination = records.index(target.as_posix().encode())
        self.assertTrue(records[destination - 2].startswith(b"C"))
        self.assertEqual(
            records[destination - 1],
            b"docs/99.templates/02.templates/03.specs/task.template.md",
        )
        self.git.commit(target.as_posix(), self.registered_task_document("completed"))
        completed = self.oid("HEAD")
        for mode in ("ci", "explicit-ref"):
            with self.subTest(mode=mode):
                result, output = (
                    self.invoke(mode, base_ref=approved_parents, to_ref=completed)
                    if mode == "ci"
                    else self.explicit(approved_parents, completed)
                )
                self.assertEqual(result, 0, output)

    def adr_document(self, artifact_id: str, *, status: str = "proposed") -> bytes:
        template = (
            self.root
            / "docs/99.templates/02.templates/02.architecture/product-architecture-decision.template.md"
        ).read_text()
        text = (
            template.replace("{{TITLE}}", "Synthetic decision")
            .replace("{{OWNER}}", "platform")
            .replace("{{UPDATED}}", "2026-11-11")
            .replace("{{ARTIFACT_ID}}", artifact_id)
            .replace("{{PREDECESSOR_ADR_ID}}", "N/A")
            .replace("{{SUBJECT}}", "hy-home.k8s")
            .replace("{{CREATED}}", "2026-11-11")
            .replace("{{AFFECTED_SPEC_LINK}}", "N/A")
        )
        return text.replace('status: "proposed"', f'status: "{status}"', 1).encode()

    def test_a_move_into_another_profile_folder_stays_refused(self) -> None:
        # DOCLIFE-R023: a relocation keeps its profile, name and ID. Since A02B the
        # workspace decision folder has its own profile, so moving an accepted
        # product ADR there is a new document under another profile, whatever
        # its file name.
        source = PurePosixPath("docs/02.architecture/02.decisions/0998-source.md")
        moved = PurePosixPath(
            "docs/00.workspace/02.architecture/02.decisions/0998-source.md"
        )
        renamed = PurePosixPath(
            "docs/00.workspace/02.architecture/02.decisions/0998-other.md"
        )
        self.git.commit(
            source.as_posix(), self.adr_document("PROD-ADR-0998", status="accepted")
        )
        self.base = self.oid("HEAD")
        for target, admitted in ((moved, False), (renamed, False)):
            with self.subTest(target=target.as_posix()):
                self.git.run("reset", "--hard", self.base)
                (self.root / target).parent.mkdir(parents=True, exist_ok=True)
                self.git.run("mv", source.as_posix(), target.as_posix())
                self.git.run("commit", "--quiet", "-m", "move ADR")
                result, output = self.explicit(self.base, self.oid("HEAD"))
                if admitted:
                    self.assertEqual(result, 0, output)
                else:
                    self.assertNotEqual(result, 0, output)
                    self.assertIn("LIFECYCLE-RENAME", output)

    def test_rejected_adr_cannot_remain_in_the_candidate(self) -> None:
        target = PurePosixPath("docs/02.architecture/02.decisions/0999-target.md")
        self.git.commit(target.as_posix(), self.adr_document("PROD-ADR-0999"))
        proposed_commit = self.oid("HEAD")
        (self.root / target).write_bytes(
            self.adr_document("PROD-ADR-0999", status="rejected")
        )
        self.git.run("add", "--", target.as_posix())

        for mode in ("staged", "strict"):
            with self.subTest(mode=mode):
                result, output = self.invoke(mode, include_path=target.as_posix())
                self.assertEqual(result, 1, output)
                self.assertIn(f"LIFECYCLE-ADR-RETAINED {target}", output)
        self.assertIn("authorized rejection removes the ADR", output)
        self.assertNotIn("Archived Lineage", output)

        self.git.run("commit", "--quiet", "-m", "historical ADR rejection")
        rejected_commit = self.oid("HEAD")
        result, output = self.explicit(proposed_commit, rejected_commit)
        self.assertEqual(result, 1, output)
        self.assertIn(f"LIFECYCLE-ADR-RETAINED {target}", output)

        self.git.run("rm", "--", target.as_posix())
        result, output = self.invoke("staged")
        self.assertEqual(result, 0, output)

    def test_distinct_adr_authoring_copies_admit_proposed_then_accepted(self) -> None:
        source = PurePosixPath("docs/02.architecture/02.decisions/0998-source.md")
        target = PurePosixPath("docs/02.architecture/02.decisions/0999-target.md")
        self.git.commit(source.as_posix(), self.adr_document("PROD-ADR-0998"))
        self.base = self.oid("HEAD")
        for scale in ("high", "low"):
            with self.subTest(scale=scale):
                self.git.run("reset", "--hard", self.base)
                target_text = self.adr_document("PROD-ADR-0999").decode()
                if scale == "low":
                    target_text = target_text.replace(
                        "## Decision\n\n",
                        "## Decision\n\n" + "Different decision. " * 600 + "\n\n",
                    )
                self.git.commit(target.as_posix(), target_text.encode())
                proposed = self.oid("HEAD")
                records = self.git.run(
                    "diff",
                    "--name-status",
                    "-z",
                    "--find-copies=1%",
                    "--find-copies-harder",
                    "-l0",
                    self.base,
                    proposed,
                    "--",
                ).split(b"\0")
                destination = records.index(target.as_posix().encode())
                self.assertTrue(records[destination - 2].startswith(b"C"))
                self.assertEqual(records[destination - 1], source.as_posix().encode())
                self.git.commit(
                    target.as_posix(),
                    target_text.replace(
                        'status: "proposed"', 'status: "accepted"', 1
                    ).encode(),
                )
                accepted = self.oid("HEAD")
                for mode in ("ci", "explicit-ref"):
                    result, output = (
                        self.invoke(mode, base_ref=self.base, to_ref=accepted)
                        if mode == "ci"
                        else self.explicit(self.base, accepted)
                    )
                    self.assertEqual(result, 0, output)

    def test_adr_authoring_copy_rejects_invalid_identity_and_provenance(self) -> None:
        source = PurePosixPath("docs/02.architecture/02.decisions/0998-source.md")
        target = PurePosixPath("docs/02.architecture/02.decisions/0999-target.md")
        self.git.commit(source.as_posix(), self.adr_document("PROD-ADR-0998"))
        self.base = self.oid("HEAD")
        for mutation in ("same-id", "source-mutated", "rename", "first-accepted"):
            with self.subTest(mutation=mutation):
                self.git.run("reset", "--hard", self.base)
                payload = self.adr_document(
                    "PROD-ADR-0998" if mutation == "same-id" else "PROD-ADR-0999",
                    status="accepted" if mutation == "first-accepted" else "proposed",
                )
                if mutation == "rename":
                    self.git.run("mv", source.as_posix(), target.as_posix())
                    (self.root / target).write_bytes(payload)
                    self.git.run("add", "--", target.as_posix())
                    self.git.run("commit", "--quiet", "-m", "renamed ADR")
                elif mutation == "source-mutated":
                    (self.root / source).write_bytes(
                        self.adr_document("PROD-ADR-0998")
                        + b"\nSource changed in same commit.\n"
                    )
                    (self.root / target).write_bytes(payload)
                    self.git.run("add", "--", source.as_posix(), target.as_posix())
                    self.git.run("commit", "--quiet", "-m", "changed source ADR")
                else:
                    self.git.commit(target.as_posix(), payload)
                if mutation != "first-accepted":
                    self.git.commit(
                        target.as_posix(),
                        payload.replace(
                            b'status: "proposed"', b'status: "accepted"', 1
                        ),
                    )
                created = self.oid("HEAD")
                result, output = self.explicit(self.base, created)
                self.assertNotEqual(result, 0, output)
                if mutation == "same-id":
                    self.assertIn("LIFECYCLE-IDENTITY-REUSE", output)
                else:
                    self.assertIn("LIFECYCLE-CREATE", output)

    def test_explicit_ref_refuses_a_new_document_below_the_namespace_maximum(
        self,
    ) -> None:
        owner = PurePosixPath("docs/02.architecture/02.decisions/0998-owner.md")
        target = PurePosixPath("docs/02.architecture/02.decisions/0997-target.md")
        self.git.commit(owner.as_posix(), self.adr_document("PROD-ADR-0998"))
        base = self.oid("HEAD")
        self.git.commit(target.as_posix(), self.adr_document("PROD-ADR-0997"))
        result, output = self.explicit(base, self.oid("HEAD"))
        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-IDENTITY-REUSE", output)
        self.git.run("reset", "--hard", base)
        self.git.commit(target.as_posix(), self.adr_document("PROD-ADR-0999"))
        result, output = self.explicit(base, self.oid("HEAD"))
        self.assertEqual(result, 0, output)

    def test_history_call_refuses_a_new_document_below_the_namespace_maximum(
        self,
    ) -> None:
        owner = PurePosixPath("docs/02.architecture/02.decisions/0998-owner.md")
        target = PurePosixPath("docs/02.architecture/02.decisions/0997-target.md")
        self.git.commit(owner.as_posix(), self.adr_document("PROD-ADR-0998"))
        base = self.oid("HEAD")
        self.git.commit(target.as_posix(), self.adr_document("PROD-ADR-0997"))
        commit = self.oid("HEAD")
        cache = VALIDATOR._CumulativeHistoryCache(self.root, self.registry)
        after = cache._snapshot(commit)[0][target]
        found = VALIDATOR._history_event_diagnostics(
            self.root, self.registry, target, base, commit, None, after, cache
        )
        self.assertEqual([item.rule_id for item in found], ["LIFECYCLE-IDENTITY-REUSE"])
        self.assertIn("base maximum", found[0].observed_transition)

    def test_ordinary_adr_edges_skip_full_context_but_supersession_keeps_it(
        self,
    ) -> None:
        target = PurePosixPath("docs/02.architecture/02.decisions/0999-target.md")
        self.git.commit(target.as_posix(), self.adr_document("PROD-ADR-0999"))
        proposed_commit = self.oid("HEAD")
        accepted = self.adr_document("PROD-ADR-0999", status="accepted")
        self.git.commit(target.as_posix(), accepted)
        accepted_commit = self.oid("HEAD")
        cache = VALIDATOR._CumulativeHistoryCache(self.root, self.registry)
        before = cache._snapshot(proposed_commit)[0][target]
        after = cache._snapshot(accepted_commit)[0][target]
        with mock.patch.object(
            cache,
            "evidence_context",
            side_effect=AssertionError("not ordinary ADR work"),
        ):
            self.assertEqual(
                VALIDATOR._history_event_diagnostics(
                    self.root,
                    self.registry,
                    target,
                    proposed_commit,
                    accepted_commit,
                    before,
                    after,
                    cache,
                ),
                (),
            )
            self.assertEqual(
                VALIDATOR._history_event_diagnostics(
                    self.root,
                    self.registry,
                    target,
                    self.base,
                    proposed_commit,
                    None,
                    before,
                    cache,
                ),
                (),
            )
        self.git.commit(
            target.as_posix(),
            accepted.replace(b'status: "accepted"', b'status: "superseded"', 1),
        )
        superseded_commit = self.oid("HEAD")
        terminal = cache._snapshot(superseded_commit)[0][target]
        with mock.patch.object(
            cache,
            "evidence_context",
            side_effect=AssertionError("terminal context required"),
        ):
            with self.assertRaisesRegex(AssertionError, "terminal context required"):
                VALIDATOR._history_event_diagnostics(
                    self.root,
                    self.registry,
                    target,
                    accepted_commit,
                    superseded_commit,
                    after,
                    terminal,
                    cache,
                )

    def test_registered_task_history_is_admitted_by_ci_and_explicit_ref(self) -> None:
        target, completed = self.registered_task_history()
        for mode in ("ci", "explicit-ref"):
            with self.subTest(mode=mode):
                result, output = (
                    self.invoke(mode, base_ref=self.base, to_ref=completed)
                    if mode == "ci"
                    else self.explicit(self.base, completed)
                )
                self.assertEqual(result, 0, output)
        self.assertTrue(
            VALIDATOR._history_proves_cumulative_create(
                self.root,
                self.registry,
                target,
                self.base,
                completed,
            )
        )

    def test_registered_task_history_is_admitted_by_real_staged_merge(self) -> None:
        self.git.run("checkout", "--quiet", "-b", "side", self.base)
        _, completed = self.registered_task_history()
        common = self.base
        self.git.run("checkout", "--quiet", self.primary_branch)
        self.git.run("merge", "--quiet", "--ff-only", common)
        self.git.commit(".agents/governance/other.md", self.document("draft"))
        self.git.run("merge", "--no-commit", "--no-ff", completed)
        result, output = self.invoke("staged")
        self.assertEqual(result, 0, output)

    def registered_task_boundary_parent(self, mutation, target, source, data):
        if mutation == "state":
            return self.registered_task_document("completed")
        if mutation == "identity":
            return data.replace(b"SPEC-9999-TSK-0001", b"SPEC-9999-TSK-0002")
        if mutation == "reused":
            self.git.commit(
                "docs/03.specs/9999-template-history/01.tasks/tsk-0002-other.md",
                data,
            )
        elif mutation == "existing-target":
            self.git.commit(target.as_posix(), data)
            return data + b"\nA later body maintenance event.\n"
        elif mutation == "missing-source":
            self.git.run("rm", "--", source.as_posix())
            self.git.run("commit", "--quiet", "-m", "missing template")
        elif mutation == "nonregular-source":
            (self.root / source).unlink()
            (self.root / source).symlink_to("plan.template.md")
            self.git.run("add", "--", source.as_posix())
            self.git.run("commit", "--quiet", "-m", "nonregular template")
        return data

    def registered_task_boundary_event(self, mutation, source, original, data):
        if mutation == "changed-source":
            (self.root / source).write_bytes(original + b"\nChanged form.\n")
            self.git.run("add", "--", source.as_posix())
        elif mutation == "binding":
            path = self.root / "docs/99.templates/registry.json"
            raw = json.loads(path.read_text())
            next(p for p in raw["profiles"] if p["id"] == "sdlc/task")[
                "template_source"
            ] = "docs/99.templates/02.templates/03.specs/plan.template.md"
            path.write_text(json.dumps(raw))
            self.git.run("add", "--", "docs/99.templates/registry.json")
        elif mutation == "proposed-duplicate":
            relative = "docs/03.specs/9999-template-history/01.tasks/tsk-0002-other.md"
            (self.root / relative).parent.mkdir(parents=True, exist_ok=True)
            (self.root / relative).write_bytes(data)
            self.git.run("add", "--", relative)

    def test_registered_task_template_boundary_rejects_invalid_inputs(self) -> None:
        target = PurePosixPath(
            "docs/03.specs/9999-template-history/01.tasks/tsk-0001-copy.md"
        )
        source = PurePosixPath(
            "docs/99.templates/02.templates/03.specs/task.template.md"
        )
        for mutation in (
            "state",
            "identity",
            "reused",
            "changed-source",
            "other-form",
            "binding",
            "missing-source",
            "nonregular-source",
            "existing-target",
            "proposed-duplicate",
        ):
            with self.subTest(mutation=mutation):
                self.setUp()
                registry = self.registry
                data = self.registered_task_document()
                original = (self.root / source).read_bytes()
                data = self.registered_task_boundary_parent(
                    mutation, target, source, data
                )
                self.base = self.oid("HEAD")
                self.registered_task_boundary_event(mutation, source, original, data)
                self.git.commit(target.as_posix(), data)
                created = self.oid("HEAD")
                cache = VALIDATOR._CumulativeHistoryCache(self.root, registry)
                before = cache._snapshot(self.base)[0]
                after = cache._snapshot(created)[0]
                candidate_source = (
                    PurePosixPath(
                        "docs/99.templates/02.templates/03.specs/plan.template.md"
                    )
                    if mutation == "other-form"
                    else source
                )
                arguments = (
                    self.root,
                    self.base,
                    created,
                    candidate_source,
                    target,
                    after[target],
                    cache,
                    before,
                    after,
                )
                if mutation == "nonregular-source":
                    with self.assertRaises(VALIDATOR.InvocationError):
                        VALIDATOR._history_registered_task_template_copy(*arguments)
                else:
                    self.assertFalse(
                        VALIDATOR._history_registered_task_template_copy(*arguments)
                    )

    def test_ordinary_canonical_task_copy_remains_rejected_by_ci(self) -> None:
        source = PurePosixPath("docs/03.specs/9998-source/01.tasks/tsk-0001-source.md")
        target = PurePosixPath(
            "docs/03.specs/9999-template-history/01.tasks/tsk-0001-copy.md"
        )
        data = self.registered_task_document()
        self.git.commit(source.as_posix(), data.replace(b"SPEC-9999", b"SPEC-9998"))
        self.base = self.oid("HEAD")
        self.git.commit(target.as_posix(), data)
        created = self.oid("HEAD")
        records = self.git.run(
            "diff",
            "--name-status",
            "-z",
            "--find-copies=1%",
            "--find-copies-harder",
            "-l0",
            self.base,
            created,
            "--",
        ).split(b"\0")
        destination = records.index(target.as_posix().encode())
        self.assertTrue(records[destination - 2].startswith(b"C"))
        self.assertEqual(records[destination - 1], source.as_posix().encode())
        # A ready first version is now a legal local initial state; a copied
        # terminal Task is still no creation history.
        self.git.commit(target.as_posix(), self.registered_task_document("completed"))
        completed_copy = self.oid("HEAD")
        self.assertFalse(
            VALIDATOR._history_proves_cumulative_create(
                self.root,
                self.registry,
                target,
                self.base,
                completed_copy,
            )
        )
        result, output = self.invoke("ci", base_ref=self.base, to_ref=completed_copy)
        self.assertNotEqual(result, 0, output)
        self.assertIn("LIFECYCLE-CREATE", output)

    def assert_registered_task_later_refusal(self, target, invalid_tip, invalid):
        if invalid == "edge":
            self.assertFalse(
                VALIDATOR._history_proves_cumulative_create(
                    self.root,
                    self.registry,
                    target,
                    self.base,
                    invalid_tip,
                )
            )
        else:
            result, output = self.invoke("ci", base_ref=self.base, to_ref=invalid_tip)
            self.assertNotEqual(result, 0, output)
            self.assertIn("TASK-TERMINAL-EVIDENCE", output)
            self.assertNotIn("LIFECYCLE-CREATE", output)

    def test_registered_template_admission_preserves_later_task_checks(self) -> None:
        for invalid in ("edge", "result"):
            with self.subTest(invalid=invalid):
                self.setUp()
                target, valid_tip = self.registered_task_history()
                valid_result, valid_output = self.invoke(
                    "ci",
                    base_ref=self.base,
                    to_ref=valid_tip,
                )
                self.assertEqual(valid_result, 0, valid_output)
                self.git.run("checkout", "--quiet", "-b", "illegal", self.base)
                for status in ("draft", "ready"):
                    self.git.commit(
                        target.as_posix(), self.registered_task_document(status)
                    )
                ready = self.oid("HEAD")
                self.assertTrue(
                    VALIDATOR._history_proves_cumulative_create(
                        self.root,
                        self.registry,
                        target,
                        self.base,
                        ready,
                    )
                )
                completed = self.registered_task_document("completed")
                if invalid == "result":
                    self.git.commit(
                        target.as_posix(),
                        self.registered_task_document("in-progress"),
                    )
                    invalid_result = completed.replace(
                        b"(../spec.md#criteria) | PASS |",
                        b"(../spec.md#criteria) | NOT_RUN |",
                    )
                    self.assertNotEqual(invalid_result, completed)
                    completed = invalid_result
                self.git.commit(target.as_posix(), completed)
                invalid_tip = self.oid("HEAD")
                self.assert_registered_task_later_refusal(target, invalid_tip, invalid)


if __name__ == "__main__":
    unittest.main()
