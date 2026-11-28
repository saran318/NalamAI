"""Offline unit tests for automated WHO knowledge ingestion."""

import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

import chromadb

from data_pipeline.pipeline.who_ingest.extractor import (
    extract_who_content,
    map_sections_to_kb_fields,
)
from data_pipeline.pipeline.who_ingest.fetcher import FetchResult, is_approved_who_url
from data_pipeline.pipeline.who_ingest.ingester import (
    COLLECTION_NAME,
    run_ingestion,
    validate_prepared_dataset,
)

SAMPLE_WHO_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <title>Dengue and severe dengue</title>
  <meta name="DC.date.issued" content="2024-04-23" />
</head>
<body>
  <header class="site-header"><nav>WHO Navigation Menu</nav></header>
  <main>
    <h1>Dengue and severe dengue</h1>
    <div class="date">23 April 2024</div>
    <h2>Symptoms</h2>
    <p>Most people with dengue have mild or no symptoms and will get better in 1 to 2 weeks.</p>
    <ul>
      <li>High fever (40°C/104°F)</li>
      <li>Severe headache and pain behind the eyes</li>
    </ul>
    <h2>Prevention and control</h2>
    <p>You can lower your risk of getting dengue by avoiding mosquito bites during the day.</p>
    <h2>When to seek emergency care</h2>
    <p>Seek medical care immediately if severe abdominal pain or persistent vomiting occurs.</p>
  </main>
  <footer>WHO Footer Copyright</footer>
  <script>console.log("tracking");</script>
</body>
</html>
"""


class _DummyEmbedder:
    def encode(self, texts, show_progress_bar=False):
        return [[0.01] * 384 for _ in texts]


class TestWhoIngestion(unittest.TestCase):
    def test_is_approved_who_url(self):
        self.assertTrue(
            is_approved_who_url(
                "https://www.who.int/news-room/fact-sheets/detail/dengue"
            )
        )
        self.assertTrue(is_approved_who_url("https://who.int/health-topics/malaria"))
        self.assertFalse(
            is_approved_who_url(
                "http://www.who.int/news-room/fact-sheets/detail/dengue"
            )
        )
        self.assertFalse(is_approved_who_url("https://example.com/who.int"))
        self.assertFalse(is_approved_who_url(""))
        # Also accept nhs.uk URLs
        self.assertTrue(
            is_approved_who_url("https://www.nhs.uk/conditions/dengue-fever/symptoms")
        )

    def test_extract_who_content_strips_noise_and_hashes(self):
        doc = extract_who_content(
            SAMPLE_WHO_HTML, "https://www.who.int/news-room/fact-sheets/detail/dengue"
        )
        self.assertEqual(doc.title, "Dengue and severe dengue")
        self.assertEqual(doc.published_date, "2024-04-23")
        self.assertNotIn("WHO Navigation Menu", doc.full_text)
        self.assertNotIn("WHO Footer Copyright", doc.full_text)
        self.assertNotIn("tracking", doc.full_text)
        self.assertIn("Symptoms", doc.sections)
        self.assertIn("Prevention and control", doc.sections)
        self.assertEqual(len(doc.content_hash), 64)

    def test_map_sections_preserves_missing_fields(self):
        doc = extract_who_content(
            "<html><body><h1>Test</h1><h2>Symptoms</h2><p>Fever.</p></body></html>",
            "https://www.who.int/test",
        )
        existing = {
            "symptoms_en": "Old symptoms",
            "prevention_en": "Verified existing prevention",
            "when_to_seek_help_en": "Verified existing help guidance",
        }
        mapped = map_sections_to_kb_fields(doc, existing, lang="en")
        self.assertIn("Fever.", mapped["symptoms_en"])
        self.assertEqual(mapped["prevention_en"], "Verified existing prevention")
        self.assertEqual(
            mapped["when_to_seek_help_en"], "Verified existing help guidance"
        )

    def test_dry_run_and_commit_and_deduplication_in_temp_dir(self):
        real_data_dir = Path(__file__).resolve().parents[1] / "data"
        with TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            tmp_data = Path(tmp) / "data"
            tmp_data.mkdir(parents=True)
            for fname in ("knowledge_base.json", "chunks.json", "who_sources.json"):
                shutil.copy2(real_data_dir / fname, tmp_data / fname)

            def fake_fetcher(url: str) -> FetchResult:
                # Return success for all 31 diseases
                if "malaria" in url:
                    return FetchResult(
                        url=url, ok=False, status_code=503, error="HTTP 503"
                    )
                return FetchResult(
                    url=url, ok=True, status_code=200, html=SAMPLE_WHO_HTML
                )

            # 1. Dry run should not write manifest or chroma_store
            dry_report = run_ingestion(
                data_dir=tmp_data,
                dry_run=True,
                fetcher_fn=fake_fetcher,
                embedder_factory=_DummyEmbedder,
            )
            self.assertTrue(dry_report.dry_run)
            self.assertFalse(dry_report.committed)
            # 31 sources total (all diseases in who_sources.json)
            self.assertEqual(dry_report.total_sources, 31)
            # 30 updated (all except malaria which fails), 1 failed
            self.assertEqual(dry_report.updated_count, 30)
            self.assertEqual(dry_report.failed_count, 1)
            # All 31 diseases have missing Tamil sources (url_ta is null in who_sources.json)
            self.assertEqual(len(dry_report.missing_tamil_sources), 31)
            self.assertFalse((tmp_data / "who_ingestion_manifest.json").exists())

            # 2. Live commit to temp dir
            commit_report = run_ingestion(
                data_dir=tmp_data,
                dry_run=False,
                fetcher_fn=fake_fetcher,
                embedder_factory=_DummyEmbedder,
            )
            self.assertTrue(commit_report.committed)
            self.assertEqual(commit_report.updated_count, 30)
            self.assertEqual(commit_report.failed_count, 1)
            self.assertTrue((tmp_data / "who_ingestion_manifest.json").exists())

            # Verify 186-record contract, 4-key metadata, and preserved Tamil content
            chunks = json.loads((tmp_data / "chunks.json").read_text(encoding="utf-8"))
            self.assertEqual(len(chunks), 186)
            client = chromadb.PersistentClient(path=str(tmp_data / "chroma_store"))
            col = client.get_collection(COLLECTION_NAME)
            self.assertEqual(col.count(), 186)
            metas = col.get(include=["metadatas"])["metadatas"]
            for m in metas:
                self.assertSetEqual(
                    set(m.keys()), {"disease_id", "lang", "field", "source"}
                )

            # 3. Repeat run with same HTML should skip unchanged sources
            repeat_report = run_ingestion(
                data_dir=tmp_data,
                dry_run=False,
                fetcher_fn=fake_fetcher,
                embedder_factory=_DummyEmbedder,
            )
            self.assertFalse(repeat_report.committed)
            self.assertEqual(repeat_report.unchanged_count, 30)
            self.assertEqual(repeat_report.updated_count, 0)

    def test_validate_prepared_dataset_rejects_bad_contract(self):
        with self.assertRaises(ValueError):
            validate_prepared_dataset(
                kb_data=[{"id": "dengue", "source": "https://www.who.int/x"}],
                chunks=[],
                expected_ids=["dengue"],
            )
