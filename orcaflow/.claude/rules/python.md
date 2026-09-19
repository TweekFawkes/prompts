---
paths:
  - "src/**"
  - "tests/**"
---

# Python rules (example)

This is a sample rules file; adapt the paths, versions, and tools to your own project.

- Target Python 3.12+ and run it through the project's virtualenv (see CLAUDE.md under Commands
  for how to create and invoke it). Do not fall back to a bare system interpreter.
- Pick one linter/formatter for the project (for example ruff, or black plus flake8) and run it via
  the lint/format command in CLAUDE.md before calling anything done.
- Tests live in a `tests/` folder and run via the test command in CLAUDE.md. Add or update a test
  for every behaviour change.
- No new runtime dependencies without a ticket that says so.
- `z/` holds notes, tickets, handoffs, and reference material. Never lint, import from, or run code
  in `z/`.
