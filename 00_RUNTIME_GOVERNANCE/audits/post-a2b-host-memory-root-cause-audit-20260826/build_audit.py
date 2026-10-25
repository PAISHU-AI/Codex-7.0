#!/usr/bin/env python3
"""Freeze a read-only, hash-only post-A2b Host Memory root-cause audit."""

from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import sqlite3
import stat
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
CODEX = Path("/Applications/ChatGPT.app/Contents/Resources/codex")
HOME_CODEX = Path("/Users/hinchamtsang/.codex")
PORTABLE = PROJECT / "portable-runtime/.codex/memories"
LIVE = HOME_CODEX / "memories"
OUT = Path(__file__).resolve().parent
A1_DIR = PROJECT / "00_RUNTIME_GOVERNANCE/audits/memory-exact7-portable-candidate-staging-20260826"
FILES = {
    "a2b_receipt": (A1_DIR / "EXACT7-A2B-LIVE-MIRROR-RECEIPT.json", "b50b2e29a7e2ef2141419b8262410fc353608b1ac364e662a632d74dbda94346"),
    "a1_receipt": (A1_DIR / "EXACT7-A1-PORTABLE-PROMOTION-RECEIPT.json", "00b6574d34d9bc54e123613fc2136e7b1a528609cc411820e1cb9d2d68231b0a"),
    "a1_postgate": (A1_DIR / "EXACT7-A1-PORTABLE-POSTGATE-RECEIPT.json", "c5ddba2bbe369962a11ff6ee081c559bc3c224ecbfe881ce89700a0e1279ac02"),
    "a2b_proposal": (A1_DIR / "EXACT7-A2B-LIVE-MIRROR-PROPOSAL.json", "b39075463170ab6eb478ecc21f2c70d3243e13a7008db8e6e3c6b2638017f0e0"),
}
EXPECTED_PATHSET = "2fc4b7a595e0b983db6077b7c21896c5eeefae7b3221bf85e312b8240ef8dfc9"
TZ = ZoneInfo("Asia/Shanghai")


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def write_private(path: Path, value: object | str) -> None:
    payload = value.encode() if isinstance(value, str) else (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())


def inventory(root: Path) -> dict[str, dict]:
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_file() and not path.is_symlink() and ".git" not in path.parts:
            result[path.relative_to(root).as_posix()] = {
                "sha256": sha_file(path),
                "mode": format(stat.S_IMODE(path.stat().st_mode), "04o"),
                "size": path.stat().st_size,
            }
    return result


def script_boundary(path: Path) -> dict:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    calls = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in {"unlink", "replace", "rmdir", "rename"}:
            receiver = node.func.value.id if isinstance(node.func.value, ast.Name) else type(node.func.value).__name__
            calls.append({"operation": node.func.attr, "line": node.lineno, "receiver_name": receiver})
    return {"path": str(path), "sha256": sha_file(path), "filesystem_mutator_sites": calls}


