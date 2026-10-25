#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[2]
MEMORY_ROOT = PROJECT / "portable-runtime/.codex/memories"
ROLLOUT_ROOT = MEMORY_ROOT / "rollout_summaries"
OUTPUT_ROOT = PROJECT / "00_RUNTIME_GOVERNANCE/remediation/same-session-memory-fusion-review-20260822"
REPORT = OUTPUT_ROOT / "FROZEN-REVIEW.json"
CANDIDATES = OUTPUT_ROOT / "FUSED-CANDIDATES.md"
GROUP_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}-[^-]+)-")


DECISIONS = {
    "2026-07-02T16-41-00-mo5O": {
        "classification": "distinct_tasks_shared_preference_only",
        "reason": "Four different Skill install/create and migration-boundary tasks share one portable-source-first preference, but their products and factual outcomes are distinct.",
    },
    "2026-07-06T03-35-43-J9u1": {
        "primary": "2026-07-06T03-35-43-J9u1-ip_agent_web_prototype_content_standard_and_guanghe_source_l.md",
        "reason": "The later verified summary expands the same prototype work with content-authority correction and source lookup, and corrects the prototype outcome to partial.",
        "facts": ["Keep the later partial status for the public prototype.", "Preserve the earlier UI interaction-debug evidence as a distinct partial subtask.", "Preserve the later content-file authority correction and lookup-only deletion boundary."],
    },
    "2026-07-17T04-03-34-DxWT": {
        "primary": "2026-07-17T04-03-34-DxWT-multimodal_prompt_to_skill_primary_support_routing.md",
        "reason": "The later archived summary covers the same technical calibration and Skill compilation while adding the final primary/support routing boundary.",
        "facts": ["Retain the multimodal technical-calibration result.", "Retain the compiled multimodal-architecture-analyst capability.", "Use the later primary/support routing contract as current."],
    },
    "2026-07-17T06-31-48-tIxx": {
        "primary": "2026-07-17T06-31-48-tIxx-paishu_global_runtime_audit_remediation_package_closure.md",
        "reason": "The later archived summary is the current truth for the same G01-G15 remediation and keeps unresolved manual gates explicit.",
        "facts": ["Preserve the four-package rebuild and remediation details from the earlier summary.", "Use the later partial closure status and manual-gate boundary.", "Do not convert historical partial audit evidence into a full pass."],
    },
    "2026-07-18T09-12-13-Jrip": {
        "primary": "2026-07-18T09-12-13-Jrip-paishu_ceo_agent_unique_entry_runtime_governance_release.md",
        "reason": "The later archived summary covers the same CEO Agent release and adds the current runtime-activation caveat.",
        "facts": ["Retain CEO sole-entry architecture and Portable/Live release facts.", "Retain the detailed build and validation evidence from the earlier summary.", "Use the later partial activation caveat rather than unconditional completion."],
    },
    "2026-07-18T15-25-21-0FRv": {
        "primary": "2026-07-18T15-25-21-0FRv-pai_zong_nb_selective_skill_fusion_release.md",
        "reason": "The later archived summary covers the same 364-item selective intake and adds final Portable/Live/Current acceptance.",
        "facts": ["Retain selective rather than wholesale intake.", "Preserve the earlier intake mechanics and source-review constraints.", "Use the later release and parity facts as current for that run."],
    },
    "2026-07-20T13-39-45-vnln": {
        "primary": "2026-07-20T13-39-45-vnln-content_production_upgrade_and_portable_a3_promotion.md",
        "reason": "The later archived summary covers the same content-system upgrade and Portable-only promotion and adds the user's no-further-action checkpoint.",
        "facts": ["Keep the content-production upgrade partial.", "Keep the Portable-only promotion success and its restricted authority.", "Preserve the later checkpoint that no additional action was then required."],
    },
    "2026-07-21T08-01-56-rVrv": {
        "primary": "2026-07-21T08-01-56-rVrv-token_rank_archive_coverage_and_accuracy_audit.md",
        "reason": "The much later archived summary consolidates installation, overwrite repair, localhost recovery, and the later 30-day accuracy audit without claiming certainty.",
        "facts": ["Retain successful Token Rank install and archive-overwrite repair.", "Retain localhost recovery history but keep the latest partial endpoint state.", "Use uncertain rather than precise for the 30-day accuracy conclusion."],
    },
    "2026-07-22T05-03-02-vWtu": {
        "primary": "2026-07-22T05-03-02-vWtu-paishu_____________c.md",
        "reason": "The later summary continues the same business-methodology corpus into a C-side solution while retaining a partial source-cleaning boundary.",
        "facts": ["Retain the earlier vector publication and business-strategy-commander linkage.", "Retain the later C-side solution report and audience clarification.", "Use the later partial status for source-material cleaning."],
    },
    "2026-07-22T09-07-03-Vprb": {
        "primary": "2026-07-22T09-07-03-Vprb-paishu_personal_ip_knowledge_base_vector_sync_wechat_bio.md",
        "reason": "The later archived summary fully includes the knowledge-base/vector work and adds the approved WeChat bio deliverable.",
        "facts": ["Retain personal-IP knowledge asset creation.", "Retain paishu-global-v2 synchronization evidence.", "Add the later 115-character WeChat bio as a distinct completed deliverable."],
    },
    "2026-07-23T01-01-33-5YYU": {
        "classification": "distinct_task_stages_no_fusion",
        "reason": "The first summary records article 9 delivery; the second records a later prompt-optimization and rollback incident. They share a series but not one replaceable outcome.",
    },
    "2026-07-30T17-48-03-qe3v": {
        "primary": "2026-07-30T17-48-03-qe3v-kimi_code_reinstall_k3_ppt_single_agent.md",
        "reason": "The later summary continues the same reinstall session through K3 PPT configuration and supersedes the earlier incomplete next-step state.",
        "facts": ["Retain reinstall and verification steps.", "Use the later successful K3 PPT configuration as current.", "Keep the earlier login uncertainty only as historical troubleshooting context."],
    },
    "2026-07-31T10-29-33-SK7K": {
        "primary": "2026-07-31T10-29-33-SK7K-seedance_skill_packaging_and_next_video_script.md",
        "reason": "The later summary includes the same Skill/rule work and adds packaging plus the next video script.",
        "facts": ["Retain detailed Seedance 2.5 sound-design rules and knowledge-topic prompts.", "Keep the Papi-style Skill outcome uncertain rather than upgrading it.", "Add the later package and next-script completion."],
    },
    "2026-08-02T13-49-15-rKN1": {
        "primary": "2026-08-02T13-49-15-rKN1-kimi_first_knowledge_base_pptx_workflow.md",
        "reason": "The later archived summary verifies the PPTX sample was eventually produced, superseding the earlier not-produced checkpoint.",
        "facts": ["Use the later successful PPTX sample outcome.", "Preserve the earlier Kimi-first carrier-governance and package-update facts.", "Keep the chronology: governance landed before the final PPTX sample."],
    },
    "2026-08-05T16-41-05-gu40": {
        "primary": "2026-08-05T16-41-05-gu40-original_ppt_architecture_plus_capability_growth_ui_redesign.md",
        "reason": "The later summary is an explicit user recalibration and therefore overrides the earlier implication that the delivery was final.",
        "facts": ["Preserve the reusable result-card method as a draft method.", "Use the later partial status for the upgraded HTML/PDF/Web Deck.", "Do not claim the earlier centralized delivery as final acceptance."],
    },
    "2026-08-09T05-17-06-rRE8": {
        "primary": "2026-08-09T05-17-06-rRE8-_____agent_______word.md",
        "reason": "The later archived summary records the final formal Word delivery for the same YueZhi Audit Agent plan.",
        "facts": ["Retain the plan-generation and role-revision steps.", "Use the later successful formal Word delivery as current.", "Preserve editable-document validation details from both summaries."],
    },
    "2026-08-09T06-35-08-UIRB": {
        "primary": "2026-08-09T06-35-08-UIRB-health_industry_knowledge_base_investor_package.md",
        "reason": "The later summary consolidates the same health knowledge-base/investor work into final project closure.",
        "facts": ["Retain four-source knowledge ingestion.", "Retain investor report and AI mind-map delivery.", "Preserve the earlier raw-PDF retention/deletion boundary."],
    },
    "2026-08-09T19-11-19-nMOZ": {
        "primary": "2026-08-09T19-11-19-nMOZ-courseware_pdf_extraction_and_vector_docs_v4_correction.md",
        "reason": "The later summary corrects stale vector documentation for the same courseware integration and is the current factual checkpoint.",
        "facts": ["Retain the independent Markdown course and method-Wiki assets.", "Keep courseware integration partial where extraction evidence was incomplete.", "Use the later vector-documentation v4 correction while preserving any pending sync boundary."],
    },
    "2026-08-11T05-58-30-BpsM": {
        "primary": "2026-08-11T05-58-30-BpsM-rebuild_colleague_packages_after_runtime_update.md",
        "reason": "The latest summary supersedes overlapping colleague-package facts with Runtime 6.0.4 artifacts, while the older Current rebuild and post-install audit instruction remain distinct chronology.",
        "facts": ["Use the latest Runtime 6.0.4 Mac/Windows colleague package scope and hashes.", "Preserve the older Current/Mac/Win permanent-surface and brand-scrub rules as historical/current-policy facts, not current package hashes.", "Preserve the post-install machine-audit instruction as a separate reusable workflow."],
    },
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_source(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8").splitlines()
    metadata: dict[str, str] = {}
    for line in lines[:8]:
        if ": " in line:
            key, value = line.split(": ", 1)
            metadata[key] = value
    updated_at = metadata.get("updated_at")
    if not updated_at:
        raise SystemExit(f"missing updated_at: {path}")
    datetime.fromisoformat(updated_at)
    normalized = {line.strip() for line in lines if line.strip()}
    return {
        "relative_path": path.relative_to(MEMORY_ROOT).as_posix(),
        "sha256": sha256(path),
        "size": path.stat().st_size,
        "thread_id": metadata.get("thread_id"),
        "updated_at": updated_at,
        "rollout_path_metadata": metadata.get("rollout_path"),
        "normalized_lines": normalized,
    }


groups: dict[str, list[Path]] = defaultdict(list)
for path in sorted(ROLLOUT_ROOT.glob("*.md")):
    match = GROUP_RE.match(path.name)
    if match:
        groups[match.group(1)].append(path)
groups = {key: paths for key, paths in groups.items() if len(paths) > 1}
if len(groups) != 19 or sum(len(paths) for paths in groups.values()) != 43:
    raise SystemExit("same-session group inventory drifted")
if set(groups) != set(DECISIONS):
    raise SystemExit("decision keys do not match current groups")

records = []
candidate_sections = []
for key, paths in groups.items():
    sources = [parse_source(path) for path in paths]
    unique_counts = []
    for source in sources:
        others = set().union(*(item["normalized_lines"] for item in sources if item is not source))
        unique_counts.append(len(source["normalized_lines"] - others))
    for source, unique_count in zip(sources, unique_counts, strict=True):
        source["unique_nonblank_line_count"] = unique_count
        del source["normalized_lines"]
    decision = DECISIONS[key]
    primary_name = decision.get("primary")
    if not primary_name:
        records.append({
            "group_id": key,
            "classification": decision["classification"],
            "genuine_overlap": False,
            "reason": decision["reason"],
            "sources": sources,
            "candidate": None,
        })
        continue
    primary = next((item for item in sources if Path(item["relative_path"]).name == primary_name), None)
    if primary is None:
        raise SystemExit(f"primary missing: {key}")
    latest = max(sources, key=lambda item: datetime.fromisoformat(item["updated_at"]))
    if latest["relative_path"] != primary["relative_path"]:
        raise SystemExit(f"primary is not latest metadata: {key}")
    superseded = [item["relative_path"] for item in sources if item is not primary]
    candidate_id = f"same-session-fusion.{key}"
    records.append({
        "group_id": key,
        "classification": "genuine_overlap_fuse_latest_primary",
        "genuine_overlap": True,
        "reason": decision["reason"],
        "sources": sources,
        "candidate": {
            "candidate_id": candidate_id,
            "primary_source": primary["relative_path"],
            "primary_sha256": primary["sha256"],
            "primary_updated_at": primary["updated_at"],
            "aggregate_supersedes": superseded,
            "raw_history_disposition": "retain_immutable",
            "fused_reusable_facts": decision["facts"],
        },
    })
    candidate_sections.extend([
        f"## {candidate_id}",
        "",
        f"- Primary: `{primary['relative_path']}`",
        f"- Primary SHA-256: `{primary['sha256']}`",
        f"- Primary updated_at: `{primary['updated_at']}`",
        "- Aggregate-only supersession: " + ", ".join(f"`{item}`" for item in superseded),
        "- Raw history: retain every source byte-for-byte.",
        "- Fused reusable facts:",
        *[f"  - {fact}" for fact in decision["facts"]],
        "",
    ])

portable_target = MEMORY_ROOT / "MEMORY.md"
body = {
    "schema_version": "paishu/same-session-memory-fusion-review-v1",
    "operation": "PLAN",
    "mutation_authority": False,
    "authority": "Canonical Portable",
    "inventory": {"group_count": 19, "source_count": 43, "genuine_overlap_groups": 17, "distinct_groups": 2},
    "groups": records,
    "proposed_portable_targets": [{
        "path": str(portable_target.resolve()),
        "pre_sha256": sha256(portable_target),
        "operation": "surgical aggregate/index consolidation only",
    }],
    "portable_noop_review": [{
        "path": str((MEMORY_ROOT / "memory_summary.md").resolve()),
        "pre_sha256": sha256(MEMORY_ROOT / "memory_summary.md"),
        "reason": "No group-specific rollout filenames are present; change only if a later relevance review proves a user-profile summary correction is needed.",
    }],
    "protected_immutable_sources": [item["relative_path"] for record in records for item in record["sources"]],
    "supersession_plan": {
        "surface": "MEMORY.md aggregate/index blocks only",
        "rule": "one latest-metadata primary per genuine-overlap group; keep unique facts and link every immutable raw source",
        "delete_or_rewrite_raw_history": False,
        "project_evidence_mutation": False,
    },
    "consequences": {
        "live": "After a separately approved Portable promotion, mirror only the changed governed aggregate target under a fresh exact A2 plan.",
        "current": "Full rollout history is excluded from Current. Rerun freshness; do not rebuild solely on assumption.",
    },
    "stop_conditions": [
        "any one of the 43 source hashes or updated_at values drifts",
        "a primary is not the latest verified source metadata within its group",
        "a factual conflict cannot be resolved without original-session evidence",
        "a unique reusable fact would be lost",
        "the Portable target pre-hash drifts",
        "the apply would edit, delete, move, or mark raw rollout history non-authoritative",
        "the apply would mutate Live, Current, Queue, project evidence, provider state, or permissions in the Portable transaction",
    ],
}
canonical = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
report = {**body, "plan_sha256": "sha256:" + hashlib.sha256(canonical).hexdigest()}

OUTPUT_ROOT.mkdir(mode=0o755, parents=False, exist_ok=False)
report_bytes = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode()
candidate_bytes = ("# Same-session fused candidates\n\nMutation authority: false. These are aggregate/index candidates; raw rollout summaries remain immutable.\n\n" + "\n".join(candidate_sections)).encode()
for path, payload in ((REPORT, report_bytes), (CANDIDATES, candidate_bytes)):
    descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
print(json.dumps({
    "report": str(REPORT),
    "report_sha256": hashlib.sha256(report_bytes).hexdigest(),
    "plan_sha256": report["plan_sha256"],
    "candidates": str(CANDIDATES),
    "candidates_sha256": hashlib.sha256(candidate_bytes).hexdigest(),
    "genuine_overlap_groups": 17,
    "distinct_groups": 2,
}, ensure_ascii=False, sort_keys=True))
