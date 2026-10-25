# Independent post-failure acceptance

Read When: Inspecting or recording independent acceptance after a native release failure.
Owner: Root Rule Governor owns approval and evidence provenance; the Agent only validates bounded input.
Update Trigger: Binding schema, evidence dependencies, receipt semantics or acceptance surface changes.
Validation: Run tests/test_post_failure_acceptance.py and independent Root holdouts before promotion.

scripts/post_failure_acceptance.py provides inspect, accept and validate. All commands require --project-root, --binding and --binding-sha256 supplied independently by Root. accept additionally requires the exact approved --output; validate requires that same path via --receipt. JSON files are strict and duplicate keys are rejected. The SHA binds locally reviewed bytes, not cryptographic actor identity or platform permission.

The binding fixes the native q178 PARTIAL/CLOSEOUT Queue with VERIFY-RELEASE FAILED, all dependency hashes, exactly six Current files, source_snapshot inventory, six approved release-to-harness transformations, execution/stdout/stderr/G09 evidence, Root provenance, UTC request lifetime and one audit-root output path. No evidence script is executed. Revalidate complete source, Current and dependent evidence whenever bound inputs change; old receipts remain historical and cannot be edited to claim freshness.

inspect reports eligible_with_residuals without accepted_at. accept exclusively creates a mode-0600 receipt and records the actual UTC accepted_at. validate checks complete receipt content, time and current input bytes. Expired bindings reject current validation without deleting historical receipts. Replaying accept at the approved path fails. Failure cleanup removes only a newly created receipt whose device/inode still match the transaction.

Only independent_acceptance=accepted_with_residuals is accepted. Native queue/release stay PARTIAL/FAILED. whole_system_all_green=false, queue_mutation=false, runtime_mutation=false, host_memory_mutation=false and provider_calls=false remain mandatory. Retain raw memory divergence, unknown actor attribution, original G09 audit failure, report-only residue and the named routing/provider/memory manual boundaries.

The interface does not promote assets, synchronize Live, rebuild Current, change authorization, delete source/runtime assets or write Host memory. Candidate implementation tests use synthetic fixtures only; a passing fixture is not actual Root execution provenance. Source freshness coverage is exactly the Root-approved source_snapshot inventory, not a claim that all system dependencies were discovered.
