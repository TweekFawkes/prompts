# Web browsing: tool reference

Read the section for the tool you picked; SKILL.md holds the routing.

Sources, 2026-12-05:
- **Measured by running:** bladebro, stealth-browser, Claude in Chrome and agent-browser.
- **From each repo's README and docs, not run:** everything else.

## Measured (2026-12-05, Windows 11)
**Reading the text of one Wikipedia article:**

| Tool | Calls | Characters returned | Notes |
|---|---|---|---|
| raw HTML (`curl`) | — | 146,272 | never read this into context |
| bladebro `see(url, mode="content")` | 1 | about 8,100 | Markdown with links; capped by `budget` (8000) |
| agent-browser `read <url>` (no browser) | 1 | 9,835 | includes the site's menus; 2.1 s |
| Claude in Chrome | 3 | about 7,400 | |
| stealth-browser | 4 | about 7,400 | |

**agent-browser 0.45.0 `--auto-connect` on the user's real, signed-in Chrome:**
- **Attach:** worked through the `chrome://inspect` toggle. bladebro 4.8.3's attach fails on that same setup because that mode serves no `/json/version`.
- **Signed-in page:** a GitHub settings page loaded as signed in. `snapshot -i -c` returned 10,996 chars (293 refs) and `read` returned 10,572.
- **Stealth:** `navigator.webdriver` was `false` in that session.
- **One-command read:** `batch "open <url>" "read" "tab close"` followed by `close` took one Bash call and about 14 s.
- **Tabs:** attaching adds one blank tab for the session, and `open` loads there. `close` left Chrome running.
- **Allow prompt:** Chrome showed it on the first of three attaches, and possibly once more briefly. The later attaches went through without one.
- **Idle daemon:** `read <url>` with no browser leaves a daemon idling for up to an hour; `agent-browser close` stops it.

## Real Chrome routes
- **agent-browser** `--auto-connect`: see SKILL.md.
  - Pass `--auto-connect` on every command, or set `AGENT_BROWSER_AUTO_CONNECT=1`.
  - Name sessions with `--session <task>`.
  - Set `AGENT_BROWSER_NO_VERSION_CHECK=1` to skip its Chrome version check.
  - Other docs-only details (not run here):
    - `tab new --label <name> [url]` opens a labeled tab, and `tab close <label>` closes it.
    - `--pin-tab` binds a session strictly to its tab.
    - `--profile <name>` copies a profile instead of attaching; close Chrome first on Windows.
- **Claude in Chrome:** `navigate` → `get_page_text{max_chars}` → `tabs_close_mcp`. Use `find` or `read_page` with a ref to scope, and `browser_batch` for action chains.
- **Playwright CLI** (`playwright-cli`, needs the Playwright Extension):
  - Attach with `attach --extension=chrome`. For another profile use `attach --cdp="extension://chrome/<Profile N>"`; `playwright-cli list --all` shows each profile's URL.
  - Every attach needs the user's click unless `PLAYWRIGHT_MCP_EXTENSION_TOKEN` is set.
  - Pages that contain a `chrome-extension://` frame detach the debugger.
- **Playwright MCP:** `--extension`, plus `--profile-dir-name "<Profile N>"` for another profile.
- **Browser MCP** (`browsermcp`): one `browser` tool that takes command lines. Batch commands, and use `find "<text>"`, `snapshot -i` or `get text`.
  - The first call needs Allow plus a six-digit code.
  - Its README warns that a malicious page could steer it into uploading or overwriting files.
  - The Chrome Web Store build includes closed-source analytics.
- **Chrome DevTools MCP** `--autoConnect`: needs Chrome 144+, the `chrome://inspect` toggle and an Allow click, and connects to the default profile only.
- **bladebro real-browser mode** (`bladebro rb …`, with its own `BLADE_HOME`):
  - **Attach:** needs `/json/version` on 4.8.3; 4.9.1 is untested.
  - **Clone:** on Windows, close Chrome before `rb refresh`, because the Cookies file is locked while Chrome runs. Whether the clone stays signed in is untested.
  - **Stealth (bladebro 4.0.0 changelog):** attaching through `chrome://inspect` can report `navigator.webdriver=true`. agent-browser measured `false`.

## Signed-out tools
- **bladebro** (MCP `mcp__bladebro__*`; CLI `bladebro`):
  - **Read:** `see(url=…, mode="content", block="images,fonts,media")`.
  - **Options:** `budget=` (default 8000 chars), `scope=eN`, `find="…"`, `extract="auto"` (Reddit, X, GitHub, HN, products), and `logs="xhr"` to find an API behind the page.
  - **Large payloads** offload to `{artifact,…}`; page through them with `see(artifact=…)`.
  - **Acting:** `act` returns a verdict and delta. Responses shrink after the third turn on a page (changelog 3.2.0). Arm `act(dialog, expect=…)` before clicks that open a confirm or prompt.
  - **Never** blindly retry a submit that came back `degraded:true`.
