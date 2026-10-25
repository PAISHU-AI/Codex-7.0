import importlib.util
import json
from pathlib import Path

ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
QUEUE = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260726-memory-union-content-file-design.json"
ENGINE = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
UNION = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py"
OUTPUT = Path(__file__).with_name("REMEDIATE-TARGET-BINDINGS.json")

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

tq = load("queue_engine", ENGINE)
dmu = load("memory_union", UNION)
queue = json.loads(QUEUE.read_text(encoding="utf-8"))
portable_root = ROOT / "portable-runtime/.codex/memories"
live_root = Path("/Users/hinchamtsang/.codex/memories")
portable = dmu.inventory(portable_root)
live = dmu.inventory(live_root)
portable_targets = []
live_targets = []
for relative in sorted(set(portable) | set(live)):
    if portable.get(relative) == live.get(relative):
        continue
    if relative in live and relative not in portable:
        portable_targets.append((portable_root / relative).resolve(strict=False))
    else:
        live_targets.append((live_root / relative).resolve(strict=False))

memory_targets = [str(path) for path in portable_targets + live_targets]
memory_hashes = {str(path): tq.sha256_path(path) for path in portable_targets + live_targets}
skill_target = Path("/Users/hinchamtsang/.codex/skills/paishu-content-file-design")
payload = {
    "schema_version": "paishu-ceo-agent/task-result-v1",
    "task_id": "REMEDIATE-TARGET-BINDINGS",
    "outcome": "SUCCEEDED",
    "redacted_summary": "Frozen exact targets: 7 Portable memory promotions, 17 Live memory mirrors, and 1 Live content-file-design Skill mirror; Current targets remain reserved for their dedicated A4 build gate.",
    "evidence_refs": ["EV-G08-DIFFERENCE-24-20260726", "EV-G15-DELIVERABILITY-20260726"],
    "sensitive_data_included": False,
    "raw_session_content_included": False,
    "runtime_mutation": False,
    "finding_bindings": [
        {
            "finding_id": "G08-DURABLE-MEMORY-UNION-24",
            "target_realpaths": memory_targets,
            "current_pre_hashes": memory_hashes,
            "compensation_scope": "atomic per-file copy with rollback; no deletion",
        },
        {
            "finding_id": "G15-CONTENT-FILE-DESIGN-LIVE-CURRENT",
            "target_realpaths": [str(skill_target)],
            "current_pre_hashes": {str(skill_target): tq.sha256_path(skill_target)},
            "compensation_scope": "atomic directory mirror only after exact A4 approval; Current remains separately gated",
        },
    ],
}
if len(portable_targets) != 7 or len(live_targets) != 17 or len(memory_targets) != 24:
    raise SystemExit("unexpected memory target classification")
OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
