#!/usr/bin/env bash
set -euo pipefail

AGENT_OS_DIR="${AGENT_OS_DIR:-$HOME/agent-os}"
TARGETS=(
  "$HOME/.agents/skills"
  "$HOME/.claude/skills"
  "$HOME/.codex/skills"
)

for dest in "${TARGETS[@]}"; do
  mkdir -p "$dest"
  for skill_dir in "$AGENT_OS_DIR"/skills/*; do
    [ -d "$skill_dir" ] || continue
    skill_name="$(basename "$skill_dir")"
    ln -sfn "$skill_dir" "$dest/$skill_name"
  done
  echo "Linked skills -> $dest"
done

echo "Done. All supported agent clients now share $AGENT_OS_DIR/skills."

if [ -x "$AGENT_OS_DIR/scripts/sync-openbot.sh" ]; then
  "$AGENT_OS_DIR/scripts/sync-openbot.sh"
fi

if [ -x "$AGENT_OS_DIR/scripts/sync-opencode.sh" ]; then
  "$AGENT_OS_DIR/scripts/sync-opencode.sh"
fi
