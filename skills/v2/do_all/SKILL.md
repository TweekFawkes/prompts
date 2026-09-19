---
name: do_all
description: Unattended drain of the whole open-ticket queue from the canonical checkout: one fresh Orca worktree plus a Claude child session per ticket running /dowork then /ship, user tickets before must before nice, canonical main synced after each merge, until the queue is empty. Use for "/do_all", "do all the tickets", "drain the backlog overnight".
argument-hint: "[--dry-run] [--max N] [--tiers user,must,nice] [--resume] [--clean]"
---

# Do all

Runs from the canonical checkout on `main`. This session is a thin dispatcher: it picks the next
ticket, cuts a worktree, launches a child Claude session there, waits, checks ground truth on
disk and on GitHub, syncs `main`, logs one line, and repeats. It never edits code, never reads a
diff, and never commits on `main`. The user is away: never ask, never stop for one failed ticket.

Set `PREFIX` in every prelude below to the same branch prefix as `CLAUDE.md` (default `agent`).
Child branches are `$PREFIX/da-NNN-slug`. Add `z_loops/` to the repo's `.gitignore` — run state
is host-local and must not be committed.

## Why the tiers exist

Earlier unattended loops stalled because child sessions filed follow-up tickets and then worked
those before the tickets the human wrote. Every ticket now carries `Priority: user | must | nice`
(`z/tickets/README.md`). This loop works every `user` ticket first, then `must`, then `nice`;
`scripts/queue.py` recomputes that order from disk each iteration, so nothing a child files can
jump the queue. A child can only file `must` or `nice` (`/dowork` step f), and a ticket that a
child branch (`$PREFIX/da-*`) introduced while claiming `user` is demoted to `must` before it
can be picked (step 2c). A `user` ticket that reaches `main` any other way mid-run stays `user`.

## Flags

