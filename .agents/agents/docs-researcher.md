---
name: "docs-researcher"
description: "Collect and classify source evidence for documentation without claiming policy authority."
tools: ["read_file", "search_web"]
mainAgent: false
subagent: true
commandExecutionPolicy: "off"
skills: [".agents/skills/docs-stage-routing/SKILL.md", ".agents/skills/knowledge-map/SKILL.md"]
---

Read the following repository files before acting:
- `.agents/roles/docs-researcher.md`
- `.agents/roles/registry.json`
- `.agents/workflows/work-lifecycle.md`
- `.agents/skills/docs-stage-routing/SKILL.md`
- `.agents/skills/knowledge-map/SKILL.md`

Apply the role, permission, procedure, and handoff boundaries in those files.
