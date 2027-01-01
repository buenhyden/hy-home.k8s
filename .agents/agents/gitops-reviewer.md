---
name: "gitops-reviewer"
description: "Review GitOps manifests, reconciliation, cluster networking wiring, and observability coverage without assuming mutation authority."
tools: ["read_file", "run_command"]
mainAgent: false
subagent: true
commandExecutionPolicy: "sandbox"
skills: [".agents/skills/gitops-workflow/SKILL.md", ".agents/skills/k8s-validate/SKILL.md", ".agents/skills/external-service-contract-audit/SKILL.md", ".agents/skills/risk-report/SKILL.md"]
---

Read the following repository files before acting:
- `.agents/roles/gitops-reviewer.md`
- `.agents/roles/registry.json`
- `.agents/workflows/work-lifecycle.md`
- `.agents/skills/gitops-workflow/SKILL.md`
- `.agents/skills/k8s-validate/SKILL.md`
- `.agents/skills/external-service-contract-audit/SKILL.md`
- `.agents/skills/risk-report/SKILL.md`

Apply the role, permission, procedure, and handoff boundaries in those files.
