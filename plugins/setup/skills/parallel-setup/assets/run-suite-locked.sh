#!/usr/bin/env bash
# Run a full test suite while holding a machine-wide lock, so one full suite runs at a time across every session.
#
#   run-suite-locked uv run pytest -n 4 -q
#   run-suite-locked npx vitest run
#
# - The lock is a flock(2) on one file, taken with `flock` (Linux, WSL) or `lockf` (macOS). The kernel drops it when
#   the holder exits for any reason, so a dead holder leaves no stale lock.
# - While another suite holds it, this names the holder (pid, start, directory, command) and reports each minute.
# - After SUITE_LOCK_WAIT_MIN minutes (default 90; 0 = do not wait) it runs nothing and exits 75.
# - The suite runs with the lock's descriptor closed, so a server it leaves behind cannot hold the lock. The exit
#   status is the suite's. INT or TERM stops the suite with TERM (bash starts a background child with INT ignored).
#   A kill -9 of this script frees the lock but leaves the suite running.
#
# Only full suites need it: run the test files you changed directly. SUITE_LOCK_DIR moves the lock (default
# /tmp/suite-lock-<uid>); it must be a directory you own, and is made private to you. Exit 73 means it is not.
set -u

[ "$#" -gt 0 ] || { echo "usage: $(basename "$0") <suite command> [args...]" >&2; exit 64; }

dir="${SUITE_LOCK_DIR:-/tmp/suite-lock-$(id -u)}"
wait_min="${SUITE_LOCK_WAIT_MIN:-90}"
holder="$dir/holder"
case "$wait_min" in
  '' | *[!0-9]*) echo "suite lock: SUITE_LOCK_WAIT_MIN must be a whole number, not '$wait_min'" >&2; exit 64 ;;
esac

# /tmp is shared: refuse a directory another user made, or a symlink, before writing in it.
while [ "${dir%/}" != "$dir" ]; do dir="${dir%/}"; done # "link/" would pass the symlink test
mkdir -p -m 700 "$dir" 2>/dev/null
if [ -L "$dir" ] || [ ! -d "$dir" ] || [ ! -O "$dir" ] || ! chmod 700 "$dir"; then
  echo "suite lock: $dir is not a directory you own; nothing was run" >&2
  exit 73
fi
exec 9>>"$dir/suite.lock" || exit 73

if command -v flock >/dev/null; then
  take() { flock -E 75 -w "$1" 9; }
elif command -v lockf >/dev/null; then
  take() { lockf -s -t "$1" 9; }
else
  echo "suite lock: needs flock (util-linux) or lockf (macOS)" >&2
  exit 69
fi

# 0 = have the lock, 75 = someone else has it, anything else is a fault that waiting will not fix.
try() {
  take "$1"
  local rc=$?
  [ "$rc" -eq 0 ] || [ "$rc" -eq 75 ] || { echo "suite lock: locking failed ($rc); nothing was run" >&2; exit 73; }
  return "$rc"
}

if ! try 0; then
  echo "suite lock: another full suite is running (waiting up to ${wait_min} min):" >&2
  sed 's/^/  /' "$holder" >&2 2>/dev/null
  waited=0
  while :; do
    if [ "$waited" -ge "$wait_min" ]; then
      echo "suite lock: gave up after ${waited} min; nothing was run." >&2
      exit 75
    fi
    try 60 && break
    waited=$((waited + 1))
    echo "suite lock: waited ${waited} min for pid $(sed -n 's/^pid=//p' "$holder" 2>/dev/null)." >&2
  done
fi

printf 'pid=%s\nstarted=%s\ncwd=%s\ncommand=%s\n' "$$" "$(date '+%Y-%m-%d %H:%M:%S')" "$PWD" "$*" >"$holder"

"$@" 9>&- &
child=$!
trap 'kill -TERM "$child" 2>/dev/null' TERM INT
while :; do
  wait "$child"
  rc=$?
  kill -0 "$child" 2>/dev/null || break # wait returns early on a trapped signal
done
: >"$holder"
exit "$rc"
