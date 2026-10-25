# E09 · Register — Register-Control Engine

> **Role**: Enforces register consistency across all files in a Skill. Where the previous engines own *what* is written, E09 owns *how* it is written — tone, vocabulary, sentence pattern, technical density. A Skill that swings between casual blog and formal spec mid-file fails E09.
>
> **Read order**: On-demand · invoked after E03 in M1 / M2 / M3 / before E04 final validation.
>
> **Stage-Engine Mapping**: Implements PASTED Stage 6 (Output Schemas · register layer).

---

## §1 · Engine Position

```
E03 (content built) → E09 Register (style enforced) → E04 (quality gated) → ...

E09 reads every file E03 produced and audits register coherence. A defective E09
pass = a Skill that *feels* inconsistent, which silently erodes user trust even
when the content is technically correct.
```

E09 also has a **skip rule**: T1-minimal Skills (single utility, A0 simple, <50 lines) bypass E09 because there's no inter-file consistency surface to enforce.

---

## §2 · Core Responsibilities

| # | Responsibility | Output artifact |
|---|---------------|-----------------|
| 1 | **Register declaration** | Primary (+ secondary) register R1~R5 for the whole Skill |
| 2 | **70/30 rule enforcement** | Per-file primary/secondary share audit |
| 3 | **Pollution-word detection** | Pollution ratio per file (AP-49 defense) |
| 4 | **Inter-file coherence** | Drift ≤ 15pp across files; violations listed |
| 5 | **Skip-rule adjudication** | T1-minimal bypass decision, recorded |

---

## §3 · Input / Output Contract

**Input**: `e03_output` full file set (every file E03 produced).

**Output schema**: `e09_output` (per-file register shares + pollution hits + drift violations) — see §11 · Handoff to E04.

**Side-effects**: may rewrite wording for register coherence; never alters structure or routing.

---

## §4 · The Five Registers (R1~R5)

skill-forge recognizes five register categories. Each Skill MUST pick a **primary register** (mandatory) and MAY pick a **secondary register** (for mixed-paradigm Skills):

| Register | Tone | Vocabulary | Sentence pattern | Example domain |
|----------|------|------------|------------------|----------------|
| **R1 · Engineering** | Direct, precise | Technical (function / pipeline / contract) | Short, declarative | API builders, refactor Skills |
| **R2 · Strategy** | Analytical, qualified | Business (tradeoff / leverage / risk) | Longer, conditional clauses | Investment, architecture review |
| **R3 · Creative** | Expressive, varied | Sensory (texture / rhythm / image) | Variable, rhythmic | Story-writing, design Skills |
| **R4 · Educational** | Patient, structured | Pedagogical (concept / example / exercise) | Building blocks, recap | Tutors, onboarding Skills |
| **R5 · Operational** | Procedural, neutral | Action-oriented (step / verify / proceed) | Imperative, sequenced | SOPs, runbooks, checklists |

Full vocabulary lists + sentence-pattern guides: [`../references/register-glossary.md`](../references/register-glossary.md). E09 loads only the relevant chapter on demand, not the full glossary.

---

## §5 · The 70/30 Rule

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   PRIMARY REGISTER SHARE: ≥ 70%
   SECONDARY REGISTER SHARE: ≤ 30%
   POLLUTION (other registers): ≤ 5%

   If primary < 70% → AP-49 (register drift) fires.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Measurement: E09 scans each file, classifying sentences/paragraphs by register cues (vocabulary + sentence pattern), then computes the distribution.

Example: A Skill chose primary=R1 Engineering, secondary=R5 Operational. Measurement of `engines/e03-crystallizer.md`:
- R1 sentences: 73% ✅
- R5 sentences: 22% ✅
- R3 sentences: 5% (pollution from creative metaphors) ⚠️ at threshold
- Verdict: pass; flag pollution for review.

---

## §6 · Pollution-Word Detection

E09 maintains a **pollution-word list** per register pair. When primary=R1, words like:

