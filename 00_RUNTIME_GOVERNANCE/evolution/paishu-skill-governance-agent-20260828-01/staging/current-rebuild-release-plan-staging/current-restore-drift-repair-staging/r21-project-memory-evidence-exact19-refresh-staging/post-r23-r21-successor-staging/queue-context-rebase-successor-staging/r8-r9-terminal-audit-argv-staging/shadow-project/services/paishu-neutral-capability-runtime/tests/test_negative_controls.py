from __future__ import annotations

import hashlib
import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class NegativeControlTests(unittest.TestCase):
    def test_out_of_scope_domain_tokens_are_absent_from_runtime_and_tests(self) -> None:
        controls = json.loads((ROOT / "scope-absence-controls.json").read_text(encoding="utf-8"))
        forbidden = set(controls["forbidden_token_hashes"])
        matches = []
        for base in (ROOT / "neutral_runtime", ROOT / "tests"):
            for path in sorted(base.rglob("*.py")):
                for token in re.findall(r"[A-Za-z][A-Za-z0-9_-]*", path.read_text(encoding="utf-8").lower()):
                    digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
                    if digest in forbidden:
                        matches.append({"path": str(path.relative_to(ROOT)), "token_hash": digest})
        self.assertEqual(matches, [])

    def test_runtime_has_no_skill_agent_installer_or_binary_asset_shape(self) -> None:
        forbidden_names = {"SKILL.md", "package.json", "pyproject.toml"}
        forbidden_suffixes = {".toml", ".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".whl"}
        findings = []
        for path in ROOT.rglob("*"):
            if not path.is_file() or "receipts" in path.parts:
                continue
            if path.name in forbidden_names or path.suffix.lower() in forbidden_suffixes or "installer" in path.name.lower():
                findings.append(str(path.relative_to(ROOT)))
        self.assertEqual(findings, [])


if __name__ == "__main__":
    unittest.main()
