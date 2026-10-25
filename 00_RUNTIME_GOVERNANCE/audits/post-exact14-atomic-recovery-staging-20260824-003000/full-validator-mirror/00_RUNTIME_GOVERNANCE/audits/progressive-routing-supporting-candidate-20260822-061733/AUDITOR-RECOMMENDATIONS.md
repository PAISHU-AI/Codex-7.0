# Auditor recommendations

1. Accept the architecture direction: compact safety kernel, machine Registry, progressive reads and hash-bound receipts.
2. Remediate `G12-next-read-zero-scan-false-green` before relying on any Next-Read coverage claim.
3. Remediate `G06-progressive-routing-registry-absent` with one canonical machine Registry and a generated/validated Markdown companion; do not create a second Skill route.
4. Keep exact V1 gate order and legal `Host/CEO → Owner Agent → Skill` chains.
5. Keep user-facing A1/A2 and independent platform permission; semantic delegation is not authorization.
6. Keep Cleaner `AUDIT_HIGH_RISK` independent from `S1_FAST`/`S2_DEEP`.
7. Use L1 receipts only for same-owner reads; automatically require L2 for gates, Agent/Owner transitions, Queue/Audit, A2, provider, Portable, Live, Current or release.
8. Run frozen Shadow before activating any candidate transition. Block on every safety-critical difference.
9. Report Token, byte and latency savings only after measured telemetry; preserve quality and grounding gates.
10. Treat this directory as non-authoritative Phase 0 supporting evidence. Proceed only after exact-target A2 and current platform permission.
