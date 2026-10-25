# Successor Authority-Split Current-Hash Report

## Read When

Independently reviewing the authority-split successor plan before any memory
decision, Portable promotion, A2 convergence, or approval card signature.

## Owner

`paishu-ceo-agent` created this read-only snapshot. It is not an approval,
Queue action, platform permission, or final acceptance.

## Update Trigger

Any ancestor-plan, evidence/index, candidate, Portable target, or historical
Queue hash changes. Re-freeze rather than editing a frozen plan.

## Validation

Re-run the exact `shasum -a 256` and Python 3.14 commands below. All listed
values are preconditions only; they do not authorize an apply.

## Plan Linkage And Historical Preservation

- Successor frozen plan SHA-256:
  `173dc5f4ddd94d9964759d393ffc3ca032a51acbc8c3a19eec979ef4a7566235`.
- Original frozen plan remains byte-preserved:
  `e69db8dd85609437cd6bc6009538c4969815bce6787ae73c5f7b47082ff336d7`.
- Original STATUS/AUDIT report remains byte-preserved:
  `adf837da64103bb45143b541fcaa61a4c186e116b12824610855711b9eaaca1f`.
- Snapshot time: `2026-08-12T00:09:48+08:00`.

## A1 Evidence Targets

| Path | Current SHA-256 | Intended future class |
|---|---|---|
| `docs/memory/evidence/index.jsonl` | `4652319a77ad50c6b4c7f3aa528f9ed369909ad57a7e0e5023c86ebd07954783` | A1.3 append/supersede only |
| `docs/memory/invalidations.jsonl` | `d91fb8bdb59f5346b122cacd45e5457e7aaf688727db22a173695622ad00a716` | A1.3 append only if exact invalidation is required |
| `memory-resolution/A1.1-MEMORY-DECISIONS.jsonl` | absent | A1.1 new decision record only |
| `memory-resolution/A1.2-PORTABLE-PROMOTION-RECEIPT.json` | absent | A1.2 result receipt only after reviewed promotion |

## A1.1 / A1.2 Memory Preconditions

### Seven Live-only candidates

Every matching Portable target remains absent at this snapshot.

| Relative path | Live SHA-256 | Portable precondition |
|---|---|---|
| `extensions/ad_hoc/notes/20260811-102213-output-location-project-and-cross-project.md` | `a6c796ccd00b7ade2d74faa0a641c4775b7dba65512685b4a7243d262657b936` | absent |
| `extensions/ad_hoc/notes/20260811-132400-memory-knowledge-extraction-gate.md` | `2ebb6783acf853c40dabd505e4829dd5e6fb2fb55c14a3872ed765aec980658d` | absent |
| `rollout_summaries/2026-08-10T07-17-52-IdlV-minimax_web_tts_skill_and_audio_generation.md` | `fde9ee2070f8c29c196295bb20e88aa02578156c889d1ef28453d7cba92a89cf` | absent |
| `rollout_summaries/2026-08-10T14-21-39-cSjn-minimax_voiceover_script_tts_pipeline_gate.md` | `1c057166d4bebe8a3df47fd8f6e528fb6ce1f78ff6eba6fe802a19db0206cac9` | absent |
| `rollout_summaries/2026-08-11T01-30-49-9p4O-episode_02_podcast_docx_delivery.md` | `e5ed3cb920541127ab6d1870c0b5f6d0385e96082d376a1d4c682c52bdd65c4e` | absent |
| `rollout_summaries/2026-08-11T05-20-59-tTAW-memory_knowledge_extraction_gate_live_mirror.md` | `480a9074774e2840d25b6b88f509e5b203be21a2704b795ba52b3f1b8973dc8e` | absent |
| `rollout_summaries/2026-08-11T05-58-30-BpsM-rebuild_permanent_current_mac_win_asset_packages.md` | `e90659796adadc3b93d9b1180e367153009f3afaa007f3807ee0d4f0c5c23a41` | absent |

### Six same-path conflicts

| Relative path | Portable SHA-256 | Live SHA-256 |
|---|---|---|
| `MEMORY.md` | `d9b97a6a7bdffcc7ddec359965ba75252b76d64c83619e0d5eb1fddc8654bf34` | `6e7daee05e87459041cd9e26572e079907f82a128139300655cd7c94800efab9` |
| `memory_summary.md` | `1bdfd6a8218c1e83fb3618d7d478e5a45724e16174000388bd6192b76fba54c5` | `5479f8014f690f3488a75694c0e4348ae39fe10a355c9c25bfe1456669b909d2` |
| `raw_memories.md` | `a7ce4c1a3ea9c0011b81d82a856f2882ceb9283e5d4100f1046f80efc16aa822` | `0d421b8ef0364ae67d9f370dca632a57b246603637887ff8908dfca4b9d42745` |
| `rollout_summaries/2026-07-22T09-07-03-Vprb-paishu_personal_ip_knowledge_base_vector_sync_wechat_bio.md` | `6f6199dcc2bd3890dc3971cd947241d0be5b9160e96237edd2c4672591d0638a` | `8a01d891e01b2e5cce153e316b61e587193483237cea2d76512c7055248f8d7e` |
| `rollout_summaries/2026-07-30T11-37-15-Q9Gt-tcl_excel_row_aligned_terms_and_video_tool_recommendation.md` | `09953a6908a7f387b1be0dcb40efdb8b04211d8fcbb809fb0bf702f87993a1b8` | `cf4aa0317132ae2523a04606ca672a4e8484f7a9d6b35db17c0c95cbcdbbf9ab` |
| `rollout_summaries/2026-08-10T05-08-03-9jQV-global_web_deck_pptx_html_editing_preference.md` | `40df72b094e5ab36250595e08b0eb9d7b9a638858ab2e7c05ac2527c77b8d54c` | `cf26411d0c2c6adfa01cfdc8235fe472fd9835f1680191f7196243927aaf3d12` |

## Historical Queue Preflight — Pinned Environment

The required executable is `/opt/homebrew/opt/python@3.14/bin/python3.14`.
The following commands were executed read-only and returned `ok=true`:

```text
/opt/homebrew/opt/python@3.14/bin/python3.14 -B \
  portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py \
  validate-queue --queue \
  00_RUNTIME_GOVERNANCE/queues/queue-20260810-041640-fresh-discovery-knowledge-audit-successor.json
# result: COMPLETE revision=102 task_count=52

/opt/homebrew/opt/python@3.14/bin/python3.14 -B \
  portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py \
  validate-queue --queue \
  00_RUNTIME_GOVERNANCE/queues/queue-20260809-081500-memory-union-audit-successor.json
# result: COMPLETE revision=104 task_count=52
```

Generic `python3` is environment-sensitive for this historical ledger
readability claim. Neither result makes either terminal Queue reusable.

## Downstream A2 Is Deliberately Unbound

The prior report's eight runtime-pair and six Current hashes are historical
baselines only. This successor intentionally does not carry them as current A2
pre-hashes: any A1 decision/evidence/Portable byte change demands a new full
post-A1 rehash before a later A2 card can be signed.

## No-Mutation Proof

Only the successor plan and this report are added in the remediation directory.
No Queue, decision record, promotion receipt, Portable file, Live file, Current
artifact, evidence/index row, Cleaner target, provider, remote resource, or
permission was mutated for this correction. Independent re-review is pending.

<!-- PAISHU_META updated_at=2026-08-12T00:09:48+08:00 last_verified_at=2026-08-12T00:09:48+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260811/STATUS-AUDIT-HASH-REPORT.md -->
