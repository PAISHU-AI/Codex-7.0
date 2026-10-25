#!/usr/bin/env python3
"""Regression contract for the autonomous runtime-automation skill."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SKILL = PROJECT / "portable-runtime/.codex/skills/runtime-automation-scripting/SKILL.md"
VALIDATOR = SKILL.parent / "scripts/validate_runtime_script.py"


class RuntimeAutomationScriptingSkillTests(unittest.TestCase):
    def test_skill_makes_runtime_choices_from_real_context(self) -> None:
        content = SKILL.read_text(encoding="utf-8")

        for required in (
            "task and desired outcome",
            "Do not ask the user to choose",
            "inspect the real runtime",
            "parameterized safe script",
            "--dry-run",
            "--apply",
            "idempotent",
            "explicit authorization",
            "validate_runtime_script.py",
        ):
            self.assertIn(required, content)

    def test_validator_rejects_mutating_bash_without_safe_mode(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            script = Path(temp) / "unsafe-cleanup.sh"
            script.write_text("#!/usr/bin/env bash\nrm -rf -- \"$1\"\n", encoding="utf-8")

            result = subprocess.run(
                ["python3", str(VALIDATOR), str(script)],
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(result.returncode, 1)
        self.assertIn("missing-dry-run", result.stdout)
        self.assertIn("missing-apply", result.stdout)

    def test_validator_accepts_checked_bash_automation_script(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            script = Path(temp) / "safe-cleanup.sh"
            script.write_text(
                "#!/usr/bin/env bash\n"
                "set -euo pipefail\n"
                "mode=\"${1:---dry-run}\"\n"
                "case \"$mode\" in --dry-run|--apply) ;; *) exit 2;; esac\n"
                "if [[ \"$mode\" == \"--apply\" ]]; then rm -rf -- \"${2:?target}\"; fi\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                ["python3", str(VALIDATOR), str(script)],
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('"ok": true', result.stdout)


if __name__ == "__main__":
    unittest.main()
