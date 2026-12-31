# Template Feedback of This Project

Owner: platform. Step 1 of [Template Feedback](../SKILL.md) sends the reader here for what
is special about this repository; the rest of the Skill is the same in every repository.
Name kinds of content here, never a secret or a private value.

| Question | Answer |
| --- | --- |
| Relation to the template | Not made from it. The document forms came from it, as the [forms README](../../../../docs/99.templates/README.md) states, which also names it. The operator decided on 2026-12-31 to align differences and not to convert. The report therefore starts with the day of the decision |
| Where to look | The files that the script lists. The same roles have other names here: `scripts/qa.py` and `scripts/validation/registry.json` for the check runner, `scripts/request_brief.py` and `scripts/provider_write_guard.py` for intake and the write guard |
| Where the evidence lies | Pull requests with their review evidence, commit messages, Tasks in `docs/03.specs/`, incident records in `docs/05.operations/04.incidents/` |
| What this project meets first | Hooks of three agent providers at once, long static checks on a busy host, several worktrees and sessions in one clone, and delivery through Argo CD |
| What to leave out | Kubernetes manifests, the host, the platform runbooks and choices of this repository alone |
| Public or private | This repository is public and the template is private. No text of the template or of its issues goes into a file, commit or pull request here. No secret, personal data, host name or internal address goes into an issue |
| Delivery of the note and the test | A branch and a pull request as for every change; the operator approves the merge. The check `template-feedback-regressions` runs the test in `qa.py quick` and in the pull request profile, not in the commit hook |
| Differences from the common edition | Only the header of `SKILL.md`: `disable-model-invocation: true`, which every Skill here carries, and the status `draft`, in which a new document starts here. Keep both when a newer edition replaces the files |
| Providers | Claude and Codex print the notice at the start of a session. Codex runs the hook only after the user trusts it in `/hooks`. Antigravity has no notice |

Approvals and data follow
[approval and safety](../../../../docs/00.workspace/04.quality/0002-approval-and-safety.md) and
the [Git policy](../../../../docs/00.workspace/03.process/0004-git.md).
