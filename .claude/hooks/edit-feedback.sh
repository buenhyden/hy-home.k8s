#!/usr/bin/env bash
# edit-feedback.sh — Claude PostToolUse adapter for the linter feedback.
# It forwards the payload to scripts/edit_feedback.py, which checks only the
# Python and shell files the call changed and tells the model what it found.
# The program is resolved from this adapter's own checkout. It never blocks:
# any failure exits 0 with no output, and the commit hook still decides.
ADAPTER_DIR="$(cd "${BASH_SOURCE[0]%/*}" && pwd)" || exit 0
FEEDBACK="$ADAPTER_DIR/../../scripts/edit_feedback.py"
[[ -f "$FEEDBACK" ]] || exit 0
bound=()
command -v timeout >/dev/null 2>&1 && bound=(timeout 25)
# -I: a script named like a standard module must not replace that module.
"${bound[@]}" python3 -I "$FEEDBACK" 2>/dev/null || true
exit 0
