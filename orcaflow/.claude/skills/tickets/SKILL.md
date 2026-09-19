---
name: tickets
description: Turns a goal into ordered, smallest-shippable tickets in z/tickets/open/, and reorders or appends to that order on request.
argument-hint: "<goal> [--priority user|must|nice] | --reorder | --add <brief> [--priority user|must|nice]"
---

# Tickets

Turn `$ARGUMENTS` into the smallest set of tickets that ship the goal, in the order a worker
should run them. Three modes: a plain goal (default), `--reorder`, and `--add <brief>`.

## 1. Ground first

- Read the newest file in `z/handoffs/` (highest timestamp prefix) other than `README.md`; if
  none exist, say so and continue.
- `ls z/tickets/open z/tickets/closed`.
- `date -u +%Y%m%d%H%M%S` for the timestamp to stamp on new files.
- For any repo lookup beyond these listings — does a symbol already exist, what does a file
  already do — dispatch the `scout` agent (Agent tool, `subagent_type: scout`) instead of
  reading files yourself. Keep the primary session small.

## 2. Plain goal: split and write

- Break the goal into tickets small enough that one `worker` finishes one in under ~30 minutes,
  each with a single verifiable acceptance check. Prefer more, smaller tickets over one broad one.
- Order by dependency: an earlier `NNN` must not need anything from a later `NNN`. Record real
  dependencies in each ticket's `Depends on:` field, not just filename order.
- Dedup guard: before creating a file, check whether the goal already names an existing ticket
  (open or closed). If so, do not create a duplicate — say in your reply which ticket covers it.
- Write each ticket with the template in `z/tickets/README.md` (read it there; do not duplicate
  it here). Filename: `NNN-YYYYMMDDHHMMSS-slug.md`. `slug` must be unique across `open/` and
  `closed/` ignoring the numeric and timestamp prefixes — grep both directories before picking.
- Record every scope assumption inside the ticket itself (Context or Out of scope); never stop
  to ask the user.
- Set `Owner:` per the README template: `worker` by default; a review, ship, or handoff ticket
  gets `Owner: primary` since the primary session runs those steps itself.
- Set `Priority:` from `--priority`; without the flag write `user`. `user` is for goals the human
  stated. `must` and `nice` are for follow-ups a session discovered while working a ticket
  (`/dowork` always passes one of those two); never write `user` for such a follow-up.

## 3. `--reorder`

- Renumber only the `NNN` prefix on existing open tickets to match the new priority. The
  timestamp and slug never change.
- Rename tracked files with `git mv old new`; rename untracked files with plain `mv`.
- Do not edit ticket bodies while reordering.

## 4. `--add <brief>`

- Write one new ticket for `<brief>`, numbered to run after every existing open ticket (highest
  `NNN` + 1). Apply the same dedup and slug-uniqueness checks as step 2.
- `Priority:` comes from `--priority` (default `user`). The queue is ordered by tier before
  `NNN`, so a `user` ticket added last still runs before every `must` and `nice` ticket, and a
  `must` or `nice` follow-up never runs before a `user` ticket, whatever its number.

## 5. Finish

- Stage the ticket files you wrote or renamed, by name — never `-A` or `.`.
- Commit: `Add tickets for <goal>` (or `Reorder tickets` / `Add ticket: <brief>` for the other
  modes), trailer `Co-Authored-By: <Model Name> <noreply@anthropic.com>` — the trailer form from
  CLAUDE.md.
- Print the resulting queue order as a numbered list
  (`python3 .claude/skills/do_all/scripts/queue.py list` prints it by tier, then `NNN`).
- Tell the user the next step is `/dowork` (one worktree, this session) or `/do_all` (unattended,
  one worktree per ticket, from the canonical checkout).
