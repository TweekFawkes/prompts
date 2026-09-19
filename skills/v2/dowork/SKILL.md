---
name: dowork
description: Drain z/tickets/open by priority tier (user, must, nice) then lowest number, one worker subagent per ticket, verify, close, file tagged follow-ups, handoff, then /ship.
argument-hint: "[ticket filename] [--one | --until NNN]"
---

# Drain the ticket queue

Drains the open ticket backlog. The user is away; never ask questions, never stop the loop for
one blocked ticket.

## Preconditions

1. Confirm `git branch --show-current` is on any branch other than `main`, inside an Orca
   worktree, not the canonical checkout. If either is false, stop and say so.
2. Install dependencies as CLAUDE.md says, if not already done.
3. Read the newest file in `z/handoffs/` (highest timestamp) other than `README.md`, for what is
   already true on disk; if none exists, run `/handoff` first so progress has somewhere to land.
4. `python3 .claude/skills/do_all/scripts/queue.py list` to get the queue in pick order.

## Loop, one ticket at a time

Pick order is priority tier first, then `NNN`: tier order is `user`, `must`, `nice` from each
ticket's `Priority:` line (a missing line counts as `user`), and within a tier the lowest `NNN`
runs first. Only tickets whose `Depends on` tickets are all in `closed/` qualify; skip tickets
whose Status is blocked. `queue.py next` prints exactly that pick, so never compute it by hand.
If an argument names a specific ticket file, do that one first. `--one` stops the loop after one
ticket closes or blocks, and combines with a filename: `/dowork <file> --one` does that ticket
and nothing else. `--until NNN` stops once a ticket numbered NNN has closed or blocked. A ticket
with `Owner: primary` is executed by the primary session itself (no worker dispatch): follow the
ticket's Steps, then close it as below, under the attempt ladder's three-round cap — after three
failed rounds, mark it blocked and continue or stop per the normal rules. A ticket whose Steps run
`/ship` is last: `/ship` closes it and writes the final handoff itself; steps e, f, and g are
skipped, and the loop ends after `/ship` returns.

a. **Dispatch the worker.** Call the Agent tool with `subagent_type: worker` and this exact prompt,
   filling in the two paths. The primary session does not read the ticket body beyond its title
   and `## Acceptance` lines; the worker reads the rest.

```
Implement ticket <path> in <worktree path>. Read CLAUDE.md, then the ticket. Touch only files the ticket names. Run the acceptance checks, then the test and lint commands from CLAUDE.md. Fill the ticket's ## Result section. Do not commit, do not move the ticket. Reply with the receipt format from your agent definition, at most 150 words.
```

b. **Read the receipt.** Parse `STATUS`, `CHANGED`, `CHECKS`, `ASSUMED`, `BLOCKER`, `FOLLOWUPS`.
   Do not read the worker's transcript or the diff yourself at this point.

c. **Verify cheaply, yourself, from the primary session:**
   - Run the test and lint commands listed in CLAUDE.md under Commands; tail the output.
   - `git status --short` — every line must be a file inside the ticket's declared scope, the
     ticket file itself, or `z/handoffs/*`. Anything else means the worker touched files it should
     not have; treat it as a failure for the attempt ladder below.

d. **Attempt ladder** on a failed check or `STATUS: blocked`:
   - Attempt 2: re-dispatch the same worker prompt, appended with: "Attempt 2 of 3. Previous
     attempt failed with: <last 20 lines>. Fix only that."
   - Attempt 3: same prompt again, but call the Agent tool with `model: "opus"` to escalate.
   - After 3 failed attempts: set `Status:` to `blocked`, e.g.
     `perl -pi -e 's/^Status: open$/Status: blocked/' <file>`, fill `## Result` with what was
     tried, and leave it under its original filename in `open/` — never rename or move it; other
     tickets' `Depends on:` lines reference it, and the pick rule already skips blocked tickets.

