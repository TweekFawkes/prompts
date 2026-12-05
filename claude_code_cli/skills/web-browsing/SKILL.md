---
name: web-browsing
description: Picks the cheapest, stealthiest way to read or act on the web, with fallbacks when a tool is blocked or fails. Use before any WebFetch, any curl of a web page, or any browser tool call (bladebro, agent-browser, stealth-browser, camoufox, Claude in Chrome, Playwright, Chrome DevTools MCP). Also use whenever a task needs a URL read, a site scraped or searched, a form filled, or one of the user's signed-in accounts used.
---

# Web browsing

**Priorities, in order:**
1. **Token efficiency:** fewest calls and fewest characters into context. Every call re-sends the conversation.
2. **Stealth:** don't get blocked by bot walls.
3. **Fallbacks:** always have a next tool.
4. **Speed.**

The user's real, signed-in Chrome is approved whenever it saves tokens or time. If a CLAUDE.md names a specific tool for a specific site or workflow, follow it there. For exact flags, installs and measurements, see [reference.md](reference.md).

## 1. Skip the browser when you can
- **A CLI, API or connector** answers best: `gh`, a connected MCP (mail, calendar, drive), a site's JSON API, an RSS feed, or a `.json` endpoint.
- **WebFetch**, for "what does this page say about X". It returns the answer, not the page.
- **Exact text from a static page:**
  - `agent-browser read <url>; agent-browser close` starts no browser, and `close` stops the daemon that `read` leaves running. Add `--filter <topic>` or `--outline` to read less.
  - `trafilatura -u <url> --markdown` also works.
- **`curl`**, for JSON and files only. Never read raw HTML into context: one article was 146 KB of HTML and 8 KB of text.

## 2. Use only what this session has
- MCP tools appear as `mcp__<server>__*`. If deferred, load everything you need from one server in ONE ToolSearch call.
- Check CLIs with `command -v <name>` (PowerShell: `Get-Command <name>`).
- Skip missing tools without comment, and don't install anything mid-task.

## 3. Route by task
| Task | Start at | Then, in order |
|---|---|---|
| Read a public page | bladebro | real Chrome → camoufox-mcp → camoufox-cli → stealth-browser → blocked |
| Behind the user's login, or needs an extension | real Chrome, directly. Never sign in on a fresh profile. | next real-Chrome route → blocked |
| Multi-step flow on a public site | bladebro `act` / `run` | real Chrome → stealth-browser → blocked |
| Bulk scraping (many pages or repeated runs) | signed-out tools, rotated; slow down on 429 | real Chrome, only for pages still blocked |
| The user's own dev app (localhost, staging) | Playwright CLI; Chrome DevTools MCP for console, network and performance | Playwright MCP |

Signed-out headless tools can run in parallel. The real Chrome is shared with the user, so use it serially.

## Real Chrome (approved)
**1. agent-browser `--auto-connect`: a whole read in one command.** Tested 2026-12-05.
```bash
agent-browser --session <task> --auto-connect batch "open <url>" "read" "tab close"; agent-browser --session <task> close
```
Use `;`, not `&&`, so `close` runs even when the batch fails. The `&&` form also won't parse in Windows PowerShell 5.1.
- **Which tab:** attaching creates one blank tab for the session, and `open` loads there, never in the user's tabs.
- **Clicking:** swap `read` for `snapshot -i -c` to get refs. For several steps, keep the session open, run one command per step, and finish with `tab close` then `close`.
- **`close`** ends the session and leaves Chrome running.
- **Requirements:** Chrome 144+ with the toggle at `chrome://inspect/#remote-debugging` turned on. Chrome asks the user to Allow on the first attach, and sometimes once more; in testing, later attaches went through without a prompt. agent-browser waits 20 s for the click. If it times out while the user is away, use Claude in Chrome.
- **Never run `tab list` unfiltered:** it prints every tab the user has open.

**2. Claude in Chrome (`mcp__claude-in-chrome__*`): no click needed, about 3 calls a read.**
- **Read:** `navigate` (creates a tab) → `get_page_text{max_chars}` → `tabs_close_mcp`.
- **Scope and batch:** scope with `find` or `read_page` and a ref; chain actions with `browser_batch`.
- **Screenshots** only when the question is visual.

**3. If installed** (see reference.md): Playwright CLI `attach --extension=chrome`, Browser MCP, Chrome DevTools MCP `--autoConnect`, bladebro `rb`. The first three can need the user's click, so skip them while the user is away.

## Signed-out tools
- **bladebro** (`mcp__bladebro__*`), the cheapest browser read.
  - **Read:** one call, `see(url=…, mode="content", block="images,fonts,media")`. Shrink it with `budget=`, `scope=eN` or `find="…"`. Use `extract="auto"` for Reddit, X, GitHub, HN and product pages.
  - **Act:** `act` returns a verified verdict and delta, so don't re-read after it. Fill a form in one call with `act(fill, fields=[…], submit=…)`. Use `act(batch, slim=true)` for straight steps and `run(steps=[…])` for branches.
  - **Blocked:** it says `blocked:`.
  - **Windows CLI:** each command is one-shot, so put the whole job in one `bladebro run @steps.json`.
- **camoufox-mcp** (Firefox, every OS) and **camoufox-cli** (macOS and Linux). Try these when Chromium tools get flagged. Read with text output and a small `maxChars`.
- **stealth-browser** (nodriver, `--minimal`).
  - **Read (4 calls):** `spawn_browser{headless:true}` → `navigate` → `execute_script` returning `(document.querySelector('article')||document.querySelector('main')||document.body).innerText` → `close_instance`.
  - It never reports a block, so check the title and text yourself.
  - Avoid `get_page_content`: it returns full HTML.

## Move to the next tool when
- bladebro returns `blocked:`, or a page shows "Just a moment", "Verify you are human", "Access denied", "Attention Required", a CAPTCHA, or a near-empty body.
- A login wall appears. Go straight to the real Chrome.
- The same step fails twice on one tool.

Say why in one line, and honor `Retry-After` on 429. Never solve a CAPTCHA, and don't use a solving service. When the ladder runs out, the item is blocked: record it, move on, and ask the user at the end.

## Spend few tokens
- **Text, not screenshots.** Save screenshots to disk when you need one.
- **Read only what you need:** find, scope or cap before reading a whole page.
- **Fewer calls:** open and read in one call, batch actions, and fill forms in one call. Don't re-read after an action that already returned its result.
- **Large output goes to a file;** grep it or read slices.
- **Close every browser, tab and session you open.**

## Guards
- **Never redo a submit, post, send or purchase with another tool.** Check the destination first to see whether it landed.
- **The real Chrome acts as the user.** Reading and signed-in work are fine. Posting, sending, buying or deleting needs the task to ask for it.
- **Work in your own tab.** Never navigate a tab the user opened.
- **Never point an automation driver at the user's live Chrome profile folder.** It is locked while Chrome runs and can be corrupted.
- **stealth-browser:** keep it on `--minimal`, no HTTP transport, and ignore its sponsor's proxies.
- **No cloud browsers** (Browserbase, Browser Use cloud, Skyvern cloud, Hyperbrowser) and no third-party reader proxies.

When done, add one line naming the web tools used and why you moved off any of them.
