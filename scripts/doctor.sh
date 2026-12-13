#!/usr/bin/env bash
set -euo pipefail

AGENT_OS_DIR="${AGENT_OS_DIR:-$HOME/agent-os}"
PROJECT_DIR="${1:-}"
ISSUES=0

warn() { echo "[WARN] $*"; ISSUES=$((ISSUES + 1)); }
ok()   { echo "[OK]   $*"; }

echo "=== Agent OS Doctor ==="

# 1. Check agents
for f in "$AGENT_OS_DIR"/agents/*.md; do
  [ -f "$f" ] || continue
  lines="$(wc -l < "$f")"
  grep -q '^name:' "$f" || warn "Missing name frontmatter: $f"
  grep -q '^description:' "$f" || warn "Missing description frontmatter: $f"
  [ "$lines" -le 35 ] || warn "Agent prompt bloated ($lines lines > 35): $f"
done

# 2. Check global skills & duplicate names
NAMES_TMP="$(mktemp)"
LOCAL_NAMES_TMP="$(mktemp)"
SEEN_PATHS_TMP="$(mktemp)"
trap 'rm -f "$NAMES_TMP" "$LOCAL_NAMES_TMP" "$SEEN_PATHS_TMP"' EXIT
for f in "$AGENT_OS_DIR"/skills/*/SKILL.md; do
  [ -f "$f" ] || continue
  lines="$(wc -l < "$f")"
  grep -q '^name:' "$f" || warn "Missing name frontmatter: $f"
  grep -q '^description:' "$f" || warn "Missing description frontmatter: $f"
  [ "$lines" -le 45 ] || warn "Skill bloated ($lines lines > 45; move details to references/): $f"
  awk '/^name:/ {gsub(/["\047\r]/, "", $2); print $2; exit}' "$f" >> "$NAMES_TMP"
done

DUPES="$(sort "$NAMES_TMP" | uniq -d || true)"
if [ -n "$DUPES" ]; then
  warn "Duplicate global skill names found: $DUPES"
fi

# 3. Optional project check (AGENTS.md, .ai/, and project-local skills)
if [ -n "$PROJECT_DIR" ]; then
  if [ -f "$PROJECT_DIR/AGENTS.md" ]; then
    alines="$(wc -l < "$PROJECT_DIR/AGENTS.md")"
    [ "$alines" -le 150 ] || warn "Project AGENTS.md too long ($alines lines > 150)"
    [ -d "$PROJECT_DIR/.ai" ] || warn "Missing .ai/ directory in $PROJECT_DIR"
  fi

  GLOBAL_SKILLS_REAL="$(readlink -f "$AGENT_OS_DIR/skills")"
  for f in "$PROJECT_DIR"/.agents/skills/*/SKILL.md "$PROJECT_DIR"/.claude/skills/*/SKILL.md; do
    [ -f "$f" ] || continue
    skill_real="$(readlink -f "$(dirname "$f")")"
    case "$skill_real" in
      "$GLOBAL_SKILLS_REAL"/*) continue ;;
    esac
    grep -Fxq "$skill_real" "$SEEN_PATHS_TMP" && continue
    echo "$skill_real" >> "$SEEN_PATHS_TMP"

    lines="$(wc -l < "$f")"
    grep -q '^name:' "$f" || warn "Missing name frontmatter (project skill): $f"
    grep -q '^description:' "$f" || warn "Missing description frontmatter (project skill): $f"
    [ "$lines" -le 45 ] || warn "Project skill bloated ($lines lines > 45): $f"

    sname="$(awk '/^name:/ {gsub(/["\047\r]/, "", $2); print $2; exit}' "$f")"
    if [ -n "$sname" ]; then
      echo "$sname" >> "$LOCAL_NAMES_TMP"
      if grep -Fxq "$sname" "$NAMES_TMP"; then
        warn "Project skill conflicts with ~/agent-os/skills/: $sname ($f)"
      fi
    fi
  done

  LOCAL_DUPES="$(sort "$LOCAL_NAMES_TMP" | uniq -d || true)"
  if [ -n "$LOCAL_DUPES" ]; then
    warn "Duplicate project skill names found: $LOCAL_DUPES"
  fi
fi

if [ "$ISSUES" -eq 0 ]; then
  ok "All agents, skills, and configs passed Anthropic brevity & schema checks."
else
  echo "Doctor finished with $ISSUES warning(s)."
  exit 1
fi
