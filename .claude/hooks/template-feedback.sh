#!/usr/bin/env bash
# template-feedback.sh — Claude SessionStart adapter for the Skill template-feedback.
# It prints at most one line, and only while the user has the weekly reports
# switched on and a week has passed. It sends nothing, runs no QA and never
# blocks: any failure exits 0 with no output.
cat >/dev/null 2>&1 || true
ADAPTER_DIR="$(cd "${BASH_SOURCE[0]%/*}" && pwd)" || exit 0
NOTICE="$ADAPTER_DIR/../../.agents/skills/template-feedback/scripts/template-feedback.py"
[[ -f "$NOTICE" ]] || exit 0
python3 -IB "$NOTICE" notice 2>/dev/null || true
exit 0
