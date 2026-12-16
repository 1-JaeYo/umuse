#!/usr/bin/env bash
# Wait until a uMuse /healthz answers {"status":"ok"}.
#   .github/scripts/wait_for_health.sh <base-url> [timeout-seconds]
set -euo pipefail
url="${1%/}/healthz"
deadline=$((SECONDS + ${2:-120}))
until grep -q '"status": *"ok"' <<<"$(curl -fsS --max-time 5 "$url" 2>/dev/null || true)"; do
  if (( SECONDS >= deadline )); then
    echo "No healthy answer from $url within ${2:-120} seconds." >&2
    exit 1
  fi
  sleep 3
done
echo "Healthy: $url"
