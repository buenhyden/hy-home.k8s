# Template Feedback of This Project

Owner: platform. Step 1 of [Template Feedback](../SKILL.md) sends the reader here for what
is special about this repository; the rest of the Skill is the same in every repository.
Name kinds of content here, never a secret or a private value.

| Question | Answer |
| --- | --- |
| Relation to the template | Not made from it. The document forms came from it, as the [forms README](../../../../docs/99.templates/README.md) states. The operator names the target when a report is due; a name found in a file does not decide it. The operator decided on 2026-12-31 to align differences and not to convert. The report therefore starts with the day of the decision. The first report of that day drew on the work at hand; the older history is looked through only when the operator asks for it |
| Where to look | The files that the script lists. The same roles have other names here: `scripts/qa.py` and `scripts/validation/registry.json` for the check runner, `scripts/request_brief.py` and `scripts/provider_write_guard.py` for intake and the write guard |
| Where the evidence lies | Pull requests with their review evidence, commit messages, Tasks in `docs/03.specs/`, incident records in `docs/05.operations/04.incidents/` |
| What this project meets first | Hooks of three agent providers at once, long static checks on a busy host, several worktrees and sessions in one clone, and delivery through Argo CD |
| What to leave out | Kubernetes manifests, the host, the platform runbooks and choices of this repository alone |
| Public or private | This repository is public and the template is private. Switch on only with `on --unnamed`, also after `off`; `repository` in the record stays empty. No name, link or issue number of the template, and no text of it or of its issues, goes into a new file, branch name, commit or pull request here. The only exception is the common files of this Skill, in this and in newer editions, which the owner of the template gave to every repository on 2026-12-31. No secret, personal data, host name or internal address goes into an issue |
| Delivery of the note and the test | A branch and a pull request as for every change; the operator approves the merge. The check `template-feedback-regressions` runs the test in `qa.py quick` and in the pull request profile, not in the commit hook |
| Differences from the common edition | Only the header of `SKILL.md`: `disable-model-invocation: true`, which every Skill here carries, and the status `draft`, in which a new document starts here. Keep both when a newer edition replaces the files |
| Who reports, and when | The record holds the decision of the operator of this repository; in the clone of anyone else, ignore the notice. Finish the request of the user first, then say that a report is due and start when the operator agrees. One session reports: look first for an open branch or pull request that changes the record |
| Approval of issues | When the operator agrees to start a report, that covers its issues. Show a text first when it is unclear whether it may leave the project |
| Known limits of edition 1.0.5 | Start the script with `python3 -IB` where the Skill or the notice says `python3 -B`; without `-I` it loads a module that lies beside it. After `off`, plain `on` fails here; use `on --unnamed`. A report needs a clone made without `--depth` and `--filter` |
| Providers | Claude and Codex print the notice at the start of a session. Codex runs the hook only after the user trusts it in `/hooks`. Antigravity has no notice. The hook needs `python3` 3.14 or newer; with an older one, or a broken record, it stays silent |

Approvals and data follow
[approval and safety](../../../../docs/00.workspace/04.quality/0002-approval-and-safety.md) and
the [Git policy](../../../../docs/00.workspace/03.process/0004-git.md).
