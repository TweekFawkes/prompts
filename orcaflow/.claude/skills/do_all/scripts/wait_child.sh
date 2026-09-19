#!/bin/bash
# Wait for a /do_all child session to finish one phase, then print exactly one VERDICT line.
#
# usage: wait_child.sh <run-dir> <dowork|ship>
# Reads <run-dir>/current.env (CANON RUN T NNN NAME WT BR H). Env knobs: MAXMIN (default 180),
# WIN_MS per orca wait window (default 540000), STALL_MIN with no file change (default 45).
# Verdicts: DONE | BLOCKED | MERGED <pr> | PR_OPEN <pr> | IDLE_NOT_DONE | STALLED | LIMIT |
#           TIMEOUT | EXITED. The same line is written to <run-dir>/verdict-<phase>-<NAME>.txt and
#           the child's last rendered screen to <run-dir>/screen-<phase>-<NAME>.txt.
# Run it from the orchestrator with the Bash tool's run_in_background so its exit is a notification.
set -u
RUN="$1"
PHASE="$2"
# shellcheck disable=SC1091
source "$RUN/current.env"
MAXMIN="${MAXMIN:-180}"
WIN_MS="${WIN_MS:-540000}"
STALL_MIN="${STALL_MIN:-45}"
OUT="$RUN/verdict-$PHASE-$NAME.txt"
SCREEN="$RUN/screen-$PHASE-$NAME.txt"
LIMIT_RE='weekly limit|usage limit|hit your limit|rate limit|out of credits'
cd "$CANON" || exit 1

if [ "$PHASE" = dowork ]; then
  NUDGE="User is away. Do not ask questions: decide, record the assumption in the ticket Result, and finish /dowork $T --one now."
else
  NUDGE="User is away. Decide yourself and finish /ship now: merge the PR with a merge commit and fast-forward the canonical checkout."
fi

log() { printf '%s\t%s\t%s\t%s\n' "$(date +%FT%T)" "$1" "$T" "$2" >> "$RUN/log.tsv"; }
finish() { printf 'VERDICT: %s\n' "$1" | tee "$OUT"; exit 0; }
screen() { orca terminal read --terminal "$H" --screen --json 2>/dev/null | jq -r '.result.terminal.tail[]?' > "$SCREEN" 2>/dev/null; }
busy() { screen; grep -q 'esc to interrupt' "$SCREEN"; }
fingerprint() {
  {
    git -C "$WT" status --porcelain 2>/dev/null
    git -C "$WT" rev-parse HEAD 2>/dev/null
    find "$WT" -path "$WT/.git" -prune -o -path "$WT/.venv" -prune -o -path "$WT/node_modules" -prune \
      -o -path "$WT/dist" -prune -o -type f -newer "$RUN/current.env" -print 2>/dev/null | wc -l
  } | shasum | cut -c1-16
}
merged_pr() { gh pr list --head "$BR" --state merged --json number --jq '.[0].number' 2>/dev/null; }
open_pr() { gh pr list --head "$BR" --state open --json number --jq '.[0].number' 2>/dev/null; }
state() {
  local m o
  m=$(merged_pr)
  if [ -n "$m" ]; then echo "MERGED $m"; return; fi
  if [ "$PHASE" = dowork ]; then
    if [ -f "$WT/z/tickets/closed/$T" ] && grep -q '^Status: closed' "$WT/z/tickets/closed/$T"; then echo DONE; return; fi
    if [ -f "$WT/z/tickets/open/$T" ] && grep -q '^Status: blocked' "$WT/z/tickets/open/$T"; then echo BLOCKED; return; fi
  else
    o=$(open_pr)
    if [ -n "$o" ]; then echo "PR_OPEN $o"; return; fi
  fi
  echo NOTYET
}

start=$(date +%s)
fp_last=""
fp_since=$start
idle_rounds=0
nudged=0
unknown_rounds=0
while :; do
  t0=$(date +%s)
  r=$(orca terminal wait --terminal "$H" --for tui-idle --timeout-ms "$WIN_MS" --json 2>/dev/null)
  st=$(jq -r '.result.wait.status // "unknown"' <<<"$r" 2>/dev/null)
  sat=$(jq -r '.result.wait.satisfied // false' <<<"$r" 2>/dev/null)
  # Empty or non-JSON output from orca leaves jq silent; treat that as an unknown wait.
  [ -n "$st" ] || st=unknown
  [ -n "$sat" ] || sat=false
  now=$(date +%s)
  [ "$st" = exited ] && finish EXITED
  if [ "$st" = unknown ]; then unknown_rounds=$((unknown_rounds + 1)); else unknown_rounds=0; fi
  [ "$unknown_rounds" -ge 5 ] && finish EXITED
  [ $(((now - start) / 60)) -ge "$MAXMIN" ] && finish TIMEOUT
  # A wait that returned in under a minute did not block; pace every later check.
  [ $((now - t0)) -lt 60 ] && quick=1 || quick=0
  s=$(state)
  if [ "$sat" != true ] || busy; then
    fp=$(fingerprint)
    if [ "$fp" != "$fp_last" ]; then fp_last=$fp; fp_since=$now; fi
    if [ $(((now - fp_since) / 60)) -ge "$STALL_MIN" ]; then
      screen
      grep -qiE "$LIMIT_RE" "$SCREEN" && finish LIMIT
      finish STALLED
    fi
    idle_rounds=0
    [ "$quick" -eq 1 ] && sleep 60
    continue
  fi
  case "$s" in
    MERGED*) finish "$s" ;;
    DONE) finish DONE ;;
    BLOCKED) finish BLOCKED ;;
  esac
  screen
  grep -qiE "$LIMIT_RE" "$SCREEN" && finish LIMIT
  idle_rounds=$((idle_rounds + 1))
  if [ "$idle_rounds" -lt 3 ]; then sleep 30; continue; fi
  if [ "$nudged" -eq 0 ]; then
    nudged=1
    idle_rounds=0
    log nudge "$PHASE"
    orca terminal send --terminal "$H" --text "$NUDGE" --enter --wait-submit 20 --json >/dev/null 2>&1
    sleep 30
    continue
  fi
  case "$s" in PR_OPEN*) finish "$s" ;; esac
  finish IDLE_NOT_DONE
done
