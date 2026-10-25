from pathlib import Path
import importlib.util
import contextlib
import io
import json
import re
import tempfile
from types import SimpleNamespace
import unittest


ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT / "candidate" / "37-skill-distillation-pro"
STATE_SCRIPT = CANDIDATE / "scripts" / "pipeline_state.py"
SPEC = importlib.util.spec_from_file_location("pipeline_state", STATE_SCRIPT)
assert SPEC and SPEC.loader
PIPELINE_STATE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PIPELINE_STATE)
WORKFLOW_SHA = "1" * 64
RULES_DIGEST = "2" * 64


class CandidateContractTests(unittest.TestCase):
    def test_required_files_exist(self):
        for relative in (
            "SKILL.md",
            "references/ria-tv-plus-workflow.md",
            "references/artifact-contract.md",
            "references/provenance.md",
            "references/schemas/pipeline-state-v1.schema.json",
            "references/schemas/stage-transition-receipt-v1.schema.json",
            "scripts/pipeline_state.py",
        ):
            self.assertTrue((CANDIDATE / relative).is_file(), relative)

    def test_identity_is_preserved(self):
        skill = (CANDIDATE / "SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(skill, r"(?m)^name: skill-distillation-pro$")
        self.assertNotRegex(skill, r"(?m)^name: cangjie-skill$")

    def test_description_is_trigger_focused(self):
        frontmatter = (CANDIDATE / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1]
        self.assertIn("multiple callable Codex skills", frontmatter)
        for shortcut in ("Triple verification", "RIA++", "Card linking", "Bait pressure"):
            self.assertNotIn(shortcut, frontmatter)

    def test_requested_mechanisms_are_present(self):
        corpus = "\n".join(
            path.read_text(encoding="utf-8")
            for path in CANDIDATE.rglob("*.md")
        )
        for marker in (
            "Whole-source comprehension",
            "Five-lane extraction",
            "Triple verification",
            "RIA++ construction",
            "Card linking",
            "Bait pressure testing",
            "PIPELINE_STATE.json",
            "video transcript",
            "podcast transcript",
            "support_context_id",
            "independence_basis",
            "shared_cause_check",
        ):
            self.assertIn(marker, corpus)

    def test_no_direct_runtime_mutation_instructions(self):
        corpus = "\n".join(
            path.read_text(encoding="utf-8")
            for path in CANDIDATE.rglob("*.md")
        )
        banned = (
            r"\brm\s+-rf\b",
            r"\bln\s+-s\b",
            r"\bcp\s+-r\b.*\.codex/skills",
            r"dangerously-skip-permissions",
        )
        for pattern in banned:
            self.assertIsNone(re.search(pattern, corpus), pattern)

    def test_state_schemas_are_valid_json(self):
        for path in (CANDIDATE / "references" / "schemas").glob("*.json"):
            payload = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(payload["type"], "object")
            self.assertFalse(payload["additionalProperties"])


class PipelineStateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.source = self.base / "source.txt"
        self.source.write_text("bounded source\n", encoding="utf-8")
        self.output = self.base / "run"
        with contextlib.redirect_stdout(io.StringIO()):
            PIPELINE_STATE.init_command(SimpleNamespace(
                source=str(self.source),
                source_id="fixture-1",
                source_kind="book",
                output_root=str(self.output),
                workflow_sha256=WORKFLOW_SHA,
                rules_digest=RULES_DIGEST,
                next_action="build overview",
            ))
        self.state = self.output / "PIPELINE_STATE.json"

    def tearDown(self):
        self.temp.cleanup()

    def transition_with_artifact(self):
        artifact = self.output / "SOURCE_OVERVIEW.md"
        artifact.write_text("overview\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            PIPELINE_STATE.transition_command(SimpleNamespace(
                state=str(self.state),
                to_stage="overview",
                status="complete",
                artifact=["SOURCE_OVERVIEW.md"],
                pending_decision=[],
                next_action="run extraction lanes",
            ))
        return artifact

    def test_atomic_transition_and_receipt_chain_verify(self):
        self.transition_with_artifact()
        result = PIPELINE_STATE.verify(
            self.state,
            self.source,
            self.output,
            WORKFLOW_SHA,
            RULES_DIGEST,
        )
        self.assertTrue(result["resumable"])
        receipts = sorted((self.output / ".state-receipts").glob("*.json"))
        self.assertEqual(len(receipts), 2)
        latest = json.loads(receipts[-1].read_text(encoding="utf-8"))
        self.assertEqual(latest["atomic_replace_evidence"], PIPELINE_STATE.ATOMIC_EVIDENCE)
        self.assertEqual(latest["next_state_sha256"], result["state_sha256"])

    def test_source_fingerprint_drift_blocks_resume(self):
        self.source.write_text("mutated source\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "source fingerprint drift"):
            PIPELINE_STATE.verify(self.state)

    def test_output_root_workflow_and_rules_drift_block_resume(self):
        other = self.base / "other"
        other.mkdir()
        with self.assertRaisesRegex(ValueError, "output_root_realpath drift"):
            PIPELINE_STATE.verify(self.state, expected_output_root=other)
        with self.assertRaisesRegex(ValueError, "workflow SHA-256 drift"):
            PIPELINE_STATE.verify(self.state, expected_workflow_sha256="3" * 64)
        with self.assertRaisesRegex(ValueError, "rules digest drift"):
            PIPELINE_STATE.verify(self.state, expected_rules_digest="4" * 64)

    def test_artifact_hash_drift_blocks_resume(self):
        artifact = self.transition_with_artifact()
        artifact.write_text("changed overview\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "artifact hash drift"):
            PIPELINE_STATE.verify(self.state)

    def test_receipt_chain_drift_blocks_resume(self):
        self.transition_with_artifact()
        receipt = self.output / ".state-receipts" / "000000-intake.json"
        payload = json.loads(receipt.read_text(encoding="utf-8"))
        payload["next_state_sha256"] = "0" * 64
        receipt.write_text(json.dumps(payload), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "receipt snapshot hash mismatch"):
            PIPELINE_STATE.verify(self.state)

    def test_orphan_receipt_blocks_resume(self):
        receipt = self.output / ".state-receipts" / "000000-intake.json"
        payload = json.loads(receipt.read_text(encoding="utf-8"))
        payload["receipt_id"] = "000001-overview"
        payload["sequence"] = 1
        (self.output / ".state-receipts" / "000001-overview.json").write_text(
            json.dumps(payload), encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "receipt/state sequence mismatch"):
            PIPELINE_STATE.verify(self.state)


if __name__ == "__main__":
    unittest.main()
