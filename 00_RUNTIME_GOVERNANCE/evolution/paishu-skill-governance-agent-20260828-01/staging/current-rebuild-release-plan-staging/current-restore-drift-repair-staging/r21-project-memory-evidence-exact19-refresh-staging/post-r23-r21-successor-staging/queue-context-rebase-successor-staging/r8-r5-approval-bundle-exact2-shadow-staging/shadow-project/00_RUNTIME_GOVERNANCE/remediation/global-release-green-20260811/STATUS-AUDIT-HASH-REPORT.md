# Global Release-Green STATUS/AUDIT Hash Report

## Read When

Reviewing or independently validating the frozen remediation plan for the
current global release-green blockers.

## Owner

`paishu-ceo-agent` produced this read-only evidence snapshot. It grants no
approval, Queue state, platform permission, or final acceptance.

## Update Trigger

Any listed source, Live target, memory candidate, Current artifact, Queue
record, or validator result changes. Create a successor snapshot; do not edit
the frozen plan to absorb drift.

## Validation

Run the listed read-only commands and `shasum -a 256` for each table row. A
hash mismatch invalidates the later apply binding.

## Snapshot And Plan Linkage

- STATUS/AUDIT command snapshot began: `2026-08-11T23:58:17+08:00`.
- Target-hash snapshot completed: `2026-08-11T23:59:00+08:00`.
- This report written: `2026-08-12T00:00:37+08:00`.
- Frozen plan:
  `FROZEN-REMEDIATION-PLAN.md`, SHA-256
  `e69db8dd85609437cd6bc6009538c4969815bce6787ae73c5f7b47082ff336d7`.
- Existing Project Control post-review plan/receipt remain relevant source
  evidence, SHA-256 `cc75e56b2fb60cd1afffdde9b25120d1cda8d68cc99c16f40f6351c53187cc91`
  and `6b39d05d84076cdbb7da24bd4c53948b15dbc270efdb481780e1209ffcb95831`.

## Actual Command Results

| Command | Exit | Evidence |
|---|---:|---|
| `python3 -B scripts/audit_runtime_version_contract.py` | 0 | `runtime_version=6.0.3`; no errors. |
| `python3 -B scripts/audit_skill_execution_tiers.py` | 0 | 332 active skills; no errors. |
| `python3 -B scripts/validate_runtime_routing_controls.py` | 0 | Host Project Control: 5 static cases, positive 3 / negative 2; no new route or dispatch authority. |
| `python3 -B scripts/audit_portable_runtime.py` | 1 | 7 skill and 1 Agent parity conflicts; Portable 332/16/11/280 versus Live 332/16/11/262. |
| `python3 -B scripts/audit_project_memory_evidence.py` | 1 | 21 errors, all `source hash mismatch`; 0 warnings. |
| `python3 -B scripts/audit_asset_pack_freshness.py --package '输出/资产包工作区/Current'` | 1 | Portable→ZIP and source→ZIP are stale; layout and checksum pass. |
| `bash scripts/restore_on_new_mac.sh --dry-run` | 1 | skills 0/7, memories 7/6, agents 0/1; `restore_dry_run_ready=0`. |
| `bash scripts/final_release_check.sh --source-only` | 1 | Its 65 + 14 + 14 boundary tests passed before fail-fast exit; no downstream success claim. |

## Queue Snapshot

| Queue file | SHA-256 | Read-only state | Binding consequence |
|---|---|---|---|
| `queue-20260810-041640-fresh-discovery-knowledge-audit-successor.json` | `6ec049cfdaada6a1603d7e7b40fccc66c1607d872d32021f635c357985b99abc` | Valid historical `COMPLETE` r102. | `audit-20260810-041640`, empty Findings snapshot; terminal with no plan/target binding. |
| `queue-20260809-081500-memory-union-audit-successor.json` | `db2a72e585e5347be35a22d7692600cc660908eaae5ea4991d1cf8905cc5d5fa` | Valid historical `COMPLETE` r104. | Older terminal lineage; no current binding. |
| `queue-20260810-191500-g01-agent-parity-audit-successor.json` | `b08564f1fd348d9014d7232e31557fc9a126bbb5084e0a832d254c9f91fb0f0d` | `QUEUE_LEDGER_INVALID`. | Not reusable. |
| `queue-20260810-010500-g01-memory-union-fresh-audit.json` | `1a87eeb232f4d3e4c4baa929df2863a0b664a27ebc7488c2781f8819deec6400` | `QUEUE_LEDGER_INVALID`. | Not reusable. |
| `queue-20260809-052700-audit-verdict-successor.json` | `70aa2adfe358cf94850c7ac958fd18e79f9a15a5517d96863d71477adc782b37` | `QUEUE_LEDGER_INVALID`. | Not reusable. |

