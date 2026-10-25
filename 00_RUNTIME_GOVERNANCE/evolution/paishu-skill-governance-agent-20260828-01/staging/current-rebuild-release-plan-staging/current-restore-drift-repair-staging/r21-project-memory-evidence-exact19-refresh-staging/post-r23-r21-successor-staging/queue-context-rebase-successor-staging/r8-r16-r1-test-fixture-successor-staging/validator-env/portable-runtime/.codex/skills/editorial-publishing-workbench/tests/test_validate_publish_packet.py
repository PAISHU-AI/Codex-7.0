from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_publish_packet.py"
SPEC = importlib.util.spec_from_file_location("validate_publish_packet", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def packet() -> dict:
    checks = {
        name: {"status": "pass", "evidence": f"{name} evidence"}
        for name in MODULE.REQUIRED_CHECKS
    }
    return {
        "schema_version": "editorial-publish-packet/v1",
        "status": "approved",
        "artifact_id": "newsletter-42",
        "version": "sha256:example",
        "source_ref": "newsletter-42.html",
        "owner": "editorial lead",
        "channel": "email",
        "release_window": "2026-07-19T09:00:00+08:00",
        "checks": checks,
        "approvals": [{"role": "editorial", "approver": "owner", "status": "approved", "at": "2026-07-18"}],
        "blocking_issues": [],
        "rollback": {"owner": "operator", "trigger": "wrong version", "action": "restore prior item"},
        "publish_action": {"mode": "local-packet", "authorized": False, "provider": ""},
        "publication_receipt": None,
    }


class PublishPacketTests(unittest.TestCase):
    def test_valid_approved_local_packet(self) -> None:
        self.assertEqual(MODULE.validate(packet()), [])

    def test_failed_check_blocks_approval(self) -> None:
        data = packet()
        data["checks"]["links"]["status"] = "fail"
        self.assertIn("approved packets require every check to pass or be not-applicable", MODULE.validate(data))

    def test_remote_approval_requires_authority(self) -> None:
        data = packet()
        data["publish_action"] = {"mode": "remote-provider", "authorized": False, "provider": "cms"}
        self.assertIn("approved remote-provider packets require explicit authorization", MODULE.validate(data))

    def test_published_requires_receipt(self) -> None:
        data = packet()
        data["status"] = "published"
        self.assertIn("published packets require publication_receipt", MODULE.validate(data))


if __name__ == "__main__":
    unittest.main()

