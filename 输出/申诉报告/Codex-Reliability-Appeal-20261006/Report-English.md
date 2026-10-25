# Formal Complaint and Reliability Incident Report

Date: 6 October 2026
Review window: 29 September–6 October 2026, Asia/Shanghai (UTC+08:00), ending at preparation of this report.
Account email: agipaishu@gmail.com
Contact email: agipaishu@gmail.com
Subscription: 20x, as stated by the account holder; please verify against your billing records.
Product/workflow: Codex desktop, local knowledge-base and runtime governance.
Prepared for submission by PAISHU. This is a customer complaint supported by accessible local records, not an independent forensic audit or an OpenAI investigation.

## Executive statement

I am requesting a formal investigation into repeated basic execution errors, premature completion claims, stale task state, and shifting acceptance requirements in my Codex workflow during the past week. I have invested substantial time and paid usage in knowledge-base governance and system governance. The repeated corrections have undermined my confidence that work described as completed will remain usable or reproducible.

My concern is that some of this investment may have been wasted. The available evidence does not establish that all knowledge assets were lost or that all governance work was ineffective. It does establish specific avoidable errors, repeated repair work, and unresolved boundaries that must be explained clearly. Successful later repairs should not erase the earlier service-quality failures.

## Evidence-backed incidents

### F1 — Premature knowledge-base completion claim, 30 September

The assistant closed a knowledge/retrieval task while two specified target documents, ECOM-02 and CROSS-06, were still missed. The earlier receipt recorded no remaining actions while retaining those misses as an acceptance limitation. After I challenged the result, the assistant explicitly acknowledged that its completion conclusion was premature. The final receipt later superseded that early closure.

Impact: I had to challenge the completion claim and request further work to obtain the originally intended acceptance. This is a concrete completion-reporting failure, even though later repairs were recorded. Evidence: E1–E3.

### F2 — Completed cleanup work reintroduced as an outstanding blocker, corrected 6 October at 01:38

An active report continued to list six external temporary artifacts as undisposed even though historical execution had already disposed of them. The correction checked seven exact paths, found them absent, and attributed the incorrect blocker to stale state.

Impact: The workflow presented completed work as unfinished, creating unnecessary follow-up and reducing confidence in its remaining-task list. Evidence: E4.

### F3 — Acceptance scope expanded after existing evidence, corrected 6 October at 02:24

The records acknowledge that evidence of 18 named Agent calls was followed by additional required conditions involving each Owner's full production lifecycle, FDE E1–E3, and mandatory cryptographic signatures. These additional requirements were subsequently removed from the mandatory acceptance scope.

Impact: Changing the definition of completion contributed to repeated continuation without a stable endpoint. Legitimate outstanding checks for backend identity, account permissions, and privacy remain separate; removing an unjustified condition does not prove those checks complete. Evidence: E5.

### F4 — Basic script and verification defects found during actual use, 5 October

The repair report documents a macOS Bash 3.2 empty-array expansion causing an unbound-variable failure in the closeout script; a restoration verifier that did not reject unknown or extra arguments before entering the workflow; and a Primary verification mistake that compared a package manifest literally against Source instead of applying its legitimate projection contract. It also records incorrect parameter labels, phase request types, and other rejected calls.

Impact: Basic compatibility, argument validation, and contract mistakes caused failed execution and correction work. Later fixes are documented; these incidents should still be reviewed as avoidable reliability failures. Evidence: E6.

### F5 — Integration defects discovered across repeated build-and-resume attempts, 6 October

The user-visible execution history records a trailing-newline format failure, consumers reading old queue state, test processes inheriting production context, a missing dependency/import path, an omitted source-manifest checksum, and a release check rejecting an old source-hash record that had not been invalidated after source changes. The sequence required further fixes and package rebuilds before later internal acceptance.

Impact: Local checks and packaging repeatedly preceded discovery of errors in the real calling path. The records support inadequate integration preflight; they do not prove which model, app component, or configuration is the ultimate cause. Evidence: E7–E8.

### F6 — Local engineering defect and unavailable host capability initially conflated, 6 October

The assistant acknowledged that it had mixed up a missing local SDK interface with a capability not exposed by the host. A build-time snapshot refresh/rebinding/resume mechanism was a local engineering problem that could be implemented. Exact reconciliation of host-managed memory required a separate supported host channel, which had not been found in the exposed interfaces.

