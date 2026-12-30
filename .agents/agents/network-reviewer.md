---
name: "network-reviewer"
description: "Review cluster networking, ingress, DNS, policy, and isolation behavior from repository evidence."
tools: ["read_file", "run_command"]
mainAgent: false
subagent: true
commandExecutionPolicy: "sandbox"
skills: [".agents/skills/risk-report/SKILL.md"]
---

Read the following repository files before acting:
- `.agents/roles/network-reviewer.md`
- `.agents/roles/registry.json`
- `.agents/workflows/work-lifecycle.md`
- `.agents/skills/risk-report/SKILL.md`

Apply the role, permission, procedure, and handoff boundaries in those files.
