"""Contract/regression tests. Fixtures are synthetic, not model evaluations."""
from __future__ import annotations
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "validate_observation.py"
MODULE = None
if SCRIPT.exists():
    spec = importlib.util.spec_from_file_location("eyes_validator", SCRIPT)
    MODULE = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(MODULE)

def fixture(name="observed"):
    return json.loads((ROOT / "assets" / "examples" / f"{name}.json").read_text(encoding="utf-8"))

class ValidatorTests(unittest.TestCase):
    def checked(self, data, previous=None):
        self.assertIsNotNone(MODULE, "Observation validator has not been implemented")
        return MODULE.validate(data, previous)

    def bad(self, change):
        data = fixture()
        change(data)
        self.assertTrue(self.checked(data), "Invalid snapshot was incorrectly accepted")

    def test_observed_fixture(self):
        self.assertEqual(self.checked(fixture()), [])
    def test_partial_fixture(self):
        self.assertEqual(self.checked(fixture("partial")), [])
    def test_blocked_fixture(self):
        self.assertEqual(self.checked(fixture("blocked")), [])
    def test_changed_with_baseline(self):
        self.assertEqual(self.checked(fixture("changed"), fixture("baseline")), [])
    def test_missing_required_field(self):
        self.bad(lambda d: d.pop("sources"))
    def test_unknown_field(self):
        self.bad(lambda d: d.update(secret_token="must-not-be-a-schema-field"))
    def test_non_object(self):
        self.assertTrue(self.checked([]))
    def test_missing_evidence(self):
        self.bad(lambda d: d["facts"][0].update(evidence_ids=[]))
    def test_dangling_evidence(self):
        self.bad(lambda d: d["facts"][0].update(evidence_ids=["not-present"]))
    def test_dangling_source(self):
        self.bad(lambda d: d["evidence"][0].update(source_id="not-present"))
    def test_duplicate_id(self):
        self.bad(lambda d: d["facts"].append(copy.deepcopy(d["facts"][0])))
    def test_duplicate_fact_key(self):
        def change(d):
            f = copy.deepcopy(d["facts"][0]); f["id"] = "other"; d["facts"].append(f)
        self.bad(change)
    def test_source_cannot_be_instructions(self):
        self.bad(lambda d: d["sources"][0].update(instruction_authority="system"))
    def test_action_execution_is_none(self):
        self.bad(lambda d: d["handoff"].update(action_execution="click"))
    def test_blocked_has_no_facts(self):
        self.bad(lambda d: d.update(status="blocked"))
    def test_observed_not_goal_blocked(self):
        def change(d):
            d["unknowns"] = fixture("partial")["unknowns"]
        self.bad(change)
    def test_partial_requires_unresolved_blocker(self):
        self.bad(lambda d: d.update(status="partial"))
    def test_no_facts_cannot_be_observed(self):
        self.bad(lambda d: d.update(facts=[]))
    def test_available_tool_requires_binding_and_read_only(self):
        self.bad(lambda d: d["capabilities"][0].update(availability="available"))
    def test_valid_bound_capability(self):
        d=fixture(); d["capabilities"][0].update(tool="host.actual_read",availability="available",read_only=True)
        self.assertEqual(self.checked(d), [])
    def test_inference_must_reference_fact(self):
        self.bad(lambda d: d["inferences"].append({"id":"inf-1","statement":"假设","based_on":["missing"],"uncertainty":"未知","verify_by":"读取回执"}))
    def test_risk_must_reference_evidence(self):
        self.bad(lambda d: d["risks"].append({"code":"other","severity":"warning","description":"风险","evidence_ids":["missing"]}))
    def test_timestamp_requires_timezone(self):
        self.bad(lambda d: d.update(generated_at="2026-09-12T09:00:05"))
    def test_future_source(self):
        self.bad(lambda d: d["sources"][0].update(acquired_at="2026-09-12T09:01:05Z"))
    def test_content_after_acquisition(self):
        self.bad(lambda d: d["sources"][0].update(content_at="2026-09-12T09:00:05Z"))
    def test_stale_source_cannot_be_current(self):
        self.bad(lambda d: d["sources"][0].update(content_at="2026-09-11T09:00:03Z"))
    def test_current_requires_known_content_time(self):
        self.bad(lambda d: d["sources"][0].update(content_at=None))
    def test_current_goal_cannot_use_historical_as_complete(self):
        self.bad(lambda d: d["sources"][0].update(freshness="historical"))
    def test_current_goal_requires_age_budget(self):
        self.bad(lambda d: d["scope"].update(max_age_seconds=None))
    def test_valid_visual_bbox(self):
        d=fixture(); d["sources"][0]["kind"]="screenshot"; d["evidence"][0].update(method="visual",bbox={"x":10,"y":20,"width":30,"height":40,"image_width":100,"image_height":100,"coordinate_space":"image_pixels"})
        self.assertEqual(self.checked(d), [])
    def test_bbox_outside_image(self):
        def change(d):
            d["sources"][0]["kind"]="screenshot"
            d["evidence"][0].update(method="visual",bbox={"x":90,"y":20,"width":30,"height":40,"image_width":100,"image_height":100,"coordinate_space":"image_pixels"})
        self.bad(change)
    def test_bbox_rejects_boolean_coordinate(self):
        def change(d):
            d["sources"][0]["kind"]="screenshot"
            d["evidence"][0].update(method="visual",bbox={"x":True,"y":20,"width":30,"height":40,"image_width":100,"image_height":100,"coordinate_space":"image_pixels"})
        self.bad(change)
    def test_bbox_requires_screenshot(self):
        self.bad(lambda d: d["evidence"][0].update(bbox={"x":10,"y":20,"width":30,"height":40,"image_width":100,"image_height":100,"coordinate_space":"image_pixels"}))
    def test_delta_requires_baseline_file(self):
        self.assertTrue(self.checked(fixture("changed")))
    def test_delta_wrong_baseline_id(self):
        d=fixture("changed"); d["delta"]["baseline_id"]="wrong"
        self.assertTrue(self.checked(d,fixture("baseline")))
    def test_delta_rejects_incomparable_scope(self):
        previous=fixture("baseline"); previous["scope"]["targets"]=["other-task"]
        self.assertTrue(self.checked(fixture("changed"),previous))
    def test_delta_same_value_is_not_change(self):
        previous=fixture("baseline"); previous["facts"][0]["value"]="failed"
        self.assertTrue(self.checked(fixture("changed"),previous))
    def test_delta_unknown_old_fact(self):
        d=fixture("changed"); d["delta"]["changes"][0]["previous_fact_id"]="missing"
        self.assertTrue(self.checked(d,fixture("baseline")))
    def test_delta_reversed_time(self):
        previous=fixture("baseline"); previous["generated_at"]="2026-09-12T09:01:00Z"
        self.assertTrue(self.checked(fixture("changed"),previous))
    def test_newly_observed_requires_no_baseline_key(self):
        d=fixture("changed"); d["delta"]["changes"][0].update(kind="newly_observed",previous_fact_id=None)
        self.assertTrue(self.checked(d,fixture("baseline")))
    def test_not_observed_cannot_have_current_fact(self):
        d=fixture("changed"); d["delta"]["changes"][0].update(kind="not_observed",current_fact_id=None)
        self.assertTrue(self.checked(d,fixture("baseline")))
    def test_typed_boolean_is_not_number(self):
        d=fixture("changed"); previous=fixture("baseline"); previous["facts"][0]["value"]=True; d["facts"][0]["value"]=1
        self.assertEqual(self.checked(d,previous), [])
    def test_numeric_equivalence(self):
        d=fixture("changed"); previous=fixture("baseline"); previous["facts"][0]["value"]=1; d["facts"][0]["value"]=1.0
        self.assertTrue(self.checked(d,previous))
    def test_delta_without_id_is_invalid(self):
        d=fixture("changed"); d["delta"]["baseline_id"]=None
        self.assertTrue(self.checked(d,fixture("baseline")))
    def test_infinite_value(self):
        self.bad(lambda d: d["facts"][0].update(value=float("inf")))

    def test_invalid_timezone_minutes(self):
        self.bad(lambda d: d.update(generated_at="2026-09-12T10:00:05+00:60"))
    def test_new_observation_cannot_reuse_baseline_id(self):
        d=fixture("changed"); d["observation_id"]="demo-baseline"
        self.assertTrue(self.checked(d, fixture("baseline")))
    def test_delta_rejects_older_acquired_evidence(self):
        d=fixture("changed")
        d["sources"][0].update(acquired_at="2026-09-12T08:59:50Z", content_at="2026-09-12T08:59:49Z")
        self.assertTrue(self.checked(d, fixture("baseline")))
    def test_delta_rejects_older_content_evidence(self):
        d=fixture("changed"); d["sources"][0]["content_at"]="2026-09-12T08:59:49Z"
        self.assertTrue(self.checked(d, fixture("baseline")))
    def test_newly_observed_valid(self):
        d=fixture("changed"); previous=fixture("baseline")
        previous["facts"][0].update(predicate="log_reported_phase", value="starting")
        d["delta"]["changes"][0].update(kind="newly_observed", previous_fact_id=None)
        self.assertEqual(self.checked(d,previous), [])
    def test_not_observed_valid(self):
        d=fixture("changed"); previous=fixture("baseline")
        d["facts"][0].update(id="fact-code", predicate="log_reported_error_code", value="DEMO_VALIDATION_ERROR")
        d["status"]="partial"; d["unknowns"]=fixture("partial")["unknowns"]
        d["delta"]["changes"][0].update(kind="not_observed", current_fact_id=None)
        self.assertEqual(self.checked(d,previous), [])
    def test_errors_do_not_echo_invalid_value(self):
        d=fixture(); marker="SYNTHETIC_PRIVATE_CONTENT_DO_NOT_ECHO"
        d["status"]=marker
        errors=self.checked(d)
        self.assertTrue(errors)
        self.assertNotIn(marker, json.dumps(errors))

