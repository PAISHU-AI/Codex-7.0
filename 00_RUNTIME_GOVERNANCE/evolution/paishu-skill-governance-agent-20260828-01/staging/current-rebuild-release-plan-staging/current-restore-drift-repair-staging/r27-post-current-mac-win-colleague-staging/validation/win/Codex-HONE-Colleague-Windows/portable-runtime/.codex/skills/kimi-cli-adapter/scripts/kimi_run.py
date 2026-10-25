#!/usr/bin/env python3
"""Run one bounded Kimi CLI prompt and capture evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCHEMA = "paihang-kimi-cli-manifest/v1"
CARRIER_DEFAULT_MODEL = "K3-256k"
CARRIER_DEFAULT_THINKING = "high"
CARRIER_CHOICES = ("html", "pptx", "pdf")
AGENT_CONTEXT_CHOICES = ("host", "sub-agent", "agentswarm", "cluster-agent", "background-agent")
AGENT_INHERITANCE_TARGETS = ("sub-agent", "agentswarm", "cluster-agent", "background-agent")
VISUAL_PLAN_ALLOWED_SCOPE = (
    "layout",
    "typography",
    "font-family",
    "font-size",
    "color-palette",
    "spacing-grid",
    "pptx-layout-specification",
    "document-visual-design-contract",
    "motion-and-static-fallback-contract",
    "paihang-ppt-skill-visual-rules",
)
ACTUAL_VISUAL_GENERATION_CHAIN = (
    "paihang-content-file-design",
    "paihang-ppt-skill",
    "paihang-visual-plan",
    "kimi-k3-first-pass-carrier-generation",
    "codex-paihang-local-materialization-and-qa",
)
AUTH_OR_QUOTA_MARKERS = (
    "api key",
    "auth",
    "authentication",
    "billing",
    "credit",
    "credits",
    "forbidden",
    "insufficient",
    "limit",
    "login",
    "no token",
    "not logged in",
    "payment",
    "permission",
    "quota",
    "rate limit",
    "token",
    "unauthorized",
    "401",
    "403",
)
RETRIABLE_FAILURE_CLASSES = {"empty-response", "timeout", "provider-command-error"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def ensure_text(value: str | bytes | None) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value


def run_text(argv: list[str]) -> str | None:
    try:
        proc = subprocess.run(argv, text=True, capture_output=True, timeout=15)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def extract_json_object(text: str) -> Any | None:
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end < start:
        return None
    try:
        return json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return None


def normalize_model_name(value: str | None) -> str:
    return re.sub(r"[^a-z0-9]+", "", (value or "").casefold())


def load_kimi_provider_models(binary: str) -> tuple[list[dict[str, Any]], str | None]:
    try:
        proc = subprocess.run(
            [binary, "provider", "list", "--json"],
            text=True,
            capture_output=True,
            timeout=15,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
        return [], exc.__class__.__name__
    if proc.returncode != 0:
        return [], f"exit-{proc.returncode}"
    data = extract_json_object(proc.stdout) or extract_json_object(f"{proc.stdout}\n{proc.stderr}")
    if not isinstance(data, dict):
        return [], "json-not-found"

    candidates: list[dict[str, Any]] = []

    def add_candidate(alias: str | None, raw: dict[str, Any]) -> None:
        candidate_alias = alias or raw.get("id") or raw.get("name") or raw.get("alias")
        if not candidate_alias:
            return
        candidates.append({
            "alias": str(candidate_alias),
            "display_name": raw.get("displayName") or raw.get("display_name") or raw.get("name"),
            "model": raw.get("model"),
            "max_context_size": raw.get("maxContextSize") or raw.get("max_context_size"),
            "support_efforts": raw.get("supportEfforts") or raw.get("support_efforts"),
            "default_effort": raw.get("defaultEffort") or raw.get("default_effort"),
        })

    def walk(value: Any, alias_hint: str | None = None) -> None:
        if isinstance(value, dict):
            has_model_fields = any(
                key in value
                for key in (
                    "displayName",
                    "display_name",
                    "model",
                    "maxContextSize",
                    "max_context_size",
                    "supportEfforts",
                    "support_efforts",
                )
            )
            if has_model_fields:
                add_candidate(alias_hint, value)
            for key, child in value.items():
                next_alias = key if isinstance(child, dict) and ("/" in key or "-" in key) else None
                walk(child, next_alias)
        elif isinstance(value, list):
            for item in value:
                walk(item, alias_hint)

    walk(data)
    deduped: list[dict[str, Any]] = []
    seen: set[str] = set()
    for candidate in candidates:
        alias = str(candidate["alias"])
        if alias in seen:
            continue
        seen.add(alias)
        deduped.append(candidate)
    return deduped, None


def resolve_kimi_cli_model(binary: str, selected_model: str | None) -> tuple[str | None, dict[str, Any]]:
    if not selected_model:
        return None, {
            "requested_model": None,
            "cli_model": None,
            "resolved": False,
            "source": "not-requested",
            "error": None,
        }

    candidates, error = load_kimi_provider_models(binary)
    base_resolution: dict[str, Any] = {
        "requested_model": selected_model,
        "cli_model": selected_model,
        "resolved": False,
        "source": "kimi-provider-list",
        "error": error,
    }
    if error or not candidates:
        return selected_model, base_resolution

    requested_norm = normalize_model_name(selected_model)
    best: tuple[int, dict[str, Any]] | None = None
    for candidate in candidates:
        alias = str(candidate["alias"])
        alias_base = alias.rsplit("/", 1)[-1]
        comparisons = [
            (5, candidate.get("display_name")),
            (4, candidate.get("model")),
            (3, alias_base),
            (2, alias),
        ]
        for score, value in comparisons:
            if normalize_model_name(str(value) if value is not None else None) == requested_norm:
                if best is None or score > best[0]:
                    best = (score, candidate)
                break

    if best is None:
        return selected_model, base_resolution

    candidate = best[1]
    cli_model = str(candidate["alias"])
    return cli_model, {
        "requested_model": selected_model,
        "cli_model": cli_model,
        "resolved": True,
        "source": "kimi-provider-list",
        "display_name": candidate.get("display_name"),
        "model": candidate.get("model"),
        "max_context_size": candidate.get("max_context_size"),
        "support_efforts": candidate.get("support_efforts"),
        "default_effort": candidate.get("default_effort"),
        "error": None,
    }


def help_supports_flag(binary: str, flag: str) -> bool:
    help_text = run_text([binary, "--help"])
    if not help_text:
        return False
    return flag in help_text


def classify_failure(exit_code: int, stdout: str, stderr: str) -> str | None:
    if exit_code == 0:
        if stdout.strip():
            return None
        return "empty-response"
    combined = f"{stdout}\n{stderr}".casefold()
    if any(marker in combined for marker in AUTH_OR_QUOTA_MARKERS):
        return "provider-auth-token-or-quota"
    if exit_code == 124:
        return "timeout"
    return "provider-command-error"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt-file", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--label", default="kimi-run")
    parser.add_argument("--model")
    parser.add_argument(
        "--thinking",
        choices=["low", "medium", "high"],
        help=(
            "Requested Kimi thinking level. If the installed Kimi CLI exposes no "
            "--thinking flag, the wrapper records this value and adds it to the "
            "prompt envelope instead of passing an unsupported CLI argument."
        ),
    )
    parser.add_argument(
        "--formal-carrier",
        action="append",
        choices=CARRIER_CHOICES,
        default=[],
        help=(
            "Mark this as a formal or near-final HTML/PPTX/PDF Kimi-first carrier generation run. "
            "When set, the <UserName> defaults are --model K3-256k and thinking high "
            "unless explicitly overridden."
        ),
    )
    parser.add_argument(
        "--agent-context",
        action="append",
        choices=AGENT_CONTEXT_CHOICES,
        default=[],
        help=(
            "Execution context that invoked this wrapper. Formal HTML/PPTX/PDF "
            "runs inherit the same K3-256k/high defaults from host, sub-agent, "
            "AgentSwarm, cluster-agent, and background-agent contexts."
        ),
    )
    parser.add_argument("--output-format", choices=["text", "stream-json"], default="text")
    parser.add_argument("--cwd", default=None)
    parser.add_argument("--skills-dir", action="append", default=[])
    parser.add_argument("--timeout-seconds", type=int, default=120)
    parser.add_argument("--max-attempts", type=int, default=3)
    parser.add_argument("--retry-delay-seconds", type=float, default=1.0)
    parser.add_argument(
        "--retry-transient-failures",
        action="store_true",
        help=(
            "Retry timeout, empty-response, and provider command errors until "
            "--max-attempts. Auth/token/quota failures are always terminal."
        ),
    )
    parser.add_argument("--confirm-external-send", action="store_true")
    return parser


def run_one_attempt(command: list[str], *, cwd: str | None, timeout_seconds: int) -> tuple[int, str, str, bool]:
    try:
        proc = subprocess.run(
            command,
            text=True,
            capture_output=True,
            cwd=cwd,
            timeout=timeout_seconds,
        )
        return proc.returncode, proc.stdout, proc.stderr, False
    except subprocess.TimeoutExpired as exc:
        stdout = ensure_text(exc.stdout)
        stderr = ensure_text(exc.stderr) + f"\nKimi command timed out after {timeout_seconds} seconds."
        return 124, stdout, stderr, True


def should_retry(failure_class: str | None, *, retry_transient_failures: bool) -> bool:
    if failure_class is None:
        return False
    return retry_transient_failures and failure_class in RETRIABLE_FAILURE_CLASSES


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.confirm_external_send:
        print(json.dumps({"ok": False, "error": "missing --confirm-external-send"}, indent=2), file=sys.stderr)
        return 2

    binary = shutil.which("kimi")
    if not binary:
        print(json.dumps({"ok": False, "error": "kimi executable not found"}, indent=2), file=sys.stderr)
        return 127
    if args.timeout_seconds < 1 or args.timeout_seconds > 600:
        print(json.dumps({"ok": False, "error": "--timeout-seconds must be between 1 and 600"}, indent=2), file=sys.stderr)
        return 2
    if args.max_attempts < 1 or args.max_attempts > 3:
        print(json.dumps({"ok": False, "error": "--max-attempts must be between 1 and 3"}, indent=2), file=sys.stderr)
        return 2
    if args.retry_delay_seconds < 0 or args.retry_delay_seconds > 30:
        print(json.dumps({"ok": False, "error": "--retry-delay-seconds must be between 0 and 30"}, indent=2), file=sys.stderr)
        return 2

    skills_dirs: list[str] = []
    for raw_dir in args.skills_dir:
        skills_dir = Path(raw_dir).expanduser().resolve()
        if not skills_dir.is_dir():
            print(json.dumps({
                "ok": False,
                "error": "skills dir not found",
                "skills_dir": str(skills_dir),
            }, indent=2), file=sys.stderr)
            return 2
        skills_dirs.append(str(skills_dir))

    formal_carriers = sorted(set(args.formal_carrier))
    agent_contexts = sorted(set(args.agent_context)) or ["host"]
    selected_model = args.model or (CARRIER_DEFAULT_MODEL if formal_carriers else None)
    selected_thinking = args.thinking or (CARRIER_DEFAULT_THINKING if formal_carriers else None)
    cli_model, model_resolution = resolve_kimi_cli_model(binary, selected_model)
    model_default_applied = bool(formal_carriers and not args.model)
    thinking_default_applied = bool(formal_carriers and not args.thinking)
    thinking_cli_supported = bool(selected_thinking and help_supports_flag(binary, "--thinking"))
    thinking_passed_to_cli = bool(selected_thinking and thinking_cli_supported)
    thinking_delivery = "none"
    if selected_thinking:
        thinking_delivery = "cli-flag" if thinking_passed_to_cli else "prompt-envelope"

    prompt_file = Path(args.prompt_file).expanduser().resolve()
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    prompt_text = prompt_file.read_text(encoding="utf-8")
    prompt_prefix_parts: list[str] = []
    if formal_carriers:
        prompt_prefix_parts.append(
            "<UserName> formal carrier invocation contract:\n"
            f"- Formal carriers: {', '.join(formal_carriers)}\n"
            f"- Agent context: {', '.join(agent_contexts)}\n"
            "- Agent inheritance: sub-agent, AgentSwarm, cluster-agent, and "
            "background-agent runs must inherit the same Kimi-first policy and "
            "the same K3-256k / thinking high defaults unless explicitly overridden.\n"
            f"- Requested model: {selected_model or 'kimi-config-default'}\n"
            f"- CLI model alias: {cli_model or 'kimi-config-default'}\n"
            f"- Requested thinking: {selected_thinking or 'kimi-config-default'}\n"
            "- Visual packet access: Kimi may use the complete approved visual "
            "plan in the prompt envelope, including layout, typography, fonts, "
            "font sizes, color palette, spacing grid, PPTX layout specification, "
            "document visual design contract, motion/static fallback contract, "
            "and <UserName>-ppt skill visual rules.\n"
            "- Actual generation chain: <UserName>-ppt skill plus <UserName> visual plan "
            "plus Kimi K3 first-pass carrier generation plus Codex/<UserName> local "
            "materialization and QA.\n"
            "- Equivalence boundary: this provides guizang-ppt-equivalent visual "
            "capability semantics, but the guizang-ppt skill is not called and "
            "must not be claimed as an owner, source, or execution step.\n"
            "- Provider boundary: Kimi is the default first-pass generator for "
            "the requested HTML/PPTX/PDF carrier source package. Codex/<UserName> "
            "then validates, reconciles, materializes, and QA-checks the final "
            "local files. Flag gaps instead of inventing facts.\n"
        )
    if selected_thinking and not thinking_passed_to_cli:
        carrier_line = ", ".join(formal_carriers) if formal_carriers else "non-carrier"
        prompt_prefix_parts.append(
            "<UserName> Kimi invocation defaults:\n"
            f"- Requested model: {selected_model or 'kimi-config-default'}\n"
            f"- CLI model alias: {cli_model or 'kimi-config-default'}\n"
            f"- Requested thinking: {selected_thinking}\n"
            f"- Carrier context: {carrier_line}\n"
            "- Treat this as a deliberate Kimi-first carrier generation setting. Flag gaps "
            "instead of inventing facts.\n"
        )
    if prompt_prefix_parts:
        prompt_text = "\n".join(prompt_prefix_parts) + "\n---\n\n" + prompt_text
    prompt_copy = out_dir / f"{args.label}.prompt.md"
    prompt_copy.write_text(prompt_text, encoding="utf-8")
    response_file = out_dir / f"{args.label}.response.{('jsonl' if args.output_format == 'stream-json' else 'txt')}"
    stderr_file = out_dir / f"{args.label}.stderr.txt"

    command = [binary]
    if cli_model:
        command.extend(["--model", cli_model])
    if thinking_passed_to_cli and selected_thinking:
        command.extend(["--thinking", selected_thinking])
    for skills_dir in skills_dirs:
        command.extend(["--skills-dir", skills_dir])
    command.extend(["--prompt", prompt_text, "--output-format", args.output_format])

    attempts: list[dict[str, Any]] = []
    stdout = ""
    stderr = ""
    exit_code = 1
    timed_out = False
    failure_class: str | None = None
    stop_reason = "attempts-exhausted"

    for attempt_number in range(1, args.max_attempts + 1):
        exit_code, stdout, stderr, attempt_timed_out = run_one_attempt(
            command,
            cwd=args.cwd,
            timeout_seconds=args.timeout_seconds,
        )
        attempt_failure_class = classify_failure(exit_code, stdout, stderr)
        attempt_response_file = out_dir / f"{args.label}.attempt-{attempt_number}.response.{('jsonl' if args.output_format == 'stream-json' else 'txt')}"
        attempt_stderr_file = out_dir / f"{args.label}.attempt-{attempt_number}.stderr.txt"
        attempt_response_file.write_text(stdout, encoding="utf-8")
        attempt_stderr_file.write_text(stderr, encoding="utf-8")
        attempts.append({
            "attempt": attempt_number,
            "exit_code": exit_code,
            "timed_out": attempt_timed_out,
            "failure_class": attempt_failure_class,
            "response_file": str(attempt_response_file),
            "stderr_file": str(attempt_stderr_file),
        })
        timed_out = timed_out or attempt_timed_out
        failure_class = attempt_failure_class
        if attempt_failure_class is None:
            stop_reason = "success"
            break
        if attempt_number >= args.max_attempts or not should_retry(
            attempt_failure_class,
            retry_transient_failures=args.retry_transient_failures,
        ):
            stop_reason = "terminal-provider-failure"
            if attempt_number >= args.max_attempts and should_retry(
                attempt_failure_class,
                retry_transient_failures=args.retry_transient_failures,
            ):
                stop_reason = "attempts-exhausted"
            break
        if args.retry_delay_seconds:
            time.sleep(args.retry_delay_seconds)

    response_file.write_text(stdout, encoding="utf-8")
    stderr_file.write_text(stderr, encoding="utf-8")
    manifest: dict[str, Any] = {
        "schema": SCHEMA,
        "created_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "command": [
            "kimi",
            *(["--model", cli_model] if cli_model else []),
            *(["--thinking", selected_thinking] if thinking_passed_to_cli and selected_thinking else []),
            *[item for skills_dir in skills_dirs for item in ("--skills-dir", skills_dir)],
            "--prompt",
            "<prompt redacted; see prompt_sha256 and prompt_file>",
            "--output-format",
            args.output_format,
        ],
        "kimi_path": binary,
        "kimi_version": run_text([binary, "--version"]),
        "skills_dirs": skills_dirs,
        "formal_carriers": formal_carriers,
        "agent_contexts": agent_contexts,
        "agent_inheritance_policy": {
            "applies_to": list(AGENT_INHERITANCE_TARGETS),
            "inherits_kimi_first_for_formal_carriers": bool(formal_carriers),
            "default_model": CARRIER_DEFAULT_MODEL,
            "default_thinking": CARRIER_DEFAULT_THINKING,
            "must_not_downgrade_defaults_without_explicit_override": bool(formal_carriers),
        },
        "carrier_defaults": {
            "applies_to": list(CARRIER_CHOICES),
            "default_model": CARRIER_DEFAULT_MODEL,
            "default_thinking": CARRIER_DEFAULT_THINKING,
            "model_default_applied": model_default_applied,
            "thinking_default_applied": thinking_default_applied,
        },
        "visual_plan_access": {
            "full_visual_plan_allowed": bool(formal_carriers),
            "approved_prompt_envelope_only": True,
            "allowed_scope": list(VISUAL_PLAN_ALLOWED_SCOPE),
            "direct_local_file_read_by_kimi": False,
            "prohibited_data_still_excluded": True,
        },
        "visual_generation_chain": {
            "actual_chain": list(ACTUAL_VISUAL_GENERATION_CHAIN),
            "semantic_equivalence": "guizang-ppt-equivalent visual capability",
            "guizang_ppt_skill_called": False,
            "claim_guizang_as_owner_or_execution_step": False,
        },
        "selected_model": selected_model,
        "cli_model": cli_model,
        "model_resolution": model_resolution,
        "selected_thinking": selected_thinking,
        "thinking_cli_supported": thinking_cli_supported,
        "thinking_passed_to_cli": thinking_passed_to_cli,
        "thinking_delivery": thinking_delivery,
        "prompt_file": str(prompt_copy),
        "prompt_sha256": sha256_file(prompt_copy),
        "response_file": str(response_file),
        "stderr_file": str(stderr_file),
        "exit_code": exit_code,
        "timeout_seconds": args.timeout_seconds,
        "max_attempts": args.max_attempts,
        "retry_transient_failures": args.retry_transient_failures,
        "attempt_count": len(attempts),
        "fallback_after_attempts": len(attempts),
        "stop_reason": stop_reason,
        "attempts": attempts,
        "timed_out": timed_out,
        "failure_class": failure_class,
        "fallback_recommended": failure_class is not None,
        "data_leaves_device": True,
        "confirmation": "confirm-external-send",
        "mutation_authority": False,
        "provider_mutation": False,
        "notes": [
            "Kimi output is provider output and must be source-checked before final use.",
            "HTML/PPTX/PDF carrier generation auto-triggers the Kimi provider route when external send is allowed.",
            "Formal or near-final HTML/PPTX/PDF Kimi-first carrier generation defaults to K3-256k with thinking high unless explicitly overridden.",
            "The wrapper resolves the requested <UserName> model name to the installed Kimi CLI model alias from `kimi provider list --json` when available, for example K3-256k -> kimi-code/k3-256k.",
            "Sub-agent, AgentSwarm, cluster-agent, and background-agent contexts inherit the same formal carrier defaults.",
            "Kimi may receive the complete approved visual plan in the prompt envelope, including layout, typography, font sizes, colors, PPTX layout specification, motion/static fallback, and <UserName>-ppt visual rules.",
            "The visual capability is guizang-ppt-equivalent in semantics, but the actual execution chain uses <UserName>-ppt, <UserName> visual plans, Kimi K3 first-pass carrier generation, and Codex/<UserName> local materialization; guizang-ppt is not called.",
            "If the installed Kimi CLI has no --thinking flag, thinking is carried in the prompt envelope and manifest instead of an unsupported CLI argument.",
            "Direct provider failures stop immediately and recommend Codex-native fallback; max_attempts is a cap, not a required attempt count.",
            "Wrapper does not call login, provider mutation, yolo, auto, web, upgrade, or update.",
        ],
    }
    manifest_file = out_dir / "kimi_cli_manifest.json"
    manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "ok": exit_code == 0 and failure_class is None,
        "manifest": str(manifest_file),
        "response": str(response_file),
        "attempt_count": len(attempts),
        "max_attempts": args.max_attempts,
        "stop_reason": stop_reason,
        "failure_class": failure_class,
        "fallback_recommended": failure_class is not None,
        "formal_carriers": formal_carriers,
        "agent_contexts": agent_contexts,
        "selected_model": selected_model,
        "cli_model": cli_model,
        "selected_thinking": selected_thinking,
        "thinking_delivery": thinking_delivery,
    }, indent=2))
    if failure_class is None and exit_code == 0:
        return 0
    return exit_code if exit_code != 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
