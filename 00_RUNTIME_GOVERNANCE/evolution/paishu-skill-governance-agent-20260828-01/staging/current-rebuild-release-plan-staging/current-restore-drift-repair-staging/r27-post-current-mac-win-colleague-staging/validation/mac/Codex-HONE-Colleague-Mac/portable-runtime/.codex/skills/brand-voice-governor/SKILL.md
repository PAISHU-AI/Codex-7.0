---
name: brand-voice-governor
description: >-
  Build, validate, version, and audit an evidence-based brand voice system from approved
  writing samples, interviews, terminology, audience context, and channel constraints.
  Use when a team needs a durable voice contract, channel overlays, forbidden patterns,
  scoring criteria, holdout tests, or drift diagnosis across writers and AI outputs. Do
  not use for visual identity, one-off copywriting, generic de-AI polishing, unsupported
  imitation of a person, or content whose facts have not been verified.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# Brand Voice Governor

Turn approved brand evidence into a reusable voice contract. Govern what stays stable,
what changes by channel, and what must never be inferred from insufficient samples.

## Ownership boundary

This Skill owns the **voice system**, not the finished article, campaign, visual identity,
or legal review.

| Need | Owner |
|---|---|
| Durable voice contract, scorecard, drift audit | `brand-voice-governor` |
| Visual brand system and assets | `brand-visual-asset-system`; still images hand off to `gpt-image-2-brand-identity-studio` and the visual engine |
| Content strategy and selling logic | `content-strategy-master` |
| Finished article or copy | the matching writing or copy Skill |
| Final robotic-pattern cleanup | `human-voice-polisher` as support only |

Do not let a support Skill erase approved voice invariants. Keep exactly one owner for the
user-facing final artifact.

## Modes

| Mode | Use when | Result |
|---|---|---|
| `BUILD` | No governed voice system exists | versioned voice contract |
| `REFINE` | New approved evidence changes an existing contract | change set plus new version |
| `AUDIT` | Drafts or channels may have drifted | scored findings and repair guidance |
| `COMPARE` | Several candidate voice directions need a decision | evidence-backed comparison |
| `HANDOFF` | Another Skill must apply the voice | bounded application packet |

Choose one primary mode. Do not rebuild a contract merely to score one draft.

## Required references

Read [output-contract.md](references/output-contract.md) before producing a structured
voice contract or audit packet. Read [source-attribution.md](references/source-attribution.md)
only for provenance or redistribution questions.

## Workflow

### 1. Lock the authority set

Inventory each source with an ID, owner, date or version, approval state, intended channel,
and rights status. Separate:

- approved canonical samples;
- useful but non-canonical examples;
- negative examples;
- interview statements;
- product, legal, or terminology constraints;
- unknown or disputed material.

Never infer a durable brand rule from one isolated sample, an unapproved draft, generated
text, or a living person's recognizable style. Ask for the smallest missing evidence that
would change the system; otherwise continue with explicit unknowns.

### 2. Extract observable signals

Describe behavior that another writer can reproduce and an auditor can inspect:

- point of view and relationship to the reader;
- sentence and paragraph rhythm;
- preferred verbs, nouns, terminology, and level of formality;
- evidence density and how claims are qualified;
- humor, emotion, directness, and disagreement style;
- opening, transition, explanation, CTA, and ending patterns;
- phrases, claims, tones, or rhetorical moves that are prohibited.

Avoid labels such as "premium", "warm", or "professional" unless each label is translated
into observable do/don't behavior with evidence.

### 3. Separate invariant from overlay

Create three layers:

1. **Core invariants**: rules that survive every approved channel.
2. **Channel overlays**: bounded changes for web, social, email, support, sales, executive,
   internal, or spoken communication.
3. **Campaign choices**: temporary decisions that must not silently become brand law.

When rules conflict, use the newest explicitly approved source. Record the conflict instead
of averaging incompatible voices.

### 4. Compile the contract

For each invariant, record:

- rule ID and concise instruction;
- why it matters to this brand and audience;
- evidence source IDs;
- positive and negative examples written in original wording;
- exceptions and channels where the rule changes;
- observable scoring criterion.

Do not copy long passages from source material. Use short evidence pointers and transformed
examples.

### 5. Build a weighted scorecard

Use 4-8 non-overlapping criteria whose weights sum to 1.0. Typical dimensions include:

- truth and evidence discipline;
- reader relationship;
- lexical and terminology fit;
- rhythm and structure;
- emotional register;
- channel fit;
- prohibited-pattern avoidance.

Make blockers explicit. A high average cannot cancel a fabricated claim, prohibited phrase,
rights violation, or material terminology error.

### 6. Hold out evidence and test

Keep at least two approved examples out of extraction when sufficient material exists.
Test whether the contract:

- recognizes the holdout examples better than plausible counterexamples;
- guides two different drafts toward similar voice behavior;
- preserves meaning while changing channel register;
- rejects prohibited patterns without flattening all personality;
- exposes uncertainty when evidence is thin.

Call the contract `ready` only when source rights are known, core rules are evidence-linked,
weights are valid, and holdout tests are recorded.

### 7. Version and monitor drift

Record version, effective date, changed rule IDs, approval owner, and superseded version.
For an audit, score by criterion, cite exact passages, distinguish blocker from preference,
and propose the smallest repair. Do not rewrite the entire artifact unless requested.

## Delivery

For `BUILD` or `REFINE`, return:

1. authority and uncertainty summary;
2. core invariants;
3. channel overlays;
4. forbidden patterns;
5. weighted scorecard;
6. holdout results;
7. version and approval state;
8. application handoff.

For `AUDIT`, lead with blocker findings, then criterion scores, evidence, and bounded fixes.
If the user wants only finished copy, pass the contract to the correct content owner and do
not emit a second final artifact.

Validate a JSON contract with:

```bash
python3 scripts/validate_voice_contract.py voice-contract.json
```

## Quality gate

- Every durable rule points to approved evidence.
- Core, channel, and campaign choices are not mixed.
- Rules are observable rather than adjective-only.
- Scorecard weights total 1.0 and blockers cannot be averaged away.
- Rights-unknown sources prevent `ready` status.
- Holdout tests include both match and rejection behavior.
- No exact living-person imitation or unsupported brand attribution appears.
- Unknowns and disputed rules remain visible.