Canonical catalog SHA-256:
`8fe9a402be56eb229143df789612a794b925d797217092971f1c4b661ea232fe`.

## Evidence-Index Finding Hashes

The evidence/index and invalidation pre-hashes are, respectively,
`4652319a77ad50c6b4c7f3aa528f9ed369909ad57a7e0e5023c86ebd07954783` and
`d91fb8bdb59f5346b122cacd45e5457e7aaf688727db22a173695622ad00a716`.

### Current-linked / Project Control set — 9 records

| Finding ID | Source | Current SHA-256 |
|---|---|---|
| `ev.2026-08-03.executive-agents-expanded.002` | `portable-runtime/.codex/agents/paishu-ceo-agent/AGENT_RUNTIME.md` | `b3e4a77dfe76d604ad0e706a59c3d6e874f446413f2702166d864f35c74f0038` |
| `ev.2026-08-03.executive-agents-expanded.023` | `docs/governance/paishu-ceo-agent.md` | `de69e0977a2ce24859c2541228cdb4eba9e544ba251009624841556f9d806852` |
| `ev.2026-08-03.executive-skill-capability-map.007` | `docs/governance/paishu-system-map.md` | `b53b57a30e8d5a62ef29cb22cceed702fa6e175567c4e3197ad4970418aaed81` |
| `ev.2026-08-04.current-memory-reconciliation-evidence.003` | `portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-host-style.md` | `f7e86e84b6564bf20422662de5d9513ff6b0538fd5ba173e459bbd82dbdb138d` |
| `ev.2026-08-11.agent-architecture-a2-closure.005` | `scripts/validate_runtime_routing_controls.py` | `2ad3478da0b32829ee41b32ddc47552e966151614e8d755e4828e26c3addc63e` |
| `ev.2026-08-11.agent-architecture-a2-closure.012` | `portable-runtime/MANIFEST.md` | `24b14ca83226fbe66a7c8a6f45e5f040c5cd12c2059280169f8e384193d62f5d` |
| `ev.2026-08-11.output-location-chinese-root.004` | `portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md` | `dfbc6795887afc043bb45dc34a9097430cf49d6e21054d6b39562df7b29cfb0e` |
| `ev.2026-08-11.knowledge-extraction-live-mirror.002` | `.ai_project.md` | `a3c210f1e09ec93557afeac84e3738ecf57b63f31659da5783d36a4567c4b905` |
| `ev.2026-08-11.package-brand-paihang-scrub.011` | `.ai_project.md` | `a3c210f1e09ec93557afeac84e3738ecf57b63f31659da5783d36a4567c4b905` |

The final two rows are current-target-linked only; their byte provenance is not
attributed by this snapshot.

### Independent historical set — 12 records

| Finding ID | Source | Current SHA-256 |
|---|---|---|
| `ev.2026-07-23.asset-package-single-version.007` | `scripts/validate_asset_package_delivery_surfaces.py` | `ba8f862311cf38581141c35ead8a22849d3bf0532f76fe7416c90e991f65da88` |
| `ev.2026-08-10.release-evidence-refresh.006` | `scripts/build_current_package.py` | `a1d078392663db06d104e93b5294404b358c5ef724c3fbb259ea034611c3c7fa` |
| `ev.2026-08-10.release-evidence-refresh.009` | `portable-runtime/.codex/skills/paishu-content-file-design/scripts/validate_document_visual_design_contract.py` | `7f735bf0fff37e91b7f0bd6b1b5818298c0529130ae4e24a3282da3efcf0d21b` |
| `ev.2026-08-10.release-evidence-refresh.010` | `portable-runtime/.codex/skills/paishu-content-file-design/tests/test_document_visual_design_contract.py` | `79e9eedc09413aa6be69e55e49205345c79b3310d28d5428b396960dda2d1932` |
| `ev.2026-08-10.release-evidence-refresh.020` | `portable-runtime/.codex/skills/paishu-content-file-design/SKILL.md` | `eb0e9e5559136af438d7b888c16e33686290b21e8dabe3c0977322285b5c2781` |
| `ev.2026-08-10.release-evidence-refresh.021` | `portable-runtime/.codex/skills/paishu-content-file-design/references/document-visual-design-contract.md` | `20b95df72188c75845397a975aa5e41d8f35e3acde02ab998852e9852f59b87b` |
| `ev.2026-08-10.release-evidence-refresh.023` | `portable-runtime/.codex/skills/paishu-content-file-design/references/final-output-rule.md` | `c2f97dd10ef481f85ccdbcd968973a32b5adbb883eb61ba722b08a53e8845ca0` |
| `ev.2026-08-11.output-cache-unification.009` | `tests/test_current_only_asset_policy.py` | `caea7584e58061a3d370de786a564fe46c54f816461583672edb96c4b9ec81b9` |
| `ev.2026-08-11.output-cache-unification.010` | `scripts/build_whitelabel_colleague_packs.py` | `e579f8095d8fecc75bfa69172620b6f3e662de525ce7f1f25ba0595148c8771b` |
| `ev.2026-08-11.output-cache-unification.013` | `scripts/final_release_check.sh` | `f6ba8e87693735918d735c7b51bd8cd693e3775e701740be2b54dfad13ebe9fc` |
| `ev.2026-08-11.output-cache-unification-fix.003` | `scripts/current_package_contract.py` | `ab2be0a0232a65ec0f5da754afd068ce5bbcc1d8268d9989bd1526a82482a5cb` |
| `ev.2026-08-11.output-cache-unification-fix.005` | `docs/project-structure.md` | `4dd5214688e6efec148901f3781466f67490868d5b68f4ca226a120b3437891a` |

