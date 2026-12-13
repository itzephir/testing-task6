#!/usr/bin/env bash
set -euo pipefail

tool=$1
package=${tool%% *}
shift
version=$(python -c 'from importlib.metadata import version; import sys; print(version(sys.argv[1]))' "$package")
log="$RUNNER_TEMP/checks.md"

printf '\n### %s\n\n````text\n$ %s\n' "$tool" "$*" >> "$log"
if "$@" 2>&1 | tee -a "$log"; then
    status=0
    result="Успешно"
else
    status=$?
    result="Ошибка"
fi

printf '\n````\n' >> "$log"
printf '| %s | %s | %s | %d |\n' "$tool" "$version" "$result" "$status" >> static-analysis.md
exit "$status"
