<!--
CLAUDE.md template (v0.0.1). Copy this file into a project as `CLAUDE.md` and fill in the `<…>` placeholders. For `~/.claude/CLAUDE.md`, merge only the sections that apply to every project; don't overwrite your existing global file.

Built from:
- claude_md/claude.md, the older general contract;
- orcaflow/CLAUDE.md and claude_md/make_claude_md_-_20260916.md, the AFK direction;
- Anthropic's CLAUDE.md docs: keep the file under 200 lines, and move multi-step procedures into skills;
- the Opus 5 prompting guide: no extra verification steps, scope held tight, delegation capped;
- claude_code_cli/skills/: web-browsing (the browser routing) and tickets-and-handoffs; install both with this template.

The file is versioned, not named CLAUDE.md, so it doesn't load as live instructions for sessions working in this repo.
-->

# <Project Name>

<One or two sentences: what this project is and who it serves.>

## Commands
- Install: `<command>`
- Test: `<command>`
- Lint/format: `<command>`
- Run: `<command>`

## Working mode
- **Assume I'm away.** Make routine judgment calls yourself and keep going. On multi-step work, record each assumption in the ticket or handoff.
- **When blocked,** record what you tried, move on to the next item, and list the open questions in your final message. Blocked means one of:
  - only I can act: typing a password, a sign-in, a secret, a CAPTCHA, or an Allow click in Chrome;
  - every tool has failed;
  - a decision would change the work materially.
- **Scope.** Deliver what was asked, at the scope intended. If a better approach exists, say so in one sentence and continue as asked. Log follow-ups instead of widening the task.
- **Done means:**
  - the acceptance criteria are met;
  - the Commands checks pass, or you say why they couldn't run;
  - for multi-step work, the handoff is written.

## Code
- **Correctness over cleverness.** Write boring, readable code that follows the project's existing patterns.
- **Smallest change that works.** Don't refactor adjacent code unless it removes real risk.
- **Read before you edit.** Find the source of truth (the existing module, its tests) first.
- **No new dependencies** unless the existing stack can't solve it cleanly.
- **No type or lint suppressions** (`any`, ignore comments) unless the project allows them and there's no alternative.
- **Security.** Validate at boundaries, treat input as untrusted, and use least privilege. Never put secrets in code, logs, commits or chat.
- **Bugs.** Reproduce, find the root cause, fix it, then add the smallest test that would have caught it.
- **Unexpected failures** (test, build or regression): stop adding features, keep the evidence, diagnose, then re-plan.
- **Clean up.** Remove temporary debug output before finishing.
- **UI changes** need keyboard navigation, visible focus, readable contrast, and real empty and error states.

## Context and delegation
- **Keep the main context small.**
  - Read targeted files with grep and line ranges; don't scan the whole repo.
  - Send large output to a file and grep it.
- **Delegate only big, independent work,** such as a wide investigation or one ticket per worker.
  - Don't delegate what you can finish in a few tool calls.
  - Don't use subagents to double-check your own work.
- **Subagent prompts are self-contained:** goal, files, acceptance criteria, stop condition, and "return at most 150 words; write anything longer to disk".
- **The strongest model plans and reviews;** faster models execute.

## Tickets and handoffs
- **Multi-step work lives on disk:** tickets in `z/tickets/`, handoffs in `z/handoffs/`. The `tickets-and-handoffs` skill has the formats and the plan, handoff and resume steps.
- **Write a handoff** after each milestone and before context gets heavy.
- **Start a new session** from the newest handoff.

## Git
- **Never commit on main.** Work on a branch or worktree.
- **Stage files by name;** never `git add -A` or `git add .`. Move tracked files with `git mv`.
- **Commits are atomic and describable.** Don't mix formatting with behavior changes, and don't rewrite history unless asked.
- **Commit trailer:** `Co-Authored-By: <Model Name> <noreply@anthropic.com>`.

## Communication
- **Lead with the outcome,** then the evidence: what you ran and its result, file paths, commands.
- **Update briefly,** only when you find something important or change direction. Summarize logs instead of pasting them.
- **State inferred assumptions** in one line each.
- **Give every file's full path.** When you mention a file, write its absolute path so it pastes straight into another tool (Windows File Explorer, PowerShell, a macOS terminal):
  - in inline code, on its own line, in one piece, with nothing else inside the backticks;
  - in the OS's native form, e.g. `C:\Users\<me>\...` with backslashes on Windows; never `~`, `/c/...` or a path relative to the working folder;
  - one full path per file, even when several share a folder.

## Web
- **Load the `web-browsing` skill first,** before any WebFetch, any `curl` of a web page, or any browser tool. It picks the cheapest, stealthiest tool and the fallbacks.
- **My real, signed-in Chrome is approved** whenever it saves tokens or time.
- **Never redo a submit, post, send or purchase with another tool.** Check the destination first.
- **The real Chrome acts as me.** Reading and signed-in work are fine. Posting, sending, buying or deleting needs the task to ask for it. Work in your own tab, never one of mine.
- **No cloud browsers and no third-party reader proxies.**
