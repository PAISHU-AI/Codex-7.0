"""Synthetic parsing specifications; passing them does not establish factual acceptance."""

import copy
import importlib.util
from pathlib import Path
import unittest

# Review changed source before execution; tests import only the local pure parser.
PARSER = Path(__file__).resolve().parents[1] / "scripts/parser.py"
spec = importlib.util.spec_from_file_location("review_candidate_parser", PARSER)
parser = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parser)


def fixture(kind="fact", identifier="KB-01", status="review", tier="internal"):
    values = {"id": identifier, "title": "Synthetic sample", "category": "Synthetic / QA",
              "knowledge_types": '["' + kind + '"]', "owner": "Fixture owner",
              "status": status, "access_tier": tier, "last_reviewed": "2026-01-15"}
    if kind == "fact":
        values["statement"] = "Fixture says value A."
    elif kind == "judgment":
        values.update(rationale="Fixture rationale", evidence_refs='["fixture:line-1"]',
                      uncertainty="Fixture uncertainty", alternatives="[]", confidence="low")
    else:
        values.update(preconditions='["Fixture condition"]', steps='["Fixture step"]',
                      stop_conditions='["Fixture stop"]', human_approval="Explicit fixture owner approval required")
    return "\n".join(f"{key}: {value}" for key, value in values.items())


def record(text, **options):
    return parser.run_pipeline(text, "fixture://synthetic", **options)["candidates"][0]