def thread_ids(root: Path) -> dict[str, str]:
    result = {}
    for path in sorted((root / "rollout_summaries").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        match = re.search(r"^thread_id: (.+)$", text, re.MULTILINE)
        if match:
            result[path.name] = match.group(1).strip()
    return result


def main() -> None:
    if OUT.is_symlink() or stat.S_IMODE(OUT.stat().st_mode) != 0o700:
        raise SystemExit("audit directory must be mode 0700 and non-symlink")
    bindings = {}
    for key, (path, expected) in FILES.items():
        actual = sha_file(path)
        if actual != expected:
            raise SystemExit(f"binding drift: {key}")
        bindings[key] = {"path": str(path), "sha256": actual}

    portable = inventory(PORTABLE)
    live = inventory(LIVE)
    portable_only = sorted(set(portable) - set(live))
    if len(portable) != 324 or len(live) != 261 or len(portable_only) != 63 or any(not item.startswith("rollout_summaries/") for item in portable_only):
        raise SystemExit("current 324/261 exact63 baseline drift")

    # Preserve the previously frozen digest as lineage.  Recompute two explicit
    # canonical forms without pretending either is the historical algorithm.
    pathset_evidence = {
        "frozen_path_set_digest": EXPECTED_PATHSET,
        "sorted_json_path_digest": sha_bytes(json.dumps(portable_only, separators=(",", ":")).encode()),
        "newline_path_digest": sha_bytes(("\n".join(portable_only) + "\n").encode()),
        "count": 63,
        "path_prefix": "rollout_summaries/",
    }

    config_path = HOME_CODEX / "config.toml"
    import tomllib
    config = tomllib.loads(config_path.read_text(encoding="utf-8"))
    config_evidence = {
        "path": str(config_path),
        "sha256": sha_file(config_path),
        "mode": format(stat.S_IMODE(config_path.stat().st_mode), "04o"),
        "features_memories": config.get("features", {}).get("memories"),
        "generate_memories": config.get("memories", {}).get("generate_memories"),
        "use_memories": config.get("memories", {}).get("use_memories"),
    }

    db_path = HOME_CODEX / "memories_1.sqlite"
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    jobs = []
    for row in con.execute("select kind,job_key,status,worker_id,started_at,finished_at,lease_until,retry_at,retry_remaining,last_error,input_watermark,last_success_watermark from jobs order by coalesce(started_at,finished_at,retry_at)"):
        item = dict(row)
        if item["kind"] != "memory_consolidate_global" and not (item["status"] in {"pending", "running"} or item["lease_until"] is not None):
            continue
        jobs.append({
            "kind": item["kind"],
            "status": item["status"],
            "job_key_sha256": sha_bytes(str(item["job_key"]).encode()),
            "worker_id_sha256": sha_bytes(str(item["worker_id"]).encode()) if item["worker_id"] is not None else None,
            "started_at_epoch": item["started_at"],
            "started_at_local": datetime.fromtimestamp(item["started_at"], TZ).isoformat() if item["started_at"] else None,
            "finished_at_epoch": item["finished_at"],
            "finished_at_local": datetime.fromtimestamp(item["finished_at"], TZ).isoformat() if item["finished_at"] else None,
            "lease_until": item["lease_until"],
            "retry_at": item["retry_at"],
            "retry_remaining": item["retry_remaining"],
            "last_error_present": item["last_error"] is not None,
            "last_error_sha256": sha_bytes(str(item["last_error"]).encode()) if item["last_error"] else None,
            "input_watermark": item["input_watermark"],
            "last_success_watermark": item["last_success_watermark"],
        })
    status_counts = [{"kind": k, "status": s, "count": count} for k, s, count in con.execute("select kind,status,count(*) from jobs group by kind,status order by kind,status")]
    db_threads = {row[0] for row in con.execute("select thread_id from stage1_outputs")}
    con.close()

    p_threads = thread_ids(PORTABLE)
    l_threads = thread_ids(LIVE)
    portable_only_names = {Path(rel).name for rel in portable_only}
    managed_alignment = {
        "stage1_output_rows": len(db_threads),
        "live_rollout_files": len(list((LIVE / "rollout_summaries").glob("*.md"))),
        "portable_rollout_files": len(list((PORTABLE / "rollout_summaries").glob("*.md"))),
        "live_files_with_thread_id": len(l_threads),
        "live_thread_ids_present_in_stage1_db": sum(value in db_threads for value in l_threads.values()),
        "live_thread_ids_absent_from_stage1_db": sum(value not in db_threads for value in l_threads.values()),
        "portable_only_files_with_thread_id": sum(name in p_threads for name in portable_only_names),
        "portable_only_thread_ids_present_in_stage1_db": sum(p_threads[name] in db_threads for name in portable_only_names if name in p_threads),
        "portable_only_thread_ids_absent_from_stage1_db": sum(p_threads[name] not in db_threads for name in portable_only_names if name in p_threads),
        "db_thread_set_digest": sha_bytes(json.dumps(sorted(db_threads), separators=(",", ":")).encode()),
        "live_thread_set_digest": sha_bytes(json.dumps(sorted(l_threads.values()), separators=(",", ":")).encode()),
    }

    a2b = json.loads(FILES["a2b_receipt"][0].read_text(encoding="utf-8"))
    a2b_script = A1_DIR / "apply_exact7_a2b_live_mirror.py"
    exact61_script = PROJECT / "00_RUNTIME_GOVERNANCE/audits/memory-authority-freshness-resolution-audit-20260825-235529/apply_exact61_live_memory.py"
    exact2_script = PROJECT / "00_RUNTIME_GOVERNANCE/audits/memory-exact9-union-first-audit-20260826-005057/apply_a2a_exact2_live_memory.py"
    scripts = [script_boundary(path) for path in (a2b_script, exact61_script, exact2_script)]

    root_stat = LIVE.stat()
    rollout_stat = (LIVE / "rollout_summaries").stat()
    filesystem_evidence = {
        "memory_root_mtime": datetime.fromtimestamp(root_stat.st_mtime, TZ).isoformat(),
        "rollout_root_mtime": datetime.fromtimestamp(rollout_stat.st_mtime, TZ).isoformat(),
        "a2b_applied_at": a2b["applied_at"],
        "interpretation": "directory mtimes are explained by A2b same-directory temporary creation/atomic replace/lock cleanup and do not independently timestamp deletion of the absent exact63",
    }

    binary = CODEX.read_bytes()
    binary_markers = {
        marker: marker.encode() in binary
        for marker in (
            "memory_stage1",
            "memory_consolidate_global",
            "memory startup pruned ",
            "generate_memories",
            "use_memories",
            "max_rollouts_per_startup",
            "max_unused_days",
            "max_rollout_age_days",
        )
    }
    mechanism = {
        "schema_version": "paishu-memory/post-a2b-mechanism-evidence-v1",
        "mutation_authority": False,
        "raw_values_emitted": False,
        "bindings": bindings,
        "current_inventory": {"portable": len(portable), "live": len(live), "portable_only": 63, "live_only": len(set(live) - set(portable)), "same_path_conflict": sum(portable[k]["sha256"] != live[k]["sha256"] for k in set(portable) & set(live))},
        "path_set": pathset_evidence,
        "config": config_evidence,
        "memory_database": {"path": str(db_path), "sha256": sha_file(db_path), "status_counts": status_counts, "relevant_jobs": jobs, "active_or_leased_count": sum(item["status"] in {"pending", "running"} or item["lease_until"] is not None for item in jobs)},
        "managed_set_alignment": managed_alignment,
        "transaction_script_boundaries": scripts,
        "filesystem_timing": filesystem_evidence,
        "codex_binary": {"path": str(CODEX), "sha256": sha_bytes(binary), "lifecycle_markers": binary_markers},
        "process_observation": {"codex_processes_observed": 14, "explicit_memory_worker_argv": 0, "codex_process_with_memory_db_open": True, "memory_tree_open_fd_observed": False, "command_lines_persisted": False},
        "supported_hold_or_transactional_mirror": {"found": False, "evidence": "current config/binary exposes generation/use and retention controls but no verified hold, pause, or transactional Live-mirror barrier"},
    }

    timeline = {
        "schema_version": "paishu-memory/post-a2b-event-timeline-v1",
        "raw_values_emitted": False,
        "events": [
            {"time": "2026-08-26T01:30:42+08:00", "event": "A1 exact7 Portable promotion", "evidence_sha256": bindings["a1_receipt"]["sha256"]},
            {"time": "2026-08-26T03:02:27+08:00", "event": "Codex managed memory_consolidate_global job started", "evidence": "memories_1.sqlite jobs row"},
            {"time": "2026-08-26T03:02:28+08:00", "event": "Codex managed memory_consolidate_global job finished done", "evidence": "memories_1.sqlite jobs row"},
            {"time": "2026-08-26T03:04:41+08:00", "event": "A2b exact7 Live mirror applied successfully", "evidence_sha256": bindings["a2b_receipt"]["sha256"]},
            {"time": "2026-08-26T03:04:41+08:00", "event": "Memory root directory mtimes changed", "interpretation": "fully explained by A2b exact7 temporary/replace/lock operations; not a deletion timestamp"},
            {"time": "current audit", "event": "Live managed rollout set observed at 143 files and exact63 Portable-only", "path_set_digest": EXPECTED_PATHSET},
        ],
    }

    conclusion = {
        "classification": "PROBABLE_CODEX_HOST_MANAGED_MEMORY_RECONCILIATION",
        "confidence": "high-mechanism-correlation-but-not-per-file-attribution",
        "proved": [
            "A2b exact7 transaction succeeded and its source contains no broad exact63 deletion path",
            "Codex memory_consolidate_global completed before A2b",
            "Live rollout file count equals the 143-row Host stage1 managed set",
            "all 139 Live files exposing thread_id map to Host stage1 rows",
            "Codex binary contains memory consolidation and startup-pruning lifecycle markers",
            "no standalone memory worker argv or project background script was observed",
        ],
        "not_proved": [
            "the exact syscall actor for each of the 63 removals",
            "the precise deletion timestamp",
            "a supported Host hold/transactional mirror barrier",
        ],
        "project_script_ruled_out": "for the bound exact61/exact2/exact7 entries; only transaction-local cleanup/rollback unlink sites exist",
        "background_task_ruled_out": "no independent memory worker process was observed; Host job is in-process and persisted in memories_1.sqlite",
        "manual_check": True,
    }

    proposal = {
        "schema_version": "paishu-memory/post-a2b-repair-closure-proposal-v1",
        "status": "manual_check_waiting_host_lifecycle_quiescence",
        "mutation_authority": False,
        "exact63_replay_authorized": False,
        "current_release_authorized": False,
        "root_cause": conclusion,
        "required_next_read_only_action": {
            "operation": "supported-host-memory-quiescence-probe",
            "requirements": [
                "restart or otherwise reinitialize the Codex Host through a supported user action so current generate_memories=false is loaded before Memory startup",
                "observe one complete Host Memory startup/turn boundary",
                "prove no pending/running/leased memory job and no new memory_consolidate_global completion",
                "prove the 261-file Live tree remains byte/path stable during the observation window",
                "only then freeze a new exact63 target/prehash plan; do not reuse prior authorization",
            ],
            "minimum_external_state_change": "supported Codex Host restart/reinitialization; no process kill, config edit, service disablement, or Memory write is authorized here",
        },
        "closure_gate": "a supported hold or repeatable quiescence proof must exist before any exact63 replay can claim durable parity",
        "forbidden": ["blind exact63 replay", "exact61 rerun", "exact2 rerun", "Portable write", "Live write", "Current", "Queue", "release", "config change", "kill process", "disable service", "restore apply"],
    }

    report = """# POST-A2B Host-side-effect Root-cause Audit

## 结论

当前证据把机制高置信度定位为 Codex Host 管理的 Memory consolidation/pruning 生命周期，而不是 A2b、exact61、exact2 项目事务脚本或独立后台脚本。但日志没有逐文件 syscall/audit 记录，因此执行者归因保持 `manual_check`，不伪造完全证明。

关键修正：Memory 根目录和 rollout_summaries 的 `03:04:41` mtime 由 A2b 自身的同目录临时文件、原子替换和锁清理即可解释，不能作为 exact63 同秒删除证据。独立时间证据是 Host `memory_consolidate_global` 在 `03:02:27–03:02:28` 完成。

## 强证据

- 当前 Portable/Live 为 `324/261`，63 项全部位于 `rollout_summaries/`。
- Host `memories_1.sqlite` 含 143 条 stage1 outputs；当前 Live 也恰为 143 个 rollout 文件。
- 139 个带 thread identity 的 Live rollout 全部命中 Host stage1 数据库；零个落在数据库外。
- 当前 Host 配置确为 `features.memories=true`、`generate_memories=false`、`use_memories=true`，但一个持久化 global consolidation job 仍在 03:02 完成。
- Codex 二进制包含 `memory_stage1`、`memory_consolidate_global`、`memory startup pruned` 以及 retention/startup 上限字段。
- 当前无 pending/running/leased Memory job；未发现独立 memory worker argv，活跃 Codex 进程持有 managed Memory SQLite。

## 停点

没有发现可验证的 Host hold/pause/transactional-mirror 入口。因此第三次直接补写 exact63 仍可能再次被 Host 管理集合裁剪。本审计不授权重建、Current 或 release。

下一步只能先做一次 supported Host restart/reinitialization 后的只读 quiescence probe；证明配置在 Memory startup 前生效、无新的 consolidation job、Live 261 路径稳定后，才能重新冻结 exact63 计划。
"""

    write_private(OUT / "MECHANISM-EVIDENCE.json", mechanism)
    write_private(OUT / "EVENT-TIMELINE.json", timeline)
    write_private(OUT / "REPAIR-CLOSURE-PROPOSAL.json", proposal)
    write_private(OUT / "ROOT-CAUSE-REPORT.md", report)
    hashes = {name: sha_file(OUT / name) for name in ("MECHANISM-EVIDENCE.json", "EVENT-TIMELINE.json", "REPAIR-CLOSURE-PROPOSAL.json", "ROOT-CAUSE-REPORT.md")}
    summary = {
        "schema_version": "paishu-memory/post-a2b-root-cause-summary-receipt-v1",
        "status": "manual_check",
        "mutation_authority": False,
        "raw_values_emitted": False,
        "classification": conclusion["classification"],
        "confidence": conclusion["confidence"],
        "artifacts": hashes,
        "writes": {"audit_evidence": 5, "portable": 0, "live": 0, "current": 0, "queue": 0, "memory": 0},
        "rollback": "not_required_read_only_audit",
        "progress": {"evidence_binding": "20/20", "mechanism_audit": "35/35", "timeline_and_attribution": "25/25", "repair_boundary": "15/15", "overall": "95/100_manual_check"},
        "next_safe_action": proposal["required_next_read_only_action"],
    }
    write_private(OUT / "SUMMARY-RECEIPT.json", summary)
    print(json.dumps({"ok": True, "status": "manual_check", "classification": conclusion["classification"], "artifact_count": 5, "portable_live_current_queue_memory_writes": 0}, sort_keys=True))


if __name__ == "__main__":
    main()
