#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
python3 -I -c 'import sys; sys.exit(0 if sys.version_info >= (3,11) else "يلزم Python 3.11 أو أحدث")'
script='Agent OS V2/scripts/connect_mcp.py'
case "${1:-}" in
  '') exec python3 -I -B "$script" --all --gateway --apply ;;
  --stdio) exec python3 -I -B "$script" --stdio ;;
  --preview) exec python3 -I -B "$script" --all --gateway ;;
  --rollback) exec python3 -I -B "$script" --rollback "${2:?حدد مسار النسخة الاحتياطية}" ;;
  *) echo 'bash install.sh [--preview | --stdio | --rollback PATH]' >&2; exit 2 ;;
esac
