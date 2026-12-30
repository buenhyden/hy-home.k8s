---
name: "architect"
description: "Own structural decisions and architecture descriptions, and trace them to requirements and the owning Spec."
tools: ["read_file", "write_file", "edit_file", "run_command"]
mainAgent: false
subagent: true
commandExecutionPolicy: "sandbox"
skills: [".agents/skills/requirements-to-design/SKILL.md", ".agents/skills/docs-stage-routing/SKILL.md"]
---

Read the following repository files before acting:
- `.agents/roles/architect.md`
- `.agents/roles/registry.json`
- `.agents/workflows/work-lifecycle.md`
- `.agents/skills/requirements-to-design/SKILL.md`
- `.agents/skills/docs-stage-routing/SKILL.md`

Apply the role, permission, procedure, and handoff boundaries in those files.
