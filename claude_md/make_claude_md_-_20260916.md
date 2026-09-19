# GOAL
Create the best possible CLAUDE.md file for claude code cli, to help achieve the following goals.
- Primary Goal: Create the Best Solutions for our Customers
- Secondary Goal: Do All of the Work Assuming the User is AFK
- Tertiary Goal(s): 
-- Keep the Context Window as Small as Possible
-- Use subagents aggressively to:
--- Keep the Primary sessions's Context Window as Small as Possible
--- Reduce cost and increase speed via
---- using the smartest models in the primary session to plan the work (e.g. fable 5.1) and then 
---- using faster models to do the work in subagents with their own context windows (e.g. sonnet 5).
-- Use handoff documents aggressively to document the work that has been done previously. Typically stored within markdown files under the folder "./z/handoffs/".
-- Use the datetimestamp in the format of "YYYYMMDDHHMMSS" as a prefix to file names, so we know when the files where created.
-- Break the work into the smallest chunks possible, documenting each chunk of work to a markdown file on disk.
--- Typically within markdown files under the folder "./z/tickets/open/". Once the work has been completed, move the markdown file to the  folder "./z/tickets/closed/" folder.
--- Number the open tickets in the order they should be worked with a filename prefix of like "001", "002", "003", etc.
-- Keep the "CLAUDE.md" as small as possible, while still doing the best possible job.
--- Leverage SKILLS to offload from the "CLAUDE.md" more complex workloads into their own files, as needed.

# RULES
Assume and account for the following:
- The user is Away From Keyboard (AFK), sleeping, and expects you to have the project done when they wake up.
- The user is using the ORCA agent IDE (https://www.onorca.dev/), which has a CLI to manage it. The user's OCRA workspaces typically have the status of either "Main", "Do Work", "Ship", or "Done".
- All work will be done within a newly created git worktree. When work is completed, it will be "ship" back to main via opening a PR, resolving any conflicts, merging it back with main, updating main with the latest code, etc.
- Always use "i-have-adhd" (https://github.com/ayghri/i-have-adhd) so that the user can better understand what is occuring (e.g. when reviewing session logs, session outputs, etc.).
- Always use "caveman" (https://github.com/juliusbrussee/caveman) so that we can reduce token cost.

# TOOLS & MODELS
- We have access to the following ai coding tools, with their associated latest models:

-- Anthropic's Claude Code CLI
--- Model(s):
---- Fable 5.1
---- Opus 5
---- Sonnet 5

-- OpenAI's Codex CLI
--- Model(s): 
---- GPT-6 Astra
---- GPT-5.6 Sol
---- GPT-5.6 Terra
---- GPT-5.6 Luna

-- Grok's Build CLI (https://x.ai/build)
--- Model(s): Grok 4.6

-- OpenCode CLI (https://opencode.ai/)
--- Optional local / self-hosted OpenAI-compatible endpoint (for example vLLM)
---- Model(s): whatever you configured as a provider (Qwen and similar)

# NOTES
Some notes:
- See this URL for best practices: https://code.claude.com/docs/en/memory#claude-md-files
- A previous CLAUDE.md that did not align with the goals above: https://raw.githubusercontent.com/TweekFawkes/prompts/refs/heads/main/claude_md/claude.md
- Prompting notes per model: `prompt_engineering_best_practices/` in this repo
- Current skills (v2 / orcaflow): `skills/v2/` and `orcaflow/` in this repo
- Older skills (v1): `skills/v1/` in this repo
