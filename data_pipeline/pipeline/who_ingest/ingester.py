"""Safe, repeatable WHO knowledge ingestion orchestrator."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
from typing import Any, Callable, Dict, List, Optional

import chromadb
from sentence_transformers import SentenceTransformer

from data_pipeline.pipeline.who_ingest.extractor import (
    ExtractedDocument,
    extract_who_content,
    map_sections_to_kb_fields,
)
from data_pipeline.pipeline.who_ingest.fetcher import FetchResult, fetch_who_page
from data_pipeline.pipeline.who_ingest.manifest import (
    is_unchanged,
    load_manifest,
    manifest_key,
    save_manifest,
)

EMBEDDING_MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"
COLLECTION_NAME = "health_knowledge"
REQUIRED_FIELDS = ("symptoms", "prevention", "when_to_seek_help")
ALLOWED_LANGS = ("en", "ta")
CHUNK_ID_RE = re.compile(r"^[a-z0-9_]+_[a-z]{2}_[a-z_]+$")
WHO_URL_RE = re.compile(r"https?://.*(who\.int|nhs\.uk)", re.IGNORECASE)


@dataclass
class SourceStatus:
    disease_id: str
    url_en: Optional[str]
    url_ta: Optional[str]
    status: str  # updated | unchanged | failed | dry_run_ready | skipped
    tamil_status: str  # preserved_existing_missing_source | updated | unchanged
    published_date: Optional[str] = None
    content_hash: Optional[str] = None
    error: Optional[str] = None


@dataclass
class IngestionReport:
    dry_run: bool
    force: bool
    total_sources: int
    updated_count: int = 0
    unchanged_count: int = 0
    failed_count: int = 0
    missing_tamil_sources: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    sources: List[SourceStatus] = field(default_factory=list)
    committed: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "dry_run": self.dry_run,
            "force": self.force,
            "total_sources": self.total_sources,
            "updated_count": self.updated_count,
            "unchanged_count": self.unchanged_count,
            "failed_count": self.failed_count,
            "missing_tamil_sources": self.missing_tamil_sources,
            "errors": self.errors,
            "committed": self.committed,
            "sources": [
                {
                    "disease_id": s.disease_id,
                    "url_en": s.url_en,
                    "url_ta": s.url_ta,
                    "status": s.status,
                    "tamil_status": s.tamil_status,
                    "published_date": s.published_date,
                    "content_hash": s.content_hash,
                    "error": s.error,
                }
                for s in self.sources
            ],
        }


def _atomic_write_json(path: Path, payload: Any) -> None:
    tmp_path = path.with_suffix(".json.tmp")
    with tmp_path.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    os.replace(tmp_path, path)


def _build_chunks_from_kb(kb_data: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """Build chunks using the exact project convention from build_chunks.py."""
    chunks: List[Dict[str, str]] = []
    for record in kb_data:
        disease_id = record["id"]
        source = record["source"]
        if not source:
            raise ValueError(f"Missing source in record '{disease_id}'")

        for lang in ALLOWED_LANGS:
            for field_name in REQUIRED_FIELDS:
                key = f"{field_name}_{lang}"
                base_text = record.get(key, "")
                if not isinstance(base_text, str) or not base_text.strip():
                    raise ValueError(
                        f"Missing or empty required field '{key}' in record '{disease_id}'"
                    )

                disease_name = record.get(f"name_{lang}", disease_id)
                if lang == "ta":
                    field_ta = {
                        "symptoms": "அறிகுறிகள்",
                        "prevention": "தடுப்பு முறைகள்",
                        "when_to_seek_help": "எப்போது மருத்துவ உதவி பெற வேண்டும்",
                    }[field_name]
                    prefix = f"[நோய்: {disease_name}, தலைப்பு: {field_ta}]"
                else:
                    field_en = field_name.replace("_", " ").capitalize()
                    prefix = f"[Disease: {disease_name}, Topic: {field_en}]"

                chunks.append(
                    {
                        "disease_id": disease_id,
                        "lang": lang,
                        "field": field_name,
                        "text": f"{prefix} {base_text}",
                        "source": source,
                    }
                )
    return chunks


def validate_prepared_dataset(
    kb_data: List[Dict[str, Any]],
    chunks: List[Dict[str, str]],
    expected_ids: List[str],
) -> None:
    """Validate prepared KB, chunks, IDs, and metadata before modifying any persistent store."""
    kb_ids = [r.get("id") for r in kb_data]
    if len(kb_ids) != len(set(kb_ids)):
        raise ValueError("Duplicate disease IDs detected in prepared knowledge base.")
    if set(kb_ids) != set(expected_ids):
        raise ValueError(
            f"Prepared disease IDs mismatch existing contract: expected {expected_ids}, got {kb_ids}"
        )

    expected_chunk_count = len(expected_ids) * len(REQUIRED_FIELDS) * len(ALLOWED_LANGS)
    if len(chunks) != expected_chunk_count:
        raise ValueError(f"Expected {expected_chunk_count} chunks, got {len(chunks)}")

    seen_ids = set()
    for chunk in chunks:
        chunk_id = f"{chunk['disease_id']}_{chunk['lang']}_{chunk['field']}"
        if not CHUNK_ID_RE.match(chunk_id):
            raise ValueError(f"Invalid deterministic chunk ID: {chunk_id}")
        if chunk_id in seen_ids:
            raise ValueError(f"Duplicate chunk ID: {chunk_id}")
        seen_ids.add(chunk_id)

        if not chunk["text"].strip():
            raise ValueError(f"Empty chunk text for {chunk_id}")
        if not WHO_URL_RE.search(chunk["source"]):
            raise ValueError(
                f"Chunk source missing official who.int URL for {chunk_id}: {chunk['source']}"
            )


def run_ingestion(
    data_dir: Optional[Path] = None,
    dry_run: bool = False,
    force: bool = False,
    source_filter: Optional[List[str]] = None,
    fetcher_fn: Callable[[str], FetchResult] = fetch_who_page,
    embedder_factory: Optional[Callable[[], Any]] = None,
) -> IngestionReport:
    """
    Fetch, extract, deduplicate, validate, and safely upsert approved WHO sources
    into knowledge_base.json, chunks.json, and ChromaDB health_knowledge.
    """
    base_data_dir = data_dir or (Path(__file__).resolve().parents[2] / "data")
    sources_path = base_data_dir / "who_sources.json"
    kb_path = base_data_dir / "knowledge_base.json"
    chunks_path = base_data_dir / "chunks.json"
    manifest_path = base_data_dir / "who_ingestion_manifest.json"
    chroma_path = base_data_dir / "chroma_store"

    with sources_path.open("r", encoding="utf-8") as fh:
        sources_cfg = json.load(fh)
    with kb_path.open("r", encoding="utf-8") as fh:
        kb_data: List[Dict[str, Any]] = json.load(fh)

    manifest = load_manifest(manifest_path)
    kb_by_id = {record["id"]: dict(record) for record in kb_data}
    original_ids = [record["id"] for record in kb_data]

    filter_set = set(source_filter) if source_filter else None
    active_sources = [
        s
        for s in sources_cfg
        if s.get("enabled", True) and (not filter_set or s["disease_id"] in filter_set)
    ]

    report = IngestionReport(
        dry_run=dry_run, force=force, total_sources=len(active_sources)
    )
    now_iso = datetime.now(timezone.utc).isoformat()
    pending_manifest_updates: Dict[str, Dict[str, Any]] = {}
    any_record_changed = False

    for src in active_sources:
        disease_id = src["disease_id"]
        if disease_id not in kb_by_id:
            msg = f"Source '{disease_id}' not in existing KB topics; will be processed if present in knowledge_base.json."
            report.errors.append(msg)
            report.failed_count += 1
            report.sources.append(
                SourceStatus(
                    disease_id=disease_id,
                    url_en=src.get("url_en"),
                    url_ta=src.get("url_ta"),
                    status="skipped",
                    tamil_status="preserved_existing_missing_source",
                    error=msg,
                )
            )
            continue

        url_en = src.get("url_en")
        url_ta = src.get("url_ta")
        tamil_status = "preserved_existing_missing_source"
        if not url_ta:
            report.missing_tamil_sources.append(disease_id)

        fetch_res = (
            fetcher_fn(url_en)
            if url_en
            else FetchResult(url="", ok=False, error="Missing url_en")
        )
        if not fetch_res.ok:
            err_msg = f"[{disease_id}] Fetch failed for {url_en}: {fetch_res.error}"
            report.errors.append(err_msg)
            report.failed_count += 1
            report.sources.append(
                SourceStatus(
                    disease_id=disease_id,
                    url_en=url_en,
                    url_ta=url_ta,
                    status="failed",
                    tamil_status=tamil_status,
                    error=fetch_res.error,
                )
            )
            continue

        try:
            extracted: ExtractedDocument = extract_who_content(fetch_res.html, url_en)
        except Exception as exc:
            err_msg = f"[{disease_id}] Extraction failed for {url_en}: {exc}"
            report.errors.append(err_msg)
            report.failed_count += 1
            report.sources.append(
                SourceStatus(
                    disease_id=disease_id,
                    url_en=url_en,
                    url_ta=url_ta,
                    status="failed",
                    tamil_status=tamil_status,
                    error=str(exc),
                )
            )
            continue

        if not force and is_unchanged(
            manifest, disease_id, "en", extracted.content_hash
        ):
            report.unchanged_count += 1
            pending_manifest_updates[manifest_key(disease_id, "en")] = {
                **manifest.get("sources", {}).get(manifest_key(disease_id, "en"), {}),
                "last_fetched_at": now_iso,
            }
            report.sources.append(
                SourceStatus(
                    disease_id=disease_id,
                    url_en=url_en,
                    url_ta=url_ta,
                    status="unchanged",
                    tamil_status=tamil_status,
                    published_date=extracted.published_date,
                    content_hash=extracted.content_hash,
                )
            )
            continue

        existing_record = kb_by_id[disease_id]
        updated_en_fields = map_sections_to_kb_fields(
            extracted, existing_record, lang="en"
        )
        existing_record.update(updated_en_fields)
        kb_by_id[disease_id] = existing_record
        any_record_changed = True

        chunk_ids = [f"{disease_id}_en_{f}" for f in REQUIRED_FIELDS]
        pending_manifest_updates[manifest_key(disease_id, "en")] = {
            "disease_id": disease_id,
            "lang": "en",
            "url": url_en,
            "title": extracted.title or src.get("source_label", disease_id),
            "published_date": extracted.published_date,
            "content_hash": extracted.content_hash,
            "last_fetched_at": now_iso,
            "last_updated_at": now_iso,
            "chunk_ids": chunk_ids,
        }

        report.updated_count += 1
        report.sources.append(
            SourceStatus(
                disease_id=disease_id,
                url_en=url_en,
                url_ta=url_ta,
                status="dry_run_ready" if dry_run else "updated",
                tamil_status=tamil_status,
                published_date=extracted.published_date,
                content_hash=extracted.content_hash,
            )
        )

    prepared_kb = [kb_by_id[did] for did in original_ids]
    prepared_chunks = _build_chunks_from_kb(prepared_kb)
    validate_prepared_dataset(prepared_kb, prepared_chunks, original_ids)

    if dry_run or not any_record_changed:
        return report

    # Prepare embeddings & ChromaDB payload BEFORE touching any files
    model = (
        embedder_factory()
        if embedder_factory
        else SentenceTransformer(EMBEDDING_MODEL_NAME)
    )
    ids = [f"{c['disease_id']}_{c['lang']}_{c['field']}" for c in prepared_chunks]
    documents = [c["text"] for c in prepared_chunks]
    metadatas = [
        {
            "disease_id": c["disease_id"],
            "lang": c["lang"],
            "field": c["field"],
            "source": c["source"],
        }
        for c in prepared_chunks
    ]
    embeddings = model.encode(documents, show_progress_bar=False)
    if hasattr(embeddings, "tolist"):
        embeddings = embeddings.tolist()

    # Commit atomically to JSON files and upsert into ChromaDB
    _atomic_write_json(kb_path, prepared_kb)
    _atomic_write_json(chunks_path, prepared_chunks)

    client = chromadb.PersistentClient(path=str(chroma_path))
    collection = client.get_or_create_collection(name=COLLECTION_NAME)
    collection.upsert(
        ids=ids, documents=documents, metadatas=metadatas, embeddings=embeddings
    )

    manifest.setdefault("sources", {}).update(pending_manifest_updates)
    save_manifest(manifest_path, manifest)
    report.committed = True
    return report
