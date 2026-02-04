"""Simple web reader using Jina's r.jina.ai renderer.

Provides `fetch_markdown(url: str) -> str` which returns the page
rendered as Markdown by Jina's reader proxy.
"""
from urllib.parse import urlparse

import requests

__all__ = ["fetch_markdown"]


def _ensure_scheme(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme:
        return url
    return f"https://{url}"


def fetch_markdown(url: str, timeout: int = 10) -> str:
    """Fetch the given `url` through Jina's reader and return markdown.

    Example:
        fetch_markdown('datatalks.club')
        fetch_markdown('https://example.com/page')

    The function ensures a scheme is present, then requests
    `https://r.jina.ai/{original_url}` and returns the text body.
    """
    if not isinstance(url, str) or not url:
        raise ValueError("url must be a non-empty string")

    normalized = _ensure_scheme(url)
    target = f"https://r.jina.ai/{normalized}"

    headers = {"User-Agent": "doc-search-web-reader/1.0"}
    resp = requests.get(target, headers=headers, timeout=timeout)
    resp.raise_for_status()
    return resp.text
