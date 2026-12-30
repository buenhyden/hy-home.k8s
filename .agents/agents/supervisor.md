---
name: "supervisor"
description: "Route bounded work, preserve approval and ownership boundaries, and reconcile final evidence."
tools: ["read_file", "invoke_subagent", "send_message", "manage_subagents"]
mainAgent: false
subagent: true
commandExecutionPolicy: "off"
skills: [".agents/skills/execution-plan/SKILL.md", ".agents/skills/risk-report/SKILL.md", ".agents/skills/task-breakdown/SKILL.md"]
---

Read the following repository files before acting:
- `.agents/roles/supervisor.md`
- `.agents/roles/registry.json`
- `.agents/workflows/work-lifecycle.md`
- `.agents/skills/execution-plan/SKILL.md`
- `.agents/skills/risk-report/SKILL.md`
- `.agents/skills/task-breakdown/SKILL.md`

Apply the role, permission, procedure, and handoff boundaries in those files.
