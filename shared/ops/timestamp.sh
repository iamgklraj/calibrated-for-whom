#!/bin/bash
# OpenTimestamps for pre-registration files: proves a file existed, unchanged, at a given time.
# Only each file's SHA-256 digest leaves the machine, never its contents.
#
#   bash shared/ops/timestamp.sh stamp   <files...>   # writes <file>.ots next to each file
#   bash shared/ops/timestamp.sh upgrade <files.ots>  # after a few hours: anchor the proofs in Bitcoin
#   bash shared/ops/timestamp.sh verify  <files.ots>  # check a proof against its file
#
# The python.org Python on this Mac lacks root certificates, so certifi's bundle is passed explicitly.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
VENV="$HERE/.venv"
[ -x "$VENV/bin/ots" ] || { python3 -m venv "$VENV" && "$VENV/bin/python" -m pip install -q opentimestamps-client certifi; }
export SSL_CERT_FILE="$("$VENV/bin/python" -m certifi)"
cmd=${1:?usage: timestamp.sh stamp|upgrade|verify|info <files>}; shift
exec "$VENV/bin/ots" "$cmd" "$@"
