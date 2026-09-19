---
name: handoff
description: Writes a handoff file from real repo state before context runs out or the session ends; with "resume" reads the newest one and continues its Next list.
argument-hint: "[slug or focus] | resume"
---

# Handoff

## Ground first (both modes)

- `git status --short`
- `git log --oneline -5`
- `git branch --show-current`
- `ls z/tickets/open`
- `orca worktree current --json` (ignore failure; not every session runs in one)
- `lsof -nP -iTCP -sTCP:LISTEN` — list open listeners, note any stray one in Gotchas, and stop
  it if it is yours and not needed for a follow-on session.

## Default mode: write

- `date -u +%Y%m%d%H%M%S` for the filename.
- Write `z/handoffs/YYYYMMDDHHMMSS-slug.md` using the template in `z/handoffs/README.md` (read
  it there; do not duplicate it here). Take the slug from `$ARGUMENTS` if given, else from the
  current focus.
- Keep it under 80 lines, facts only: what is true on disk right now, what to do next, what to
  avoid. No pasted code or logs — point at files, commits, and tickets instead.
- Commit the handoff file by name: `Write handoff <slug>`, trailer
  `Co-Authored-By: <Model Name> <noreply@anthropic.com>` — the trailer form from CLAUDE.md.
- Write the handoff BEFORE `/compact` or ending the session — not after.

## `resume` mode

- Read the newest file in `z/handoffs/` other than `README.md`; if none exist, say so and
  continue.
- Compare its `Branch` and sha against the ground-first output above.
- If they still match, act on its `## Next` list in order.
- If they have drifted — different branch, different sha, moved worktree — do not trust the
  stale `Next` list blindly: note the drift at the top of a fresh handoff first, then continue.
