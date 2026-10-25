# Memory and knowledge extraction gate

created_at: 2026-08-11T13:24+08:00
updated_at: 2026-08-11T13:24+08:00
last_verified_at: 2026-08-11T13:24+08:00
authority_scope: global-user-preference-candidate
freshness_status: intake-candidate
source_hash: unknown

PAISHU explicitly set a durable memory and knowledge governance rule:

- Common or generic knowledge should not enter the memory system; the model should handle it from its own general capability.
- Long-term memory should keep only three classes: cross-project user preferences and stable working rules; current-project collaboration rules, boundaries, safety requirements, and validation gates; current-project facts, structure, decisions, evidence, roadmap, and reusable materials.
- Every memory or knowledge-base write must be extracted first. Do not store basic common sense, generic methods unless PAISHU has turned them into fixed workflow, low-value one-off details, raw long text, chat records, process logs, or information the model can reasonably reconstruct.
- The storage target should remain separated: global user memory/global rules for cross-project preferences, project `AGENTS.md` for project rules and gates, and `.ai_project.md`, `docs/`, or local knowledge roots for project facts and reusable evidence.
- The goal is not to remember more, but to reduce context pollution and make future calls faster, more accurate, and closer to PAISHU's real workflow.

Suggested consolidation: fold this into the global memory/user-skill capture rules as an extraction-first write gate, and retain this note as evidence only. [ad-hoc note]
