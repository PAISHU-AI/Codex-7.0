"""Bounded synthetic tests; no filesystem writes or external services."""

import copy
import importlib.util
import json
import pathlib
import sys
import unittest

PARSER_PATH = pathlib.Path(__file__).resolve().parent.parent / "scripts/parser.py"
SPEC = importlib.util.spec_from_file_location("staged_parser", PARSER_PATH)
parser = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(parser)

REFERENCE = "synthetic:structured-text-fixtures-v1"

def unit(identifier, labels=("fact",)):
    values = {
        "id": identifier, "title": "合成记录 " + identifier,
        "knowledge_types": list(labels),
        "owner": "fixture_owner", "status": "draft", "access_tier": "internal",
    }
    if "fact" in labels:
        values.update(statement="合成事实，仅用于测试", evidence="fixture evidence")
    if "judgment" in labels:
        values.update(
            rationale="fixture rationale", evidence="fixture evidence",
            uncertainty="fixture uncertainty", alternatives=["fixture alternative"],
        )
    if "action" in labels:
        values.update(
            preconditions=["fixture prerequisite"], steps=["fixture step"],
            stop_conditions=["fixture stop"], human_approval="required before action",
        )
    return values

def source_record(values):
    lines = []
    for key, value in values.items():
        if isinstance(value, list):
            value = json.dumps(value, ensure_ascii=False)
        elif isinstance(value, bool):
            value = "true" if value else "false"
        else:
            value = str(value)
        lines.append(key + ": " + value)
    return "\n".join(lines)

def source_batch(values):
    return "\n---\n".join(source_record(value) for value in values)

def clean_values():
    labels = [
        ("fact",), ("judgment",), ("action",),
        ("fact", "judgment", "action"), ("fact",),
        ("judgment",), ("action",), ("fact", "action"),
        ("fact", "judgment"), ("fact",),
    ]
    values = [unit("u%02d" % (index + 1), label)
              for index, label in enumerate(labels)]
    values[0].update(valid_from="2026-01-01", valid_until="2026-12-31")
    values[9].update(related_ids=["u01"], relation_evidence="u01 supports this unit")
    return values

