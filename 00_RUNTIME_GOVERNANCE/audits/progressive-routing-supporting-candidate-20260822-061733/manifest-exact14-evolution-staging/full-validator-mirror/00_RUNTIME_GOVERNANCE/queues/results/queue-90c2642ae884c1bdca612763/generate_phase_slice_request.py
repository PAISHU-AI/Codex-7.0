import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260726-memory-union-content-file-design.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
OUT_DIR = Path(__file__).parent

def load(path):
    spec = importlib.util.spec_from_file_location("queue_engine", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

finding_id = sys.argv[1]
engine = load(ENGINE_PATH)
queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
parent = queue["tasks"][f"REMEDIATE-FINDING-{finding_id}"]["definition"]["finding_binding"]
portable_prefix = str(ROOT / "portable-runtime/.codex/memories") + "/"
portable = [target for target in parent["target_realpaths"] if target.startswith(portable_prefix)]
external = [target for target in parent["target_realpaths"] if target not in portable]
slices = []
if portable:
    slices.append({"phase": "A3", "user_action_class": "A1", "target_realpaths": portable})
if external:
    slices.append({"phase": "A4", "user_action_class": "A2", "target_realpaths": external})
request = {
    "schema_version": "paishu-ceo-agent/phase-slice-request-v1",
    "queue_id": queue["queue_id"],
    "parent_finding_id": finding_id,
    "parent_binding_digest": engine.parent_finding_binding_digest(parent),
    "plan_digest": queue["plan_digest"],
    "target_bindings_digest": queue["target_bindings_digest"],
    "binding_revision": queue["revision"],
    "engine_sha256": engine.engine_sha256(),
    "creator": "paishu-ceo-agent",
    "rationale": "Partition the frozen parent targets into non-overlapping Portable A3 and external A4 execution slices.",
    "issued_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
    "remediation_authority": False,
    "sensitive_data_included": False,
    "raw_session_content_included": False,
    "slices": slices,
}
(OUT_DIR / f"PHASE-SLICE-{finding_id}.json").write_text(json.dumps(request, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
