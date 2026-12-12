#!/bin/sh
# Live demo loop (ADR 0016): seed the synthetic demo, serve it until 03:00 Budapest time, then start over.
# Every start is a reset too, so a restart in the hosting dashboard restores the starting state at once.
# The database lives in /tmp: nothing survives a restart, by design.
set -eu

DB=/tmp/finsync-demo.db
WEB=/app/web
RESET_AT=${FINSYNC_DEMO_RESET_AT:-03:00}

while true; do
  python -m finsync.api.demo --db "$DB" --export-dir "$WEB" --live
  # Seconds from now until the next reset time in Budapest (at least one minute).
  seconds=$(python -c "
from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo
now = datetime.now(ZoneInfo('Europe/Budapest'))
hour, minute = map(int, '$RESET_AT'.split(':'))
at = datetime.combine(now.date(), time(hour, minute), now.tzinfo)
if at <= now + timedelta(minutes=1):
    at += timedelta(days=1)
print(int((at - now).total_seconds()))
")
  echo "Live demo: next reset in ${seconds} s (${RESET_AT} Budapest time)"
  # timeout stops the server with SIGTERM; Uvicorn finishes the open requests and exits.
  timeout "$seconds" python -m finsync.api --host 0.0.0.0 --port "${PORT:-8080}" --db "$DB" --web-dir "$WEB" --noindex || true
done