class Tests(unittest.TestCase):
    clean_receipt = None

    def run_values(self, values, schema=None, **kwargs):
        text = source_batch(values)
        result = parser.run_pipeline(
            text, REFERENCE, schema or parser.knowledge_schema(), **kwargs
        )
        metrics = result["metrics"]
        self.assertEqual(metrics["total"], metrics["accepted"] + metrics["rejected"])
        self.assertEqual(metrics["fallback_count"], 0)
        self.assertEqual(metrics["fallback_actual"], 0)
        self.assertEqual(metrics["fallback_pending"], len(result["fallback_requests"]))
        return text, result

    def assert_rejected(self, values, reason, **kwargs):
        text, result = self.run_values(values, **kwargs)
        self.assertTrue(result["rejected"])
        reasons = [
            item for record in result["rejected"]
            for item in record["rejection_reasons"]
        ]
        self.assertIn(reason, reasons)
        self.assertTrue(all(
            record["review_required"] and not record["authoritative"]
            for record in result["rejected"]
        ))
        return text, result

    def assert_trace(self, text, records):
        for record in records:
            start, end = record["source_span"]
            self.assertGreaterEqual(start, 0)
            self.assertLessEqual(end, len(text))
            self.assertEqual(record["source_ref"], REFERENCE)
            for field, trace in record["field_provenance"].items():
                left, right = trace["source_span"]
                self.assertTrue(start <= left <= right <= end)
                self.assertEqual(text[left:right], trace["source_value"])
                if "parsed_value" in trace:
                    self.assertEqual(trace["parsed_value"], record["data"][field])
            for left, right in record["normalization_map"]:
                self.assertTrue(start <= left < right <= end)

    def test_ten_clean_positive_records_and_trace(self):
        expected = clean_values()
        text, result = self.run_values(expected)
        self.assertEqual(result["metrics"]["total"], 10)
        self.assertEqual(result["metrics"]["accepted"], 10)
        self.assertEqual(result["metrics"]["rejected"], 0)
        self.assertEqual(result["metrics"]["fallback_pending"], 0)
        self.assertEqual([r["data"] for r in result["accepted"]], expected)
        self.assertTrue(all(not r["authoritative"] for r in result["accepted"]))
        self.assert_trace(text, result["accepted"])
        self.assertTrue(result["accepted"][-1]["review_required"])
        Tests.clean_receipt = result["metrics"]

    def test_deterministic_replay_and_no_input_mutation(self):
        schema = parser.knowledge_schema()
        before = copy.deepcopy(schema)
        text = source_batch(clean_values())
        first = parser.run_pipeline(text, REFERENCE, schema)
        second = parser.run_pipeline(text, REFERENCE, schema)
        self.assertEqual(json.dumps(first, sort_keys=True, ensure_ascii=False),
                         json.dumps(second, sort_keys=True, ensure_ascii=False))
        self.assertEqual(schema, before)

    def test_missing_required_field(self):
        value = unit("u01")
        del value["title"]
        self.assert_rejected([value], "missing_required:title")

    def test_impossible_date(self):
        value = unit("u01")
        value["valid_from"] = "2026-02-30"
        self.assert_rejected([value], "invalid_value:valid_from")

    def test_reversed_dates(self):
        value = unit("u01")
        value.update(valid_from="2026-10-02", valid_until="2026-10-01")
        self.assert_rejected([value], "reversed_effective_dates")

    def test_unknown_dates_and_relations_remain_absent(self):
        _, result = self.run_values([unit("u01")])
        data = result["accepted"][0]["data"]
        for key in ("valid_from", "valid_until", "related_ids", "human_approval"):
            self.assertNotIn(key, data)

    def test_duplicate_ids_reject_every_occurrence(self):
        _, result = self.assert_rejected(
            [unit("u01"), unit("u01")], "duplicate_id"
        )
        self.assertEqual(result["metrics"]["accepted"], 0)
        self.assertEqual(result["metrics"]["rejected"], 2)

    def test_out_of_bounds_span_never_becomes_fallback_request(self):
        text = source_record(unit("u01"))
        result = parser.run_pipeline(
            text, REFERENCE, parser.knowledge_schema(), spans=[[0, len(text) + 1]]
        )
        self.assertEqual(result["metrics"]["total"], 1)
        self.assertEqual(result["metrics"]["rejected"], 1)
        self.assertEqual(result["metrics"]["fallback_pending"], 0)
        self.assertEqual(result["rejected"][0]["source_span"], None)

    def test_reversed_noninteger_and_boolean_spans(self):
        text = source_record(unit("u01"))
        for span in ([2, 1], [0.0, 5], [False, 5], "bad"):
            with self.subTest(span=span):
                result = parser.run_pipeline(
                    text, REFERENCE, parser.knowledge_schema(), spans=[span]
                )
                self.assertEqual(result["metrics"]["rejected"], 1)
                self.assertEqual(result["metrics"]["fallback_pending"], 0)

    def test_overlapping_spans_reject_both(self):
        text = source_record(unit("u01"))
        result = parser.run_pipeline(
            text, REFERENCE, parser.knowledge_schema(),
            spans=[[0, len(text)], [1, len(text)]],
        )
        self.assertEqual(result["metrics"]["rejected"], 2)
        self.assertTrue(all(
            "overlapping_source_span" in r["rejection_reasons"]
            for r in result["rejected"]
        ))

    def test_relation_without_source_evidence(self):
        value = unit("u02")
        value["related_ids"] = ["u01"]
        self.assert_rejected(
            [unit("u01"), value], "unsupported_relation_evidence"
        )

    def test_unresolved_relation(self):
        value = unit("u01")
        value.update(related_ids=["absent"], relation_evidence="absent supports unit")
        self.assert_rejected([value], "unresolved_related_id")

    def test_relation_to_rejected_target_and_cascade(self):
        first, second, third = unit("u01"), unit("u02"), unit("u03")
        del first["title"]
        second.update(related_ids=["u01"], relation_evidence="u01 supports second")
        third.update(related_ids=["u02"], relation_evidence="u02 supports third")
        _, result = self.run_values([first, second, third])
        self.assertEqual(result["metrics"]["accepted"], 0)
        for record in result["rejected"][1:]:
            self.assertIn("unresolved_related_id", record["rejection_reasons"])

    def test_normalization_and_unicode_source_mapping(self):
        text = source_record(unit("u01")).replace(
            "title: 合成记录 u01", "title\uff1a\t合成\u00a0记录 u01"
        ).replace("\n", "\r\n")
        result = parser.run_pipeline(
            text, REFERENCE, parser.knowledge_schema(), mode="semi-stable"
        )
        self.assertEqual(result["metrics"]["accepted"], 1)
        record = result["accepted"][0]
        self.assertTrue(record["review_required"])
        self.assertEqual(record["data"]["title"], "合成 记录 u01")
        self.assertIn("normalized_character", record["confidence_reasons"])
        self.assert_trace(text, result["accepted"])
        self.assertEqual(record["field_provenance"]["title"]["source_value"],
                         "合成\u00a0记录 u01")

    def test_ambiguous_ocr_not_repaired(self):
        text = source_record(unit("u01")).replace("title:", "tltle:")
        result = parser.run_pipeline(
            text, REFERENCE, parser.knowledge_schema(), mode="semi-stable"
        )
        self.assertEqual(result["metrics"]["rejected"], 1)
        reasons = result["rejected"][0]["rejection_reasons"]
        self.assertIn("unknown_field:tltle", reasons)
        self.assertIn("missing_required:title", reasons)

    def test_mixed_type_does_not_drop_missing_label_requirement(self):
        value = unit("u01", ("fact", "judgment", "action"))
        del value["human_approval"]
        self.assert_rejected([value], "missing_action:human_approval")

    def test_invalid_enum_and_identifier(self):
        bad_status, bad_id = unit("u01"), unit("bad id")
        bad_status["status"] = "approved-by-parser"
        self.assert_rejected([bad_status], "invalid_value:status")
        self.assert_rejected([bad_id], "invalid_value:id")

    def test_duplicate_field_and_unknown_field(self):
        text = source_record(unit("u01")) + "\ntitle: replacement\ninvented: value"
        result = parser.run_pipeline(text, REFERENCE, parser.knowledge_schema())
        self.assertEqual(result["metrics"]["rejected"], 1)
        reasons = result["rejected"][0]["rejection_reasons"]
        self.assertIn("duplicate_field:title", reasons)
        self.assertIn("unknown_field:invented", reasons)

    def test_low_confidence_stays_rejected(self):
        schema = parser.knowledge_schema()
        schema["min_chars"] = 1000
        _, result = self.assert_rejected([unit("u01")], "low_confidence", schema=schema)
        self.assertEqual(result["metrics"]["accepted"], 0)
        self.assertEqual(result["metrics"]["fallback_pending"], 1)

    def test_free_form_keeps_schema_and_exact_pending_chunk(self):
        text, result = self.run_values([unit("u01")], mode="free-form")
        self.assertEqual(result["metrics"]["accepted"], 0)
        self.assertEqual(result["metrics"]["fallback_pending"], 1)
        request = result["fallback_requests"][0]
        self.assertFalse(request["executed"])
        self.assertEqual(request["source_text"], text)
        self.assertEqual(request["target_schema"], parser.knowledge_schema())

    def test_generic_primitive_types_and_negative_values(self):
        schema = {
            "profile": "generic",
            "fields": {
                "id": {"type": "string", "required": True, "id": True},
                "count": {"type": "integer", "required": True},
                "amount": {"type": "number", "required": True},
                "enabled": {"type": "boolean", "required": True},
            },
        }
        text = "id: x1\ncount: 3\namount: 2.5\nenabled: true"
        result = parser.run_pipeline(text, REFERENCE, schema)
        self.assertEqual(result["metrics"]["accepted"], 1)
        self.assertEqual(result["accepted"][0]["data"],
                         {"id": "x1", "count": 3, "amount": 2.5, "enabled": True})
        for old, new, field in (
            ("count: 3", "count: 3.5", "count"),
            ("amount: 2.5", "amount: NaN", "amount"),
            ("enabled: true", "enabled: yes", "enabled"),
        ):
            with self.subTest(field=field):
                rejected = parser.run_pipeline(text.replace(old, new), REFERENCE, schema)
                self.assertIn("invalid_value:" + field,
                              rejected["rejected"][0]["rejection_reasons"])

    def test_small_sample_and_empty_input_are_honest(self):
        _, result = self.run_values([unit("u01")])
        self.assertEqual(result["metrics"]["sample_warning"], "fewer_than_ten")
        empty = parser.run_pipeline("", REFERENCE, parser.knowledge_schema())
        self.assertEqual(empty["metrics"]["total"], 0)
        self.assertEqual(empty["metrics"]["accepted"], 0)
        self.assertEqual(empty["metrics"]["rejected"], 0)

    def test_invalid_schema_source_and_bounds_fail_closed(self):
        schema = parser.knowledge_schema()
        text = source_record(unit("u01"))
        for invalid in ({}, {"profile": "generic", "fields": {}},
                        dict(schema, threshold=2)):
            with self.subTest(schema=invalid):
                with self.assertRaises(ValueError):
                    parser.run_pipeline(text, REFERENCE, invalid)
        with self.assertRaises(ValueError):
            parser.run_pipeline(text, "", schema)
        with self.assertRaises(ValueError):
            parser.run_pipeline("x" * 250001, REFERENCE, schema)
        with self.assertRaises(ValueError):
            parser.run_pipeline(text, REFERENCE, schema, spans=[[0, 1]] * 1001)

if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print(json.dumps({
        "testsRun": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "successful": result.wasSuccessful(),
        "clean_fixture_metrics": Tests.clean_receipt,
        "provider_calls": 0,
    }, ensure_ascii=False, sort_keys=True))
    sys.exit(0 if result.wasSuccessful() else 1)
