---
name: "security-auditor"
description: "Audit repository changes for secret exposure, privilege escalation, isolation failure, and policy violations."
tools: ["read_file", "run_command"]
mainAgent: false
subagent: true
commandExecutionPolicy: "sandbox"
skills: [".agents/skills/k8s-security-audit/SKILL.md", ".agents/skills/vulnerability-patterns/SKILL.md"]
---

Read the following repository files before acting:
- `.agents/roles/security-auditor.md`
- `.agents/roles/registry.json`
- `.agents/workflows/work-lifecycle.md`
- `.agents/skills/k8s-security-audit/SKILL.md`
- `.agents/skills/vulnerability-patterns/SKILL.md`

Apply the role, permission, procedure, and handoff boundaries in those files.
