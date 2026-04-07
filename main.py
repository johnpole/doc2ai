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
from src.processor import build_output_content, process_file, ConversionError
from src.settings import RuntimeSettings, reset_runtime_settings, set_runtime_settings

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
    return build_output_content(file_path, output_format=output_format)


def split_into_chunks(content: str, chunk_size: int | None) -> list[str]:
    if not chunk_size or len(content) <= chunk_size:
        return [content]

    blocks = [block.strip() for block in content.split("\n\n---\n\n") if block.strip()]
    chunks: list[str] = []
    current = ""

    for block in blocks:
        candidate = block if not current else current + "\n\n---\n\n" + block
        if current and len(candidate) > chunk_size:
            chunks.append(current)
            current = block
        else:
            current = candidate

    if current:
        chunks.append(current)
    return chunks


def write_chunked_outputs(
    file_path: Path,
    output_dir: Path,
    output_format: str,
    overwrite: bool,
    chunk_size: int | None,
) -> list[Path]:
    content = build_output_content(file_path, output_format=output_format)
    chunks = split_into_chunks(content, chunk_size)

    output_dir.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []
    for index, chunk in enumerate(chunks, 1):
        suffix = "" if len(chunks) == 1 else f"_part{index:02d}"
        out_path = output_dir / f"{file_path.stem}{suffix}.{output_format}"
        if out_path.exists() and not overwrite:
            out_path = output_dir / f"{file_path.stem}{suffix}_{file_path.suffix.lstrip('.')}.{output_format}"
        out_path.write_text(chunk, encoding="utf-8")
        outputs.append(out_path)
    return outputs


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
    parser.add_argument(
        "--no-analysis",
        action="store_true",
        help="Skip the local summary/keyword analysis block.",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        metavar="N",
        help="Limit PDF pages or PPT slides converted.",
    )
    parser.add_argument(
        "--max-rows",
        type=int,
        metavar="N",
        help="Limit non-empty spreadsheet rows per sheet.",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        metavar="CHARS",
        help="Split large outputs into chunks of roughly this many characters.",
    )
    parser.add_argument(
        "--gemini",
        action="store_true",
        help="Use lean defaults for downstream grounded AI workflows.",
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

    settings = RuntimeSettings(
        include_analysis=not args.no_analysis,
        max_pages=args.max_pages,
        max_rows=args.max_rows,
        chunk_size=args.chunk_size,
    )
    if args.gemini:
        settings = RuntimeSettings(
            include_analysis=False if not args.no_analysis else False,
            max_pages=args.max_pages or 40,
            max_rows=args.max_rows or 200,
            chunk_size=args.chunk_size or 12000,
        )
        if args.format == "md":
            pass
    set_runtime_settings(settings)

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
            content = convert_to_string(files[0], args.format)
            chunks = split_into_chunks(content, settings.chunk_size)
            for index, chunk in enumerate(chunks, 1):
                if index > 1:
                    sys.stdout.write("\n\n===== DOC2AI CHUNK BREAK =====\n\n")
                sys.stdout.write(chunk)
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
                out_paths = write_chunked_outputs(
                    file_path,
                    output_dir,
                    output_format=args.format,
                    overwrite=args.overwrite,
                    chunk_size=settings.chunk_size,
                )
                for out_path in out_paths:
                    results.append((file_path, out_path, None))
            except ConversionError as e:
                results.append((file_path, None, str(e)))
            finally:
                progress.advance(task)

    console.print()
    print_summary(results)

    failed = sum(1 for _, _, err in results if err is not None)
    reset_runtime_settings()
    return 1 if failed > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
