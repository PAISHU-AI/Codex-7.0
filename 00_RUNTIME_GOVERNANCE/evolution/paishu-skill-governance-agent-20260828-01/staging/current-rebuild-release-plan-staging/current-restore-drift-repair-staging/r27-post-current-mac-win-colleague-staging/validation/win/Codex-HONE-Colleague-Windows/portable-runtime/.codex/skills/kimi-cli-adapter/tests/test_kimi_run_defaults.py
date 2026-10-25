#!/usr/bin/env python3
"""Regression tests for <UserName> Kimi carrier defaults."""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WRAPPER = ROOT / "scripts" / "kimi_run.py"


def write_fake_kimi(path: Path, *, supports_thinking: bool, exit_code: int = 0) -> None:
    thinking_help = "  --thinking <level>\\n" if supports_thinking else ""
    body = f"""#!/usr/bin/env python3
import json
import os
import sys

args = sys.argv[1:]
if "--help" in args:
    print("Usage: kimi [options]\\n  -m, --model <model>\\n  -p, --prompt <prompt>\\n{thinking_help}", end="")
    raise SystemExit(0)
if "--version" in args:
    print("0.fake")
    raise SystemExit(0)
if args[:2] == ["provider", "list"] and "--json" in args:
    print(json.dumps({{
        "models": {{
            "kimi-code/k3-256k": {{
                "displayName": "K3-256k",
                "model": "k3-256k",
                "maxContextSize": 262144,
                "supportEfforts": ["low", "high", "max"],
                "defaultEffort": "high"
            }}
        }}
    }}))
    raise SystemExit(0)
capture = os.environ.get("KIMI_CAPTURE")
if capture:
    with open(capture, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(args) + "\\n")
print("kimi carrier source package")
raise SystemExit({exit_code})
"""
    path.write_text(body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


def run_wrapper(tmp: Path, *, supports_thinking: bool, extra_args: list[str]) -> tuple[subprocess.CompletedProcess[str], dict, list[str], str]:
    fake_dir = tmp / "fake-bin"
    fake_dir.mkdir()
    capture = tmp / "argv.jsonl"
    write_fake_kimi(fake_dir / "kimi", supports_thinking=supports_thinking)
    prompt = tmp / "prompt.md"
    prompt.write_text("# Task\nDraft from approved sources only.\n", encoding="utf-8")
    out_dir = tmp / "out"
    env = os.environ.copy()
    env["PATH"] = str(fake_dir) + os.pathsep + env.get("PATH", "")
    env["KIMI_CAPTURE"] = str(capture)
    proc = subprocess.run(
        [
            sys.executable,
            str(WRAPPER),
            "--prompt-file",
            str(prompt),
            "--out-dir",
            str(out_dir),
            "--label",
            "carrier",
            "--timeout-seconds",
            "5",
            "--max-attempts",
            "1",
            "--confirm-external-send",
            *extra_args,
        ],
        text=True,
        capture_output=True,
        env=env,
    )
    manifest = json.loads((out_dir / "kimi_cli_manifest.json").read_text(encoding="utf-8"))
    captured = json.loads(capture.read_text(encoding="utf-8").splitlines()[0])
    sent_prompt = (out_dir / "carrier.prompt.md").read_text(encoding="utf-8")
    return proc, manifest, captured, sent_prompt


def test_formal_carrier_defaults_without_thinking_flag() -> None:
    with tempfile.TemporaryDirectory() as raw:
        proc, manifest, captured, sent_prompt = run_wrapper(
            Path(raw),
            supports_thinking=False,
            extra_args=["--formal-carrier", "html"],
        )
    assert proc.returncode == 0, proc.stderr
    assert manifest["selected_model"] == "K3-256k"
    assert manifest["cli_model"] == "kimi-code/k3-256k"
    assert manifest["model_resolution"]["resolved"] is True
    assert manifest["model_resolution"]["display_name"] == "K3-256k"
    assert manifest["selected_thinking"] == "high"
    assert manifest["thinking_cli_supported"] is False
    assert manifest["thinking_passed_to_cli"] is False
    assert manifest["thinking_delivery"] == "prompt-envelope"
    assert manifest["carrier_defaults"]["model_default_applied"] is True
    assert manifest["carrier_defaults"]["thinking_default_applied"] is True
    assert manifest["agent_inheritance_policy"]["default_model"] == "K3-256k"
    assert manifest["agent_inheritance_policy"]["default_thinking"] == "high"
    assert manifest["visual_plan_access"]["full_visual_plan_allowed"] is True
    assert manifest["visual_generation_chain"]["guizang_ppt_skill_called"] is False
    assert "--model" in captured and "kimi-code/k3-256k" in captured
    assert "--thinking" not in captured
    assert "<UserName> formal carrier invocation contract" in sent_prompt
    assert "CLI model alias: kimi-code/k3-256k" in sent_prompt
    assert "Requested thinking: high" in sent_prompt


def test_formal_carrier_passes_thinking_flag_when_supported() -> None:
    with tempfile.TemporaryDirectory() as raw:
        proc, manifest, captured, sent_prompt = run_wrapper(
            Path(raw),
            supports_thinking=True,
            extra_args=["--formal-carrier", "pptx"],
        )
    assert proc.returncode == 0, proc.stderr
    assert manifest["selected_model"] == "K3-256k"
    assert manifest["cli_model"] == "kimi-code/k3-256k"
    assert manifest["selected_thinking"] == "high"
    assert manifest["thinking_cli_supported"] is True
    assert manifest["thinking_passed_to_cli"] is True
    assert manifest["thinking_delivery"] == "cli-flag"
    assert "--model" in captured and "kimi-code/k3-256k" in captured
    assert "--thinking" in captured and "high" in captured
    assert "<UserName> formal carrier invocation contract" in sent_prompt
    assert "<UserName> Kimi invocation defaults" not in sent_prompt


def test_explicit_model_and_thinking_override_carrier_defaults() -> None:
    with tempfile.TemporaryDirectory() as raw:
        proc, manifest, captured, sent_prompt = run_wrapper(
            Path(raw),
            supports_thinking=False,
            extra_args=[
                "--formal-carrier",
                "pdf",
                "--model",
                "custom-model",
                "--thinking",
                "medium",
            ],
        )
    assert proc.returncode == 0, proc.stderr
    assert manifest["selected_model"] == "custom-model"
    assert manifest["cli_model"] == "custom-model"
    assert manifest["model_resolution"]["resolved"] is False
    assert manifest["selected_thinking"] == "medium"
    assert manifest["carrier_defaults"]["model_default_applied"] is False
    assert manifest["carrier_defaults"]["thinking_default_applied"] is False
    assert "--model" in captured and "custom-model" in captured
    assert "--thinking" not in captured
    assert "Requested thinking: medium" in sent_prompt


def test_agent_contexts_inherit_carrier_defaults_and_visual_boundary() -> None:
    with tempfile.TemporaryDirectory() as raw:
        proc, manifest, _captured, sent_prompt = run_wrapper(
            Path(raw),
            supports_thinking=False,
            extra_args=[
                "--formal-carrier",
                "html",
                "--formal-carrier",
                "pptx",
                "--agent-context",
                "sub-agent",
                "--agent-context",
                "agentswarm",
            ],
        )
    assert proc.returncode == 0, proc.stderr
    assert manifest["agent_contexts"] == ["agentswarm", "sub-agent"]
    assert manifest["agent_inheritance_policy"]["inherits_kimi_first_for_formal_carriers"] is True
    assert "sub-agent" in manifest["agent_inheritance_policy"]["applies_to"]
    assert "agentswarm" in manifest["agent_inheritance_policy"]["applies_to"]
    assert manifest["visual_plan_access"]["approved_prompt_envelope_only"] is True
    assert "font-size" in manifest["visual_plan_access"]["allowed_scope"]
    assert "paihang-ppt-skill-visual-rules" in manifest["visual_plan_access"]["allowed_scope"]
    assert manifest["visual_generation_chain"]["actual_chain"] == [
        "paihang-content-file-design",
        "paihang-ppt-skill",
        "paihang-visual-plan",
        "kimi-k3-first-pass-carrier-generation",
        "codex-paihang-local-materialization-and-qa",
    ]
    assert manifest["visual_generation_chain"]["guizang_ppt_skill_called"] is False
    assert manifest["visual_generation_chain"]["claim_guizang_as_owner_or_execution_step"] is False
    assert "Agent inheritance" in sent_prompt
    assert "complete approved visual plan" in sent_prompt
    assert "guizang-ppt skill is not called" in sent_prompt


def main() -> int:
    tests = [
        test_formal_carrier_defaults_without_thinking_flag,
        test_formal_carrier_passes_thinking_flag_when_supported,
        test_explicit_model_and_thinking_override_carrier_defaults,
        test_agent_contexts_inherit_carrier_defaults_and_visual_boundary,
    ]
    failures: list[str] = []
    for test in tests:
        try:
            test()
        except Exception as exc:  # noqa: BLE001 - standalone test runner
            failures.append(f"{test.__name__}: {exc}")
    print(json.dumps({"ok": not failures, "failures": failures}, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