## Portable → Live Exact Pairs

| Portable authority path | Portable SHA-256 | Live target SHA-256 |
|---|---|---|
| `paishu-content-file-design/SKILL.md` | `eb0e9e5559136af438d7b888c16e33686290b21e8dabe3c0977322285b5c2781` | `00a819674c1827984f8dc24cfd8834b2bf531de13416257413326a094fea9149` |
| `paishu-content-file-design/references/document-visual-design-contract.md` | `20b95df72188c75845397a975aa5e41d8f35e3acde02ab998852e9852f59b87b` | `c4faf44a2dccc415cc9719c7758a9d2ce35d0c499e70344d3cfae2c76da89519` |
| `paishu-content-file-design/references/final-output-rule.md` | `c2f97dd10ef481f85ccdbcd968973a32b5adbb883eb61ba722b08a53e8845ca0` | `e67a1d07ff162b66e7fee137d39f2d057faf1ed6daf513c9751bde92333d75c4` |
| `paishu-content-file-design/scripts/validate_document_visual_design_contract.py` | `7f735bf0fff37e91b7f0bd6b1b5818298c0529130ae4e24a3282da3efcf0d21b` | `f05bc0ae89637ff8b8dafea0552ef927784da746117fcbb3ef9ed5dfbb71003b` |
| `paishu-content-file-design/tests/test_document_visual_design_contract.py` | `79e9eedc09413aa6be69e55e49205345c79b3310d28d5428b396960dda2d1932` | `798831a7b6a34cdaddc2c31d50612122f4b2e88094b1e7df976a4353232e0fc0` |
| `yonghu-preferences/user-skills/role-host-style.md` | `f7e86e84b6564bf20422662de5d9513ff6b0538fd5ba173e459bbd82dbdb138d` | `1b6073ae802b7cab4e85f0326452393d6f84eec13fe3354a8b7df80e30829f82` |
| `yonghu-preferences/user-skills/routing-core.md` | `dfbc6795887afc043bb45dc34a9097430cf49d6e21054d6b39562df7b29cfb0e` | `b527f632c5cc11566c6bd0c0999f72966231ee43e74ada2db9505c49374a6b0a` |
| `paishu-ceo-agent/AGENT_RUNTIME.md` | `b3e4a77dfe76d604ad0e706a59c3d6e874f446413f2702166d864f35c74f0038` | `ab60d5a9e5e0738a8b4b1c9786be034a39f98338eb4ee1d299bb2aada2f337d7` |

The two accepted Live-only shims are protected and currently match their
preservation contract: `task_queue.py`
`c403b267d324caad37954709cad95af25d84221bceac27597a793fe1491e8f22`,
and `test_queue_e2e.py`
`656662bd9bfad6598c1dcae8c225ab376951f0e98d4583d5f6f97a7ad46f3eb5`.

## Memory Union Exact Candidates

### Live-only intake candidates — 7

