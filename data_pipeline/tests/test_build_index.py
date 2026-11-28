import json
import re
import shutil
import unittest
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import chromadb

import data_pipeline.pipeline.build_index as build_index_module

CHROMA_PATH = Path(__file__).resolve().parents[1] / "data" / "chroma_store"
CHUNKS_PATH = Path(__file__).resolve().parents[1] / "data" / "chunks.json"
EXPECTED_DISEASE_IDS = [
    "dengue",
    "malaria",
    "tuberculosis",
    "diarrhoeal_disease",
    "diabetes",
    "hypertension",
    "hiv",
    "typhoid",
    "chikungunya",
    "flu_and_cold",
    "nutrition",
    # 20 new diseases
    "covid_19",
    "asthma",
    "stroke",
    "chickenpox",
    "rabies",
    "copd",
    "coronary_artery_disease",
    "cancer",
    "chronic_kidney_disease",
    "anaemia",
    "influenza",
    "urinary_tract_infection",
    "fungal_skin_infections",
    "scabies",
    "conjunctivitis",
    "hepatitis_a",
    "hepatitis_b",
    "hepatitis_c",
    "pneumonia",
    "leptospirosis",
]
WHO_URL_RE = re.compile(r"https?://.*(who\.int|nhs\.uk)", re.IGNORECASE)
TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")


def load_chunks():
    with CHUNKS_PATH.open("r", encoding="utf-8") as handle:
        chunks = json.load(handle)
    if not isinstance(chunks, list):
        raise TypeError("chunks.json must contain a top-level JSON list.")
    return chunks


