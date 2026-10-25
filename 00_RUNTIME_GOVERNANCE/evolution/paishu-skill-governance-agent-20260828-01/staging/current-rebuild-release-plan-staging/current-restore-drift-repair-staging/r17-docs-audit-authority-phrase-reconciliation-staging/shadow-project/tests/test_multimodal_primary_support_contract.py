from __future__ import annotations

import hashlib
import re
import unittest
import zipfile
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SKILL_DIR = PROJECT / "portable-runtime/.codex/skills/multimodal-architecture-analyst"
ROUTER = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/skill-router-style.md"
HOST = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-host-style.md"
PACKAGE = PROJECT / "knowledge-retrieval/99_COMPILED_SKILLS/multimodal-architecture-analyst.skill"
METADATA = PROJECT / "knowledge-retrieval/06_RESEARCH/unified-multimodal-architecture-prompt/metadata.yml"


class MultimodalPrimarySupportContractTests(unittest.TestCase):
    def test_reversible_pairing_has_one_final_owner(self) -> None:
        skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        protocol = (SKILL_DIR / "references/evidence-and-output-protocol.md").read_text(encoding="utf-8")
        router = ROUTER.read_text(encoding="utf-8")
        host = HOST.read_text(encoding="utf-8")

        self.assertIn('version: "1.2.0"', skill)
        self.assertIn("delivery_role: PRIMARY | SUPPORT", skill)
        self.assertIn("forces participation, not", skill)
        self.assertIn("another primary artifact contains a material architecture claim", skill)
        self.assertIn("exactly one user-facing final-delivery", skill)
        self.assertIn("Architecture Calibration Packet", protocol)
        self.assertIn("Reversible Multimodal Primary/Support Contract", router)
        self.assertIn("forces participation, not primary", router)
        self.assertIn("material architecture", router)
        self.assertIn("exactly one user-facing final-delivery", router)
        self.assertIn("exactly one user-facing final-delivery", host)

    def test_support_packet_is_complete_and_prompt_only_safe(self) -> None:
        protocol = (SKILL_DIR / "references/evidence-and-output-protocol.md").read_text(encoding="utf-8")
        for field in (
            "scope:",
            "claims_checked:",
            "evidence_labels:",
            "allowed_wording:",
            "forbidden_wording:",
            "replacement_text:",
            "unresolved_unknowns:",
            "integration_constraints:",
        ):
            self.assertIn(field, protocol)
        self.assertIn("one complete code block", protocol)
        self.assertIn("do not create a second user-facing final", protocol)

    def test_bidirectional_and_negative_cases_are_frozen(self) -> None:
        cases = (SKILL_DIR / "references/evaluation-cases.md").read_text(encoding="utf-8")
        for case_number in range(12, 19):
            self.assertRegex(cases, rf"(?m)^## E{case_number} — ")
        self.assertIn("Multimodal PRIMARY with writing support", cases)
        self.assertIn("Prompt PRIMARY with multimodal support", cases)
        self.assertIn("Passive non-activation for incidental wording", cases)
        self.assertIn("Evidence conflict survives integration", cases)

    def test_compiled_package_matches_canonical_and_metadata(self) -> None:
        self.assertTrue(PACKAGE.is_file())
        digest = hashlib.sha256(PACKAGE.read_bytes()).hexdigest()
        metadata = METADATA.read_text(encoding="utf-8")
        match = re.search(r"(?m)^  package_sha256: ([0-9a-f]{64})$", metadata)
        self.assertIsNotNone(match)
        self.assertEqual(digest, match.group(1))

        expected = {
            path.relative_to(SKILL_DIR).as_posix(): path.read_bytes()
            for path in SKILL_DIR.rglob("*")
            if path.is_file()
        }
        with zipfile.ZipFile(PACKAGE) as archive:
            packaged = {
                name: archive.read(name)
                for name in archive.namelist()
                if not name.endswith("/")
            }
        self.assertEqual(packaged, expected)


if __name__ == "__main__":
    unittest.main()
