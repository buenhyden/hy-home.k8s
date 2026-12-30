---
name: "k8s-implementer"
description: "Implement explicitly scoped Kubernetes and GitOps changes and validate the affected reconciliation surface."
tools: ["read_file", "write_file", "edit_file", "run_command"]
mainAgent: false
subagent: true
commandExecutionPolicy: "sandbox"
skills: [".agents/skills/deployment-strategies/SKILL.md", ".agents/skills/gitops-workflow/SKILL.md", ".agents/skills/k8s-validate/SKILL.md", ".agents/skills/external-service-contract-audit/SKILL.md"]
---

Read the following repository files before acting:
- `.agents/roles/k8s-implementer.md`
- `.agents/roles/registry.json`
- `.agents/workflows/work-lifecycle.md`
- `.agents/skills/deployment-strategies/SKILL.md`
- `.agents/skills/gitops-workflow/SKILL.md`
- `.agents/skills/k8s-validate/SKILL.md`
- `.agents/skills/external-service-contract-audit/SKILL.md`

Apply the role, permission, procedure, and handoff boundaries in those files.