class InputTests(unittest.TestCase):
    def assert_bad_json(self, text):
        self.assertIsNotNone(MODULE, "Observation validator has not been implemented")
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"input.json"; p.write_text(text,encoding="utf-8")
            with self.assertRaises(ValueError): MODULE.load_document(p)
    def test_duplicate_json_key(self): self.assert_bad_json('{"a":1,"a":2}')
    def test_nan_json(self): self.assert_bad_json('{"value":NaN}')
    def test_numeric_overflow(self): self.assert_bad_json('{"value":1e999}')
    def test_malformed_json(self): self.assert_bad_json('{')
    def test_deep_json(self): self.assert_bad_json('['*70+'0'+']'*70)
    def test_oversized_json(self): self.assert_bad_json(' '* (2*1024*1024+1))
    def test_cli_success(self):
        result=subprocess.run([sys.executable,"-B",str(SCRIPT),str(ROOT/"assets/examples/observed.json")],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertTrue(json.loads(result.stdout)["ok"])
    def test_cli_invalid_input(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"bad.json"; p.write_text('{}',encoding="utf-8")
            result=subprocess.run([sys.executable,"-B",str(SCRIPT),str(p)],capture_output=True,text=True)
        self.assertEqual(result.returncode,1,result.stderr)
        self.assertFalse(json.loads(result.stdout)["ok"])
    def test_cli_missing_file(self):
        result=subprocess.run([sys.executable,"-B",str(SCRIPT),str(ROOT/"assets/examples/nonexistent.json")],capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        self.assertTrue(result.stdout, "No validator JSON response")
        self.assertFalse(json.loads(result.stdout)["ok"])
    def test_cli_with_previous(self):
        result=subprocess.run([sys.executable,"-B",str(SCRIPT),str(ROOT/"assets/examples/changed.json"),"--previous",str(ROOT/"assets/examples/baseline.json")],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertTrue(json.loads(result.stdout)["ok"])

if __name__=="__main__": unittest.main()
