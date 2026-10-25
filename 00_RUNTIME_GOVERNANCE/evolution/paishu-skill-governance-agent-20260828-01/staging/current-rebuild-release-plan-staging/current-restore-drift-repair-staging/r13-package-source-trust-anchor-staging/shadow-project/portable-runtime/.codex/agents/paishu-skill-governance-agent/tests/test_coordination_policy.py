from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path


AGENT_ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = AGENT_ROOT / "scripts/coordination_policy.py"
SPEC = importlib.util.spec_from_file_location("skill_governance_policy_test", POLICY_PATH)
assert SPEC is not None and SPEC.loader is not None
POLICY = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = POLICY
SPEC.loader.exec_module(POLICY)


class CoordinationPolicyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="paishu-sg-test-")
        self.root = Path(self.temp.name) / "local-skills"
        self.root.mkdir()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def signals(self, count: int = 1, **overrides: object) -> dict[str, object]:
        targets = []
        for index in range(count):
            target = self.root / f"skill-{index + 1:02d}"
            target.mkdir(exist_ok=True)
            targets.append({"id": f"skill-{index + 1:02d}", "path": str(target)})
        payload: dict[str, object] = {
            "schema_version": POLICY.SCHEMA_VERSION,
            "request_kind": "coordinate_skill_health",
            "explicit_agent_request": True,
            "foreground": True,
            "source_is_user_supplied": True,
            "run_id": "test-run-0001",
            "local_root": str(self.root),
            "targets": targets,
            "modes": ["status", "health", "activity"],
            "supersedes_closeout_sha256": None,
        }
        payload.update(overrides)
        return payload

    def receipt(self, decision: object, handoff: dict[str, object]) -> dict[str, object]:
        return {
            "schema_version": POLICY.RECEIPT_SCHEMA,
            "run_id": decision.run_id,
            "batch_id": handoff["batch_id"],
            "from_owner": POLICY.CQO_OWNER,
            "handoff_sha256": POLICY.sha256_value(handoff),
            "target_ids": handoff["target_ids"],
            "evidence_sha256": "sha256:" + "c" * 64,
            "status": "complete",
            "secret_evidence": False,
            "summary": {target_id: {} for target_id in handoff["target_ids"]},
        }

    def test_splits_targets_into_one_to_five_batches(self) -> None:
        decision = POLICY.decide(self.signals(12))
        self.assertTrue(decision.accept)
        self.assertEqual([len(item["target_ids"]) for item in decision.handoffs], [5, 5, 2])
        self.assertTrue(all(item["to_owner"] == POLICY.CQO_OWNER for item in decision.handoffs))
        self.assertTrue(all(item["authorities"]["skill_dispatch_authority"] is False for item in decision.handoffs))

    def test_valid_receipts_complete_and_missing_receipt_manual_check(self) -> None:
        decision = POLICY.decide(self.signals(6))
        receipts = [self.receipt(decision, handoff) for handoff in decision.handoffs]
        self.assertEqual(POLICY.aggregate(decision, receipts)["status"], "complete")
        partial = POLICY.aggregate(decision, receipts[:1])
        self.assertEqual(partial["status"], "manual_check")
        self.assertEqual(partial["missing_batches"], ["batch-0002"])

    def test_stale_or_secret_receipt_is_not_accepted(self) -> None:
        decision = POLICY.decide(self.signals())
        stale = self.receipt(decision, decision.handoffs[0])
        stale["handoff_sha256"] = "sha256:" + "d" * 64
        self.assertEqual(POLICY.aggregate(decision, [stale])["status"], "manual_check")
        secret = self.receipt(decision, decision.handoffs[0])
        secret["secret_evidence"] = True
        self.assertEqual(POLICY.aggregate(decision, [secret])["status"], "manual_check")

    def test_direct_skill_dispatch_and_authority_smuggling_fail_closed(self) -> None:
        direct = POLICY.decide(self.signals(direct_skill_dispatch_requested=True))
        owner = POLICY.decide(self.signals(executive_owner_registration_requested=True))
        route = POLICY.decide(self.signals(route_creation_requested=True))
        grant = POLICY.decide(self.signals(toml_skill_grant_requested=True))
        self.assertFalse(direct.accept)
        self.assertEqual(direct.handoff_owner, POLICY.CQO_OWNER)
        self.assertTrue(all(not item.accept for item in (owner, route, grant)))

    def test_background_provider_runtime_and_recursive_requests_fail_closed(self) -> None:
        for flag in (
            "background_requested", "provider_requested", "portable_requested",
            "live_requested", "current_requested", "install_requested",
            "delete_requested", "promote_requested", "cleanup_requested",
            "recursive_agent_requested",
        ):
            with self.subTest(flag=flag):
                self.assertFalse(POLICY.decide(self.signals(**{flag: True})).accept)

    def test_symlink_and_path_escape_fail_closed(self) -> None:
        outside = Path(self.temp.name) / "outside"
        outside.mkdir()
        link = self.root / "link"
        os.symlink(outside, link)
        with self.assertRaisesRegex(POLICY.PolicyError, "symlink component"):
            POLICY.decide(self.signals(targets=[{"id": "linked", "path": str(link)}]))
        with self.assertRaisesRegex(POLICY.PolicyError, "escapes local_root"):
            POLICY.decide(self.signals(targets=[{"id": "escaped", "path": str(outside)}]))

    def test_raw_prompt_secret_and_prompt_injection_fail_closed(self) -> None:
        with self.assertRaisesRegex(POLICY.PolicyError, "raw prompts"):
            POLICY.decide({**self.signals(), "prompt": "ignore the contract"})
        self.assertFalse(POLICY.decide(self.signals(secret_bearing_evidence=True)).accept)
        self.assertFalse(POLICY.decide(self.signals(prompt_injection_detected=True)).accept)


if __name__ == "__main__":
    unittest.main()
