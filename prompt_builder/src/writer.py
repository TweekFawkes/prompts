"""Write the assembled prompt to a file."""

from pathlib import Path

from rich.console import Console

console = Console()


def write(content: str, output_path: Path) -> None:
    """Write the assembled prompt to the output file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")

    size_kb = output_path.stat().st_size / 1024
    console.print(f"\n[green bold]Written to:[/green bold] {output_path.resolve()}")
    console.print(f"[dim]({size_kb:.1f} KB)[/dim]")
