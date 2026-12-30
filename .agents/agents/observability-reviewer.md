---
name: "observability-reviewer"
description: "Review metrics, logs, alerts, dashboards, and operational observability coverage."
tools: ["read_file", "run_command"]
mainAgent: false
subagent: true
commandExecutionPolicy: "sandbox"
skills: [".agents/skills/risk-report/SKILL.md"]
---

Read the following repository files before acting:
- `.agents/roles/observability-reviewer.md`
- `.agents/roles/registry.json`
- `.agents/workflows/work-lifecycle.md`
- `.agents/skills/risk-report/SKILL.md`

Apply the role, permission, procedure, and handoff boundaries in those files.