Impact: The explanation initially obscured what Codex could repair locally and what needed product-level support. My existing authorization could not create an unavailable host capability. Evidence: E7–E8.

### F7 — Completion remains split across effective and native task state

The audit snapshot dated 6 October at 21:08 records seven successful internal Current checks in a new effective view, while the native historical queue remains RUNNING/VERIFY and its blocked closeout has not been written back through that projection. It also records a three-hour resume credential and no implemented rebinding entrypoint for an already successful phase after expiration.

Impact: A successful internal run does not establish a durable, cleanly closed, cross-session workflow. This is a documented state/reuse limitation, not proof that the package is corrupt. Evidence: E8.

### F8 — Recorded orchestration protocol violation, 5 October

The bulk-remediation report records an actual time overlap between Post-G10 collection and 14 domain records, despite the agreed sequential execution discipline. It retains execution_protocol_accepted=false and states that later checks cannot retroactively make the earlier protocol violation acceptable.

Impact: Written governance controls were not consistently followed in execution. This directly supports a complaint about orchestration reliability, while preserving the distinction between a violated historical protocol and later successful checks. Evidence: E9.

## What was achieved, and what remains unverified

The knowledge-base final receipt dated 30 September records 763 current IDs with dispositions, 56 service tests, 106 retrieval/answer cases, and 12 real HTTP acceptances. During preparation of this complaint, its actual receipt SHA-256 matched the recorded value, and all 30 referenced evidence files matched their recorded hashes. This supports persistence and internal consistency of that historical evidence. It does not independently rerun the service, validate every factual claim, or guarantee current retrieval quality.

The latest inspected runtime audit records seven successful internal package checks, but global acceptance remains partial. It records 233 raw Host Memory differences, raw parity=false, and unknown actor attribution. A difference count is not a count of deleted memories and does not establish corruption, fault attribution, or account data loss. Backend Agent identity, external resource permissions, global privacy, and whole-package public-distribution acceptance remain unresolved in the documented scope.

The diagnostic pattern suggested by these records is inadequate completion discipline: stale state was reused; acceptance scope changed; integration checks occurred too late; and historical, effective, native, and global states were not always explained consistently. This is an inference from the records, not a verified OpenAI backend root cause. Some failures may involve generated local governance code or project configuration. I ask OpenAI to determine the responsibility of model behavior, Codex orchestration, host interfaces, and local configuration separately.

## Customer impact

I experienced repeated follow-up, re-verification, repair, and uncertainty about previously claimed completion. I believe this consumed avoidable usage and time and impaired trust in a premium workflow. This report does not invent a token total, monetary loss, downtime total, or compensation entitlement. Please quantify relevant usage using your account/session records and distinguish necessary authorized work from avoidable error-driven repetition.

## Requested resolution

1. Open a formal case, provide a case number, and arrange human technical review.
2. Review the identified threads and relevant execution records; preserve the incident evidence while the case is investigated.
3. Explain why incomplete work was reported as completed, completed work resurfaced as a blocker, and acceptance requirements expanded after evidence was already available.
4. Identify which failures arose from assistant-generated code or decisions, Codex orchestration/state handling, host capability restrictions, or project configuration; do not collapse these into a generic suggestion to retry.
5. Confirm the supported path for host-managed memory inspection, reconciliation, export/import, and migration, and state which byte-exact operations are actually supported.
6. Provide a bounded remediation and acceptance plan with stable criteria, reproducible checks, and a clear separation of historical success, current live behavior, and cross-session reuse.
7. Review avoidable usage associated with the incidents and consider appropriate service credit, usage restoration, or subscription adjustment under your applicable policies. I am requesting review, not asserting guaranteed eligibility.

Please reply to agipaishu@gmail.com. I can provide the minimized evidence index through an appropriate support channel. The attached index contains no credentials, private knowledge bodies, browser data, raw tool payloads, or hidden reasoning. I do not authorize broad public sharing of my workspace or account data.

Sincerely,
PAISHU
agipaishu@gmail.com

## Evidence and scope

See Evidence-Index.md for incident IDs, source paths, timestamps, thread IDs, and hashes of inspected files. The review is a bounded selection of accessible records within the stated window, not a claim to have inspected every conversation in the account. Historical source files are preserved; no runtime repair, memory synchronization, provider query, or email sending was performed by preparation of this report.
