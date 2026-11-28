import json
import re
import unittest
from pathlib import Path
from collections import Counter, defaultdict

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "chunks.json"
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
REQUIRED_FIELDS = ["disease_id", "lang", "field", "text", "source"]
ALLOWED_LANGS = {"en", "ta"}
ALLOWED_FIELDS = {"symptoms", "prevention", "when_to_seek_help"}
TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")
WHO_URL_RE = re.compile(r"https?://.*(who\.int|nhs\.uk)", re.IGNORECASE)


def load_chunks():
    with DATA_FILE.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, list):
        raise TypeError("chunks.json must contain a JSON list at top level.")
    return data


class TestChunksContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chunks = load_chunks()

    def test_json_loads(self):
        self.assertIsInstance(self.chunks, list)

    def test_chunk_count(self):
        # 31 diseases × 3 required fields × 2 languages = 186 chunks
        self.assertEqual(
            len(self.chunks),
            186,
            "There must be exactly 186 chunks for 31 diseases × 3 fields × 2 languages.",
        )

    def test_unique_disease_ids_count(self):
        ids = {c.get("disease_id") for c in self.chunks}
        self.assertEqual(len(ids), 31, "There must be exactly 31 unique disease IDs.")
        missing = [did for did in EXPECTED_DISEASE_IDS if did not in ids]
        self.assertFalse(missing, f"Missing expected disease IDs: {missing}")

    def test_language_distribution(self):
        en_count = sum(1 for c in self.chunks if c.get("lang") == "en")
        ta_count = sum(1 for c in self.chunks if c.get("lang") == "ta")
        # 31 diseases × 3 fields × 1 language = 93 per language
        self.assertEqual(en_count, 93, "There must be exactly 93 English chunks.")
        self.assertEqual(ta_count, 93, "There must be exactly 93 Tamil chunks.")

    def test_field_distribution(self):
        symptoms = sum(1 for c in self.chunks if c.get("field") == "symptoms")
        prevention = sum(1 for c in self.chunks if c.get("field") == "prevention")
        when_help = sum(1 for c in self.chunks if c.get("field") == "when_to_seek_help")
        # 31 diseases × 1 per field per language = 62 per field
        self.assertEqual(symptoms, 62, "There must be exactly 62 symptoms chunks.")
        self.assertEqual(prevention, 62, "There must be exactly 62 prevention chunks.")
        self.assertEqual(
            when_help, 62, "There must be exactly 62 when_to_seek_help chunks."
        )

    def test_each_chunk_has_exact_fields_and_no_empty(self):
        for idx, c in enumerate(self.chunks, start=1):
            self.assertIsInstance(c, dict, f"Chunk {idx} must be a JSON object.")
            keys = set(c.keys())
            self.assertSetEqual(
                keys,
                set(REQUIRED_FIELDS),
                f"Chunk {idx} must contain exactly the required fields.",
            )
            empty = [k for k in REQUIRED_FIELDS if not str(c.get(k, "")).strip()]
            self.assertFalse(empty, f"Chunk {idx} has empty required fields: {empty}")

    def test_lang_and_field_values_allowed(self):
        for idx, c in enumerate(self.chunks, start=1):
            self.assertIn(
                c.get("lang"),
                ALLOWED_LANGS,
                f"Chunk {idx} has invalid lang: {c.get('lang')}",
            )
            self.assertIn(
                c.get("field"),
                ALLOWED_FIELDS,
                f"Chunk {idx} has invalid field: {c.get('field')}",
            )

    def test_no_duplicate_chunk_identities(self):
        seen = set()
        for idx, c in enumerate(self.chunks, start=1):
            key = (c.get("disease_id"), c.get("lang"), c.get("field"))
            self.assertNotIn(
                key, seen, f"Duplicate chunk identity found for chunk {idx}: {key}"
            )
            seen.add(key)

    def test_sources_non_empty_and_include_who_url(self):
        for idx, c in enumerate(self.chunks, start=1):
            source = str(c.get("source", "")).strip()
            self.assertTrue(source, f"Chunk {idx} source is empty.")
            # Accept both who.int and nhs.uk
            self.assertRegex(
                source,
                WHO_URL_RE,
                f"Chunk {idx} source must include an official WHO or NHS URL: {source}",
            )
            # Must contain either who.int or nhs.uk
            has_who = "who.int" in source.lower()
            has_nhs = "nhs.uk" in source.lower()
            self.assertTrue(
                has_who or has_nhs,
                f"Chunk {idx} source does not reference an official WHO or NHS URL: {source}",
            )

    def test_english_chunks_have_english_content(self):
        for idx, c in enumerate(self.chunks, start=1):
            if c.get("lang") == "en":
                text = str(c.get("text", ""))
                self.assertRegex(
                    text,
                    r"[A-Za-z]",
                    f"Chunk {idx} English text lacks English letters.",
                )

    def test_tamil_chunks_have_tamil_unicode(self):
        for idx, c in enumerate(self.chunks, start=1):
            if c.get("lang") == "ta":
                text = str(c.get("text", ""))
                self.assertRegex(
                    text,
                    r"[\u0B80-\u0BFF]",
                    f"Chunk {idx} Tamil text lacks Tamil Unicode characters.",
                )
                self.assertIsNotNone(
                    TAMIL_RE.search(text),
                    f"Chunk {idx} Tamil text does not contain Tamil Unicode characters.",
                )

    def test_text_preserved_and_non_empty(self):
        for idx, c in enumerate(self.chunks, start=1):
            text = c.get("text")
            self.assertTrue(
                isinstance(text, str) and text.strip(),
                f"Chunk {idx} text must be a non-empty string.",
            )

    def test_disease_has_six_combinations(self):
        from collections import defaultdict

        counts = defaultdict(int)
        for c in self.chunks:
            counts[c.get("disease_id")] += 1
        for did in EXPECTED_DISEASE_IDS:
            self.assertEqual(
                counts.get(did, 0),
                6,
                f"Disease '{did}' must have exactly 6 chunks (3 fields × 2 languages). Found: {counts.get(did, 0)}",
            )

    def test_expected_count_matches_31_disease_dataset(self):
        disease_counts = {}
        for chunk in self.chunks:
            disease_counts[chunk["disease_id"]] = (
                disease_counts.get(chunk["disease_id"], 0) + 1
            )
        self.assertEqual(sum(disease_counts.values()), 186)
        self.assertEqual(len(disease_counts), 31)
        for did in EXPECTED_DISEASE_IDS:
            self.assertIn(did, disease_counts)


if __name__ == "__main__":
    unittest.main()