| Pollution category | Examples |
|--------------------|----------|
| Marketing fluff | "powerful", "revolutionary", "best-in-class", "next-generation" |
| Creative overflow | "elegant dance", "symphony of", "weaving together" |
| Emotional appeal | "we deeply believe", "passionate about", "love what we do" |

...trigger AP-49 if their density exceeds threshold. The list is register-pair-specific:
- R1 forbids marketing fluff strongly
- R3 forbids overly bureaucratic phrasing
- R5 forbids everything narrative

Detection script: pollution-word match in `scripts/self_audit.py`.

---

## §7 · The Inter-File Coherence Check

Beyond per-file register share, E09 checks register coherence **across files**:

```
For each file in the Skill:
  Compare register signature against the Skill's declared primary register.

  Drift = (per-file register signature) − (declared primary register)

  If any file's drift > 15 percentage points → inter-file coherence violation.
```

Example: Skill declares primary=R1 (Engineering). All engines/* score 75-80% R1 ✅. But `playbooks/beginner-guide.md` scores 50% R1, 45% R4 — beginner-guide drifted toward Educational register. E09 flags it.

Two acceptable resolutions:
- a) Declare playbooks/ as a "secondary register zone" — beginner-guide is allowed to skew R4
- b) Rewrite beginner-guide to maintain R1 primary

The declaration of register-skewed zones must be **explicit in metadata** (not implicit), to prevent silent drift.

---

## §8 · Anti-Patterns Bound to E09

| AP | Risk | E09 defense |
|----|------|-------------|
| AP-49 (P0) | Register drift / pollution-word density too high | 70/30 rule + pollution scan |
| AP-19 (P1) | Bilingual chaos (Chinese/English mixed) | Mono-language enforcement per file (skill-forge is English-only Genesis) |
| AP-24 (P1) | Acronym undefined on first use | First-use scan |
| AP-26 (P1) | Copyright signature missing | Per-file footer check |

---

## §9 · Failure Modes & Recovery

| Failure | Symptom | Recovery |
|---------|---------|----------|
| Drift across many files | Multiple files exceed 15pp drift | Likely the declared primary register was wrong; reconsider at E02 |
| Pollution density borderline | All files at 4-6% pollution (just below threshold) | Tighten — pollution this widespread suggests systemic style issue |
| Coherence checked but mismatched zones not declared | playbooks/ drift not flagged because no zone declaration | Either add the zone declaration OR rewrite to primary |
| Single file dramatically off | One file at 40% wrong register | Likely written by someone with different style; rewrite or quarantine |

---

## §10 · Skip Rule (when E09 is bypassed)

E09 is **skipped** in these cases:

```
- T1-minimal Skill: single utility, A0 simple, < 50 lines of total content
- S-Low utility-type: pure tool with no narrative content
- Single-file demonstration / example Skill
```

In these cases there is no inter-file consistency surface; running E09 would be over-engineering. The skip is **declared in metadata** so future audits know E09 was intentionally bypassed.

---

## §11 · Handoff to E04

```yaml
e09_output:
  primary_register_declared: R1 | R2 | R3 | R4 | R5
  secondary_register_declared: null | R1 | ... | R5
  per_file_registers:
    "engines/e01-stethoscope.md": { primary_share: 0.78, secondary_share: 0.18, pollution: 0.04 }
    ...
  ap_49_status: passed | warning | violated
  pollution_word_hits: [list]
  inter_file_drift_violations: [list of files exceeding 15pp]
  zones_declared: [{ path, allowed_register }]
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：引擎层 · engines/e09-register　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue production — final quality gate next | → `engines/e04-gatekeeper.md` |
| Need detailed register vocabulary | → `references/register-glossary.md` |
| Hit AP-49 register drift | → `shared/anti-patterns.md` (AP-49 deep) |
| Multi-language material / AP-LANG-1 mixed-language pollution | → `references/language-policy.md` |
| Return to master control | → `SKILL.md` |
