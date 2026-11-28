"""HTML extraction, cleaning, and field mapping for WHO fact sheets."""

from dataclasses import dataclass, field
import hashlib
import re
from typing import Dict, List, Optional

from bs4 import BeautifulSoup


NOISE_TAGS = ("script", "style", "nav", "header", "footer", "aside", "form", "noscript", "svg")
NOISE_CLASS_PATTERN = re.compile(
    r"(nav|menu|breadcrumb|footer|header|cookie|social|share|sidebar|related|banner)",
    re.IGNORECASE,
)

SECTION_FIELD_KEYWORDS = {
    "symptoms": ("symptom", "sign", "clinical", "overview", "key facts"),
    "prevention": ("prevent", "control", "protect", "treatment", "management", "vaccine", "who response"),
    "when_to_seek_help": ("seek", "emergency", "diagnos", "test", "severe", "complication", "care"),
}


@dataclass
class ExtractedDocument:
    """Cleaned content and metadata extracted from a WHO HTML page."""

    url: str
    title: str
    published_date: Optional[str]
    sections: Dict[str, str] = field(default_factory=dict)
    full_text: str = ""
    content_hash: str = ""


def _normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _extract_title(soup: BeautifulSoup) -> str:
    h1 = soup.find("h1")
    if h1 and h1.get_text(strip=True):
        return _normalize_whitespace(h1.get_text(" ", strip=True))
    og_title = soup.find("meta", attrs={"property": "og:title"})
    if og_title and og_title.get("content"):
        return _normalize_whitespace(str(og_title["content"]))
    if soup.title and soup.title.string:
        return _normalize_whitespace(soup.title.string)
    return ""


def _extract_published_date(soup: BeautifulSoup) -> Optional[str]:
    meta_candidates = [
        ("name", "DC.date.issued"),
        ("name", "dc.date.issued"),
        ("property", "article:published_time"),
        ("property", "article:modified_time"),
        ("name", "last-modified"),
    ]
    for attr, val in meta_candidates:
        tag = soup.find("meta", attrs={attr: val})
        if tag and tag.get("content"):
            cleaned = _normalize_whitespace(str(tag["content"]))
            if cleaned:
                return cleaned

    time_tag = soup.find("time")
    if time_tag:
        dt = time_tag.get("datetime") or time_tag.get_text(" ", strip=True)
        if dt:
            return _normalize_whitespace(str(dt))

    date_el = soup.find(class_=re.compile(r"(date|timestamp)", re.IGNORECASE))
    if date_el:
        text = _normalize_whitespace(date_el.get_text(" ", strip=True))
        if text and len(text) <= 80:
            return text
    return None


def extract_who_content(html: str, url: str) -> ExtractedDocument:
    """Extract cleaned article sections, title, date, and SHA-256 hash from WHO HTML."""
    if not html or not html.strip():
        raise ValueError(f"Empty HTML provided for {url}")

    try:
        soup = BeautifulSoup(html, "lxml")
    except Exception:
        soup = BeautifulSoup(html, "html.parser")

    title = _extract_title(soup)
    published_date = _extract_published_date(soup)

    # Remove non-content elements
    for tag_name in NOISE_TAGS:
        for el in soup.find_all(tag_name):
            el.decompose()

    for el in soup.find_all(attrs={"class": NOISE_CLASS_PATTERN}):
        # Guard against decomposing main article containers accidentally
        if el.name not in ("main", "article", "body"):
            el.decompose()

    root = soup.find("main") or soup.find("article") or soup.body or soup
    sections: Dict[str, str] = {}
    current_heading = "Overview"
    bucket: List[str] = []

    for node in root.find_all(["h2", "h3", "p", "li"]):
        text = _normalize_whitespace(node.get_text(" ", strip=True))
        if not text:
            continue
        if node.name in ("h2", "h3"):
            if bucket:
                sections[current_heading] = " ".join(bucket)
                bucket = []
            current_heading = text
        else:
            if text not in bucket:
                bucket.append(text)

    if bucket:
        sections[current_heading] = " ".join(bucket)

    if not sections:
        fallback_text = _normalize_whitespace(root.get_text(" ", strip=True))
        if not fallback_text:
            raise ValueError(f"No readable content extracted from {url}")
        sections["Overview"] = fallback_text

    full_text = "\n\n".join(f"{heading}: {body}" for heading, body in sections.items())
    content_hash = hashlib.sha256(full_text.encode("utf-8")).hexdigest()

    return ExtractedDocument(
        url=url,
        title=title,
        published_date=published_date,
        sections=sections,
        full_text=full_text,
        content_hash=content_hash,
    )


def _truncate_clean_sentences(text: str, max_chars: int = 900) -> str:
    cleaned = _normalize_whitespace(text)
    if len(cleaned) <= max_chars:
        return cleaned
    cutoff = cleaned.rfind(".", 0, max_chars)
    if cutoff > 200:
        return cleaned[: cutoff + 1].strip()
    return cleaned[:max_chars].rsplit(" ", 1)[0].strip() + "..."


def map_sections_to_kb_fields(
    extracted: ExtractedDocument,
    existing_record: Dict[str, str],
    lang: str = "en",
) -> Dict[str, str]:
    """
    Map extracted WHO sections into the 3 existing KB fields for the given language.
    Preserves existing verified field text when a specific section is not found.
    """
    mapped: Dict[str, str] = {}
    for field_name, keywords in SECTION_FIELD_KEYWORDS.items():
        matched_parts = [
            body
            for heading, body in extracted.sections.items()
            if any(kw in heading.lower() for kw in keywords)
        ]
        if matched_parts:
            mapped[f"{field_name}_{lang}"] = _truncate_clean_sentences(" ".join(matched_parts))
        else:
            existing_key = f"{field_name}_{lang}"
            mapped[existing_key] = existing_record[existing_key]
    return mapped
