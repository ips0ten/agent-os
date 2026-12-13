#!/usr/bin/env bash
set -euo pipefail

AGENT_OS_DIR="${AGENT_OS_DIR:-$HOME/agent-os}"
TARGET_DIR="${1:-.}"

mkdir -p "$TARGET_DIR/.ai/rules"

for f in SPEC.md STATE.md DECISIONS.md CHANGELOG.md PRODUCT.md; do
  if [ ! -f "$TARGET_DIR/.ai/$f" ]; then
    cp "$AGENT_OS_DIR/templates/.ai/$f" "$TARGET_DIR/.ai/$f"
  fi
done

if [ ! -f "$TARGET_DIR/.ai/rules/example-scoped-rule.md" ]; then
  cp "$AGENT_OS_DIR/templates/.ai/rules/example-scoped-rule.md" "$TARGET_DIR/.ai/rules/example-scoped-rule.md"
fi

if [ ! -f "$TARGET_DIR/AGENTS.md" ]; then
  cp "$AGENT_OS_DIR/templates/AGENTS.md" "$TARGET_DIR/AGENTS.md"
fi

if [ ! -e "$TARGET_DIR/CLAUDE.md" ]; then
  ln -s "AGENTS.md" "$TARGET_DIR/CLAUDE.md"
fi

echo "Initialized portable Agent OS memory in: $TARGET_DIR"
echo "Optional deterministic hooks: copy $AGENT_OS_DIR/templates/hooks/claude-settings.json -> $TARGET_DIR/.claude/settings.json"
