#!/usr/bin/env bash
# يشغّل Ollama مؤقتاً على 127.0.0.1:11434 فقط أثناء تنفيذ الأمر ثم يوقفه تلقائياً لتحرير الرام.
set -euo pipefail

if ! command -v ollama >/dev/null 2>&1 && [[ ! -x "$HOME/.local/bin/ollama" ]]; then
  echo "ollama غير مثبت في PATH أو ~/.local/bin/ollama" >&2
  exit 1
fi

OLLAMA_BIN="${OLLAMA_BIN:-$(command -v ollama || echo "$HOME/.local/bin/ollama")}"
export OLLAMA_HOST="${OLLAMA_HOST:-127.0.0.1:11434}"

STARTED_BY_US=0
OLLAMA_PID=""

cleanup() {
  if [[ "$STARTED_BY_US" -eq 1 && -n "$OLLAMA_PID" ]]; then
    kill "$OLLAMA_PID" 2>/dev/null || true
    wait "$OLLAMA_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

if ! curl -fsS "http://$OLLAMA_HOST/api/tags" >/dev/null 2>&1; then
  "$OLLAMA_BIN" serve >/dev/null 2>&1 &
  OLLAMA_PID=$!
  STARTED_BY_US=1
  for _ in $(seq 1 30); do
    if curl -fsS "http://$OLLAMA_HOST/api/tags" >/dev/null 2>&1; then
      break
    fi
    sleep 0.5
  done
fi

"$@"
