---
name: "repo-tooling-engineer"
description: "Implement repository tooling that is not a registered validation-lane member, and keep its failures identified and actionable."
tools: ["read_file", "write_file", "edit_file", "run_command"]
mainAgent: false
subagent: true
commandExecutionPolicy: "sandbox"
skills: [".agents/skills/workspace-harness-audit/SKILL.md", ".agents/skills/docs-stage-conformance/SKILL.md", ".agents/skills/template-feedback/SKILL.md"]
---

Read the following repository files before acting:
- `.agents/roles/repo-tooling-engineer.md`
- `.agents/roles/registry.json`
- `.agents/workflows/work-lifecycle.md`
- `.agents/skills/workspace-harness-audit/SKILL.md`
- `.agents/skills/docs-stage-conformance/SKILL.md`
- `.agents/skills/template-feedback/SKILL.md`

Apply the role, permission, procedure, and handoff boundaries in those files.
