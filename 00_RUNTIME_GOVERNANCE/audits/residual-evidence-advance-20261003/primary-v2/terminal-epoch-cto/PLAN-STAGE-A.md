# Stage A isolated candidate freeze

Owner=paishu-cto-agent; Primary=/root/residual_primary_v2; mutation_authority=false.
Write set: candidate/part_05.py, part_08.py, part_09.py, part_11.py; candidate/STAGE-A.patch; tests/test_terminal_epoch_stage_a.py; PLAN-STAGE-A.md; FREEZE-STAGE-A.json.
No Canonical/Live/Queue/Current/Memory writes or candidate execution authorized by this freeze.

Only eligible V8 settlement + lease-free PARTIAL/CLOSEOUT or approved-supersede CANCELLED/CLOSEOUT derived from PARTIAL/CLOSEOUT enables per-call argv replay. Ineligible inputs keep original strict validator path and existing cancel/catalog recovery behavior.
Internal context binds queue canonical content SHA, ID/run/revision/path and settlement result SHA. No global/env replay switch. PARTIAL rev199 and legitimate CANCELLED rev200 get separately recomputed contexts; termination marker receives its existing full validation before any successful return.

Call graph: validate_queue_termination_source -> validate_queue_data(private per-call context) -> handler_argv(private context only for V8 package freshness) -> _v8_profile(queue).validate_settlement + exact-six/project -> deterministic argv. Other validators unchanged. successor ordinary-load catches only the exact ProfileError('v8 Host memory drift') in addition to QueueError, then invokes strict terminal validator. No broad ValueError catch.

Tests draft: real frozen Queue bytes cloned into a temporary directory; original dependencies only read. Synthetic epoch injected solely at current_profile_memory_snapshot comparison boundary; no validator/live_binding patched to succeed. No physical Host memory writes/reads. Candidate uses a real task-owned stage_a_task_queue.py entrypoint and authentic new engine digest. Its hash-bound table loads four candidates and thirteen unchanged canonical parts. Byte-identical profile/scope/late dependencies are copied beside it with original pins unchanged. Original __file__ overlay proposal was rejected before execution and withdrawn. Old two-transition ledger is expected to reject the new identity before argv; this is an actual bounded identity probe, not a successful epoch-repair claim. No command handlers executed. Temporary supersede authorization and Queue clone writes only. Current posthash failure injected at sha256_file for one exact Current target; original Current bytes untouched. Existing inert STATUS termination/successor fixture tests verify non-V8 behavior unchanged.

Required cases: terminal validator and bindings success under drift; ordinary handler/load/claim fail; supersede rev+1, post-terminal validation, same-ID successor fresh STATUS->AUDIT with no plan/approval/results/attempts/leases; altered argv/settlement/context sourcehash/revision/path/result/lease/nonCLOSEOUT/Currentposthash/Rootdigest fail; malformed terminal marker fails; existing STATUS cancel/supersede success. Current prestate/live-binding checks unchanged; expired envelope remains fail closed (stage B deferred).

Runner planned: python3 -B <tests/test_terminal_epoch_stage_a.py> --freeze <FREEZE-STAGE-A.json>
Test execution requires separate Root/Primary approval. Full Portable promotion/rebound entrypoint hash and fresh engine discovery are outside this candidate contract.

Additional derived artifacts explicitly authorized by Primary: candidate/stage_a_task_queue.py and three exact-byte dependencies current_profile_v8.py, scope_engine_handover.py, late_claim_correction.py. First real identity probe must stop on rejection; no old engine is imported, no compatibility/approval/Source override is allowed. A success expectation for the 19 later scenarios is deferred behind authentic identity acceptance.
