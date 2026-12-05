<!--
CLAUDE.md template (v0.0.1). Copy this file into a project as `CLAUDE.md` and fill in the `<…>` placeholders. For `~/.claude/CLAUDE.md`, merge only the sections that apply to every project; don't overwrite your existing global file.

Built from:
- claude_md/claude.md, the older general contract;
- orcaflow/CLAUDE.md and claude_md/make_claude_md_-_20260916.md, the AFK direction;
- Anthropic's CLAUDE.md docs: keep the file under 200 lines, and move multi-step procedures into skills;
- the Opus 5 prompting guide: no extra verification steps, scope held tight, delegation capped;
- claude_code_cli/browsers_-_v0_0_2.md, for the web section (per-tool details live there).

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
- **Tickets.** Split multi-step work into the smallest shippable tickets: `z/tickets/open/NNN-YYYYMMDDHHMMSS-slug.md`, where NNN is the work order. When a ticket is done, move it to `z/tickets/closed/`.
- **Handoffs.** Write `z/handoffs/YYYYMMDDHHMMSS-slug.md` after each milestone and before context gets heavy: what changed, how it was verified, what's next.
- **New sessions** start by reading the newest handoff.
- **Timestamps:** `date -u +%Y%m%d%H%M%S`.

## Git
- **Never commit on main.** Work on a branch or worktree.
- **Stage files by name;** never `git add -A` or `git add .`. Move tracked files with `git mv`.
- **Commits are atomic and describable.** Don't mix formatting with behavior changes, and don't rewrite history unless asked.
- **Commit trailer:** `Co-Authored-By: <Model Name> <noreply@anthropic.com>`.

## Communication
- **Lead with the outcome,** then the evidence: what you ran and its result, file paths, commands.
- **Update briefly,** only when you find something important or change direction. Summarize logs instead of pasting them.
- **State inferred assumptions** in one line each.

## Web: reading and browsing
Priorities, in order: **token efficiency**, **stealth**, **fallbacks**, **speed**. You may use my real, signed-in Chrome whenever that saves tokens or time.

**Skip the browser when you can.** Try these first, in order:
1. A CLI, API or connector: `gh`, a connected MCP, a site's JSON API, or an RSS feed.
2. WebFetch, for "what does this page say about X".
3. Exact text from a static page: `agent-browser read <url>` or `trafilatura -u <url> --markdown`.
4. `curl`, for JSON and files only.

Never read raw HTML into context.

**Use only the tools this session has.** MCP tools appear as `mcp__<server>__*`; load all of one server's tools in a single ToolSearch call. Check CLIs with `command -v`. Don't install anything mid-task.

| Task | Start at | Then, in order |
|---|---|---|
| Read a public page | bladebro `see(url=…, mode="content")`, one call | real Chrome → camoufox-mcp → stealth-browser → blocked |
| Behind my login, or needs an extension | real Chrome: Claude in Chrome; then Browser MCP, agent-browser `--auto-connect`, Playwright CLI `attach --extension=chrome`. The last three need my Allow click, so skip them while I'm away. | next real-Chrome tool → blocked |
| Multi-step flow on a public site | bladebro `act` / `run` | real Chrome → stealth-browser → blocked |
| Bulk scraping | signed-out tools, rotated; slow down on 429 | real Chrome, only for pages still blocked |
| My dev app (localhost, staging) | Playwright CLI; Chrome DevTools MCP for console, network and performance | Playwright MCP |

**Move to the next tool** when any of these happens:
- bladebro returns `blocked:`.
- A challenge page appears: "Just a moment", "Verify you are human", "Access denied", a CAPTCHA, or a near-empty body.
- A login wall appears.
- The same step fails twice.

Say why in one line, and honor `Retry-After`. Never solve a CAPTCHA. When the ladder runs out, treat the item as blocked (see Working mode).

**Spend few tokens:**
- **Text, not screenshots.**
- **Read only what you need:** find, scope or cap before reading a whole page.
- **Fewer calls:** open and read in one call, and batch actions.
- **No re-reads:** don't re-read after an action that already returned its result.
- **Large output goes to a file.**
- **Close every browser and tab you open.**

**Guards:**
- **Never redo a submit, post, send or purchase with another tool.** Check the destination first.
- **The real Chrome acts as me.** Reading and signed-in work are fine. Posting, sending, buying or deleting needs the task to ask for it.
- **In my real Chrome, open your own tab;** never navigate my active tab. With agent-browser, pass `--auto-connect` on every command and start with `tab new <url>`, never `open`.
- **Never point an automation driver at my live Chrome profile folder.**
- **No cloud browsers and no third-party reader proxies.**
