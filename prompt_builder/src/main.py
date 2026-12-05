"""Prompt Builder — chain prompt snippets into a structured prompt file."""

import argparse
import sys
from pathlib import Path

import questionary
from rich.console import Console

try:
    from .scanner import scan
    from .selector import select_snippets, prompt_role, prompt_goal, prompt_output_path
    from .assembler import assemble
    from .writer import write
except ImportError:
    from scanner import scan
    from selector import select_snippets, prompt_role, prompt_goal, prompt_output_path
    from assembler import assemble
    from writer import write

console = Console()

# Known snippet folder names — used to detect a valid snippets directory
SNIPPET_MARKERS = {"techstack", "context", "deployment", "mcp_servers", "models", "testing", "webapps", "roles"}


def _has_snippets(path: Path) -> bool:
    """Check if a directory looks like it contains snippet folders."""
    if not path.is_dir():
        return False
    children = {p.name for p in path.iterdir() if p.is_dir()}
    return bool(children & SNIPPET_MARKERS)


def _search_upward(start: Path) -> Path | None:
    """Walk up from start looking for a directory that contains snippet folders."""
    current = start.resolve()
    for _ in range(10):  # safety limit
        if _has_snippets(current):
            return current
        parent = current.parent
        if parent == current:
            break
        current = parent
    return None


def _resolve_snippets_dir(cli_arg: str | None) -> Path:
    """Determine the snippets directory, trying multiple strategies."""

    # 1. Explicit CLI argument — trust it
    if cli_arg:
        p = Path(cli_arg).resolve()
        if _has_snippets(p):
            return p
        console.print(f"[yellow]Provided path has no snippet folders:[/yellow] {p}")
        # Fall through to interactive prompt

    # 2. Search upward from the exe / script location
    if getattr(sys, "frozen", False):
        start = Path(sys.executable).resolve().parent
    else:
        start = Path(__file__).resolve().parent.parent.parent

    found = _search_upward(start)
    if found:
        return found

    # 3. Search upward from the current working directory
    found = _search_upward(Path.cwd())
    if found:
        return found

    # 4. Nothing worked — ask the user interactively
    console.print(
        "\n[yellow]Could not auto-detect the snippets directory.[/yellow]\n"
        "[dim]Looked for folders like: techstack/, context/, deployment/, etc.[/dim]\n"
    )

    while True:
        answer = questionary.path(
            "Where are your prompt snippet folders?",
            only_directories=True,
        ).ask()

        if answer is None:
            raise KeyboardInterrupt

        p = Path(answer).resolve()
        if _has_snippets(p):
            return p

        console.print(
            f"[yellow]No snippet folders found in:[/yellow] {p}\n"
            "[dim]Expected subfolders like techstack/, context/, deployment/, etc.[/dim]\n"
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build structured prompts from snippet files."
    )
    parser.add_argument(
        "--snippets-dir",
        help="Path to the snippets directory (repo root). Auto-detected by default.",
    )
    parser.add_argument(
        "--output", "-o",
        help="Output file path. Default: output/prompt.md relative to snippets dir.",
    )
    parser.add_argument(
        "--list", "-l",
        action="store_true",
        dest="list_only",
        help="List available snippets and exit.",
    )
    args = parser.parse_args()

    console.print(f"\n[bold]Prompt Builder v0.1.0[/bold]\n")

    try:
        snippets_dir = _resolve_snippets_dir(args.snippets_dir)
    except KeyboardInterrupt:
        console.print("\n[dim]Cancelled.[/dim]")
        sys.exit(130)

    console.print(f"[dim]Snippets: {snippets_dir}[/dim]\n")

    # Scan for snippets
    grouped = scan(snippets_dir)
    total = sum(len(v) for v in grouped.values())

    if total == 0:
        console.print(
            "[yellow]No snippet .md files found in the expected subfolders.[/yellow]\n"
            f"[dim]Searched: {snippets_dir}[/dim]\n"
            "[dim]Expected subfolders like techstack/, context/, deployment/ with .md files inside.[/dim]"
        )
        sys.exit(1)

    console.print(f"Found [bold]{total}[/bold] snippets in [bold]{len(grouped)}[/bold] categories.\n")

    # List-only mode
    if args.list_only:
        for category, snippets in grouped.items():
            console.print(f"[bold cyan]{category}/[/bold cyan]")
            for s in snippets:
                tags_str = ", ".join(s.tags) if s.tags else "no tags"
                console.print(f"  {s.display_name:<35} \\[{tags_str}]")
        sys.exit(0)

    try:
        # Interactive selection
        selected = select_snippets(grouped)
        if not selected:
            console.print("[yellow]No snippets selected.[/yellow]")

        role = prompt_role(selected, snippets_dir)
        goal = prompt_goal()

        default_output = str(snippets_dir / "output" / "prompt.md")
        output_path_str = args.output or prompt_output_path(default_output)
        output_path = Path(output_path_str).resolve()

        # Assemble
        result = assemble(selected, role, goal)

        # Summary
        console.print(f"\n[bold]Building prompt with {len(selected)} snippets...[/bold]")

        # Write
        write(result, output_path)

    except KeyboardInterrupt:
        console.print("\n[dim]Cancelled.[/dim]")
        sys.exit(130)


if __name__ == "__main__":
    main()
