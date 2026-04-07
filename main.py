#!/usr/bin/env python3
"""
doc2ai — Convert any document to AI-readable Markdown/text.

Usage:
    python main.py report.pdf
    python main.py ./docs/
    python main.py invoice.pdf --output-dir ./output --format txt
    python main.py ./docs/ --recursive --overwrite
"""

import argparse
import sys
from pathlib import Path

from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn

from src.converters import SUPPORTED_EXTENSIONS
from src.processor import process_file, ConversionError

console = Console()


def collect_files(paths: list[Path], recursive: bool) -> list[Path]:
    """Expand paths to individual files, skipping unsupported ones."""
    files: list[Path] = []
    for p in paths:
        if p.is_file():
            if p.suffix.lower() in SUPPORTED_EXTENSIONS:
                files.append(p)
            else:
                console.print(f"[yellow]Skipping unsupported file:[/yellow] {p.name}")
        elif p.is_dir():
            pattern = "**/*" if recursive else "*"
            for child in sorted(p.glob(pattern)):
                if child.is_file() and child.suffix.lower() in SUPPORTED_EXTENSIONS:
                    files.append(child)
        else:
            console.print(f"[red]Not found:[/red] {p}")
    return files


def print_summary(results: list[tuple[Path, Path | None, str | None]]) -> None:
    table = Table(title="Conversion Summary", show_lines=True)
    table.add_column("Input File", style="cyan")
    table.add_column("Output", style="green")
    table.add_column("Status", style="bold")

    success = sum(1 for _, out, err in results if err is None)
    failed = len(results) - success

    for src, out, err in results:
        if err is None:
            table.add_row(src.name, str(out), "[green]✓ OK[/green]")
        else:
            table.add_row(src.name, "—", f"[red]✗ {err}[/red]")

    console.print(table)
    console.print(
        f"\n[bold]Total:[/bold] {len(results)} files — "
        f"[green]{success} converted[/green], [red]{failed} failed[/red]"
    )


def convert_to_string(
    file_path: Path,
    output_format: str,
) -> str:
    """Return converted content directly without requiring a persistent output folder."""
    from tempfile import TemporaryDirectory

    with TemporaryDirectory(prefix="doc2ai_stdout_") as temp_dir:
        out_path = process_file(
            file_path,
            Path(temp_dir),
            output_format=output_format,
            overwrite=True,
        )
        return out_path.read_text(encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="doc2ai",
        description="Convert any document to AI-readable Markdown or plain text.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"Supported extensions:\n  {', '.join(SUPPORTED_EXTENSIONS)}",
    )
    parser.add_argument(
        "inputs",
        nargs="*",
        metavar="FILE_OR_DIR",
        help="File(s) or folder(s) to convert.",
    )
    parser.add_argument(
        "--output-dir", "-o",
        default="output",
        metavar="DIR",
        help="Directory for converted files (default: ./output).",
    )
    parser.add_argument(
        "--format", "-f",
        choices=["md", "txt"],
        default="md",
        metavar="FORMAT",
        help="Output format: md (default) or txt.",
    )
    parser.add_argument(
        "--recursive", "-r",
        action="store_true",
        help="Recursively process subdirectories.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing output files.",
    )
    parser.add_argument(
        "--list-formats",
        action="store_true",
        help="List all supported file formats and exit.",
    )
    parser.add_argument(
        "--stdout",
        action="store_true",
        help="Print converted output to stdout for a single file.",
    )

    args = parser.parse_args()

    if args.list_formats:
        console.print("[bold]Supported file formats:[/bold]")
        for ext in SUPPORTED_EXTENSIONS:
            console.print(f"  {ext}")
        return 0

    if not args.inputs:
        parser.print_help()
        return 1

    input_paths = [Path(p) for p in args.inputs]
    output_dir = Path(args.output_dir)

    files = collect_files(input_paths, args.recursive)

    if not files:
        console.print("[yellow]No supported files found.[/yellow]")
        return 1

    if args.stdout:
        if len(files) != 1:
            console.print("[red]--stdout only supports a single input file.[/red]")
            return 1
        try:
            sys.stdout.write(convert_to_string(files[0], args.format))
            if not sys.stdout.isatty():
                sys.stdout.flush()
            return 0
        except ConversionError as e:
            console.print(f"[red]{e}[/red]")
            return 1

    console.print(f"\n[bold]doc2ai[/bold] — converting {len(files)} file(s) → [cyan]{output_dir}/[/cyan]\n")

    results: list[tuple[Path, Path | None, str | None]] = []

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
        transient=False,
    ) as progress:
        task = progress.add_task("Converting...", total=len(files))

        for file_path in files:
            progress.update(task, description=f"[cyan]{file_path.name}[/cyan]")
            try:
                out_path = process_file(
                    file_path,
                    output_dir,
                    output_format=args.format,
                    overwrite=args.overwrite,
                )
                results.append((file_path, out_path, None))
            except ConversionError as e:
                results.append((file_path, None, str(e)))
            finally:
                progress.advance(task)

    console.print()
    print_summary(results)

    failed = sum(1 for _, _, err in results if err is not None)
    return 1 if failed > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