- `--dry-run`: print the queue order and the first pick; create nothing, touch no run state.
- `--max N`: stop after N tickets were attempted (default 30).
- `--tiers user,must,nice`: which tiers to work, always in this order (default all three;
  `--tiers user` works only the human's tickets).
- `--resume`: reuse the newest run under `z_loops/do_all/` (its manifest and attempted list)
  instead of starting a new one.
- `--clean`: after a verified merge, remove the worktree and its local branch with
  `orca worktree rm` (default keeps them and closes only the child terminal).

## Shell rules for every block below

The Bash tool runs zsh and forgets variables between calls. Every block therefore starts with
this prelude (written `<prelude>` below):

```
CANON=$(git rev-parse --show-toplevel); cd "$CANON"; RUN=$(cat "$CANON/z_loops/do_all/CURRENT"); Q="$CANON/.claude/skills/do_all/scripts/queue.py"; PREFIX=agent
```

Blocks that need the ticket in flight add, on the next line, `source "$RUN/current.env"`
(written `<env>` below). `current.env` exists only from step 2b of the first iteration on.

Never write a bare glob (`for f in dir/*.md`): zsh aborts the whole call when it matches
nothing. Use `find` or `git ls-files`. Log lines are
`printf '%s\t%s\t%s\t%s\n' "$(date +%FT%T)" <event> <ticket> "<detail>" >> "$RUN/log.tsv"` where
`<event>` is exactly one of `start launch demote nudge ship merged blocked failed limit end` and
the reason goes in `<detail>`. Per-iteration files in the run dir are keyed by `$NAME`
(`da-NNN-slug`, unique per worktree), never by `NNN` alone: a child may file a new ticket that
reuses a closed ticket's number.

## 0. Preconditions (one Bash call)

```
CANON=$(git rev-parse --show-toplevel); cd "$CANON"
git branch --show-current                                     # must print main
git fetch origin && git rev-list --count origin/main..HEAD    # must print 0
git status --short | grep -vE '^\?\? z/(tickets/open|handoffs)/'   # must print nothing
orca status --json | jq -c .ok; gh auth status 2>&1 | head -2
# Install dependencies as CLAUDE.md says, if the project is not already runnable.
```

Stop with the failing line if a check fails: a canonical checkout ahead of `origin/main` or with
dirty tracked files is the human's to resolve. Untracked files under `z/tickets/open/` and
`z/handoffs/` are the inbox and are expected.

## 1. Start, resume, or dry-run

`--dry-run` first, because it must not touch run state:

```
CANON=$(git rev-parse --show-toplevel); cd "$CANON"; git pull --ff-only origin main; Q="$CANON/.claude/skills/do_all/scripts/queue.py"
python3 "$Q" list; python3 "$Q" next
```

Print both and stop. Otherwise, first replay the inbox of a run that crashed between steps 2c and
2i (its files sit only in the gitignored `inbox-backup/`); this is a no-op after a clean run:

```
CANON=$(git rev-parse --show-toplevel); cd "$CANON"; git fetch origin
PREV=$(cat "$CANON/z_loops/do_all/CURRENT" 2>/dev/null); if [ -n "$PREV" ] && [ -d "$PREV/inbox-backup" ]; then (cd "$PREV/inbox-backup" && find . -type f -name '*.md' | sed 's#^\./##') | while read -r f; do [ -e "$CANON/$f" ] && continue; [ -n "$(git ls-tree --name-only origin/main "$f")" ] && continue; [ -n "$(git ls-tree --name-only origin/main "z/tickets/closed/$(basename "$f")")" ] && continue; mkdir -p "$(dirname "$CANON/$f")" && cp "$PREV/inbox-backup/$f" "$CANON/$f" && echo "REPLAYED $f"; done; fi
```

A replayed file is untracked again in canonical and lands through the next worktree like any
other inbox file. Then start a run:

```
CANON=$(git rev-parse --show-toplevel); cd "$CANON"; git pull --ff-only origin main
TS=$(date -u +%Y%m%d%H%M%S); RUN="$CANON/z_loops/do_all/$TS"
mkdir -p "$RUN/inbox-backup"; echo "$RUN" > "$CANON/z_loops/do_all/CURRENT"
find z/tickets/open -maxdepth 1 -name '*.md' -exec basename {} \; | grep -vi '^readme' | sort > "$RUN/manifest.txt"
: > "$RUN/attempted.txt"; : > "$RUN/log.tsv"
echo "user,must,nice" > "$RUN/tiers.txt"; echo 30 > "$RUN/max.txt"; echo no > "$RUN/clean.txt"
printf '%s\tstart\t-\tmain %s\n' "$(date +%FT%T)" "$(git rev-parse --short HEAD)" >> "$RUN/log.tsv"
Q="$CANON/.claude/skills/do_all/scripts/queue.py"
python3 "$Q" list --manifest "$RUN/manifest.txt" --attempted "$RUN/attempted.txt" --tiers "$(cat "$RUN/tiers.txt")"
```

Write `--tiers`, `--max`, and `--clean` into `tiers.txt`, `max.txt`, and `clean.txt`. With
`--resume`, run the replay block and the pull only: `RUN` already sits in
`z_loops/do_all/CURRENT`, and its manifest, attempted list, and log are kept. `z_loops/` is
gitignored; the run dir is host-local state and survives this session.

## 2. One iteration per ticket

### a. Sync and pick

```
<prelude>
git pull --ff-only origin main
if [ "$(wc -l < "$RUN/attempted.txt")" -ge "$(cat "$RUN/max.txt")" ]; then echo MAX_REACHED; else python3 "$Q" next --manifest "$RUN/manifest.txt" --attempted "$RUN/attempted.txt" --tiers "$(cat "$RUN/tiers.txt")"; fi
```

`NONE` or `MAX_REACHED` ends the loop (go to section 3). Otherwise the printed filename is `T`.

### b. Cut the worktree and record the iteration

```
<prelude>
T=<file>; NNN=${T:0:3}; SLUG=$(echo "$T" | sed -E 's/^[0-9]{3}-[0-9]{14}-//; s/\.md$//' | cut -c1-32); NAME="da-$NNN-$SLUG"
git show-ref --verify -q "refs/heads/$PREFIX/$NAME" && NAME="$NAME-$(date +%H%M%S)"
orca worktree create --name "$NAME" --repo "path:$CANON" --base-branch main --no-parent --json > "$RUN/wt-$NAME.json"
WT=$(jq -r .result.worktree.path "$RUN/wt-$NAME.json"); BR=$(jq -r '.result.worktree.branch | sub("^refs/heads/";"")' "$RUN/wt-$NAME.json")
[ -d "$WT/z/tickets/open" ] || echo "BAD_WORKTREE $WT"
printf 'CANON=%s\nRUN=%s\nT=%s\nNNN=%s\nNAME=%s\nWT=%s\nBR=%s\n' "$CANON" "$RUN" "$T" "$NNN" "$NAME" "$WT" "$BR" > "$RUN/current.env"
echo "$T" >> "$RUN/attempted.txt"; echo "$WT $BR"
```

`BAD_WORKTREE` means the create failed: log `failed` with detail `worktree-create`, and go to
step a (the ticket is attempted; the run report shows it). `--base-branch main` is the shared
local `main` that step a just fast-forwarded. A ticket goes into `attempted.txt` before its child
starts, so a crash mid-iteration can never loop on it. The branch name must start with
`$PREFIX/da-`; `queue.py audit --child-prefix "$PREFIX/da-"` recognizes child-filed tickets by
that prefix in the merge commit that introduced them.

### c. Land the inbox and demote impostors

Untracked files under `z/tickets/open/` and `z/handoffs/` in the canonical checkout are the
human's inbox (this session never commits on `main`). Copy them into the worktree and commit them
there so they ship with this PR, then move the canonical copies aside into the run dir so the
child's `/ship` can fast-forward canonical `main` without tripping over untracked files. They come
back in step i (not carried by the merge) or on any failure (steps d, f, h). Then demote any open
ticket that a child branch introduced while claiming `user`.

```
<prelude>
<env>
git ls-files --others --exclude-standard -- z/tickets/open z/handoffs | grep -v "$(basename "$RUN")-do-all-run.md" > "$RUN/inbox-$NAME.txt"
while read -r f; do [ -n "$f" ] || continue; mkdir -p "$(dirname "$RUN/inbox-backup/$f")" && cp "$CANON/$f" "$WT/$f" && git -C "$WT" add "$f" && mv "$CANON/$f" "$RUN/inbox-backup/$f" || { echo "INBOX_COPY_FAILED $f"; continue; }; case "$f" in z/tickets/open/*) basename "$f" >> "$RUN/manifest.txt";; esac; done < "$RUN/inbox-$NAME.txt"
python3 "$Q" audit --manifest "$RUN/manifest.txt" --open "$WT/z/tickets/open" --closed "$WT/z/tickets/closed" --git "$WT" --child-prefix "$PREFIX/da-" > "$RUN/demote-$NAME.txt"
while read -r f; do [ -n "$f" ] || continue; python3 "$Q" demote "$WT/z/tickets/open/$f" && git -C "$WT" add "z/tickets/open/$f" && printf '%s\tdemote\t%s\tchild-filed ticket claimed user\n' "$(date +%FT%T)" "$f" >> "$RUN/log.tsv"; done < "$RUN/demote-$NAME.txt"
git -C "$WT" diff --cached --quiet || git -C "$WT" commit -q -m "Land orchestrator inbox and normalize ticket priorities" -m "Co-Authored-By: <Model Name> <noreply@anthropic.com>"
wc -l < "$RUN/inbox-$NAME.txt"; wc -l < "$RUN/demote-$NAME.txt"
```

A canonical inbox file is moved only after its copy is staged in the worktree, so
`INBOX_COPY_FAILED` leaves the original in place. Restoring the inbox (used by steps d, f, h, and
i) is this one line; it never overwrites a file that reappeared on `main`:

```
while read -r f; do [ -n "$f" ] && [ ! -e "$CANON/$f" ] && [ -e "$RUN/inbox-backup/$f" ] && cp "$RUN/inbox-backup/$f" "$CANON/$f"; done < "$RUN/inbox-$NAME.txt"
```

### d. Launch the child session

```
<prelude>
<env>
orca worktree set --worktree "name:$NAME" --workspace-status in-progress --comment "do_all $(basename "$RUN"): $T" --json | jq -c .ok
orca terminal create --worktree "name:$NAME" --title "$NAME" --command "claude --model 'claude-fable-5-1[1m]' --effort xhigh --permission-mode bypassPermissions" --json > "$RUN/term-$NAME.json"
H=$(jq -r .result.terminal.handle "$RUN/term-$NAME.json"); echo "H=$H" >> "$RUN/current.env"
orca terminal wait --terminal "$H" --for tui-idle --timeout-ms 120000 --json | jq -c .result.wait.satisfied
orca terminal send --terminal "$H" --text "/dowork $T --one" --enter --wait-submit 20 --json | jq -c .result.send.prompt.stages
printf '%s\tlaunch\t%s\t%s %s %s\n' "$(date +%FT%T)" "$T" "$NAME" "$WT" "$H" >> "$RUN/log.tsv"
```

The send result must list `turn_started`. If it does not, send `--text "" --enter` once and read
the screen (`orca terminal read --terminal "$H" --screen --json | jq -r '.result.terminal.tail[]' | tail -6`);
if the prompt still did not start, log `failed` with detail `launch`, restore the inbox, leave
the worktree, and go to step a.

### e. Wait for `/dowork` (background)

Call the Bash tool with `run_in_background: true` and this exact command:

```
bash "$(git rev-parse --show-toplevel)/.claude/skills/do_all/scripts/wait_child.sh" "$(cat "$(git rev-parse --show-toplevel)/z_loops/do_all/CURRENT")" dowork
```

Do nothing else while it runs; one wait per terminal, never two. When the completion notification
arrives, read the verdict: `<prelude>`, `<env>`, `cat "$RUN/verdict-dowork-$NAME.txt"`. If the
task ended and that file is missing, run the same command again; it is idempotent.

### f. Act on the `/dowork` verdict

- `DONE`: go to step g.
- `MERGED <pr>`: the ticket was the last pickable one in that worktree, so `/dowork` reviewed
  and shipped by itself; go to step i.
- `BLOCKED`: `/dowork` marked the ticket blocked after three attempts. Log `blocked` with
  detail `$WT`, set the card comment, restore the inbox, keep the worktree and terminal, go to
  step a.
- `IDLE_NOT_DONE`, `STALLED`, `TIMEOUT`, `EXITED`: log `failed` with detail `<verdict> $WT`;
  the last screen is in `$RUN/screen-dowork-$NAME.txt`
  (`grep -iE 'error|blocked|limit|question' "$RUN/screen-dowork-$NAME.txt" | tail -3`). Restore
  the inbox, keep the worktree and its terminal for the human, comment the card, go to step a.
- `LIMIT`: the child hit a usage limit. Log `limit`, restore the inbox, write the report
  (step j), and stop the whole run; the chat summary names the reset time from the screen file.

Card comment: `orca worktree set --worktree "name:$NAME" --comment "do_all: <verdict> $T" --json | jq -c .ok`.

### g. Ship

```
<prelude>
<env>
orca terminal send --terminal "$H" --text "/ship" --enter --wait-submit 20 --json | jq -c .result.send.prompt.stages
printf '%s\tship\t%s\tsent\n' "$(date +%FT%T)" "$T" >> "$RUN/log.tsv"
```

Then the same background wait as step e with `ship` as the second argument; the verdict lands
in `$RUN/verdict-ship-$NAME.txt`.

### h. Act on the `/ship` verdict

- `MERGED <pr>`: go to step i.
- `PR_OPEN <pr>`: the PR exists but did not merge (conflict, not mergeable). Log `failed` with
  detail `pr-open <pr> $WT`, restore the inbox, leave the PR for the human, go to step a.
- `IDLE_NOT_DONE`: `/ship` stopped on purpose (secret-scan hit, three NO-GO review rounds) or
  died; the screen file says which. Log `failed` with detail `ship: <first matching line>`,
  restore the inbox, go to step a.
- `STALLED`, `TIMEOUT`, `EXITED`, `LIMIT`: as in step f.

### i. Verify `main`, log, tidy

```
<prelude>
<env>
git fetch origin && git pull --ff-only origin main
git ls-tree --name-only origin/main "z/tickets/closed/$T"        # must print the path
while read -r f; do [ -n "$f" ] || continue; case "$f" in z/tickets/open/$T) continue;; esac; [ -n "$(git ls-tree --name-only origin/main "$f")" ] || echo "NOT_CARRIED $f"; done < "$RUN/inbox-$NAME.txt"
git rev-parse --short HEAD
git -C "$WT" status --porcelain | wc -l; git -C "$WT" log --oneline origin/main..HEAD | wc -l   # both 0
```

If the closed ticket is not on `origin/main`, the merge did not carry it: log `failed` with
detail `merge-missing-ticket`, restore the inbox, keep the terminal open, go to step a. Any
`NOT_CARRIED` file gets restored the same way (the restore line skips files that exist). Then log
`merged` with detail `PR #<n> main <sha>`, close the child terminal
(`orca terminal close --terminal "$H" --tab --json | jq -c .ok`), and with `clean.txt` = `yes`
and both counts 0, also `orca worktree rm --worktree "name:$NAME" --json` (never `--force`).
Any listener the child left behind: `lsof -nP -iTCP -sTCP:LISTEN | grep -i python`; kill only
PIDs whose cwd is `$WT`.

### j. Report after every iteration

```
<prelude>
python3 "$Q" report --run "$RUN" > "$RUN/report.md"
R="z/handoffs/$(basename "$RUN")-do-all-run.md"; if git ls-files --error-unmatch "$R" >/dev/null 2>&1; then echo "report already tracked; kept only in $RUN"; else cp "$RUN/report.md" "$R"; fi
```

The copy under `z/handoffs/` stays untracked on purpose; the next `/do_all` run lands it through
its first worktree like any other inbox file, and a fresh session reads it first because it is the
newest handoff. Once it is tracked (after that landing) it is never rewritten, so canonical never
turns dirty. Print one chat line: `N merged, M failed/blocked, next: <file or NONE>`. Then go to
step a.

## 3. End of run

Log `end`, write the report once more (step j), and print in chat: merged PRs with links,
blocked or failed tickets with their worktree paths, tickets that appeared during the run (from
the report), and the next pick. Nothing else.

## Context discipline

Every Bash call prints at most about ten lines: `jq -c`, `tail`, `wc -l`. Never `cat` a ticket, a
diff, a transcript, or a whole screen file; a failure gets at most
`grep -iE 'error|blocked|no-go|secret|limit' "$RUN/screen-dowork-$NAME.txt" "$RUN/screen-ship-$NAME.txt" | tail -5`.
Worktrees are never entered for editing; `git -C` and `orca` do everything from the canonical
checkout.

## Gotchas

- One background `wait_child.sh` per terminal at a time. Re-arming while one runs means two
  waits fight over the same terminal.
- `orca terminal send` submits one short line reliably; multi-line text gets pasted, not
  submitted. All policy the child needs already lives in `/dowork`, `/ship`, and `CLAUDE.md`.
- `orca terminal wait --for tui-idle` returns satisfied when the child's turn ends even if a
  background shell it started still runs; the disk and GitHub checks in `wait_child.sh` decide,
  never idle alone. A wait that returns in under a minute is paced with a sleep so an Orca
  hiccup cannot hot-loop `gh` and `find`; five unknown wait results in a row count as `EXITED`.
- `orca worktree create --base-branch main` uses the shared local `main`; keep the pull in step a
  ahead of the cut.
- A ticket attempted once in a run is never retried in that run, so a failure cannot loop.
  `--resume` keeps that list; a fresh run clears it. A restored inbox ticket shows as
  `skip:attempted` in the report until the next run.
- The child's `/dowork --one` ships by itself when the ticket it closed was the last pickable one
  in its worktree; the `MERGED` verdict in step f covers that.
- Weekly usage shows in the child's status line (`7d:` bar); `LIMIT` stops the run instead of
  turning every remaining ticket into `failed`.
- Verified 2026-09-19 with Orca CLI on Claude Code 2.1.277: worktree path at
  `.result.worktree.path`, terminal handle at `.result.terminal.handle`, send stages at
  `.result.send.prompt.stages`, wait flag at `.result.wait.satisfied`, screen lines at
  `.result.terminal.tail[]`; `wait_child.sh` DONE, BLOCKED, and nudge-then-IDLE_NOT_DONE paths
  exercised against a live probe terminal.
