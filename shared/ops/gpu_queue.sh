#!/bin/bash
# Run GPU jobs one after another (the Mac has one GPU), keeping it awake meanwhile.
#
#   nohup bash shared/ops/gpu_queue.sh WAIT_PID project:target [project:target ...] \
#       > shared/ops/gpu_queue.log 2>&1 &
#
# WAIT_PID: a process to wait for first (0 for none). Each job runs `make <target>` in
# projects/<project>/ with output to projects/<project>/logs/<target>.log. The queue stops
# at the first failing job so a broken stage is not followed by work that depends on it.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
wait_pid=${1:-0}; shift
if [ "$wait_pid" != 0 ]; then
  echo "$(date '+%F %T') waiting for pid $wait_pid"
  while kill -0 "$wait_pid" 2>/dev/null; do sleep 60; done
fi
for job in "$@"; do
  project=${job%%:*}; target=${job#*:}
  dir="$ROOT/projects/$project"
  mkdir -p "$dir/logs"
  echo "$(date '+%F %T') start $project: make $target"
  (cd "$dir" && make "$target") > "$dir/logs/$target.log" 2>&1 &
  pid=$!
  caffeinate -is -w "$pid" &
  wait "$pid"
  rc=$?
  echo "$(date '+%F %T') end   $project: make $target (exit $rc)"
  [ $rc -eq 0 ] || { echo "stopping the queue"; exit $rc; }
done
echo "$(date '+%F %T') queue done"
