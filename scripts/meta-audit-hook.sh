#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${1:-.}"
DECISIONS="$PROJECT_DIR/.ai/DECISIONS.md"
MARKER="$PROJECT_DIR/.ai/.last_meta_audit"

[ -f "$DECISIONS" ] || exit 0

PATTERN_COUNT="$(grep -ciE 'Pattern:|Ruling:' "$DECISIONS" || true)"
LAST_COUNT=0
if [ -f "$MARKER" ]; then
  LAST_COUNT="$(cat "$MARKER" 2>/dev/null || echo 0)"
fi

NEW_ITEMS=$((PATTERN_COUNT - LAST_COUNT))

if [ "$NEW_ITEMS" -ge 2 ]; then
  echo "$PATTERN_COUNT" > "$MARKER"
  echo "[META-AUDIT TRIGGER] Detected $NEW_ITEMS new Pattern/Ruling entries in $DECISIONS."
  echo "ACTION: Invoke 'optimizer' agent to review $DECISIONS and present a 3-line approval card if a reusable skill or workflow upgrade is warranted."
fi
