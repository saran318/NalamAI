#!/usr/bin/env python3
import json
import re
import sys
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
HAS_NHS = re.compile(r"nhs\.uk", re.IGNORECASE)


def load_records():
    with DATA_FILE.open("r", encoding="utf-8") as handle:
        records = json.load(handle)
    if not isinstance(records, list):
        raise TypeError("knowledge_base.json must contain a list of records.")
    return records


def as_pass(value):
    return "PASS" if value else "FAIL"


def check_all():
    try:
        records = load_records()
    except Exception as exc:  # pragma: no cover - quick validation script
        return {
            "Records": False,
            "Required fields": False,
            "Unique IDs": False,
            "English content": False,
            "Tamil content": False,
            "Tamil Unicode": False,
            "WHO sources": False,
            "Schema consistency": False,
            "overall": False,
            "details": [f"JSON load failed: {exc}"],
        }

    checks = {
        "Records": isinstance(records, list) and len(records) == len(EXPECTED_IDS),
        "Required fields": True,
        "Unique IDs": True,
        "English content": True,
        "Tamil content": True,
        "Tamil Unicode": True,
        "WHO sources": True,
        "Schema consistency": True,
    }

    if not isinstance(records, list):
        checks["Records"] = False
        checks["Required fields"] = False
        checks["Unique IDs"] = False
        checks["English content"] = False
        checks["Tamil content"] = False
        checks["Tamil Unicode"] = False
        checks["WHO sources"] = False
        checks["Schema consistency"] = False
        return {
            **checks,
            "overall": False,
            "details": ["knowledge_base.json is not a JSON list."],
        }

    actual_ids = [record.get("id") for record in records]
    if len(records) != len(EXPECTED_IDS):
        checks["Records"] = False
    if len(actual_ids) != len(set(actual_ids)):
        checks["Unique IDs"] = False

    for record_index, record in enumerate(records, start=1):
        fields = set(record.keys()) if isinstance(record, dict) else set()
        if set(REQUIRED_FIELDS) != fields:
            checks["Schema consistency"] = False
        for field in REQUIRED_FIELDS:
            value = record.get(field, "") if isinstance(record, dict) else ""
            if field not in record or not str(value).strip():
                checks["Required fields"] = False
        for field in ENGLISH_FIELDS:
            value = str(record.get(field, "")) if isinstance(record, dict) else ""
            if not re.search(r"[A-Za-z]", value):
                checks["English content"] = False
        for field in TAMIL_FIELDS:
            value = str(record.get(field, "")) if isinstance(record, dict) else ""
            if not re.search(r"[\u0B80-\u0BFF]", value):
                checks["Tamil content"] = False
            if not TAMIL_RE.search(value):
                checks["Tamil Unicode"] = False
        if isinstance(record, dict):
            source = str(record.get("source", "")).lower()
            # Accept both who.int and nhs.uk
            if not (
                HAS_NHS.search(source) or "who.int" in source or "nhs.uk" in source
            ):
                checks["WHO sources"] = False

    expected_missing = [
        disease_id for disease_id in EXPECTED_IDS if disease_id not in actual_ids
    ]
    if expected_missing:
        checks["Records"] = False

    checks["overall"] = all(
        checks[key]
        for key in [
            "Records",
            "Required fields",
            "Unique IDs",
            "English content",
            "Tamil content",
            "Tamil Unicode",
            "WHO sources",
            "Schema consistency",
        ]
    )
    return checks


def main():
    results = check_all()
    print("Phase 1 Knowledge Base Validation")
    print("---------------------------------")
    for label in [
        "Records",
        "Required fields",
        "Unique IDs",
        "English content",
        "Tamil content",
        "Tamil Unicode",
        "WHO sources",
        "Schema consistency",
    ]:
        print(f"{label}: {as_pass(results.get(label, False))}")
    print(f"Overall: {as_pass(results.get('overall', False))}")
    return 0 if results.get("overall", False) else 1


if __name__ == "__main__":
    raise SystemExit(main())
