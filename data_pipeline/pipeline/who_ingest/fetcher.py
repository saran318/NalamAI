"""HTTP fetcher for approved WHO source URLs with retries and domain validation."""

from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlparse
import time

import requests


DEFAULT_USER_AGENT = "NalamAI-WHO-Ingestor/1.0 (+https://www.who.int)"
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


@dataclass
class FetchResult:
    """Result of fetching a single approved WHO URL."""

    url: str
    ok: bool
    status_code: Optional[int] = None
    html: str = ""
    error: Optional[str] = None


def is_approved_who_url(url: str) -> bool:
    """Return True only for HTTPS URLs hosted on approved public-health domains (who.int, nhs.uk)."""
    if not url or not isinstance(url, str):
        return False
    parsed = urlparse(url.strip())
    if parsed.scheme != "https":
        return False
    hostname = (parsed.hostname or "").lower()
    return any(
        hostname == domain or hostname.endswith(f".{domain}")
        for domain in ("who.int", "nhs.uk")
    )


def fetch_who_page(
    url: str,
    timeout: int = 15,
    max_retries: int = 3,
    backoff_seconds: float = 1.0,
    session: Optional[requests.Session] = None,
) -> FetchResult:
    """Fetch an approved WHO web page with bounded retries and clear error reporting."""
    if not is_approved_who_url(url):
        return FetchResult(
            url=url,
            ok=False,
            error=f"Rejected unapproved URL (must be https://*.who.int): {url}",
        )

    client = session or requests.Session()
    headers = {
        "User-Agent": DEFAULT_USER_AGENT,
        "Accept": "text/html,application/xhtml+xml",
    }

    last_error: Optional[str] = None
    last_status: Optional[int] = None

    for attempt in range(1, max_retries + 1):
        try:
            response = client.get(url, headers=headers, timeout=timeout)
            last_status = response.status_code

            if response.status_code == 200:
                if not response.text or not response.text.strip():
                    return FetchResult(
                        url=url,
                        ok=False,
                        status_code=response.status_code,
                        error="Empty response body received from WHO page.",
                    )
                response.encoding = response.encoding or "utf-8"
                return FetchResult(
                    url=url,
                    ok=True,
                    status_code=response.status_code,
                    html=response.text,
                )

            last_error = f"HTTP {response.status_code}"
            if response.status_code not in RETRYABLE_STATUS_CODES:
                break
        except requests.RequestException as exc:
            last_error = str(exc)

        if attempt < max_retries and backoff_seconds > 0:
            time.sleep(backoff_seconds * (2 ** (attempt - 1)))

    return FetchResult(
        url=url,
        ok=False,
        status_code=last_status,
        error=f"Failed after {max_retries} attempt(s): {last_error}",
    )
