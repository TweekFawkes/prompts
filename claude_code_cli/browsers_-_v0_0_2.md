# Browser Tool Routing (v0.0.2)

> **Superseded (2026-12-05)** by the [`web-browsing` skill](skills/web-browsing/SKILL.md) and its [reference](skills/web-browsing/reference.md), which add the agent-browser test results. This file is kept as history: don't paste it. Its agent-browser entry is out of date: tested, `open` loads in the session's own new tab, not the user's tab, and `navigator.webdriver` read `false`.

Paste only the `<browser_routing>` block into an agent (Claude Code CLI or similar) before any task that may touch the web. The sections after it are reference material, kept out of the prompt to save tokens.

Sources, 2026-12-05:
- Tool facts come from each repo's README and docs.
- bladebro, stealth-browser and Claude in Chrome were also run on a real page.

<browser_routing>

<priorities>
Pick web tools by these priorities, in order:
1. **Token efficiency.** Fewest calls, fewest characters returned into context. Every call re-sends the conversation, so one call returning 8 KB beats four calls returning 8 KB.
2. **Stealth.** Don't get blocked by bot walls.
3. **Availability.** When a tool fails, move to the next one; never stall on one tool.
4. **Speed.**

You are approved to use my real, signed-in browser profile whenever that saves tokens or gets the job done faster. If a CLAUDE.md names a specific tool for a specific site or workflow, follow it there; use this routing everywhere else.
</priorities>

