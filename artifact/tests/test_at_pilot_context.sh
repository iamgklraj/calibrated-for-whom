#!/bin/bash
# scripts/at_pilot_context.sh against a fake Ollama database and a fake context script (the real app is never touched):
# auto-update is off during the command and restored after, the context is set and restored, the exit status is kept.
set -u
# Refuse to run against a wrapper that would ignore the fakes and restart the real Ollama app (happened once, 2026-11-18).
grep -q 'SET_CONTEXT' scripts/at_pilot_context.sh && grep -q 'STOP_OLLAMA' scripts/at_pilot_context.sh || \
  { echo 'at_pilot_context.sh does not take SET_CONTEXT/STOP_OLLAMA: refusing to run (it would touch the real app)'; exit 2; }
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
sqlite3 "$T/db.sqlite" "CREATE TABLE settings (id INTEGER PRIMARY KEY, auto_update_enabled BOOLEAN NOT NULL DEFAULT 1, context_length INTEGER); INSERT INTO settings VALUES (1, 1, 262144);"
printf '#!/bin/bash\necho "context $1" >> "%s/calls"\n' "$T" > "$T/set.sh"
run() { OLLAMA_DB="$T/db.sqlite" SET_CONTEXT="$T/set.sh" STOP_OLLAMA=true bash scripts/at_pilot_context.sh "$@"; }
run sh -c "sqlite3 '$T/db.sqlite' 'SELECT auto_update_enabled FROM settings;' > '$T/inside'" > /dev/null
inside=$(cat "$T/inside")
after=$(sqlite3 "$T/db.sqlite" "SELECT auto_update_enabled FROM settings;")
calls=$(tr '\n' ' ' < "$T/calls")
run false > /dev/null; status=$?
fail=0
[ "$inside" = 0 ] || { echo "FAIL: auto-update inside the job is '$inside', not 0"; fail=1; }
[ "$after" = 1 ] || { echo "FAIL: auto-update after the job is '$after', not restored to 1"; fail=1; }
[ "$calls" = "context 4096 context 262144 " ] || { echo "FAIL: context calls were '$calls'"; fail=1; }
[ "$status" = 1 ] || { echo "FAIL: exit status $status, not the command's 1"; fail=1; }
[ $fail = 0 ] && echo "at_pilot_context: 4 checks passed"
exit $fail
