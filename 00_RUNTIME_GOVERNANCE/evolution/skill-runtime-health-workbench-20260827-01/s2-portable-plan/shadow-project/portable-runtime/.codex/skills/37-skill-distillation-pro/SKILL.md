---
name: skill-distillation-pro
description: Create a traceable, tested pack of multiple callable Codex skills when the user asks to turn a book, course, video or podcast transcript, long-form document set, repository, or proven workflow into reusable methods. Not for summaries, reviews, transcript cleanup, or author impersonation.
---

# Skill Distillation Pro

Turn source-backed methods into a small, coherent set of executable Codex skills. Preserve the existing `skill-distillation-pro` identity; do not create a parallel meta-skill or route.

## Select the smallest mode

- **Focused distillation:** use the existing compact workflow when the source contains one clear method or the user wants one Skill.
- **RIA-TV++ pack:** use the governed pipeline below when a book, course, video transcript, podcast transcript, document collection, or repository may yield multiple independently callable Skills.
- **Summary only:** do not invoke this Skill when the user wants only a synopsis, review, notes, transcript cleanup, or imitation of an author.

For the pack mode, read [references/ria-tv-plus-workflow.md](references/ria-tv-plus-workflow.md) and [references/artifact-contract.md](references/artifact-contract.md), then use `scripts/pipeline_state.py` for every state change and resume check. Read [references/provenance.md](references/provenance.md) only when reviewing, packaging, distributing, or refreshing this adapted workflow.

## Source and authority gate

Before extraction:

1. Obtain the actual source text or a user-authorized local path. Do not distill from model memory.
2. Record title, creator, date/version, source kind, path or URI, content hash when available, access boundary, and citation locator scheme.
3. For video, podcast, or course media, require an authorized transcript or subtitle source. Media acquisition, login, download, transcription, and provider use remain separate actions.
4. Check rights and privacy. Use short, necessary excerpts and rewrite methods in original language; do not reproduce substantial source text.
5. Compare proposed outputs with installed Skills. Merge, narrow, or reject units that would duplicate an existing capability.

If the source, rights, locator scheme, target output root, or intended audience is materially unclear, stop at a source-intake report instead of inventing content.

## RIA-TV++ pack contract

Run the resumable stages in order:

1. **Whole-source comprehension:** map structure, claims, terminology, evidence, limitations, and application potential.
2. **Five-lane extraction:** independently scan for frameworks, principles, cases, counterexamples, and glossary terms. These are five logical lanes, not a requirement to exceed the active Agent budget; run parallel waves only when the Host permits independent bounded work.
3. **Triple verification:** accept a method unit only when it has independent source support, useful predictive transfer, and non-common distinctiveness. Keep accepted and rejected decisions separately.
4. **RIA++ construction:** build each accepted Skill from source anchor, interpretation, prior application, future trigger, executable procedure, and boundary.
5. **Card linking:** model only real `depends-on`, `contrasts-with`, and `composes-with` relationships; generate an index and shared glossary.
6. **Bait pressure testing:** test positive triggers, unrelated negatives, sibling-Skill decoys, and ambiguous boundaries. Rebuild the method contract when failures expose a structural problem.
7. **Delivery candidate:** produce a manifest, digest, test evidence, and install proposal. Do not install, symlink, promote to Canonical Portable, mirror to Live, or rebuild Current without the separate applicable authorization and platform permission.

Initialize or verify `PIPELINE_STATE.json` before doing stage work. After every stage, use the standard-library writer to atomically record the source fingerprint, output-root realpath, workflow hash, rules digest, completed artifact hashes, pending decisions, next stage, and transition receipt. Resume only when the verifier passes all bindings and the receipt chain; otherwise fail closed, invalidate the affected evidence, and re-enter at the earliest affected stage.

## Generated Skill requirements

Every generated Skill must:

- solve one transferable task and have a discriminating `name` and `description`;
- use only frontmatter fields supported by the target Codex runtime;
- separate source evidence from executable instructions;
- state inputs, observable steps, completion checks, stop conditions, and non-applicable cases;
- link neighboring Skills only when the relationship changes selection or execution;
- include test prompts covering should-trigger, should-not-trigger, sibling decoy, and boundary cases;
- pass the current system Skill validator and any meaningful behavior checks before becoming an install candidate.

Do not force a predetermined number of Skills. A valid result may contain zero Skills when the source offers no distinctive, supported, reusable method.

## Output contract

Return:

- source-intake and whole-source comprehension evidence;
- accepted and rejected candidate ledgers with reasons;
- one directory per generated Skill;
- cross-Skill index, glossary, and relationship graph;
- pressure-test fixtures and results;
- a human-readable digest;
- overlap, license, privacy, validation, residual-risk, and installation-status notes.

Installation status must be one of `not_requested`, `candidate_only`, `waiting_approval`, `installed`, or `blocked`. Never report `installed` from file generation alone.
