#!/bin/bash
# Run one GPU command at the pilot's 4,096-token Ollama context, with the Ollama app's automatic updates off, then
# restore the author's own context and update setting, even on failure (the author's decisions of 2026-11-16 and
# 2026-11-18; docs/prereg/plan-main-2026-11-18.md). The command's exit status is kept. The Ollama version is logged at
# the start and at the end. shared/ops/set_ollama_context.sh restarts the app and stops any loaded model, so run this
# only between GPU jobs (the GPU queue runs one job at a time).
#
#   bash scripts/at_pilot_context.sh <command> [args ...]        # AUTHOR_CONTEXT=262144 by default
#
# Tests (tests/test_at_pilot_context.sh) point OLLAMA_DB and SET_CONTEXT at fakes and set STOP_OLLAMA=true, so that
# the real app is never touched.
set -u
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
SET="${SET_CONTEXT:-$ROOT/shared/ops/set_ollama_context.sh}"
DB="${OLLAMA_DB:-$HOME/Library/Application Support/Ollama/db.sqlite}"
AUTHOR_CONTEXT=${AUTHOR_CONTEXT:-262144}
[ $# -gt 0 ] || { echo "usage: at_pilot_context.sh <command> [args ...]" >&2; exit 2; }

# Stop the app and server the way set_ollama_context.sh does, so the app's settings can be written safely.
stop_app() {
  local app srv
  app=$(pgrep -f "Ollama.app/Contents/MacOS/Ollama"); srv=$(pgrep -f "ollama serve")
  [ -n "$app$srv" ] && kill -TERM $app $srv 2>/dev/null
  for _ in $(seq 1 30); do
    pgrep -f "ollama serve" >/dev/null || pgrep -f "Ollama.app/Contents/MacOS/Ollama" >/dev/null || return 0
    sleep 1
  done
  return 1
}
STOP="${STOP_OLLAMA:-stop_app}"

AUTO_BEFORE=$(sqlite3 "$DB" "SELECT auto_update_enabled FROM settings;") || { echo "cannot read $DB" >&2; exit 1; }
restore() {
  echo "at exit: $(ollama --version 2>&1 | tail -1)"
  $STOP || echo "at_pilot_context.sh: the app did not stop before restoring its settings" >&2
  sqlite3 "$DB" "UPDATE settings SET auto_update_enabled = $AUTO_BEFORE;" \
    || echo "at_pilot_context.sh: could not restore auto_update_enabled to $AUTO_BEFORE" >&2
  bash "$SET" "$AUTHOR_CONTEXT" || echo "at_pilot_context.sh: could not restore the context to $AUTHOR_CONTEXT" >&2
}
trap restore EXIT
trap 'exit 129' HUP; trap 'exit 130' INT; trap 'exit 143' TERM
$STOP || { echo "the Ollama app did not stop" >&2; exit 1; }
sqlite3 "$DB" "UPDATE settings SET auto_update_enabled = 0;" || exit 1
echo "auto-update: $AUTO_BEFORE -> 0 for this job"
bash "$SET" 4096 || exit 1
ollama --version; ollama list
"$@"