class TestBuildIndex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = chromadb.PersistentClient(path=str(CHROMA_PATH))
        cls.collection = cls.client.get_collection(name="health_knowledge")
        cls.chunks = load_chunks()
        cls.chunk_by_id = {
            (chunk["disease_id"], chunk["lang"], chunk["field"]): chunk
            for chunk in cls.chunks
        }

    def test_chroma_persistent_store_exists(self):
        self.assertTrue(
            CHROMA_PATH.exists(), "Persistent Chroma store path does not exist."
        )
        self.assertTrue(
            (CHROMA_PATH / "chroma.sqlite3").exists(),
            "The Chroma SQLite database is missing.",
        )

    def test_health_knowledge_collection_exists(self):
        collections = {c.name for c in self.client.list_collections()}
        self.assertIn(
            "health_knowledge",
            collections,
            "The health_knowledge collection should exist.",
        )

    def test_collection_count_matches_chunks(self):
        expected_count = len(self.chunks)
        self.assertEqual(
            self.collection.count(),
            expected_count,
            f"The collection should contain exactly {expected_count} records to match chunks.json.",
        )

    def test_all_ids_are_unique(self):
        ids = self.collection.get(include=[])["ids"]
        self.assertEqual(len(ids), len(set(ids)), "All stored IDs should be unique.")

    def test_ids_follow_deterministic_format(self):
        ids = self.collection.get(include=[])["ids"]
        pattern = re.compile(r"^[a-z0-9_]+_[a-z]{2}_[a-z_]+$")
        for record_id in ids:
            self.assertRegex(
                record_id,
                pattern,
                f"ID '{record_id}' is not in the expected disease_lang_field format.",
            )

    def test_all_records_have_required_metadata_fields(self):
        result = self.collection.get(include=["metadatas", "documents"])
        for idx, metadata in enumerate(result["metadatas"], start=1):
            self.assertIsInstance(
                metadata, dict, f"Record {idx} metadata is not an object."
            )
            expected_keys = {"disease_id", "lang", "field", "source"}
            self.assertSetEqual(
                set(metadata.keys()),
                expected_keys,
                f"Record {idx} metadata does not match expected fields.",
            )
            self.assertTrue(
                metadata["disease_id"].strip(), f"Record {idx} disease_id is empty."
            )
            self.assertTrue(metadata["lang"].strip(), f"Record {idx} lang is empty.")
            self.assertTrue(metadata["field"].strip(), f"Record {idx} field is empty.")
            self.assertTrue(
                metadata["source"].strip(), f"Record {idx} source is empty."
            )

    def test_metadata_matches_chunks_json(self):
        result = self.collection.get(include=["metadatas", "documents"])
        stored = {
            (meta["disease_id"], meta["lang"], meta["field"]): meta
            for meta in result["metadatas"]
        }
        self.assertEqual(
            len(stored),
            len(self.chunks),
            "Stored chunk metadata should match the number of chunk definitions.",
        )
        for key, chunk in self.chunk_by_id.items():
            self.assertIn(
                key, stored, f"Missing stored metadata for chunk key {key!r}."
            )
            metadata = stored[key]
            self.assertEqual(metadata["disease_id"], chunk["disease_id"])
            self.assertEqual(metadata["lang"], chunk["lang"])
            self.assertEqual(metadata["field"], chunk["field"])
            self.assertEqual(metadata["source"], chunk["source"])

    def test_documents_are_non_empty(self):
        result = self.collection.get(include=["documents"])
        for idx, document in enumerate(result["documents"], start=1):
            self.assertTrue(
                isinstance(document, str) and document.strip(),
                f"Stored document {idx} is empty.",
            )

    def test_language_distribution(self):
        result = self.collection.get(include=["metadatas"])
        lang_counts = Counter(meta["lang"] for meta in result["metadatas"])
        expected_total = len(self.chunks)
        self.assertEqual(lang_counts["en"] + lang_counts["ta"], expected_total)
        self.assertEqual(
            lang_counts["en"],
            expected_total // 2,
            "Half of the chunks should be English.",
        )
        self.assertEqual(
            lang_counts["ta"],
            expected_total // 2,
            "Half of the chunks should be Tamil.",
        )

    def test_field_distribution(self):
        result = self.collection.get(include=["metadatas"])
        field_counts = Counter(meta["field"] for meta in result["metadatas"])
        expected_total = len(self.chunks)
        self.assertEqual(
            field_counts["symptoms"]
            + field_counts["prevention"]
            + field_counts["when_to_seek_help"],
            expected_total,
        )
        self.assertEqual(
            field_counts["symptoms"],
            expected_total // 3,
            "Symptoms should account for one-third of the chunks.",
        )
        self.assertEqual(
            field_counts["prevention"],
            expected_total // 3,
            "Prevention should account for one-third of the chunks.",
        )
        self.assertEqual(
            field_counts["when_to_seek_help"],
            expected_total // 3,
            "when_to_seek_help should account for one-third of the chunks.",
        )

    def test_sources_contain_official_who_url(self):
        result = self.collection.get(include=["metadatas"])
        for idx, metadata in enumerate(result["metadatas"], start=1):
            source = str(metadata["source"]).strip()
            # Accept both who.int and nhs.uk
            self.assertRegex(
                source,
                WHO_URL_RE,
                f"Record {idx} source is not an official WHO or NHS URL: {source}",
            )

    def test_sample_id_can_be_retrieved(self):
        result = self.collection.get(
            ids=["dengue_en_symptoms"], include=["metadatas", "documents"]
        )
        self.assertEqual(
            len(result["ids"]), 1, "The sample disease ID should be present."
        )
        item = result["metadatas"][0]
        self.assertEqual(item["disease_id"], "dengue")
        self.assertEqual(item["lang"], "en")
        self.assertEqual(item["field"], "symptoms")
        self.assertIn("Disease: Dengue, Topic: Symptoms", result["documents"][0])

    def test_build_script_second_run_keeps_collection_stable(self):
        with TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
            tmp_root = Path(tmpdir)
            data_dir = tmp_root / "data"
            data_dir.mkdir(parents=True)
            shutil.copytree(Path(__file__).resolve().parents[1] / "data", data_dir, dirs_exist_ok=True)

            with patch.object(
                build_index_module, "__file__", str(data_dir / "build_index.py")
            ):
                build_index_module.build_index()
                build_index_module.build_index()

            temp_client = chromadb.PersistentClient(path=str(data_dir / "chroma_store"))
            temp_collection = temp_client.get_collection(name="health_knowledge")
            expected_count = len(self.chunks)
            self.assertEqual(
                temp_collection.count(),
                expected_count,
                f"Running the build script twice in a temp copy should keep the collection at {expected_count}.",
            )
            temp_collection = None
            temp_client = None

    def test_tamil_documents_stay_valid_unicode(self):
        result = self.collection.get(include=["metadatas", "documents"])
        for idx, metadata in enumerate(result["metadatas"], start=1):
            if metadata["lang"] == "ta":
                document = result["documents"][idx - 1]
                self.assertRegex(
                    document,
                    r"[\u0B80-\u0BFF]",
                    f"Tamil document {idx} does not contain Tamil Unicode. (Document: {document[:50]!r})",
                )
                self.assertIsNotNone(
                    TAMIL_RE.search(document),
                    f"Tamil document {idx} does not contain Tamil Unicode characters.",
                )

    def test_all_expected_disease_ids_are_present(self):
        result = self.collection.get(include=["metadatas"])
        disease_ids = {meta["disease_id"] for meta in result["metadatas"]}
        missing = [
            disease_id
            for disease_id in EXPECTED_DISEASE_IDS
            if disease_id not in disease_ids
        ]
        self.assertFalse(missing, f"Missing disease IDs in vector index: {missing}")

    def test_every_disease_has_expected_chunk_count(self):
        result = self.collection.get(include=["metadatas"])
        counts = defaultdict(int)
        for metadata in result["metadatas"]:
            counts[metadata["disease_id"]] += 1
        expected_per_disease = len(self.chunks) // len(EXPECTED_DISEASE_IDS)
        for disease_id in EXPECTED_DISEASE_IDS:
            self.assertEqual(
                counts.get(disease_id, 0),
                expected_per_disease,
                f"Disease '{disease_id}' should have exactly {expected_per_disease} records in the vector index.",
            )


if __name__ == "__main__":
    unittest.main()
