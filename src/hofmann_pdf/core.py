"""Core logic: resolve the viewer API, download pages and build the PDF."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote, urlparse

import pymupdf

USER_AGENT = "hofmann-pdf/1.0"
VIEWER_CONFIG_URL = "https://widgetviewer.photoconnector.net/config.json"
DEFAULT_TIMEOUT = 30
DEFAULT_RETRIES = 3
PDF_DPI = 150.0


class HofmannError(RuntimeError):
    """Base error for all expected, user-facing failures."""


class LinkAccessError(HofmannError):
    """Raised when the share link is expired, private or not recognised."""


class NetworkError(HofmannError):
    """Raised when a request fails after all retries."""


def _request(url: str, timeout: int = DEFAULT_TIMEOUT) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def _request_with_retries(url: str, retries: int = DEFAULT_RETRIES) -> bytes:
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            return _request(url)
        except urllib.error.HTTPError as exc:
            if exc.code in {401, 403}:
                raise LinkAccessError(
                    "The share link is private, expired or invalid. "
                    "Make sure you are using the public share link."
                ) from exc
            if exc.code == 404:
                raise LinkAccessError(
                    "The photo book was not found. Check that the share link is complete."
                ) from exc
            if 400 <= exc.code < 500:
                raise NetworkError(f"The server rejected the request (HTTP {exc.code}).") from exc
            last_error = exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = exc
        if attempt < retries - 1:
            time.sleep(1.0 + attempt)
    raise NetworkError(f"Could not reach the server after {retries} attempts: {last_error}")


def get_viewer_api_url() -> str:
    """Read the viewer API base URL from the viewer configuration."""
    try:
        data = json.loads(_request_with_retries(VIEWER_CONFIG_URL).decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise NetworkError("The viewer configuration could not be read.") from exc
    api_url = str(data.get("ViewerApi", "")).rstrip("/")
    if not api_url.startswith(("https://", "http://")):
        raise NetworkError("The viewer configuration does not contain a valid API URL.")
    return api_url


def fetch_widget(viewer_api: str, widget_id: str, security_id: str) -> dict:
    """Fetch the widget description (page image URLs and dimensions)."""
    url = f"{viewer_api}/{quote(widget_id, safe='')}/{quote(security_id, safe='')}"
    try:
        data = json.loads(_request_with_retries(url).decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise LinkAccessError(
            "The share link did not return a valid photo book. "
            "Make sure you are using the public share link."
        ) from exc
    pages = data.get("pages")
    if not isinstance(pages, list) or not pages:
        raise LinkAccessError(
            "The photo book has no pages. The share link may be expired or incomplete."
        )
    return data


def is_flysheet(url: str) -> bool:
    """Return True for the blank filler sheets included in the viewer data."""
    name = os.path.basename(urlparse(url).path).lower()
    return name.startswith("flysheet")


def page_urls(widget: dict) -> list[str]:
    """Return the real page image URLs, excluding blank flysheets."""
    pages = [url for url in widget.get("pages", []) if isinstance(url, str) and url]
    real_pages = [url for url in pages if not is_flysheet(url)]
    if not real_pages:
        raise LinkAccessError("The photo book does not contain any downloadable pages.")
    return real_pages


def download_pages(urls: list[str], destination: Path, on_page=None) -> list[Path]:
    """Download page images into ``destination`` in order.

    ``on_page`` is an optional callback invoked after each page with
    ``(completed_count, file_path)``.
    """
    destination.mkdir(parents=True, exist_ok=True)
    files: list[Path] = []
    width = max(3, len(str(len(urls))))
    for index, url in enumerate(urls, start=1):
        extension = os.path.splitext(urlparse(url).path)[1].lower() or ".jpg"
        if extension not in {".jpg", ".jpeg", ".png", ".webp"}:
            extension = ".jpg"
        path = destination / f"page_{index:0{width}d}{extension}"
        content = _request_with_retries(url)
        if not content:
            raise NetworkError(f"Page {index} could not be downloaded (empty response).")
        path.write_bytes(content)
        files.append(path)
        if on_page is not None:
            on_page(index, path)
    return files


def build_pdf(image_files: list[Path], output_path: Path, dpi: float = PDF_DPI) -> int:
    """Create a PDF from the page images and return the number of pages."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    document = pymupdf.open()
    try:
        for image_file in image_files:
            pixmap = pymupdf.Pixmap(str(image_file))
            width = pixmap.width * 72.0 / dpi
            height = pixmap.height * 72.0 / dpi
            page = document.new_page(width=width, height=height)
            page.insert_image(page.rect, filename=str(image_file), keep_proportion=True)
        document.save(str(output_path), garbage=3, deflate=True)
        return len(document)
    finally:
        document.close()


def generate_pdf(
    viewer_api: str,
    widget_id: str,
    security_id: str,
    output_path: Path,
    keep_images: bool = False,
    on_pages_known=None,
    on_download=None,
    on_build_start=None,
    on_build_done=None,
) -> dict:
    """Download a shared photo book and write it as a PDF.

    Returns a summary dictionary with ``output``, ``pages``, ``size`` and
    ``images_dir`` (``None`` unless ``keep_images`` is True).
    """
    widget = fetch_widget(viewer_api, widget_id, security_id)
    urls = page_urls(widget)
    if on_pages_known is not None:
        on_pages_known(len(urls))

    if keep_images:
        images_dir = output_path.with_name(f"{output_path.stem}_pages")
        if images_dir.exists():
            shutil.rmtree(images_dir)
        images_dir.mkdir(parents=True)
        temp_dir = None
    else:
        temp_dir = tempfile.mkdtemp(prefix="hofmann_pdf_")
        images_dir = Path(temp_dir)

    try:
        images = download_pages(urls, images_dir, on_page=on_download)
        if on_build_start is not None:
            on_build_start(len(images))
        page_count = build_pdf(images, output_path)
        if on_build_done is not None:
            on_build_done(page_count)
        result = {
            "output": output_path,
            "pages": page_count,
            "size": output_path.stat().st_size,
            "images_dir": images_dir if keep_images else None,
        }
        return result
    finally:
        if temp_dir is not None:
            shutil.rmtree(temp_dir, ignore_errors=True)
