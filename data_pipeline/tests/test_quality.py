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
ENGLISH_FIELDS = ["name_en", "symptoms_en", "prevention_en", "when_to_seek_help_en"]
TAMIL_FIELDS = ["name_ta", "symptoms_ta", "prevention_ta", "when_to_seek_help_ta"]
TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")
WHO_URL_RE = re.compile(r"https?://.*(who\.int|nhs\.uk)", re.IGNORECASE)


def load_records():
    with DATA_FILE.open("r", encoding="utf-8") as handle:
        records = json.load(handle)
    if not isinstance(records, list):
        raise TypeError("knowledge_base.json did not contain a list of records.")
    return records


class TestKnowledgeBaseQuality(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = load_records()

    def test_record_count_and_expected_ids(self):
        self.assertEqual(
            len(self.records),
            len(EXPECTED_IDS),
            "The knowledge base should contain exactly one record per expected disease ID.",
        )
        actual_ids = [record.get("id") for record in self.records]
        missing = [
            disease_id for disease_id in EXPECTED_IDS if disease_id not in actual_ids
        ]
        self.assertFalse(missing, f"Expected disease IDs were missing: {missing}")

    def test_every_record_has_required_fields(self):
        for index, record in enumerate(self.records, start=1):
            missing = [field for field in REQUIRED_FIELDS if field not in record]
            self.assertFalse(
                missing, f"Record {index} is missing required fields: {missing}"
            )
            empty_fields = [
                field
                for field in REQUIRED_FIELDS
                if not str(record.get(field, "")).strip()
            ]
            self.assertFalse(
                empty_fields,
                f"Record {index} contains empty values for: {empty_fields}",
            )

    def test_ids_are_unique_and_not_blank(self):
        seen = set()
        for index, record in enumerate(self.records, start=1):
            disease_id = str(record.get("id", "")).strip()
            self.assertTrue(disease_id, f"Record {index} has a blank disease ID.")
            self.assertNotIn(
                disease_id, seen, f"Duplicate disease ID detected: {disease_id}"
            )
            seen.add(disease_id)

    def test_english_and_tamil_fields_are_meaningful(self):
        for index, record in enumerate(self.records, start=1):
            for field in ENGLISH_FIELDS:
                value = str(record.get(field, "")).strip()
                self.assertRegex(
                    value,
                    r"[A-Za-z]",
                    f"Record {index} field '{field}' lacks English content.",
                )
            for field in TAMIL_FIELDS:
                value = str(record.get(field, "")).strip()
                self.assertRegex(
                    value,
                    r"[\u0B80-\u0BFF]",
                    f"Record {index} field '{field}' lacks Tamil content.",
                )
                self.assertIsNotNone(
                    TAMIL_RE.search(value),
                    f"Record {index} field '{field}' does not contain Tamil Unicode characters.",
                )

    def test_sources_are_official_who_links(self):
        for index, record in enumerate(self.records, start=1):
            source = str(record.get("source", "")).strip()
            # Accept both who.int and nhs.uk URLs
            self.assertRegex(
                source,
                WHO_URL_RE,
                f"Record {index} source must include an official WHO or NHS URL: {source}",
            )

    def test_schema_is_consistent_for_all_records(self):
        expected_schema = set(REQUIRED_FIELDS)
        for index, record in enumerate(self.records, start=1):
            self.assertSetEqual(
                set(record.keys()),
                expected_schema,
                f"Record {index} does not follow the expected schema.",
            )

    def test_no_duplicate_record_payloads_exist(self):
        payloads = [
            json.dumps(record, sort_keys=True, ensure_ascii=False)
            for record in self.records
        ]
        self.assertEqual(
            len(payloads),
            len(set(payloads)),
            "Duplicate record payloads were found in the knowledge base.",
        )


if __name__ == "__main__":
    unittest.main()