<step_0_skip_the_browser>
Use something cheaper than a browser when it answers the question:
- **A CLI, API or connector.** Examples: `gh` for GitHub, a connected MCP (mail, calendar, drive, docs), a site's JSON API, an RSS/Atom feed, or `.json` endpoints such as Reddit's.
- **WebFetch** (or the harness's fetch tool), for "what does this public page say about X". It returns the answer, not the page.
- **Exact text from a static page, with no browser:**
  - `agent-browser read <url>` tries the site's Markdown or `llms.txt` first, then falls back to readable text. Add `--filter <topic>` or `--outline` to read less.
  - `trafilatura -u <url> --markdown` returns the main text only.
  - Move to a browser read when the page is JS-rendered or comes back blocked or empty.
- **`curl`**, for JSON and files only. Never read raw HTML into context: one Wikipedia article was 146 KB of HTML and about 8 KB of text.
</step_0_skip_the_browser>

<step_1_check_availability>
Use only tools that exist in this session.
- MCP tools appear as `mcp__<server>__*`. If they are deferred, load every tool you'll need from one server in ONE ToolSearch call.
- For a CLI, check with `command -v <name>` (on Windows, `Get-Command <name>`).

Skip missing tools without comment. Don't install anything mid-task unless I ask.
</step_1_check_availability>

<step_2_route_by_task>
| Task | Start at | Then, in order |
|---|---|---|
| Read or scrape one public page | Step 0, then **bladebro** | real profile (real fingerprint and cookies) → camoufox-mcp → camoufox-cli → stealth-browser → stop and ask me |
| Anything behind my login, or that needs an extension | **real profile**, directly. Never sign in on a fresh profile. | the next real-profile tool → stop and ask me |
| Interactive multi-step flow on a public site | **bladebro** `act` / `run` | real profile → stealth-browser → stop and ask me |
| Bulk scraping (many pages, or repeated runs) | **signed-out tools first**, so my accounts don't get flagged | rotate among signed-out tools and slow down on 429 → real profile, for the pages that are still blocked |
| My own dev app (localhost, staging): test or debug | **Playwright CLI**; **Chrome DevTools MCP** for console, network or performance | Playwright MCP. Stealth doesn't matter here. |

For speed, signed-out headless tools can run pages in parallel. The real profile is one shared browser, so use it serially.
</step_2_route_by_task>

<tools>
**Signed-out, stealth, token-efficient (first choice)**
- **bladebro** (MCP `mcp__bladebro__*`; CLI `bladebro`).
  - **Read:** one call, `see(url=…, mode="content", block="images,fonts,media")`. Cap the output with `budget=` (default 8000 chars), read one subtree with `scope=eN`, and locate an element or a piece of text with `find="…"`. Use `extract="auto"` for Reddit, X, GitHub, HN and product pages.
  - **Act:** `act` returns a verified verdict and delta, so skip the re-read. Fill a form in one call with `act(fill, fields=[…], submit=…)`, chain straight steps with `act(batch, slim=true)`, and use `run(steps=[…])` for branches and loops.
  - **Blocked:** it says `blocked:`, or reports an HTTP 403/429/503 notice.
  - **Windows CLI:** each command is one-shot, so put the whole job in one `bladebro run @steps.json`.

**Signed-out, different engine (Firefox / Camoufox)**
Try these when Chromium tools get flagged.
- **camoufox-mcp** (whit3rabbit; works on Windows, macOS and Linux).
  - Read with `outputMode: "text"` and a small `maxChars` (the default is 30000). Use `browse_find` and `browse_snapshot` with `maxElements` to scope.
  - Set `captchaPolicy: "pause"` so a challenge is handed to me, not solved.
- **camoufox-cli** (Bin-Huang; **macOS and Linux only**, no native Windows).
  - Read with `text body`, or `snapshot -i` for interactive elements only (`-s "<css>"` scopes it).
  - Save screenshots to a file: `screenshot page.png`.

**Signed-out, full browser (nodriver)**
- **stealth-browser** (`mcp__stealth-browser__*`; run with `--minimal`).
  - **Read (4 calls):** `spawn_browser{headless:true}` → `navigate` → `execute_script` with `(document.querySelector('article')||document.querySelector('main')||document.body).innerText` → `close_instance`.
  - **No block signal:** `navigate` says `success: true` even on a challenge page, so check the title and text yourself.
  - **Screenshots:** `take_screenshot{file_path:"<abs>.png"}` saves a PNG to disk.
  - **Avoid `get_page_content`:** it returns full HTML.
- **nodriver-mcp-server** (optional; same engine). Trim its 72 tools with `NODRIVER_TOOL_GROUPS`, and use `find_elements` rather than `take_snapshot`.

**My real, signed-in browser (approved)**
Routes marked **needs my click** wait for me to approve in Chrome. If I'm away, skip them.
1. **Claude in Chrome** (`mcp__claude-in-chrome__*`).
   - **Read:** `navigate` (creates a tab) → `get_page_text{max_chars}` → `tabs_close_mcp`.
   - **Scope and batch:** scope with `find` or `read_page` and a ref, and chain actions with `browser_batch`.
   - **Screenshots:** take one only when the question is visual.
2. **Browser MCP** (`browsermcp`, extension + MCP; **needs my click** the first time). It has one `browser` tool that takes command lines. Batch commands, and use `find "<text>"`, `snapshot -i` or `get text`.
3. **agent-browser** `--auto-connect` (token-efficient CLI; **needs my click**). It finds the running Chrome through `DevToolsActivePort`.
   - Requirements: Chrome 144+, the toggle at `chrome://inspect/#remote-debugging`, and me clicking Allow within 20 s.
   - Pass `--auto-connect` on every command, or set `AGENT_BROWSER_AUTO_CONNECT=1`.
   - Open work in a new tab with `tab new <url>`. Never `open`: it navigates my active tab.
   - Then read with `snapshot -i -c` (interactive elements only, compact) or `read` (the tab's rendered text).
   - Stealth cost: attaching this way can expose `navigator.webdriver=true`.
4. **Playwright CLI** or **Playwright MCP**, through the Playwright Extension. Both connect to the `Default` profile unless told otherwise, and both **need my click** unless `PLAYWRIGHT_MCP_EXTENSION_TOKEN` is set.
   - **CLI:** `playwright-cli attach --extension=chrome`. For another profile, use `attach --cdp="extension://chrome/<Profile N>"`; `playwright-cli list --all` shows each profile's URL.
   - **MCP:** `--extension`, plus `--profile-dir-name "<Profile N>"` for another profile.
5. **Chrome DevTools MCP** `--autoConnect` (**needs my click**). Same toggle and stealth cost as agent-browser. It connects to the default profile only.
6. **bladebro real-browser mode** (`bladebro rb …`), only if already configured with its own `BLADE_HOME`.

**Local dev and debugging (stealth irrelevant)**
- **Playwright CLI** (`playwright-cli`, headless by default). Built to save tokens: `goto` and `click` write the snapshot to `.playwright-cli/*.yml` and return the path.
  - Use `find <text>`, `snapshot <ref>` or `--depth=N` to read parts.
  - `--raw eval "document.body.innerText"` returns page text.
  - Add `--filename=` to send snapshots, screenshots and eval output to a file.
- **Chrome DevTools MCP** for console, network and performance.
  - `--slim` exposes 3 tools; `--isolated` uses a temporary profile; `--no-usage-statistics` stops telemetry.
  - `take_snapshot`, `take_screenshot` and `evaluate_script` accept `filePath`.
- **Playwright MCP**.
  - Save snapshots to files with `browser_snapshot{filename}`, and search them with `browser_find`.
  - `--image-responses omit` keeps images out of context. `--snapshot-mode none` turns snapshots off.
</tools>

<move_down_rules>
Move to the next tool when any of these happens:
- bladebro returns `blocked:`.
- The page shows a challenge or block: "Just a moment", "Verify you are human", "Access denied", "Attention Required", a CAPTCHA, or a near-empty body.
- A login wall appears on a task that needs me signed in. Go straight to the real profile.
- The same step fails twice on one tool.

Say in one line why you moved. On 429, honor `Retry-After`. Never solve a CAPTCHA, and don't use a CAPTCHA-solving service. When the ladder runs out, stop and ask me; a challenge I can clear in my own browser usually ends it.
</move_down_rules>

<token_rules>
- **Text, not pixels.** Screenshot only when layout or visuals are the question, and save it to disk when the tool allows.
- **Read only what you need.** Find, scope or cap before reading a whole page.
- **Fewer calls.** Open and read in one call, batch actions, and fill forms in one call. Don't re-read after an action that already returned its result.
- **Large output goes to a file.** Write it to disk, then grep it or read slices.
- **Housekeeping.** Load only the tool schemas you'll use. Close every browser instance and tab you open.
</token_rules>

<guards>
- **Never redo a sent action with another tool.** Once a submit, post, send or purchase has gone out, check the destination first to see whether it landed.
- **The real profile acts as me.** It is approved for reading and signed-in work. Posting, sending, buying or deleting still needs the task to ask for it.
- **Use your own tab in my real Chrome.** Never navigate my active tab.
- **Never point a driver's user-data-dir at my live Chrome profile folder.** It is locked while Chrome runs and can be corrupted, and Chrome 136+ refuses remote debugging on its default profile folder anyway. Reach the real profile through an extension or by attaching.
- **stealth-browser:** keep it on `--minimal`, no HTTP transport, and ignore its sponsor's proxy offers.
- **Browser MCP:** a page could steer it into uploading or overwriting files. Don't run it against untrusted pages with file paths in play.
- **No cloud browsers and no third-party reader proxies.** This covers Browserbase, Browser Use cloud, Skyvern cloud, Hyperbrowser, and reader proxies; the reasons are cost and third-party risk.
</guards>

<report>
When done, add one line listing which web tools you used and why you moved off any of them.
</report>

</browser_routing>

## Setup reference (install only when I ask)

| Tool | Install |
|---|---|
| bladebro | `npm install -g bladebro`, then add an MCP server with command `bladebro` and args `["mcp"]` (on Windows, run it through `cmd /c bladebro mcp`) |
| stealth-browser | `uv tool install browserstealthmcp`, then add the `stealth-browser-mcp --minimal` binary as an MCP server |
| camoufox-mcp | `claude mcp add camoufox -- npx -y camoufox-mcp-server@latest` |
| camoufox-cli | `npm install -g camoufox-cli`, then `camoufox-cli install` (macOS and Linux) |
| nodriver-mcp-server | `uv tool install nodriver-mcp` |
| Browser MCP | Chrome Web Store extension, then `claude mcp add --scope user browsermcp -- npx @browsermcp/mcp@latest` |
| agent-browser | `npm install -g agent-browser`, then `agent-browser install` (Windows, macOS and Linux). Set `AGENT_BROWSER_NO_VERSION_CHECK=1` to stop its Chrome version check. |
| trafilatura | `pip install trafilatura` (or `uv tool install trafilatura`) |
| Playwright CLI | `npm install -g @playwright/cli@latest`, then `playwright-cli install --skills` |
| Playwright MCP | `claude mcp add playwright npx @playwright/mcp@latest` |
| Chrome DevTools MCP | `claude mcp add chrome-devtools --scope user npx chrome-devtools-mcp@latest` |
| Claude in Chrome | https://claude.com/claude-in-chrome |

**Considered, not added (2026-12-05):**
- **OpenCLI:** a CLI that reaches the real Chrome through its own extension. Playwright CLI `attach --extension` already covers that, and OpenCLI's extension asks for `debugger` and `cookies` access on all sites.
- **browser-use CLI:** attaches to the real Chrome and handles a `/json/version` 404. But telemetry is on by default, and its README tells agents to send feedback on every run.
- **dev-browser:** no Windows support.
- **rodney:** attaching needs `/json/version`.
- **shot-scraper:** no attach to a running Chrome.
- **pinchtab:** attach is off by default, and Windows support is "best-effort".
- **Scrapling:** overlaps stealth-browser and camoufox.
- **markitdown:** overlaps trafilatura.

**Dropped:**
- **rlgrpe/camoufox-mcp-python:** deprecated by its author.
- **Cloud browsers:** Browserbase, Browser Use, Skyvern cloud and Hyperbrowser, because of cost and third-party risk.

**Measured 2026-12-05,** on one Wikipedia article, reading its text:

| Tool | Calls | Characters returned |
|---|---|---|
| bladebro | 1 | about 8.1K (Markdown with links) |
| Claude in Chrome | 3 | about 7.4K |
| stealth-browser | 4 | about 7.4K |
