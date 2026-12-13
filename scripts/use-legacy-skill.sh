#!/usr/bin/env bash
set -euo pipefail

AGENT_OS_DIR="${AGENT_OS_DIR:-$HOME/agent-os}"
LEGACY_ROOTS=(
  "$AGENT_OS_DIR/legacy/skills"
  "$HOME/.local/share/opencode-skill-pack/superpowers/skills"
)

list_skills() {
  echo "Available legacy skills:"
  for root in "${LEGACY_ROOTS[@]}"; do
    [ -d "$root" ] || continue
    for skill_dir in "$root"/*; do
      [ -f "$skill_dir/SKILL.md" ] || continue
      printf '  %-38s %s\n' "$(basename "$skill_dir")" "$root"
    done
  done
}

if [ "${1:-}" = "--list" ] || [ "$#" -eq 0 ]; then
  list_skills
  echo
  echo "Usage: $(basename "$0") <skill-name> [project-dir]"
  exit 0
fi

SKILL="$1"
PROJECT="${2:-.}"
SOURCE=""

for root in "${LEGACY_ROOTS[@]}"; do
  if [ -f "$root/$SKILL/SKILL.md" ]; then
    SOURCE="$root/$SKILL"
    break
  fi
done

if [ -z "$SOURCE" ]; then
  echo "Legacy skill not found: $SKILL" >&2
  echo >&2
  list_skills >&2
  exit 1
fi

DESTINATION="$PROJECT/.opencode/skills"
mkdir -p "$DESTINATION"

if [ -e "$DESTINATION/$SKILL" ] && [ ! -L "$DESTINATION/$SKILL" ]; then
  echo "Refusing to overwrite an existing non-symlink: $DESTINATION/$SKILL" >&2
  exit 1
fi

ln -sfn "$SOURCE" "$DESTINATION/$SKILL"
echo "Linked legacy skill '$SKILL' -> $DESTINATION/$SKILL"