class FrozenSyntheticMatrix(unittest.TestCase):
    def test_fact_flat_shape(self):
        envelope = record(fixture())
        self.assertEqual(envelope["schema"], "structured-parse-candidate-v1")
        self.assertEqual(envelope["target_schema"], "knowledge-unit-v2")
        result = parser.to_flat_knowledge_unit(envelope)
        self.assertEqual(result["state"], "flat_candidate_requires_owner_review")
        self.assertEqual(result["unit"]["schema_version"], "paishu/knowledge-unit-v2")
        self.assertNotIn("data", result["unit"])
        self.assertEqual(result["unit"]["category"], "Synthetic / QA")
        self.assertFalse(result["unit"]["authoritative"])
        self.assertFalse(result["unit"]["ingestion_ready"])
        self.assertTrue(result["unit"]["review_required"])

    def test_judgment(self):
        unit = parser.to_flat_knowledge_unit(record(fixture("judgment")))["unit"]
        self.assertEqual(unit["evidence_refs"], ["fixture:line-1"])
        self.assertEqual(unit["confidence"], "low")

    def test_action(self):
        unit = parser.to_flat_knowledge_unit(record(fixture("action")))["unit"]
        self.assertIn("approval", unit["human_approval"])

    def test_mixed(self):
        fact = fixture().replace('["fact"]', '["fact", "judgment", "action"]')
        additions = fixture("judgment").split("rationale: ", 1)[1]
        actions = fixture("action").split("preconditions: ", 1)[1]
        self.assertIsNotNone(parser.to_flat_knowledge_unit(record(fact + "\nrationale: " + additions + "\npreconditions: " + actions))["unit"])

    def test_missing_source_backed_fields_pending(self):
        for key in ("category", "last_reviewed", "owner", "status"):
            with self.subTest(key=key):
                text = "\n".join(line for line in fixture().splitlines() if not line.startswith(key + ":"))
                result = parser.to_flat_knowledge_unit(record(text))
                self.assertIsNone(result["unit"])
                self.assertIn("missing_required:" + key, result["issues"])

    def test_real_status_and_access_enums(self):
        for status in ("draft", "review", "active", "deprecated"):
            for tier in ("public", "internal", "confidential"):
                with self.subTest(status=status, tier=tier):
                    result = parser.to_flat_knowledge_unit(record(fixture(status=status, tier=tier)))
                    self.assertEqual(result["unit"]["status"], status)
                    self.assertFalse(result["ingestion_ready"])
        for text in (fixture(status="retired"), fixture(tier="restricted")):
            self.assertIsNone(parser.to_flat_knowledge_unit(record(text))["unit"])

    def test_dates_and_no_backfill(self):
        for value in ("2026-02-30", "20260101", "null"):
            self.assertIsNone(parser.to_flat_knowledge_unit(record(fixture().replace("2026-01-15", value)))["unit"])
        unit = parser.to_flat_knowledge_unit(record(fixture()))["unit"]
        for name in ("valid_from", "valid_until", "related_ids", "supersedes"):
            self.assertNotIn(name, unit)
        self.assertIsNone(parser.to_flat_knowledge_unit(record(fixture() + "\nvalid_from: 2026-02-01\nvalid_until: 2026-01-01"))["unit"])
        nullable = parser.to_flat_knowledge_unit(record(fixture() + "\nvalid_until: null"))["unit"]
        self.assertIsNone(nullable["valid_until"])

    def test_no_approval_inference(self):
        text = "\n".join(line for line in fixture("action").splitlines() if not line.startswith("human_approval:"))
        result = parser.to_flat_knowledge_unit(record(text))
        self.assertIn("missing_action:human_approval", result["issues"])

    def test_relations_require_source_and_review(self):
        base = fixture() + '\nrelated_ids: ["KB-02"]'
        self.assertIsNone(parser.to_flat_knowledge_unit(record(base))["unit"])
        result = parser.to_flat_knowledge_unit(record(base + "\nrelation_evidence: Fixture mentions KB-02"))
        self.assertEqual(result["unit"]["related_ids"], ["KB-02"])
        self.assertTrue(result["review_required"])
        empty = parser.to_flat_knowledge_unit(record(fixture() + "\nrelated_ids: []"))["unit"]
        self.assertEqual(empty["related_ids"], [])

    def test_ocr_crlf_exact_character_provenance(self):
        text = fixture().replace(": ", "：\t").replace("\n", "\r\n")
        envelope = record(text)
        for trace in envelope["field_provenance"].values():
            left, right = trace["source_span"]
            self.assertEqual(text[left:right], trace["source_value"])
        self.assertIsNotNone(parser.to_flat_knowledge_unit(envelope)["unit"])

    def test_duplicate_ids_and_labels(self):
        result = parser.run_pipeline(fixture() + "\n---\n" + fixture(), "fixture://synthetic")
        self.assertEqual(result["metrics"]["flagged"], 2)
        self.assertTrue(all("duplicate_id" in r["issues"] for r in result["candidates"]))
        self.assertIn("duplicate_field:title", record(fixture() + "\ntitle: Different")["issues"])

    def test_unknown_malformed_and_free_form(self):
        for suffix in ("\nunknown: X", "\nUnlabelled prose"):
            self.assertIsNone(parser.to_flat_knowledge_unit(record(fixture() + suffix))["unit"])
        result = parser.run_pipeline(fixture(), "fixture://synthetic", mode="free-form")
        self.assertEqual(result["metrics"]["fallback_actual"], 0)
        self.assertEqual(result["metrics"]["fallback_pending"], 1)
        self.assertFalse(result["fallback_requests"][0]["executed"])

    def test_invalid_and_overlapping_spans(self):
        for spans in ([[0, 99999]], [[0, 10], [5, 20]], [[False, 10]]):
            with self.subTest(spans=spans), self.assertRaises(ValueError):
                parser.run_pipeline(fixture(), "fixture://synthetic", spans=spans)

    def test_adapter_is_pure_and_checks_trace(self):
        envelope = record(fixture())
        frozen = copy.deepcopy(envelope)
        result = parser.to_flat_knowledge_unit(envelope)
        result["unit"]["title"] = "Changed result"
        self.assertEqual(envelope, frozen)
        envelope["extracted_fields"]["category"] = "Invented"
        self.assertIsNone(parser.to_flat_knowledge_unit(envelope)["unit"])
        envelope = record(fixture())
        envelope["source_span"] = [0, 99999]
        self.assertIsNone(parser.to_flat_knowledge_unit(envelope)["unit"])
        for broken in ({"issues": None}, {"extracted_fields": {"knowledge_types": ["invented"]}, "field_provenance": {}},
                       {"extracted_fields": {7: "bad"}, "field_provenance": {}}):
            envelope = record(fixture())
            envelope.update(broken)
            self.assertIsNone(parser.to_flat_knowledge_unit(envelope)["unit"])

    def test_generic_and_resource_limits(self):
        schema = {"profile": "generic", "fields": {"count": {"type": "integer", "required": True}}}
        result = parser.run_pipeline("count: 42", "fixture://generic", schema)
        self.assertEqual(result["candidates"][0]["extracted_fields"], {"count": 42})
        self.assertIsNone(parser.to_flat_knowledge_unit(result["candidates"][0])["unit"])
        for text, ref in (("x" * (parser.MAX_SOURCE_CHARS + 1), "fixture://large"), (fixture(), "")):
            with self.assertRaises(ValueError):
                parser.run_pipeline(text, ref)
        with self.assertRaises(ValueError):
            parser.run_pipeline("count: true", "fixture://bad", {"profile": "generic", "fields": {"count": {"type": "bogus"}}})


if __name__ == "__main__":
    unittest.main()
