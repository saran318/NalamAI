"""Ingestion manifest persistence for SHA-256 deduplication and source tracking."""

import json
import os
from pathlib import Path
from typing import Any, Dict


def load_manifest(manifest_path: Path) -> Dict[str, Any]:
    """Load the WHO ingestion manifest or return an empty structure if absent."""
    if not manifest_path.exists():
        return {"version": 1, "sources": {}}
    with manifest_path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict) or "sources" not in data:
        return {"version": 1, "sources": {}}
    return data


def save_manifest(manifest_path: Path, manifest: Dict[str, Any]) -> None:
    """Atomically write the WHO ingestion manifest as UTF-8 JSON."""
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = manifest_path.with_suffix(".json.tmp")
    with tmp_path.open("w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
    os.replace(tmp_path, manifest_path)


def manifest_key(disease_id: str, lang: str) -> str:
    return f"{disease_id}:{lang}"


def is_unchanged(manifest: Dict[str, Any], disease_id: str, lang: str, content_hash: str) -> bool:
    """Return True if the manifest already records the exact same content_hash."""
    entry = manifest.get("sources", {}).get(manifest_key(disease_id, lang))
    if not entry:
        return False
    return entry.get("content_hash") == content_hash