- **camoufox-mcp** (whit3rabbit; Windows, macOS and Linux):
  - **Output:** `outputMode` is `text`, `html` or `metadata`. `maxChars` defaults to 30000; set it lower. Use `browse_find` and `browse_snapshot{maxElements}` to scope.
  - **Challenges:** `captchaPolicy: "pause"` hands a challenge to the user.
  - **JavaScript:** `evaluate` is off unless `CAMOUFOX_MCP_ALLOW_EVALUATE=1`.
- **camoufox-cli** (macOS and Linux only):
  - **Read:** `text body`, or `snapshot -i`, scoped with `-s "<css>"`.
  - **Screenshots:** `screenshot page.png` saves to a file.
  - **Sessions:** `--persistent [path]` keeps a fixed fingerprint and cookies.
- **stealth-browser** (nodriver, `--minimal`, 21 tools):
  - **Read:** `spawn_browser{headless:true}` → `navigate` → `execute_script` → `close_instance`.
  - **Screenshots:** `take_screenshot{file_path:"<abs>.png"}` saves a PNG.
  - **Avoid `get_page_content`:** it is full HTML and spills to a JSON file under its data dir.
  - **Detection tests (its own weekly CI):** 9/9 on Windows, headed and headless.
  - **Blocks:** it never says blocked. `navigate` returns `success: true` on challenge pages.
- **nodriver-mcp-server** (optional, same engine): trim its 72 tools with `NODRIVER_TOOL_GROUPS`, and use `find_elements` rather than `take_snapshot`.

## Dev and debugging (stealth irrelevant)
- **Playwright CLI** (`playwright-cli`, headless by default):
  - `goto` and `click` write the snapshot to `.playwright-cli/*.yml` and return the path instead of the page.
  - Use `find <text>`, `snapshot <ref>` or `--depth=N` to read parts.
  - `--raw eval "document.body.innerText"` returns page text; `--filename=` sends output to a file.
- **Chrome DevTools MCP:**
  - `--slim` exposes 3 tools; `--isolated` uses a temporary profile; `--no-usage-statistics` stops its default telemetry.
  - `take_snapshot`, `take_screenshot` and `evaluate_script` accept `filePath`.
  - The package also ships a `chrome-devtools` CLI.
- **Playwright MCP:**
  - `browser_snapshot{filename}` saves to a file, and `browser_find` searches it.
  - `--image-responses omit` keeps images out of context; `--snapshot-mode none` turns snapshots off.

## Install (only when the user asks)
| Tool | Install |
|---|---|
| bladebro | `npm install -g bladebro`, then an MCP server with command `bladebro` and args `["mcp"]` (on Windows through `cmd /c bladebro mcp`) |
| agent-browser | `npm install -g agent-browser`. Attaching to Chrome needs nothing more; `agent-browser install` downloads Chrome for Testing for launched browsers. |
| trafilatura | `pip install trafilatura` or `uv tool install trafilatura` |
| stealth-browser | `uv tool install browserstealthmcp`, then add `stealth-browser-mcp --minimal` as an MCP server |
| camoufox-mcp | `claude mcp add camoufox -- npx -y camoufox-mcp-server@latest` |
| camoufox-cli | `npm install -g camoufox-cli`, then `camoufox-cli install` |
| nodriver-mcp-server | `uv tool install nodriver-mcp` |
| Browser MCP | Chrome Web Store extension, then `claude mcp add --scope user browsermcp -- npx @browsermcp/mcp@latest` |
| Playwright CLI | `npm install -g @playwright/cli@latest`, then `playwright-cli install --skills` |
| Playwright MCP | `claude mcp add playwright npx @playwright/mcp@latest` |
| Chrome DevTools MCP | `claude mcp add chrome-devtools --scope user npx chrome-devtools-mcp@latest` |
| Claude in Chrome | https://claude.com/claude-in-chrome |

## Considered, not added
- **OpenCLI:** its extension asks for `debugger` and `cookies` access on all sites, and Playwright CLI `attach --extension` already covers that route.
- **browser-use CLI:** telemetry is on by default, and its README tells agents to send feedback on every run.
- **dev-browser:** no Windows support.
- **rodney:** attaching needs `/json/version`.
- **shot-scraper:** no attach.
- **pinchtab:** attach is off by default, and Windows support is "best-effort".
- **Scrapling:** overlaps stealth-browser and camoufox.
- **markitdown:** overlaps trafilatura.
- **rlgrpe/camoufox-mcp-python:** deprecated.
- **Cloud browsers:** cost and third-party risk.
