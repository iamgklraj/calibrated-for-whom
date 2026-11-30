#!/bin/bash
# Set the Ollama app's context length and restart it, for one GPU job. p03's PDNC run needs 16384,
# because its longest prompt is 12,722 tokens plus 2,048 output (scripts/check_context.py).
#
#   bash shared/ops/set_ollama_context.sh 16384   # before the job
#   bash shared/ops/set_ollama_context.sh 4096    # after it (the app's default)
#
# The app keeps its own setting, settings.context_length in its SQLite database, which is what
# Settings -> Context length changes in the GUI, and passes it to the server. So this script sets
# that value (with the app stopped) as well as the launchd variable, restarts the app, and checks in
# the server log that the server took the value. It exits non-zero if it did not.
# It kills the running server and any loaded model, so run it only between GPU jobs.
set -u
N=${1:?usage: set_ollama_context.sh <context length>}
case "$N" in (*[!0-9]*|'') echo "context length must be a number" >&2; exit 2;; esac
DB="$HOME/Library/Application Support/Ollama/db.sqlite"
LOG="$HOME/.ollama/logs/server.log"

app=$(pgrep -f "Ollama.app/Contents/MacOS/Ollama")
srv=$(pgrep -f "ollama serve")
[ -n "$app$srv" ] && kill -TERM $app $srv 2>/dev/null
for _ in $(seq 1 30); do
  pgrep -f "ollama serve" >/dev/null || pgrep -f "Ollama.app/Contents/MacOS/Ollama" >/dev/null || break
  sleep 1
done
if pgrep -f "ollama serve" >/dev/null || pgrep -f "Ollama.app/Contents/MacOS/Ollama" >/dev/null; then
  echo "Ollama did not stop" >&2; exit 1
fi

sqlite3 "$DB" "UPDATE settings SET context_length = $N;" || { echo "could not update $DB" >&2; exit 1; }
if [ "$N" = 4096 ]; then launchctl unsetenv OLLAMA_CONTEXT_LENGTH; else launchctl setenv OLLAMA_CONTEXT_LENGTH "$N"; fi

open -a Ollama
for _ in $(seq 1 60); do curl -s -m 2 http://localhost:11434/api/version >/dev/null && break; sleep 1; done
sleep 2
if ! grep "server config" "$LOG" | tail -1 | grep -q "OLLAMA_CONTEXT_LENGTH:$N "; then
  echo "the Ollama server did not take OLLAMA_CONTEXT_LENGTH=$N (see $LOG)" >&2; exit 1
fi
echo "$(date '+%F %T') Ollama context length set to $N (app setting, launchd, server log checked)"
