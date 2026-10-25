# A2 Runtime Sync Plan — 15 Exact Portable-to-Live Targets

## Authority and Boundary

- User authorization: continue the 88-source closure; this A2 slice is limited to the 15 rows below.
- Direction: Canonical Portable -> Live execution mirror only.
- Excluded: all `~/.codex/memories` paths, Current delivery files, provider actions, source packages, deletion, and any Live-only asset.
- Prehash policy: any mismatch from the values below aborts before the first write.

## Exact Target Bindings

| Relative target | Portable SHA-256 | Live pre-hash |
|---|---|---|
| `skills/seedance-prompt/SKILL.md` | `46f85b7cfed0d7146620aa9d37a7d7e0a913ea7fad66bd2a95934139567092fe` | `738dcd1392dd3f6340a679525233714f8eec471828ac70746472d70e26bcc59a` |
| `skills/seedance-prompt/references/zh/seedance-2-5.md` | `52de339f14d4eb833ee822da4bae071f61e1f4b7b3ed1d7681a72927b39689ec` | `8935684b0a6b528875436e0b30886f38dc28f86c534082a65fbce9389734721d` |
| `skills/seedance-prompt/references/zh/syntax.md` | `40ddfa760ff9ea60f5b123002b8b59ab15079601e0210986e80b899ce865cd83` | `631b9fc12ce6db5259df36179b4ae5427b1f01e480d074baa56181a7cba227a7` |
| `agents/paishu-ceo-agent/contracts/executable-task-catalog.json` | `8fe9a402be56eb229143df789612a794b925d797217092971f1c4b661ea232fe` | `6f90d974fbe88b4481b3ac6d2dd145bb353166fde2bc6162c444bb832bf30ba5` |
| `agents/paishu-ceo-agent/contracts/same-path-conflict-review.md` | `bb4a412be8bce4aaf483ecdbf2d2d9c506ce4f7ada2d0975ea9772b5340c8b4c` | `absent` |
| `agents/paishu-ceo-agent/contracts/status-audit-remediate-queue.md` | `1b49eb3134b3d75faa3ef33349629b99e797396b24271553461680692d6058b1` | `970a5733cc08e44abf9b6e7332dd60505072eb98839c7d67a06dea7f33e0908a` |
| `agents/paishu-ceo-agent/contracts/union-first-plan-review-44.md` | `ade33c2e654c0775f1ec28f92f4dc9483c2bed4f6215e46d5320b196d49f7e63` | `absent` |
| `agents/paishu-ceo-agent/scripts/durable_memory_successor_plan.py` | `5ade93c52aa2ff9d675f2cc0d0fd5b48f11875cf676836abc3705cbc6fbf019f` | `absent` |
| `agents/paishu-ceo-agent/scripts/review_same_path_conflicts.py` | `e2c1f7f462ee639511436ba8c3fafac00dac5d2257414d2c49db8a8040e1b5fa` | `absent` |
| `agents/paishu-ceo-agent/scripts/review_union_first_plan_44.py` | `fb8686ca8b180ec30fb610fcbc82ca48aee350e66058476e609f9721a1cbd89b` | `absent` |
| `agents/paishu-ceo-agent/scripts/task_queue.py` | `c9d50af3d447228d96e40aad0290b27289b6ef0f451dc81f9a14ba6d45d74230` | `cb8feb974e8df5c9d70b33d488a142cdd757fdd104edfa42206cd7828b1f07ae` |
| `agents/paishu-ceo-agent/tests/test_failure_governance.py` | `1b13a44fe1817f31a5da03f6f206d36a1af44c1cfadf300f938a8f3fda5b652b` | `665d5a13767571bd881295a90a39ad1c93cf7f21e6943504a41d53e3c1d368c7` |
| `agents/paishu-ceo-agent/tests/test_same_path_conflict_review.py` | `410beabac567d38cd071f82bf5939c90c36fdc48ded3231fde9851cb7b414bc4` | `absent` |
| `agents/paishu-ceo-agent/tests/test_task_queue.py` | `089cdaa8cfe4652b505653d5861a90313067afbf8e6ea8d6db24960d6d325a24` | `94ce1ba956ce0f3b65a59727b7ea9318aea1228b724922837ac40d7f6a754488` |
| `agents/paishu-ceo-agent/tests/test_union_first_plan_review_44.py` | `b0f36af2663c0e559bde4ebaf13d55668e91534f462849009350c008b6b86ca3` | `absent` |

## Expected Verification

- The 15 Live file hashes equal their Portable counterparts after write.
- Seedance is verified as one atomic three-file set.
- The CEO Agent catalog validator and agent validator pass.
- `audit_portable_runtime.py` may still report only the quarantined 50 memory differences; that result is not release acceptance.

## Apply Receipt

- Applied at: `2026-08-09T03:42+08:00`.
- Result: all 15 exact Live targets have byte parity with their Canonical Portable counterparts.
- Live memory files: zero writes.
- Current delivery files: zero writes.
- Release status: still blocked by 8 same-path memory conflicts; 22 Portable-only memory files remain preserved and 20 Live-only memory files remain intake candidates.

<!-- PAISHU_META updated_at=2026-08-09T03:42+08:00 last_verified_at=2026-08-09T03:42+08:00 authority_scope=project source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
