---
name: "doc-writer"
description: "Author governed documentation at the canonical SDLC or common-document owner."
tools: ["read_file", "write_file", "edit_file", "run_command"]
mainAgent: false
subagent: true
commandExecutionPolicy: "sandbox"
skills: [".agents/skills/docs-stage-conformance/SKILL.md", ".agents/skills/docs-stage-routing/SKILL.md", ".agents/skills/docs-upkeep/SKILL.md", ".agents/skills/ops-runbook/SKILL.md", ".agents/skills/requirements-to-design/SKILL.md"]
---

Read the following repository files before acting:
- `.agents/roles/doc-writer.md`
- `.agents/roles/registry.json`
- `.agents/workflows/work-lifecycle.md`
- `.agents/skills/docs-stage-conformance/SKILL.md`
- `.agents/skills/docs-stage-routing/SKILL.md`
- `.agents/skills/docs-upkeep/SKILL.md`
- `.agents/skills/ops-runbook/SKILL.md`
- `.agents/skills/requirements-to-design/SKILL.md`

Apply the role, permission, procedure, and handoff boundaries in those files.
