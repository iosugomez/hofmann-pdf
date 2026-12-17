# hofmann-pdf

A small command-line tool that downloads a **publicly shared** Hofmann online photo book and saves it as a PDF.

It works on Windows, Linux and macOS, needs no graphical interface, and produces a clean PDF with the cover, all inner pages and the back cover.

> **Note:** This project was generated with the help of artificial intelligence.

## Features

- Takes a Hofmann share link and generates a multi-page PDF.
- Skips the blank filler sheets included by the online viewer.
- Clear progress bar and friendly error messages.
- Automatically names the output file, or choose your own path.
- Optional `--keep-images` flag to keep the downloaded page images.
- Cross-platform: pure Python, no OS-specific code.

## Requirements

- Python 3.10 or newer.
- A **public share link** from Hofmann (the link must contain `widgetId` and `securityId`).

Private account links are not supported and are never accessed by this tool.

## Installation

Run these commands from the root of this repository.

### Recommended: install with pip and run as a module

```bash
python -m pip install .
```

This installs the tool and its dependencies for your Python interpreter.

### Or install with pipx

```bash
pipx install .
```

### Or install with uv

```bash
uv tool install .
```

> **Important:** After installation, the recommended way to run the tool is:
>
> ```bash
> python -m hofmann_pdf "<share-link>"
> ```
>
> This works even when the `hofmann-pdf` command is not on your `PATH` (a common issue on Windows). If `hofmann-pdf` is recognised in your terminal, you can use it too.

## Usage

Put the share link **inside double quotes**. The `&` character in the link is treated as a command separator by the terminal if it is not quoted.

```bash
python -m hofmann_pdf "https://www.hofmann.es/view-online-photo-book?widgetId=00000000-0000-0000-0000-000000000000&securityId=11111111-1111-1111-1111-111111111111"
```

By default the PDF is saved in the current directory as:

```
hofmann-<widgetId>.pdf
```

### Options

| Option | Description |
| --- | --- |
| `-o FILE`, `--output FILE` | Output PDF path or directory. |
| `--keep-images` | Keep the downloaded page images next to the PDF. |
| `-V`, `--version` | Show the version and exit. |
| `-h`, `--help` | Show help and exit. |

### Examples

Save to a custom file:

```bash
python -m hofmann_pdf "https://www.hofmann.es/view-online-photo-book?widgetId=00000000-0000-0000-0000-000000000000&securityId=11111111-1111-1111-1111-111111111111" -o my-photobook.pdf
```

Save into a folder:

```bash
python -m hofmann_pdf "<share-link>" -o ./exports/
```

Keep the page images:

```bash
python -m hofmann_pdf "<share-link>" --keep-images
```

If the `hofmann-pdf` command is available on your system, these are equivalent:

```bash
hofmann-pdf "<share-link>"
```

## Why did `hofmann-pdf` say “not recognized” or “command not found”?

When Python installs a package, the `hofmann-pdf` launcher is placed in your Python `Scripts` folder, which is not always added to `PATH` (especially on Windows). The tool is still installed and can always be run with:

```bash
python -m hofmann_pdf "<share-link>"
```

On some Linux distributions use `python3` instead of `python`:

```bash
python3 -m hofmann_pdf "<share-link>"
```

## Getting a valid share link

1. Open your Hofmann photo book from **My Account → Online products**.
2. Use the **share** option to create a public link.
3. Copy that link. It should look like `https://www.hofmann.es/view-online-photo-book?widgetId=...&securityId=...`.

See [MANUAL.md](MANUAL.md) for a detailed step-by-step guide.

## Troubleshooting

| Problem | Solution |
| --- | --- |
| `Invalid link` | Make sure the URL starts with `https://`, belongs to `hofmann.es` or `hofmann.pt`, and is wrapped in double quotes. |
| `The link does not contain a widgetId and a securityId` | You probably copied the link from your private account, or forgot to wrap the link in double quotes. Use the public share link enclosed in `"..."` so the shell does not split it at `&`. |
| `The share link is private, expired or invalid` | Generate a new share link from the photo book page. |
| `hofmann-pdf` is not recognised | Run `python -m hofmann_pdf "<share-link>"` instead. |
| `No module named hofmann_pdf` | Install the project first with `python -m pip install .` from the repository root. |
| `Could not reach the server` | Check your internet connection and try again. |

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).

## Disclaimer

This tool only downloads content from public Hofmann share links that you are allowed to access. It does not bypass authentication or access private accounts. Please respect copyright and the terms of service of the platforms you use.
