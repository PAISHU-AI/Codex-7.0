from pathlib import Path
import hashlib
import importlib.util
import json
import unittest


PILOT = Path(__file__).resolve().parents[1]
RUN = PILOT / "run"
REPO = Path("/private/tmp/cangjie-skill-20260826")
CANDIDATE = PILOT.parent / "candidate" / "37-skill-distillation-pro"
PROJECT = PILOT.parents[4]
SPEC = importlib.util.spec_from_file_location("pipeline_state", CANDIDATE / "scripts" / "pipeline_state.py")
assert SPEC and SPEC.loader
PIPELINE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PIPELINE)
TREE_SPEC = importlib.util.spec_from_file_location("normalized_tree", PROJECT / "scripts" / "build_pai_zong_nb_live_sync_plan.py")
assert TREE_SPEC and TREE_SPEC.loader
TREE = importlib.util.module_from_spec(TREE_SPEC)
TREE_SPEC.loader.exec_module(TREE)
WORKFLOW_SHA = "eeab6c8f5282ebbc16fba47c9ebce72f36b23adfdad5f72e28b86cd54e9ad025"
RULES_DIGEST = "4a9f5676a8c09fd659f0d8ca391385afbb6ca19b675fa681f7301ce9f485a81b"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class LongPilotTests(unittest.TestCase):
    def test_fixed_repository_snapshot_matches(self):
        snapshot = json.loads((PILOT / "SOURCE_SNAPSHOT.json").read_text(encoding="utf-8"))
        self.assertEqual(snapshot["commit"], "5f03a4cd8b521673f7a67ca6279330ec943bb369")
        selected = [item for item in snapshot["files"] if not item.get("evidence_only")]
        self.assertEqual(len(snapshot["files"]), snapshot["selected_file_count"])
        self.assertEqual(len(selected), 19)
        for item in snapshot["files"]:
            self.assertEqual(sha256(REPO / item["path"]), item["sha256"], item["path"])

    def test_final_state_receipt_and_artifacts_resume(self):
        result = PIPELINE.verify(
            RUN / "PIPELINE_STATE.json",
            PILOT / "SOURCE_SNAPSHOT.json",
            RUN,
            WORKFLOW_SHA,
            RULES_DIGEST,
        )
        self.assertTrue(result["resumable"])
        state = json.loads((RUN / "PIPELINE_STATE.json").read_text(encoding="utf-8"))
        receipts = sorted((RUN / ".state-receipts").glob("*.json"))
        self.assertEqual(len(receipts), state["transition_seq"] + 1)
        self.assertEqual(result["latest_receipt_id"], state["latest_receipt_id"])

    def test_degraded_source_and_digest_drift_fail_closed(self):
        degraded = json.loads((PILOT / "degraded" / "SOURCE_SNAPSHOT.degraded.json").read_text(encoding="utf-8"))
        self.assertLess(degraded["selected_file_count"], 20)
        with self.assertRaisesRegex(ValueError, "source realpath drift"):
            PIPELINE.verify(RUN / "PIPELINE_STATE.json", expected_source=PILOT / "degraded" / "SOURCE_SNAPSHOT.degraded.json")
        with self.assertRaisesRegex(ValueError, "workflow SHA-256 drift"):
            PIPELINE.verify(RUN / "PIPELINE_STATE.json", expected_workflow_sha256="0" * 64)
        with self.assertRaisesRegex(ValueError, "rules digest drift"):
            PIPELINE.verify(RUN / "PIPELINE_STATE.json", expected_rules_digest="f" * 64)
        degraded_run = PILOT / "degraded" / "run"
        degraded_state = json.loads((degraded_run / "PIPELINE_STATE.json").read_text(encoding="utf-8"))
        integrity = PIPELINE.verify(
            degraded_run / "PIPELINE_STATE.json",
            PILOT / "degraded" / "SOURCE_SNAPSHOT.degraded.json",
            degraded_run,
            WORKFLOW_SHA,
            RULES_DIGEST,
        )
        self.assertTrue(integrity["resumable"])
        self.assertEqual(degraded_state["current_stage"], "intake")
        self.assertEqual(degraded_state["stage_status"], "blocked")
        self.assertEqual(degraded_state["latest_receipt_id"], "000001-intake")

    def test_generated_skill_frontmatter_is_minimal_and_unique(self):
        names = []
        for skill_file in sorted((RUN / "skills").glob("*/SKILL.md")):
            block = skill_file.read_text(encoding="utf-8").split("---", 2)[1].strip().splitlines()
            keys = [line.split(":", 1)[0] for line in block if line and not line.startswith(" ")]
            self.assertEqual(keys, ["name", "description"])
            names.append(block[0].split(":", 1)[1].strip())
        self.assertEqual(len(names), 3)
        self.assertEqual(len(set(names)), 3)

    def test_generated_skill_normalized_tree_hashes_reproduce(self):
        manifest = json.loads((RUN / "pack-manifest.json").read_text(encoding="utf-8"))
        for item in manifest["skills"]:
            self.assertEqual(
                TREE.normalized_tree_hash(RUN / item["path"]),
                item["normalized_tree_sha256"],
                item["name"],
            )

    def test_pressure_fixture_and_results_are_consistent(self):
        fixture_ids = set()
        for fixture in (RUN / "skills").glob("*/evals/test-prompts.json"):
            payload = json.loads(fixture.read_text(encoding="utf-8"))
            fixture_ids.update(case["id"] for case in payload["test_cases"])
        results = json.loads((RUN / "eval-results.json").read_text(encoding="utf-8"))
        result_ids = {item["id"] for item in results["results"]}
        self.assertEqual(fixture_ids, result_ids)
        self.assertEqual(results["case_count"], 18)
        self.assertEqual(results["failed"], 0)
        self.assertEqual(results["sibling_decoy_failures"], 0)
        self.assertFalse(results["blind_model_review"])

    def test_manifest_remains_candidate_only(self):
        manifest = json.loads((RUN / "pack-manifest.json").read_text(encoding="utf-8"))
        self.assertTrue(manifest["parent_mechanism_promotion_ready_after_chain_repair"])
        self.assertFalse(manifest["full_book_or_noisy_transcript_parent_promotion_blocker"])
        self.assertFalse(manifest["promotion_permission"])
        self.assertFalse(manifest["mutation_authority"])
        self.assertTrue(all(item["installation_status"] == "candidate_only" for item in manifest["skills"]))

    def test_cqo_independent_review_binding(self):
        binding = json.loads((RUN / "CQO_REVIEW_BINDING.json").read_text(encoding="utf-8"))
        review = PILOT.parent / "independent-review" / "CQO-PROMOTION-REVIEW.md"
        self.assertEqual(sha256(review), binding["source_sha256"])
        self.assertTrue(binding["selection_review"]["independent"])
        self.assertEqual(binding["selection_review"]["matched"], 18)
        self.assertEqual(binding["selection_review"]["mismatched"], 0)
        self.assertEqual(binding["execution_boundary"]["required_status_when_completion_evidence_is_absent"], "waiting_input")
        self.assertFalse(binding["first_real_run"]["parent_mechanism_promotion_blocker"])


if __name__ == "__main__":
    unittest.main()
