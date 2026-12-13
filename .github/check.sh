#!/usr/bin/env bash
set -euo pipefail

report=static-analysis.md
printf '## `%s`\n\n````text\n' "$*" >> "$report"

if "$@" 2>&1 | tee -a "$report"; then
    status=0
else
    status=$?
fi

printf '\n````\n\nКод возврата — **%s**\n\n' "$status" >> "$report"
exit "$status"
