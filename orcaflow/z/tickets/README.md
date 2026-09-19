# Tickets

One ticket is the smallest unit of work that can be built, verified, and closed on its own.
Open tickets live in `open/`, ordered by priority tier and then by the `NNN` prefix (lowest runs
first within a tier). A finished ticket is moved to `closed/` after its Result is filled and Status
is set to closed, with `git mv` (plain `mv` if it was never committed).

Filename: `NNN-YYYYMMDDHHMMSS-slug.md`

- `NNN` is unique across `open/` and orders tickets within a tier (`001`, `002`, ...). Renumber only the prefix when priorities change.
- `YYYYMMDDHHMMSS` is the creation time from `date -u +%Y%m%d%H%M%S` (drop `-u` and set `TZ` for local time).
- `slug` is verb-led kebab-case, unique across `open/` and `closed/` ignoring prefixes.

Skills: `/tickets` writes and reorders tickets, `/dowork` drains them, `/do_all` drains them
unattended one worktree per ticket, `/handoff` records progress.

Owner is worker by default. Owner: primary marks a ticket the primary session runs itself
(review, ship, handoff) instead of dispatching a worker. `/do_all` skips Owner: primary review and
ship tickets, because every worktree it cuts reviews and ships its own PR.

Priority decides which tickets run first, across the whole queue:

- `user`: the human wrote it or asked for it. Always worked first. A ticket without a Priority
  line counts as `user`.
- `must`: a follow-up a session discovered that the shipped work is wrong or unverifiable
  without (a defect it exposed, a failing check outside its scope, a review BLOCK deferred to a
  ticket). Worked after every `user` ticket.
- `nice`: an improvement, cleanup, or NIT that can wait. Worked last.

Pick order is `user` before `must` before `nice`, then lowest `NNN`. A session working a ticket
files at most two follow-ups, tags each `must` or `nice`, never `user`, and files none when the
ticket it worked was itself `nice` (it notes them in Result as text instead). The human sets the
day's focus by writing `user` tickets; `.claude/skills/do_all/scripts/queue.py list` prints the
effective order.

## Template

```markdown
# <Title: verb-led, one line>

Status: open | blocked | closed
Created: YYYY-MM-DD HH:MM (UTC)
Depends on: <ticket filenames or none>
Owner: worker | primary
Priority: user | must | nice

## Goal
One paragraph. What exists when this ticket is done and why it matters to the customer.

## Context
- Files and symbols to touch, with paths.
- Relevant decisions from handoffs or earlier tickets.

## Steps
1. Bounded action.
2. Bounded action.

## Acceptance
- [ ] Verifiable check (a command and its expected result, or a file that must exist).
- [ ] Test command from CLAUDE.md under Commands green.
- [ ] Lint/format command from CLAUDE.md under Commands green.

## Out of scope
- Anything tempting but not required. File a new ticket instead.

## Result
Filled at close: what changed, commands run, assumptions made, follow-up tickets filed.
```