e. **Close a ticket that passed:**
   1. Confirm `## Result` is filled. `dowork` itself, not the worker, then sets `Status: closed`,
      e.g. `perl -pi -e 's/^Status: open$/Status: closed/' <file>` (check line 3 first: a worker
      sometimes writes `Status: done`; normalize that to `closed` too).
   2. `git mv z/tickets/open/<file> z/tickets/closed/<file>` (plain `mv` then `git add <file>` if
      the ticket was never committed).
   3. Stage every changed file by name — never `-A`, never `.`.
   4. Commit: `<Ticket title> (closes NNN)`, trailer
      `Co-Authored-By: <Model Name> <noreply@anthropic.com>` — the trailer form from CLAUDE.md.
   5. `git status --short` must now be empty.

   Exception: a ticket whose Steps run `/ship` is closed by `/ship` itself before the push; do
   not close it here.

f. **File follow-ups, tagged.** The receipt's `FOLLOWUPS` line lists what the worker noticed but
   did not do, each tagged `must` or `nice`. For each entry, at most two per ticket, run
   `/tickets --add "<brief>" --priority must` or `--priority nice`. `must` means the work just
   shipped is wrong or unverifiable without it: a defect it exposed, a failing check outside its
   scope, a review BLOCK deferred to a ticket. Everything else is `nice`. Never `--priority user`;
   that tier belongs to the human. When the ticket just closed is itself `Priority: nice`, file
   nothing: its Result keeps the notes as text. A follow-up that duplicates an open or closed
   ticket is not filed. `/tickets --add` commits on this branch, so the new ticket lands on main
   with the PR and runs after every remaining `user` ticket, whatever its number.

g. **Record progress.** Append one bullet under the newest handoff (other than `README.md`)'s
   `## Done` section naming the closed ticket and its commit. Then stage and commit it by name:
   `git add z/handoffs/<file> && git commit -m "Update handoff: <ticket NNN>"`, trailer
   `Co-Authored-By: <Model Name> <noreply@anthropic.com>` — the trailer form from CLAUDE.md. The
   working tree must be clean before the next ticket is dispatched. Every third closed ticket,
   instead run `/handoff` to start a fresh handoff file. After the reviewer runs and returns
   `VERDICT: GO`, write `Review: VERDICT GO at <short sha>` into that same handoff's `Review:`
   line, then commit that the same way.

   Exception: skipped for the `/ship` ticket — `/ship` writes its own final handoff.

Repeat the loop until `open/` is empty, only blocked tickets remain, a `--one`/`--until` stop
condition is reached, or no open ticket has all of its `Depends on` closed. In that last case,
print the queue state (`python3 .claude/skills/do_all/scripts/queue.py list`) and the recommended
next command, then stop.

## After the loop

Record at loop start whether `open/` contains any `Owner: primary` ticket for review or for
ship. Those tickets own their steps and run in pick order like any other. Run the implicit tail
(reviewer, then `/ship`) only when no such ticket existed at loop start.

Otherwise (no review or ship ticket existed at loop start): if `open/` is empty or contains only
blocked tickets, dispatch the reviewer agent (`subagent_type: reviewer`, base `origin/main`, given
the list of tickets this run closed). Route any `BLOCK` or `FIX` finding to a worker to resolve,
then re-run the primary-side verification in step c. Once the reviewer's verdict is `GO`, invoke
`/ship`. If the stop condition was `--one` or `--until` and pickable tickets remain in `open/`, do
not ship — print the current queue state and the exact next command (`/dowork`,
`/dowork --until NNN`, or `/ship` when the caller is `/do_all`) instead.

## Context discipline

The primary session never `cat`s large files, full diffs, or worker transcripts — it reads
receipts and the commands in step c only. Anything longer belongs in a ticket's `## Result` or a
handoff file, not in chat output.

## Server hygiene

Any server a worker started must be stopped before that ticket is considered closed. Record
`lsof -nP -iTCP -sTCP:LISTEN` before dispatching the ticket, then run it again after; kill only
the listeners that appeared in between, not ones that were already running.
