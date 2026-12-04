#!/usr/bin/env bash
# Run a named test from the Intellectus checkout and keep a private local log.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)" || exit 1
cd "$ROOT" || exit 1

if [[ $# -lt 2 ]]; then
    printf 'Usage: bash MacTest.sh <test-name> <command> [arguments...]\n' >&2
    exit 2
fi
NAME="$1"
shift
if [[ ! "$NAME" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]]; then
    printf 'Invalid test name: %s\n' "$NAME" >&2
    exit 2
fi

ENVIRONMENT="$ROOT/.intellectus-local/environment.sh"
if [[ ! -f "$ENVIRONMENT" ]]; then
    printf 'Missing installation environment: %s\n' "$ENVIRONMENT" >&2
    exit 1
fi
source "$ENVIRONMENT" || exit 1

# On macOS Node may resolve /var to /private/var before loading a file.
# Use the physical temp directory consistently in fixtures and child processes.
TEMP_ROOT="$(cd "${TMPDIR:-/tmp}" && pwd -P)" || exit 1
export TMPDIR="$TEMP_ROOT/"

LOG_ROOT="$ROOT/.intellectus-local/test-logs/$NAME"
mkdir -p "$LOG_ROOT" || exit 1
RUN_DIR="$(mktemp -d "$LOG_ROOT/$(date +%Y%m%d-%H%M%S)-XXXXXXXX")" || exit 1
LOG="$RUN_DIR/output.log"
START="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
{
    printf 'Test: %s\nStarted UTC: %s\nWorking directory: %s\n' "$NAME" "$START" "$ROOT"
    printf 'Command:'
    printf ' %q' "$@"
    printf '\nTMPDIR: %s\n\n' "$TMPDIR"
} > "$LOG" || exit 1

printf 'Logging to %s\n' "$LOG"
"$@" 2>&1 | tee -a "$LOG"
STATUSES=("${PIPESTATUS[@]}")
TEST_STATUS="${STATUSES[0]}"
TEE_STATUS="${STATUSES[1]}"
END="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
{
    printf 'test=%s\nstarted_utc=%s\nfinished_utc=%s\nexit_code=%s\nlog_exit_code=%s\n' "$NAME" "$START" "$END" "$TEST_STATUS" "$TEE_STATUS"
} > "$RUN_DIR/status.txt" || exit 1
printf '\nExit status: %s\nLog: %s\n' "$TEST_STATUS" "$LOG" | tee -a "$LOG"
if [[ "$TEE_STATUS" -ne 0 ]]; then
    printf 'Log capture failed (tee exit %s).\n' "$TEE_STATUS" >&2
    exit "$TEE_STATUS"
fi
exit "$TEST_STATUS"
