import json
import re
import unittest
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "knowledge_base.json"
REQUIRED_FIELDS = [
    "id",
    "name_en",
    "name_ta",
    "symptoms_en",
    "symptoms_ta",
    "prevention_en",
    "prevention_ta",
    "when_to_seek_help_en",
    "when_to_seek_help_ta",
    "source",
]
# 31 diseases: original 11 + 20 new India-relevant topics
EXPECTED_IDS = [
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
ENGLISH_FIELDS = [
    "name_en",
    "symptoms_en",
    "prevention_en",
    "when_to_seek_help_en",
]
TAMIL_FIELDS = [
    "name_ta",
    "symptoms_ta",
    "prevention_ta",
    "when_to_seek_help_ta",
]
TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")
WHO_URL_RE = re.compile(r"https?://.*(who\.int|nhs\.uk)", re.IGNORECASE)
HAS_NHS = re.compile(r"nhs\.uk", re.IGNORECASE)


def load_records():
    with DATA_FILE.open("r", encoding="utf-8") as handle:
        records = json.load(handle)
    if not isinstance(records, list):
        raise TypeError(
            "knowledge_base.json must contain a JSON list at the top level."
        )
    return records


class TestKnowledgeBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = load_records()

    def test_json_loads(self):
        self.assertIsInstance(self.records, list)
        self.assertGreater(
            len(self.records),
            0,
            "The knowledge base should contain at least one disease record.",
        )

    def test_record_count(self):
        self.assertEqual(
            len(self.records),
            len(EXPECTED_IDS),
            "The knowledge base should contain exactly one record per expected disease ID.",
        )

    def test_expected_disease_ids_exist(self):
        actual_ids = {record["id"] for record in self.records}
        missing_ids = [
            disease_id for disease_id in EXPECTED_IDS if disease_id not in actual_ids
        ]
        self.assertFalse(missing_ids, f"Missing expected disease IDs: {missing_ids}")

    def test_required_fields_exist(self):
        for index, record in enumerate(self.records, start=1):
            missing = [field for field in REQUIRED_FIELDS if field not in record]
            self.assertFalse(
                missing, f"Record {index} is missing required fields: {missing}"
            )

    def test_required_fields_are_not_empty(self):
        for index, record in enumerate(self.records, start=1):
            empty_fields = []
            for field in REQUIRED_FIELDS:
                value = record.get(field)
                if value is None or not str(value).strip():
                    empty_fields.append(field)
            self.assertFalse(
                empty_fields,
                f"Record {index} contains empty required fields: {empty_fields}",
            )

    def test_ids_are_unique(self):
        disease_ids = [record["id"] for record in self.records]
        self.assertEqual(
            len(disease_ids), len(set(disease_ids)), "Disease IDs must be unique."
        )

    def test_english_fields_contain_content(self):
        for index, record in enumerate(self.records, start=1):
            for field in ENGLISH_FIELDS:
                value = str(record.get(field, ""))
                self.assertRegex(
                    value,
                    r"[A-Za-z]",
                    f"Record {index} field '{field}' does not contain English-language content.",
                )

    def test_tamil_fields_contain_content(self):
        for index, record in enumerate(self.records, start=1):
            for field in TAMIL_FIELDS:
                value = str(record.get(field, ""))
                self.assertRegex(
                    value,
                    r"[\u0B80-\u0BFF]",
                    f"Record {index} field '{field}' does not contain Tamil-language content.",
                )

    def test_tamil_fields_use_tamil_unicode(self):
        for index, record in enumerate(self.records, start=1):
            for field in TAMIL_FIELDS:
                value = str(record.get(field, ""))
                self.assertIsNotNone(
                    TAMIL_RE.search(value),
                    f"Record {index} field '{field}' does not contain Tamil Unicode characters.",
                )

    def test_sources_use_who_urls(self):
        for index, record in enumerate(self.records, start=1):
            source = str(record.get("source", ""))
            # Accept both who.int and nhs.uk URLs
            self.assertRegex(
                source,
                WHO_URL_RE,
                f"Record {index} source does not contain an official WHO or NHS URL: {source}",
            )
            # Must contain either who.int or nhs.uk
            self.assertTrue(
                HAS_NHS.search(source) or "who.int" in source.lower(),
                f"Record {index} source does not reference an official WHO or NHS URL: {source}",
            )

    def test_schema_is_consistent(self):
        expected_schema = set(REQUIRED_FIELDS)
        for index, record in enumerate(self.records, start=1):
            self.assertSetEqual(
                set(record.keys()),
                expected_schema,
                f"Record {index} schema does not match the required schema.",
            )

    def test_no_unexpected_duplicate_records(self):
        unique_serialized = {
            json.dumps(record, sort_keys=True, ensure_ascii=False)
            for record in self.records
        }
        self.assertEqual(
            len(unique_serialized),
            len(self.records),
            "Unexpected duplicate disease records were detected.",
        )


if __name__ == "__main__":
    unittest.main()
