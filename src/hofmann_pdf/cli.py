"""Command line interface for hofmann-pdf."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeElapsedColumn,
)
from rich.text import Text

from . import __version__
from .core import HofmannError, generate_pdf, get_viewer_api_url
from .utils import InvalidLinkError, default_filename, extract_ids

console = Console()
error_console = Console(stderr=True)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hofmann-pdf",
        description=(
            "Download a publicly shared Hofmann online photo book and save it as a PDF."
        ),
        epilog=(
            "Example:\n"
            "  hofmann-pdf \"https://www.hofmann.es/view-online-photo-book"
            "?widgetId=<id>&securityId=<token>\"\n\n"
            "Only public share links work. Links from a private account are not supported."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "url",
        help="Public Hofmann share link (must contain widgetId and securityId).",
    )
    parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        help="Output PDF path or directory. Default: hofmann-<widgetId>.pdf",
    )
    parser.add_argument(
        "--keep-images",
        action="store_true",
        help="Also keep the downloaded page images next to the PDF.",
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def _print_banner() -> None:
    title = Text("Hofmann PDF", style="bold white")
    subtitle = Text(
        f"Save a shared Hofmann photo book as a PDF  |  v{__version__}",
        style="dim",
    )
    console.print(
        Panel.fit(
            Text.assemble(title, "\n", subtitle),
            border_style="cyan",
            padding=(0, 2),
        )
    )


def _resolve_output(value: str | None, widget_id: str) -> Path:
    filename = default_filename(widget_id)
    if not value:
        return Path.cwd() / filename
    path = Path(value).expanduser()
    if path.exists() and path.is_dir():
        return path / filename
    if value.endswith(("/", "\\")):
        return path / filename
    return path


def _format_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024
    return f"{num_bytes} B"


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    _print_banner()

    try:
        widget_id, security_id = extract_ids(args.url)
    except InvalidLinkError as exc:
        error_console.print(
            Panel(
                f"[bold red]Invalid link[/bold red]\n{exc}",
                border_style="red",
                title="Error",
            )
        )
        return 2

    output_path = _resolve_output(args.output, widget_id)

    progress = Progress(
        SpinnerColumn(style="cyan"),
        TextColumn("[bold]{task.description}"),
        BarColumn(bar_width=32, style="cyan", complete_style="green"),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        console=console,
        transient=False,
    )

    console.print(f"[dim]Output:[/dim] [bold]{output_path}[/bold]")
    console.print()

    try:
        with progress:
            lookup = progress.add_task("Preparing photo book", total=None)
            download_task = progress.add_task(
                "Downloading pages", total=1, visible=False
            )
            build_task = progress.add_task("Building PDF", total=1, visible=False)

            viewer_api = get_viewer_api_url()
            progress.remove_task(lookup)

            def on_pages_known(page_count: int) -> None:
                progress.update(download_task, visible=True, total=page_count, completed=0)

            def on_download(done: int, _path: Path) -> None:
                progress.update(download_task, completed=done)

            def on_build_start(page_count: int) -> None:
                progress.update(build_task, visible=True, total=page_count, completed=0)

            def on_build_done(page_count: int) -> None:
                progress.update(build_task, completed=page_count)

            result = generate_pdf(
                viewer_api,
                widget_id,
                security_id,
                output_path,
                keep_images=args.keep_images,
                on_pages_known=on_pages_known,
                on_download=on_download,
                on_build_start=on_build_start,
                on_build_done=on_build_done,
            )
    except HofmannError as exc:
        error_console.print()
        error_console.print(
            Panel(
                f"[bold red]Could not create the PDF[/bold red]\n{exc}",
                border_style="red",
                title="Error",
            )
        )
        return 1
    except KeyboardInterrupt:
        error_console.print("\n[yellow]Cancelled.[/yellow]")
        return 130

    console.print()
    summary = Text.assemble(
        ("PDF created", "bold green"),
        "\n",
        ("Pages:  ", "dim"),
        f"{result['pages']}",
        "\n",
        ("Size:   ", "dim"),
        _format_size(result["size"]),
        "\n",
        ("Saved:  ", "dim"),
        str(result["output"]),
    )
    if result.get("images_dir"):
        summary.append("\n")
        summary.append("Images: ", style="dim")
        summary.append(str(result["images_dir"]))
    console.print(Panel(summary, border_style="green", padding=(0, 1)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