| Relative path under `$HOME/.codex/memories` | Live SHA-256 |
|---|---|
| `extensions/ad_hoc/notes/20260811-102213-output-location-project-and-cross-project.md` | `a6c796ccd00b7ade2d74faa0a641c4775b7dba65512685b4a7243d262657b936` |
| `extensions/ad_hoc/notes/20260811-132400-memory-knowledge-extraction-gate.md` | `2ebb6783acf853c40dabd505e4829dd5e6fb2fb55c14a3872ed765aec980658d` |
| `rollout_summaries/2026-08-10T07-17-52-IdlV-minimax_web_tts_skill_and_audio_generation.md` | `fde9ee2070f8c29c196295bb20e88aa02578156c889d1ef28453d7cba92a89cf` |
| `rollout_summaries/2026-08-10T14-21-39-cSjn-minimax_voiceover_script_tts_pipeline_gate.md` | `1c057166d4bebe8a3df47fd8f6e528fb6ce1f78ff6eba6fe802a19db0206cac9` |
| `rollout_summaries/2026-08-11T01-30-49-9p4O-episode_02_podcast_docx_delivery.md` | `e5ed3cb920541127ab6d1870c0b5f6d0385e96082d376a1d4c682c52bdd65c4e` |
| `rollout_summaries/2026-08-11T05-20-59-tTAW-memory_knowledge_extraction_gate_live_mirror.md` | `480a9074774e2840d25b6b88f509e5b203be21a2704b795ba52b3f1b8973dc8e` |
| `rollout_summaries/2026-08-11T05-58-30-BpsM-rebuild_permanent_current_mac_win_asset_packages.md` | `e90659796adadc3b93d9b1180e367153009f3afaa007f3807ee0d4f0c5c23a41` |

### Same-path conflicts — 6

| Relative path | Portable SHA-256 | Live SHA-256 |
|---|---|---|
| `MEMORY.md` | `d9b97a6a7bdffcc7ddec359965ba75252b76d64c83619e0d5eb1fddc8654bf34` | `6e7daee05e87459041cd9e26572e079907f82a128139300655cd7c94800efab9` |
| `memory_summary.md` | `1bdfd6a8218c1e83fb3618d7d478e5a45724e16174000388bd6192b76fba54c5` | `5479f8014f690f3488a75694c0e4348ae39fe10a355c9c25bfe1456669b909d2` |
| `raw_memories.md` | `a7ce4c1a3ea9c0011b81d82a856f2882ceb9283e5d4100f1046f80efc16aa822` | `0d421b8ef0364ae67d9f370dca632a57b246603637887ff8908dfca4b9d42745` |
| `rollout_summaries/2026-07-22T09-07-03-Vprb-paishu_personal_ip_knowledge_base_vector_sync_wechat_bio.md` | `6f6199dcc2bd3890dc3971cd947241d0be5b9160e96237edd2c4672591d0638a` | `8a01d891e01b2e5cce153e316b61e587193483237cea2d76512c7055248f8d7e` |
| `rollout_summaries/2026-07-30T11-37-15-Q9Gt-tcl_excel_row_aligned_terms_and_video_tool_recommendation.md` | `09953a6908a7f387b1be0dcb40efdb8b04211d8fcbb809fb0bf702f87993a1b8` | `cf4aa0317132ae2523a04606ca672a4e8484f7a9d6b35db17c0c95cbcdbbf9ab` |
| `rollout_summaries/2026-08-10T05-08-03-9jQV-global_web_deck_pptx_html_editing_preference.md` | `40df72b094e5ab36250595e08b0eb9d7b9a638858ab2e7c05ac2527c77b8d54c` | `cf26411d0c2c6adfa01cfdc8235fe472fd9835f1680191f7196243927aaf3d12` |

## Current Delivery Pre-Hashes — Six Replacement Targets

`.DS_Store` is excluded by the package policy and deliberately not a target.

| Current path | SHA-256 |
|---|---|
| `PAISHU-Codex-Current.zip` | `fac8299f5d10470a94b4c337a08245d3a00208b20f37bcf73f4ed676bb2b23ac` |
| `PAISHU-Codex-Current.SHA256.txt` | `dd6d3d221b60e0c27c7478eeca7634dfeee50e948c2ad761093770273d5cc681` |
| `PAISHU-Codex-Current.install.sh` | `7d565e8c682e1c2b3f2f33c0c64024dc32f04e29ba1e2f62fa7272e8c33668f6` |
| `PAISHU-Codex-Current.install.sh.SHA256.txt` | `413c994ab3580ab47852644ed19fa1a06f18adfc52fe680c1b9e2cf83673e767` |
| `PAISHU-Codex-Current.system-prompt-runtime.txt` | `b21861c7af0a21448b3ae35e42d8faeb54a67a1810595c74a530e124fa92f78a` |
| `PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt` | `0fa1609995eab9f1dea9ed00a55032c90266f5fd7873d075a4bd3aaf67f43490` |

## Scope And Review State

No A2 operation, Queue mutation, Portable/Live/Current/evidence-index change,
Cleaner operation, provider call, remote action, or permission change occurred
while producing this report. This is not an independent review or final
release acceptance.

<!-- PAISHU_META updated_at=2026-08-12T00:00:37+08:00 last_verified_at=2026-08-12T00:00:37+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
