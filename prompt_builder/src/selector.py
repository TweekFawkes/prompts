"""Interactive TUI for selecting snippets, role, and goal."""

from pathlib import Path

import questionary
from rich.console import Console

try:
    from .scanner import Snippet
except ImportError:
    from scanner import Snippet

console = Console()

CUSTOM_ROLE_CHOICE = ">> Write a custom role"
SKIP_ROLE_CHOICE = ">> Skip (no role)"


def _load_roles(roles_dir: Path) -> list[tuple[str, str]]:
    """Load saved roles from the roles directory.

    Returns list of (display_name, role_text) tuples, sorted by name.
    """
    roles = []
    if not roles_dir.is_dir():
        return roles

    for md_file in sorted(roles_dir.glob("*.md")):
        text = md_file.read_text(encoding="utf-8").strip()
        if text:
            name = md_file.stem.replace("_", " ").replace("-", " ").title()
            roles.append((name, text))
    return roles


def _save_role(roles_dir: Path, role_text: str) -> None:
    """Save a custom role to the roles directory for future use."""
    roles_dir.mkdir(parents=True, exist_ok=True)

    # Generate a filename from the first few words
    words = role_text.split()[:6]
    slug = "_".join(w.lower().strip(".,;:!?") for w in words if w.strip(".,;:!?"))
    slug = slug or "custom_role"
    # Avoid overwriting existing files
    base = slug
    counter = 1
    filepath = roles_dir / f"{slug}.md"
    while filepath.exists():
        slug = f"{base}_{counter}"
        filepath = roles_dir / f"{slug}.md"
        counter += 1

    filepath.write_text(role_text.strip() + "\n", encoding="utf-8")
    console.print(f"[green]Role saved to:[/green] {filepath.name}")


def select_snippets(grouped: dict[str, list[Snippet]]) -> list[Snippet]:
    """Show a checkbox prompt with snippets grouped by category."""
    choices = []
    for category, snippets in grouped.items():
        choices.append(questionary.Separator(f"  ── {category} ──"))
        for snippet in snippets:
            rel_path = f"{snippet.category}/{snippet.path.name}"
            label = f"{snippet.display_name:<35} ({rel_path})"
            choices.append(questionary.Choice(title=label, value=snippet))

    selected = questionary.checkbox(
        "Select snippets to include (Space to toggle, Enter to confirm):",
        choices=choices,
    ).ask()

    if selected is None:
        raise KeyboardInterrupt
    return selected


def prompt_role(selected_snippets: list[Snippet], snippets_dir: Path) -> str:
    """Ask user to pick a saved role, write a custom one, or skip."""
    has_snippet_role = any("role" in s.tags for s in selected_snippets)
    if has_snippet_role:
        console.print(
            "\n[dim]Note: Some selected snippets already define a <role>. "
            "Your choice here will appear first.[/dim]"
        )

    roles_dir = snippets_dir / "roles"
    saved_roles = _load_roles(roles_dir)

    # Build the choice list
    choices = []
    for name, text in saved_roles:
        # Show a preview (first 80 chars)
        preview = text[:80].replace("\n", " ")
        if len(text) > 80:
            preview += "..."
        label = f"{name:<30} {preview}"
        choices.append(questionary.Choice(title=label, value=text))

    if choices:
        choices.append(questionary.Separator("  ──────────"))
    choices.append(questionary.Choice(title=CUSTOM_ROLE_CHOICE, value=CUSTOM_ROLE_CHOICE))
    choices.append(questionary.Choice(title=SKIP_ROLE_CHOICE, value=SKIP_ROLE_CHOICE))

    selected = questionary.select(
        "Select a ROLE (who should Claude be?):",
        choices=choices,
    ).ask()

    if selected is None:
        raise KeyboardInterrupt

    if selected == SKIP_ROLE_CHOICE:
        return ""

    if selected == CUSTOM_ROLE_CHOICE:
        role_text = questionary.text(
            "Enter your custom role:"
        ).ask()
        if role_text is None:
            raise KeyboardInterrupt
        role_text = role_text.strip()
        if not role_text:
            return ""

        # Offer to save for future use
        save = questionary.confirm(
            "Save this role for future use?",
            default=False,
        ).ask()
        if save is None:
            raise KeyboardInterrupt
        if save:
            _save_role(roles_dir, role_text)

        return role_text

    # User picked a saved role
    return selected


def prompt_goal() -> str:
    """Ask user for the goal (required)."""
    while True:
        goal = questionary.text(
            "Enter the GOAL (the task for Claude):"
        ).ask()

        if goal is None:
            raise KeyboardInterrupt
        goal = goal.strip()
        if goal:
            return goal
        console.print("[yellow]Goal is required. Please enter a task description.[/yellow]")


def prompt_output_path(default: str) -> str:
    """Ask user for output file path."""
    path = questionary.text(
        "Output file:",
        default=default,
    ).ask()

    if path is None:
        raise KeyboardInterrupt
    return path.strip() or default
