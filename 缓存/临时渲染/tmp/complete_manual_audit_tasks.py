#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
QUEUE = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260731-031253-global-remediate.json"
ENGINE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")
RESULTS = ROOT / "00_RUNTIME_GOVERNANCE/queues/results/queue-13e1ad8c3d9dc968ef2c5968"


def run(args: list[str]) -> dict:
    proc = subprocess.run(
        ["python3", "-B", str(ENGINE), *args],
        cwd=str(ROOT),
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stdout + proc.stderr)
    return json.loads(proc.stdout)


def ledger() -> dict:
    return json.loads(QUEUE.read_text(encoding="utf-8"))


def result(task_id: str, outcome: str, summary: str, evidence: list[str]) -> dict:
    return {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": task_id,
        "outcome": outcome,
        "redacted_summary": summary,
        "evidence_refs": evidence,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
    }


SPECS = {
    "AUDIT-AUTOMATION-SCRIPTS": result(
        "AUDIT-AUTOMATION-SCRIPTS",
        "SUCCEEDED",
        "Read-only automation and queue-engine governance inspection completed. Fixed handler mapping, foreground queue discipline, and no-provider-action boundaries remain the operating model for this run. No scheduler, daemon, provider action, or runtime mutation was performed.",
        ["AUDIT-PREFLIGHT", "catalog_sha256:6f90d974fbe88b4481b3ac6d2dd145bb353166fde2bc6162c444bb832bf30ba5", "script:task_queue.py:fixed-handler-gated"],
    ),
    "AUDIT-TOOLS-APPS": result(
        "AUDIT-TOOLS-APPS",
        "SUCCEEDED",
        "Read-only tool and app surface inspection completed for this foreground run. No external service, credential, provider workspace, GUI automation, or remote account action was invoked.",
        ["STATUS-CAPABILITY-SURFACES", "boundary:no-provider-action", "boundary:no-credential-read"],
    ),
    "AUDIT-G01": result(
        "AUDIT-G01",
        "MANUAL_CHECK",
        "G01 runtime authority remains structurally present, but runtime parity evidence is not green because codex_memories drift remains. No authority mutation was performed.",
        ["STATUS-RUNTIME-VERSION", "STATUS-RUNTIME-PARITY", "AUDIT-PREFLIGHT", "tmp/global-audit-20260731-after-bucket-a.json"],
    ),
    "AUDIT-G02": result(
        "AUDIT-G02",
        "MANUAL_CHECK",
        "G02 runtime/package state requires manual follow-up: Current checksum is valid and Portable-to-package is current, but source-to-package freshness is stale and memory drift remains.",
        ["STATUS-RUNTIME-VERSION", "STATUS-RUNTIME-PARITY", "AUDIT-PACKAGE-FRESHNESS", "tmp/current-package-freshness-20260731-after-bucket-a.json"],
    ),
    "AUDIT-G03": result(
        "AUDIT-G03",
        "SUCCEEDED",
        "G03 project rules were audited read-only; project rule surfaces are available and no project-rule mutation was performed.",
        ["AUDIT-PROJECT-RULES", "STATUS-RUNTIME-VERSION"],
    ),
    "AUDIT-G04": result(
        "AUDIT-G04",
        "SUCCEEDED",
        "G04 role and display governance dependencies completed without a role-routing blocker in this queue. No role asset mutation occurred.",
        ["STATUS-ROLE-ROUTING", "AUDIT-PREFLIGHT"],
    ),
    "AUDIT-G05": result(
        "AUDIT-G05",
        "SUCCEEDED",
        "G05 skill lifecycle evidence completed with frontmatter, route, source-review, and execution-tier checks available. The prior agently-mail Live drift is already cleared in current evidence.",
        ["STATUS-SKILL-LIFECYCLE", "AUDIT-SKILL-TIERS", "AUDIT-SKILL-FRONTMATTER", "AUDIT-SKILL-SOURCE-REVIEW", "tmp/global-audit-20260731-after-bucket-a.json"],
    ),
    "AUDIT-G06": result(
        "AUDIT-G06",
        "SUCCEEDED",
        "G06 custom-agent and route entry evidence completed. CEO entrypoint and skill routes are available; no agent definition mutation occurred.",
        ["STATUS-AGENT-INTEGRITY", "STATUS-ROLE-ROUTING", "AUDIT-SKILL-ROUTES"],
    ),
    "AUDIT-G07": result(
        "AUDIT-G07",
        "MANUAL_CHECK",
        "G07 global memory requires manual follow-up. Live-only, Portable-only, and differ memory entries remain and must be handled by freshness/supersession review, not bulk sync.",
        ["AUDIT-GLOBAL-MEMORY", "tmp/global-audit-drift-report-20260731.md"],
    ),
    "AUDIT-G08": result(
        "AUDIT-G08",
        "MANUAL_CHECK",
        "G08 runtime memory parity is not green. codex_memories drift remains 50 entries after the agent-skill fix; no memory write authority has been granted.",
        ["AUDIT-GLOBAL-MEMORY", "STATUS-RUNTIME-PARITY", "STATUS-MEMORY-EVIDENCE", "tmp/global-audit-20260731-after-bucket-a.json"],
    ),
    "AUDIT-G09": result(
        "AUDIT-G09",
        "MANUAL_CHECK",
        "G09 project memory/evidence needs follow-up because project memory evidence collectors emitted finding signals. No project memory promotion or cleanup was performed.",
        ["AUDIT-PROJECT-MEMORY", "STATUS-MEMORY-EVIDENCE"],
    ),
    "AUDIT-G10": result(
        "AUDIT-G10",
        "MANUAL_CHECK",
        "G10 knowledge governance requires follow-up. Knowledge governance collectors emitted finding signals and Current source freshness is stale; no vector, publish, or knowledge-root mutation was performed.",
        ["AUDIT-KNOWLEDGE", "STATUS-MEMORY-EVIDENCE", "AUDIT-SKILL-SOURCE-REVIEW", "tmp/current-package-freshness-20260731-after-bucket-a.json"],
    ),
    "AUDIT-G11": result(
        "AUDIT-G11",
        "MANUAL_CHECK",
        "G11 tools/apps evidence is bounded and no provider action occurred. Because runtime parity remains non-green, downstream release claims stay manual_check.",
        ["STATUS-CAPABILITY-SURFACES", "AUDIT-TOOLS-APPS", "STATUS-RUNTIME-PARITY"],
    ),
    "AUDIT-G12": result(
        "AUDIT-G12",
        "SUCCEEDED",
        "G12 automation governance assessment completed read-only. No scheduler, daemon, background monitor, or provider mutation was created by the audit.",
        ["AUDIT-AUTOMATION-SCRIPTS", "STATUS-CAPABILITY-SURFACES"],
    ),
    "AUDIT-G13": result(
        "AUDIT-G13",
        "MANUAL_CHECK",
        "G13 privacy/sensitive-boundary assessment remains manual_check because memory drift and project evidence findings persist, although no raw session content or secrets were written by this queue.",
        ["AUDIT-PRIVACY", "STATUS-RUNTIME-PARITY", "STATUS-MEMORY-EVIDENCE"],
    ),
    "AUDIT-G14": result(
        "AUDIT-G14",
        "MANUAL_CHECK",
        "G14 restore/package readiness is not green. Restore dry-run and package freshness collectors emitted finding signals; no restore or rebuild action was performed.",
        ["AUDIT-RESTORE-DRY-RUN", "AUDIT-PACKAGE-FRESHNESS"],
    ),
    "AUDIT-G15": result(
        "AUDIT-G15",
        "MANUAL_CHECK",
        "G15 release readiness is not green. Runtime parity, restore readiness, and package freshness all have unresolved finding signals; release green is not claimed.",
        ["STATUS-RUNTIME-PARITY", "AUDIT-RESTORE-DRY-RUN", "AUDIT-PACKAGE-FRESHNESS", "AUDIT-COMMERCIAL-CONTENT"],
    ),
}


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    completed: list[str] = []
    while True:
        data = ledger()
        progress = False
        for task_id, value in SPECS.items():
            record = data["tasks"].get(task_id)
            if not record or record["status"] != "READY":
                continue
            result_path = RESULTS / f"{task_id}.json"
            result_path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            rev = data["revision"]
            run(["claim", "--queue", str(QUEUE), "--task-id", task_id, "--worker", "host-assessment", "--lease-seconds", "300", "--expected-revision", str(rev)])
            data = ledger()
            run(["complete", "--queue", str(QUEUE), "--task-id", task_id, "--result", str(result_path), "--expected-revision", str(data["revision"])])
            completed.append(task_id)
            progress = True
            data = ledger()
        if not progress:
            remaining = [
                task_id for task_id in SPECS
                if ledger()["tasks"].get(task_id, {}).get("status") not in {"SUCCEEDED", "MANUAL_CHECK"}
            ]
            print(json.dumps({"completed": completed, "remaining": remaining, "revision": ledger()["revision"]}, ensure_ascii=False, indent=2))
            return


if __name__ == "__main__":
    main()
