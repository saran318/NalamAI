import json
import re
import unittest
from pathlib import Path
from unittest.mock import patch

from data_pipeline.pipeline import retrieve

CHUNKS_PATH = Path(__file__).resolve().parents[1] / "data" / "chunks.json"
EXPECTED_DISEASE_IDS = {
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
}
VALID_LANGS = {"en", "ta"}
VALID_FIELDS = {"symptoms", "prevention", "when_to_seek_help"}
TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")


def load_chunks_by_key():
    with CHUNKS_PATH.open("r", encoding="utf-8") as handle:
        chunks = json.load(handle)
    return {
        (chunk["disease_id"], chunk["lang"], chunk["field"]): chunk for chunk in chunks
    }


class TestRetrievalContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chunk_lookup = load_chunks_by_key()

    def test_get_context_exists_and_is_callable(self):
        self.assertTrue(callable(retrieve.get_context))

    def test_default_signature_supports_user_question_and_top_k(self):
        import inspect

        signature = inspect.signature(retrieve.get_context)
        self.assertEqual(
            list(signature.parameters.keys()), ["user_question", "top_k", "language"]
        )
        self.assertEqual(signature.parameters["top_k"].default, 3)

    def test_english_query_returns_successful_results(self):
        result = retrieve.get_context("What are the symptoms of dengue?", top_k=3)
        self.assertIsInstance(result, dict)
        self.assertEqual(result["status"], "success")
        self.assertIsInstance(result["results"], list)
        self.assertGreater(len(result["results"]), 0)
        self.assertLessEqual(len(result["results"]), 3)

    def test_tamil_query_returns_successful_results(self):
        result = retrieve.get_context("டெங்கு காய்ச்சலியின் அறிகுறிகள் என்ன?", top_k=3)
        self.assertIsInstance(result, dict)
        self.assertEqual(result["status"], "success")
        self.assertIsInstance(result["results"], list)
        self.assertGreater(len(result["results"]), 0)
        self.assertLessEqual(len(result["results"]), 3)

    def test_successful_response_has_required_fields(self):
        result = retrieve.get_context("What are the symptoms of dengue?", top_k=3)
        self.assertIn("status", result)
        self.assertIn("results", result)
        if result["status"] == "success":
            self.assertTrue(result["results"])
            first = result["results"][0]
            for key in [
                "text",
                "disease_id",
                "field",
                "language",
                "source",
                "relevance_score",
            ]:
                self.assertIn(key, first, f"Missing result key: {key}")

    def test_each_result_has_non_empty_text_and_valid_fields(self):
        result = retrieve.get_context("What are the symptoms of dengue?", top_k=3)
        for item in result["results"]:
            self.assertTrue(item["text"].strip())
            self.assertIn(item["disease_id"], EXPECTED_DISEASE_IDS)
            self.assertIn(item["field"], VALID_FIELDS)
            self.assertIn(item["language"], VALID_LANGS)
            self.assertTrue(item["source"].strip())
            # Accept both who.int and nhs.uk
            self.assertIn("who.int", item["source"].lower()) or "nhs.uk" in item[
                "source"
            ]

    def test_source_values_are_preserved_from_chunks(self):
        result = retrieve.get_context("What are the symptoms of dengue?", top_k=3)
        for item in result["results"]:
            key = (item["disease_id"], item["language"], item["field"])
            expected_source = self.chunk_lookup.get(key, {}).get("source")
            if expected_source:
                self.assertEqual(item["source"], expected_source)

    def test_top_k_1_returns_at_most_one_result(self):
        result = retrieve.get_context("What are the symptoms of dengue?", top_k=1)
        self.assertLessEqual(len(result["results"]), 1)

    def test_top_k_3_returns_at_most_three_results(self):
        result = retrieve.get_context("What are the symptoms of dengue?", top_k=3)
        self.assertLessEqual(len(result["results"]), 3)

    def test_empty_question_is_handled_safely(self):
        result = retrieve.get_context("   ", top_k=3)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["results"], [])

    def test_invalid_top_k_is_handled_safely(self):
        result = retrieve.get_context("What are the symptoms of dengue?", top_k=0)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["results"], [])

    def test_no_results_behavior_matches_actual_implementation(self):
        with patch.object(
            retrieve._collection,
            "query",
            return_value={"documents": [[]], "metadatas": [[]], "distances": [[]]},
        ):
            result = retrieve.get_context(
                "This query should not match anything", top_k=3
            )
            self.assertEqual(result["status"], "success")
            self.assertEqual(result["results"], [])

    def test_retrieval_errors_are_handled_without_crashing(self):
        with patch.object(
            retrieve._collection, "query", side_effect=RuntimeError("simulated blast")
        ):
            result = retrieve.get_context("What are the symptoms of dengue?", top_k=3)
            self.assertEqual(result["status"], "error")
            self.assertIn("Retrieval failed", result["message"])
            self.assertEqual(result["results"], [])

    def test_repeated_calls_reuse_initialized_resources(self):
        retrieve._model = None
        retrieve._collection = None
        first = retrieve.get_context("What are the symptoms of dengue?", top_k=1)
        self.assertEqual(first["status"], "success")
        first_model = retrieve._model
        first_collection = retrieve._collection
        self.assertIsNotNone(first_model)
        self.assertIsNotNone(first_collection)
        second = retrieve.get_context("What are the symptoms of dengue?", top_k=1)
        self.assertEqual(second["status"], "success")
        self.assertIs(retrieve._model, first_model)
        self.assertIs(retrieve._collection, first_collection)

    def test_tamil_unicode_is_returned_in_python_strings(self):
        result = retrieve.get_context(
            "டெங்கு காய்ச்சலinus அறிகுறிகள் என்ன?", top_k=3, language="ta"
        )
        for item in result["results"]:
            self.assertRegex(
                item["text"],
                r"[\u0B80-\u0BFF]",
                "Tamil text should remain valid Tamil Unicode in the returned Python string.",
            )
            self.assertIsNotNone(TAMIL_RE.search(item["text"]))

    def test_score_field_is_relevance_score_and_uses_distance_semantics(self):
        result = retrieve.get_context("What are the symptoms of dengue?", top_k=3)
        for item in result["results"]:
            self.assertIn("relevance_score", item)
            score = item["relevance_score"]
            self.assertIsInstance(score, (int, float))
            self.assertGreaterEqual(score, 0)
            # retrieve.py explicitly computes a Chroma distance and labels it relevance_score;
            # lower is better, not percentage/probability.
            self.assertTrue(score >= 0)


if __name__ == "__main__":
    unittest.main()
