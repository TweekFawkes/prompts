# Handoffs

A handoff lets a fresh session continue without replaying the old one. Write one after every
milestone, before compaction, and before ending a session. The newest file is the first thing a
new session reads.

Filename: `YYYYMMDDHHMMSS-slug.md`, timestamp from `date -u +%Y%m%d%H%M%S` (drop `-u` and set
`TZ` for local time).

Keep it under 80 lines. Facts only: what is true on disk right now, what to do next, what to
avoid. Do not paste code or logs; point at files, commits, and tickets instead.

The Review line records the newest reviewer verdict and the sha it applied to; `pending` means a
review is running or came back NO-GO and fixes are in flight. `/ship` skips a re-review when the
GO verdict's sha is HEAD or every commit since it touches only `z/`.

## Template

```markdown
# Handoff: <slug>

Written: YYYY-MM-DD HH:MM (UTC)
Branch: <branch> at <short sha> in <worktree path>
Orca status: <todo|in-progress|in-review|completed>
Review: VERDICT GO at <short sha> | pending at <short sha> | none

## Goal
One or two sentences on the overall objective.

## Done
- Ticket `NNN-...` closed: one line on what changed (PR #, commit).

## In progress
- Ticket `NNN-...`: current state, last command run, what remains.

## Next
1. First action a fresh session should take.
2. Then this.

## Decisions and assumptions
- Decision, and why, in one line each.

## Gotchas
- Anything that cost time: flaky test, orphaned server on port N, tool quirk.
```
