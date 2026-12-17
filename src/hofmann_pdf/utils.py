"""Small helpers for validating share links and building file names."""

from __future__ import annotations

import re
from urllib.parse import parse_qs, urlparse

ALLOWED_HOSTS = ("hofmann.es", "hofmann.pt")
ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]+$")


class InvalidLinkError(ValueError):
    """Raised when the supplied URL is not a valid Hofmann share link."""


def _host_is_allowed(hostname: str | None) -> bool:
    if not hostname:
        return False
    host = hostname.lower().rstrip(".")
    return any(host == allowed or host.endswith(f".{allowed}") for allowed in ALLOWED_HOSTS)


def extract_ids(url: str) -> tuple[str, str]:
    """Extract ``(widget_id, security_id)`` from a Hofmann share URL.

    Supported query parameters are ``widgetId``/``securityId`` (the standard
    Hofmann share link) and the shorter aliases ``wid``/``sid`` used by the
    viewer itself.
    """
    url = (url or "").strip()
    if not url:
        raise InvalidLinkError("The link is empty.")

    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise InvalidLinkError("The link must start with http:// or https://.")
    if not _host_is_allowed(parsed.hostname):
        raise InvalidLinkError(
            "The link must be a Hofmann share link from hofmann.es or hofmann.pt."
        )

    params = parse_qs(parsed.query)
    widget_id = (params.get("widgetId") or params.get("wid") or [""])[0].strip()
    security_id = (params.get("securityId") or params.get("sid") or [""])[0].strip()

    if not widget_id or not security_id:
        raise InvalidLinkError(
            "The link does not contain a widgetId and a securityId. "
            "Use the public share link, not the link from your private account. "
            "Also wrap the link in double quotes: the shell treats '&' as a "
            "command separator if it is not quoted."
        )

    for name, value in (("widgetId", widget_id), ("securityId", security_id)):
        if not ID_PATTERN.fullmatch(value):
            raise InvalidLinkError(f"The {name} in the link has an invalid format.")

    return widget_id, security_id


def default_filename(widget_id: str) -> str:
    """Return the default output PDF file name for a widget id."""
    safe_id = re.sub(r"[^A-Za-z0-9_-]", "", widget_id) or "photobook"
    return f"hofmann-{safe_id}.pdf"
