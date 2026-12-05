---
name: tickets-and-handoffs
description: Tracks multi-step work on disk so it survives context limits and new sessions. Use to split a goal into numbered tickets under z/tickets/, to write a handoff note under z/handoffs/ after a milestone, before context gets heavy or before a session ends with work left, and to resume from the newest handoff ("resume", "pick up where we left off", "what's next"). Standalone; for the Orca workflow use the orcaflow handoff and tickets skills instead.
argument-hint: "plan <goal> | handoff [slug] | resume"
---

# Tickets and handoffs

Pick the mode from `$ARGUMENTS`, or from the request if no argument is given.

**Timestamp format: `YYYYMMDDHHMMSS`, in UTC.**
- Bash: `date -u +%Y%m%d%H%M%S`
- PowerShell: `(Get-Date).ToUniversalTime().ToString('yyyyMMddHHmmss')`

## plan: split a goal into tickets
- One ticket is the smallest change that ships and can be verified on its own.
- File name: `z/tickets/open/NNN-<timestamp>-<slug>.md`. NNN is the work order, continuing after the highest number in `open/` and `closed/`.
- Template:
  ```markdown
  # NNN: <title>
  Status: open
  ## Goal
  ## Acceptance
  - [ ] <a check someone can run>
  ## Files
  ## Notes
  ```
- **Working a ticket:** set `Status: in-progress`, and record assumptions and decisions under Notes.
- **Done:** all Acceptance boxes are checked and the project's checks pass. Move the file to `z/tickets/closed/`: `git mv` if it is tracked, plain `mv` otherwise.
- **Blocked:** set `Status: blocked`, write what you tried under Notes, and move to the next ticket.

## handoff: write one
**When:** after each milestone; before context gets heavy (hand off first, compact second); before ending a session with work left.

1. **Ground in real state, not memory:** `git status --short`, `git log --oneline -5`, `git branch --show-current`, and `ls z/tickets/open`.
2. **Write** `z/handoffs/<timestamp>-<slug>.md`, under 80 lines, facts only:
   ```markdown
   # Handoff: <slug>
   ## Done
   - <change>, verified by <command and result>
   ## State on disk
   Branch, uncommitted files, anything left running.
   ## Next
   1. <first step, concrete enough to start without rereading the session>
   ## Gotchas and assumptions
   ## Open questions for the user
   ```

## resume
1. Read the newest `z/handoffs/*.md` by its filename timestamp, skipping any README.
2. Check its claims against `git status --short` and `git log --oneline -5`. Where they differ, trust the repo and note the difference.
3. Continue from its Next list, then the lowest-numbered open ticket.
