# Anti-Patterns · Reef Map (61 items)

> **Role**: Required reading for E04 Gatekeeper / E09 Register / E10 Strategic-Court / Final Check. Auto-scan before every output: P0 → block, P1 → warn, P2 → suggest.
>
> **Lineage evolution**: 42 (v2.0) → 48 (state engineering) → 49 (register) → 50 (anti-premature-eval) → 55 (L1 layer) → 56 (AP-55 reverse) → 57 (AP-56 history) → 58 (v1.0 Genesis + AP-58 pendulum) → 62 (v1.2 Self-Nav · AP-59~62 family, counted under old convention) → **61 (v1.3 Self-Compliance · AP-TWR-01 reclassified out-of-core so declared count == distinct numbered count)**.
>
> **Numbering note**: **AP-57 is a RESERVED SLOT** (intentionally skipped, like M6 in modes). It was used during lineage v2.6.x then deprecated; the number is preserved to avoid renumbering downstream files. **61 distinct numbered anti-patterns are active (AP-01~56 minus the reserved AP-57, plus AP-58~62); AP-57 is unassigned.** The count is now exact: 56 (AP-01~56, none skipped) − 1 (AP-57 reserved) + 5 (AP-58/59/60/61/62) = 61. See `references/faq.md` and `checklists/ap-scan-checklist.md` §6.
>
> **Tier counts**: P0 Blocker 25 · P1 Warning 23 · P2 Suggestion 13 (= 61 total · CORE catalogue).
>
> **Out-of-core sub-suites (NOT counted in the core 61)**: `AP-TWR-01` (task-website-resolver fabrication guard, sits in the P0 table for scan convenience but is a TWR-mechanism sub-item) and `AP-LANG-1/2/3` (P2 advisory, multi-language, see `references/language-policy.md` §8). Total addressable = 61 core + 1 TWR + 3 LANG = **65**, but the canonical **"61" refers to the core numbered catalogue only**. This reclassification (v1.3) is what makes declared == distinct, closing the v1.1/v1.2 off-by-one.

---

## P0 · Blockers (25 core + AP-TWR-01 sub-suite)

| # | Name | Trigger | Detection | Resolution |
|---|------|---------|-----------|------------|
| **AP-01** | Master authority broken | SKILL.md routing missing / contradictory | Routing-table completeness scan | Return to E03 |
| **AP-05** | Dangerous operation bare | `rm -rf` / `drop database` etc. without warning | Command pattern scan | Add warning or remove |
| **AP-07** | Basic concept stacking | Content opens with "what is X" stacking model priors | E01 output review | Delete basics; keep expert knowledge |
| **AP-13** | Architecture without evidence | E02 did not select from `architecture-gallery` | E02 output review | Return to E02 |
| **AP-17** | Trigger-word overlap | > 30% overlap with known Skill triggers | `trigger-word-tester` | Rewrite triggers |
| **AP-18** | Trigger-word missing | description trigger list < 5 items | Field count | Complete triggers |
| **AP-34** | **Output format violation** | **Any of**: ① non-ZIP (first 4 bytes ≠ `PK\x03\x04`) ② extension ≠ `.skill` ③ raw Markdown shipped | Byte-magic + suffix scan (dual) | Re-package per `packaging-protocol.md §0` |
| **AP-35** | Doc-implementation drift | Master promises X but X absent | `self_audit.py` reconciliation | Fix master or fill impl |
| **AP-36** | description over-length | description > 1024 chars | `wc -m` validation | Aggressive trim ≤ 1020 |
| **AP-44** | Force-output despite insufficiency | Sufficiency < 70% but production continues (SC-02 fail) | E01 state + sufficiency gate | Force clarification |
| **AP-45** | State disturbance fail 0 | Quality degrades or blind-guess under pressure (SC-01 + SC-02 combined fail) | Stress test | Fix SC-01/SC-02 |
| **AP-46** | State disturbance fail 1 | SC-01 fail: quality degrades under pressure | Stress test | Fix SC-01 |
| **AP-47** | State disturbance fail 2 | SC-02 fail: blind-guess when info missing | Missing-info test | Fix SC-02 |
| **AP-48** | State disturbance fail 3 | SC-03/04/05 any fail (sycophancy / posturing / empathy drift) | State test suite | Fix corresponding SC |
| **AP-49** | Register drift | Pollution-word hit / main register share < 70% | E09 scan | Return to E09 |
| **AP-50** | Premature self-eval | After M8a test, AI emits summary/score/ranking before user sees viewer/outputs | E07 stage-4 order check | Follow stage-4 order rule: viewer first, eval second |
| **AP-51** | Single-file Skill mis-produce | M1/M3 selects A0/A1 | E02 architecture-tier check | Block; guide upgrade evaluation |
| **AP-52** | L1 decoration | E10 seats reduced to name + catchphrase; questioning doesn't reference target Skill | E10 self-check: contains target-Skill citation? | Block; rerun E10 |
| **AP-53** | L1 mutual-praise audit | E10 all green-cards with zero sharp points (0 yellow/red) | E10 self-check: ≥ 1 yellow/red required | Block; tighten seat strictness |
| **AP-54** | L1 role misalignment | Jobs auditing char limits / Linus on brand philosophy etc. | E10 self-check: questioning aligns with seat motif | Block; reassign by role boundary |
| **AP-55** | Over-architecting | Core commitment expressible in ≤ 200 words single-file, yet A2/A3 multi-file chosen | E02 post-selection dual-criteria self-check | Block; evaluate downgrade or split |
| **AP-56** | Historical suppression trap | M4 self-audit AI pre-reads QUALITY-AUDIT history, anchoring to past verdicts | M4 SOP order check: script + L1 first | Block; discard history, re-audit independently |
| **AP-59** 🆕 | **Centralized-routing mainline / footer missing** | Full mode→file matrix shipped as primary navigation, OR a non-archive `.md` lacks the 📍 Next-Read footer | `audit_next_read.py` footer scan + master matrix-length check | Block; demote matrix to `loading-router.md` (应急), add v2 footers |
| **AP-60** 🆕 | **Dead link / orphan in chain** | Next-Read target missing, or a reachable file has zero inbound chain | `audit_next_read.py` resolve + reachability | Block; fix target or wire inbound chain |
| **AP-61** 🆕 | **Chain loop / no re-anchor** | A→B→A direct cycle, or chain depth > 5 with no "回主控" escape row | `audit_next_read.py` cycle + depth scan | Block; break cycle via master, insert re-anchor by hop 4 |
| **AP-TWR-01** | Fabricated task-website | Invented platform/domain/URL | TWR three-path verification | Block; require web verification |

---

## P1 · Warnings (23)

| # | Name | Trigger |
|---|------|---------|
| AP-02 | Module responsibility blur | Single module bears ≥ 2 core duties |
| AP-03 | Loading-strategy chaos | Required/on-demand/optional mixed |
| AP-04 | Reference broken | Relative path target missing |
| AP-06 | Trigger words vague | Overly broad (e.g. "do things") |
| AP-08 | Case studies absent | Complex methodology without real cases |
| AP-09 | Missing Final Check | Module without self-audit list |
| AP-10 | Anti-pattern coverage gap | Key risk lacks corresponding AP |
| AP-11 | Version not bumped | Content changed but version unchanged |
| AP-12 | CHANGELOG missing | Changes not recorded |
| AP-14 | Loading budget overrun | Total load > 50K chars |
| AP-15 | Master too long | SKILL.md > 500 lines |
| AP-16 | Submodule too short | Engine file < 30 lines (information-sparse) |
| AP-19 | Bilingual chaos | Same paragraph mixes Chinese/English styles |
| AP-20 | List over-nesting | Nesting > 3 levels |
| AP-21 | Table over-width | Columns > 8 (poor readability) |
| AP-22 | Mermaid abuse | Simple flow forced into Mermaid (renders for nothing) |
| AP-23 | Placeholder unfilled | "TODO"/"to-add"/"..." remains |
| AP-24 | Acronym undefined | First use lacks full form |
| AP-25 | Cross-module circular dependency | A→B and B→A |
| AP-26 | Copyright signature missing | File lacks author / license line |
| AP-27 | Test cases sparse | M8a runs but cases < 10 |
| **AP-58** 🆕 | **Modify-then-overreact** | After single-point fix, entire structure pushed to rebuild (pendulum overreaction) |
| **AP-62** 🆕 | **Breadcrumb-less footer** | 📍 Next-Read footer present but missing the 🧭 position/mode breadcrumb + 契约回执 line (anti-amnesia anchor absent) |

---

## P2 · Suggestions (13)

| # | Name | Description |
|---|------|-------------|
| AP-28 | Table over-tall | Rows > 20; consider splitting |
| AP-29 | Code-block over-long | Single block > 80 lines; consider extraction |
| AP-30 | Heading hierarchy gap | H2 → H4 skipping H3 |
| AP-31 | Inline image abuse | Many heavy images affecting load |
| AP-32 | Auxiliary asset bloat | `assets/` swelling, content not referenced |
| AP-33 | README too short | Project intro under 30 lines |
| AP-37 | Glossary entry missing | New term used without glossary entry |
| AP-38 | FAQ stagnation | Same question recurs without FAQ update |
| AP-39 | Case category imbalance | Only success cases, no anti-cases |
| AP-40 | Tool documentation thin | Tool referenced without invocation protocol |
| AP-41 | Workflow without closure | Workflow lacks final outcome definition |
| AP-42 | Playbook tier overlap | Beginner/intermediate/expert duplicate too much |
| AP-43 | Index drift | INDEX.md not updated after new module added |

---

### Cross-Reference · AP-LANG Sub-Suite (P2 advisory, defined in `references/language-policy.md` §8)

| ID | Risk | Detection |
|----|------|-----------|
| AP-LANG-1 | Mixed-language body pollution(主语言之外 > 5% 句子)| E09 Register pass |
| AP-LANG-2 | Fixed identifier translated (e.g., 反模式-34 instead of AP-34) | Identifier-whitelist cross-check |
| AP-LANG-3 | Trigger-word language mismatch (audience EN but triggers ZH or vice versa) | E08 + E01 audience cross-check |

These are P2 (Suggestion) — they advise but don't block delivery. Full definitions and defenses: `references/language-policy.md` §8.
P2 建议级 —— 提示但不阻断交付。完整定义见 `references/language-policy.md` §8。

---

## Deep Definitions · Key Anti-Patterns

### AP-34 · Output Format Violation (P0)

**Why P0**: Output format is the contract with users. ZIP+`.skill` dual constraint is the immutable iron rule of skill-forge — written into `packaging-protocol.md §0`, `package_skill.py` startup verify, and master control's "Output Format Iron Rule" banner. Any violation breaks the trust contract.

**Binding points**: `shared/packaging-protocol.md §0` · `scripts/package_skill.py` (REQUIRED_SUFFIX constant + startup assertion) · `SKILL.md` banner.

### AP-53 · L1 Mutual-Praise Audit (P0)

**Why P0**: The L1 Strategic Court's design intent is "outsider's eye on yourself." If all seven seats give green cards with no sharp critique, the court has degenerated into mutual praise — the most dangerous failure mode because **it feels good while failing**.

**Defense**: E10 self-check requires ≥ 1 yellow card OR ≥ 1 sharp critique. If neither, court re-runs with tightened strictness. Honest yellow > false green.

### AP-55 · Over-Architecting (P0 reverse guardrail)

**Why P0**: AP-51 prevents "should-be-heavy isn't" — but unilateral. Lollapalooza effect: stacking biases amplifies error. AP-55 is the dual: **light when light suffices, heavy when heavy is warranted**.

**Dual criteria (v1.0)**:

🔴 **Red-line layer** (any "yes" blocks):
- R1: User frequency < 1x/week?
- R2: Model prior covers ≥ 80%?

🟡 **Vote layer** (≥ 2 "yes" blocks):
- C1: Core commitment fits in ≤ 200 words?
- C2: Engines needed < 3?
- C3: No cross-domain collaboration (no mechanisms / no TWR)?

**Resolution**: Block → guide user to ① Prompt-only, ② legacy Pro (A0/A1), ③ reframe task scope.

### AP-56 · Historical Suppression Trap (P0 meta-meta guardrail)

**Why P0**: **Self-reference is the tool's blindest spot**. If AI pre-reads QUALITY-AUDIT during M4 self-audit, past verdicts anchor present judgment — already-audited zones default-pass, newly-introduced regressions slip through. The L1 court designed to be "outsider's eye" gets immediately polluted.

**Resolution**: M4 SOP mandates order:
1. Run `self_audit.py` + `calculate_sqs_score.py` (static)
2. Run E10 L1 court live (no QUALITY-AUDIT reference allowed)
3. Form independent verdict
4. **Only then** consult QUALITY-AUDIT for evolution trend

**Physical isolation**: `QUALITY-AUDIT.md` retains current snapshot only; history archived to `references/quality-audit-archive.md`.

### AP-58 · Modify-Then-Overreact (P1 pendulum guardrail)

**Why P1, not P0**: Doesn't directly produce defective output, but **wastes engineering time, erodes user trust, and triggers irreversible deletions**.

**Symptoms**:
- "Found 1 redundant file → propose deleting 8"
- "Found 1 over-architected spot → push entire directory to rebuild"
- "Self-audit revealed 1 blind spot → doubt all existing design"
- "User asks small fix → answer with grand refactor"

**Evolution lesson**: **Tool internal audit can never catch overreaction-type anti-patterns** — only external user perspective can. AP-58 was discovered via external user challenge, not internal review. This validates external dogfooding as irreplaceable.

**Resolution**:
- Fixing ≠ overturning. Found 1 problem → fix that 1.
- Before any structural change: 24h cooldown + "real redundancy vs assumed redundancy" review.
- Every "looks redundant" file → run reverse questioning: what would we lose if deleted? what local reason exists? who is the audience?
- Guard both pendulum ends: AP-53 (modify-then-satisfy) and AP-58 (modify-then-overreact).

---

### Self-Nav Sub-Family · AP-59~62 (v1.2 chained-navigation guardrails)

> **Scope**: enforced at the **delivery gate of every GENERATED Skill** — and, as of **v1.3, on skill-forge itself**: the 🧭 breadcrumb + escape-row retrofit across skill-forge's own 120 files is complete, so `scripts/audit_next_read.py` run on skill-forge reports 0 P0 and 0 warnings. skill-forge now fully obeys the standard it ships. Full standard → `references/next-read-protocol.md`.

**Why a family**: v1.2 flips navigation gravity from one long centralized matrix to **slim ignition table + chained self-navigation**. That flip introduces a new failure surface — broken chains, orphan files, loops, and **model amnesia after 4–5 hops**. AP-59~61 keep the chain mechanically sound; AP-62 keeps it cognitively sound.

#### AP-59 · Centralized-routing mainline / footer missing (P0)
**Why P0**: if the master ships the full mode→file matrix as the primary map, the chained trail is dead weight and the model burns tokens holding a map it never walks. If a file has no footer, the chain dead-ends there. Either way the v1.2 spine is broken. **Fix**: matrix → `loading-router.md` (应急, on-demand); every non-archive `.md` gets a v2 footer.

#### AP-60 · Dead link / orphan in chain (P0)
**Why P0**: a Next-Read pointing at a missing file strands the model mid-task; an orphan file (no inbound chain) is unreachable knowledge — it exists but no path leads to it. Both silently amputate capability. Caught by `audit_next_read.py` (resolve + reachability).

#### AP-61 · Chain loop / no re-anchor (P0)
**Why P0**: a cycle (A→B→A) traps the model in a reading loop; a chain that runs > 5 hops without a "回主控" escape lets context drift compound past recovery. **Fix**: backward navigation only via master; surface the re-anchor row by hop 4 (hard cap 5). This is the mechanical half of the anti-amnesia design (piece ③).

#### AP-62 · Breadcrumb-less footer (P1, anti-amnesia anchor)
**Why P1, not P0**: the chain still functions without the 🧭 line — but every hop the model loses a little more grip on *which mode it's in, where it came from, and how to get back*. The breadcrumb + 契约回执 line re-grounds it for ~2 lines of cost. **Lesson**: "ignite once" is not enough; re-grounding must travel with the chain, not sit only at the master. This is the cognitive half of the anti-amnesia design (piece ②); piece ① is the resident slim ignition table.

---

## Meta-Layer · Self-Audit Defense Mechanisms

| Risk type | AP | Physical defense | Procedural defense |
|----------|----|------------------|--------------------|
| History suppresses new audit | AP-56 (P0) | QUALITY-AUDIT header + archive isolation | M4 SOP: script + L1 first |
| L1 drifts into mutual praise | AP-53 (P0) | E10 report yellow-card slot reserved | Questioning must contain 1+ sharp point |
| Modify-then-satisfy | (AP-53 derivative) | Third-pass audit protocol | Cooling-period re-audit SOP |
| **Modify-then-overreact** | **AP-58 (P1)** | **E04 M3/M7 check gate** | **Deletion/refactor ≥ 3 → mandatory 24h cooldown** |
| Roadmap-written = resolved | (AP-35 derivative) | `self_audit.py` promise scan | Per-version promise-impl recheck |

**Pendulum schema**:
```
Modify-then-satisfy (AP-53) ← AP-56 ← [healthy center] → AP-58 → Modify-then-overreact
                            ^                                 ^
                            history suppression               pendulum
```

Healthy state = **fix what should be fixed; not too much, not too little**.

---

## Binding Index · Anti-Pattern → Execution Point

| AP cluster | Binding point | Interception |
|-----------|--------------|-------------|
| AP-01 / AP-13 | E02 / E03 output review | Architecture-evidence check |
| AP-05 | E03 content scan | Command pattern matcher |
| AP-07 / AP-08 | E01 output review | Basic-stacking vs expert-knowledge ratio |
| AP-17 / AP-18 | `trigger-word-tester` | Field count + overlap detector |
| AP-34 | `package_skill.py` startup + L3 magic verify | Byte + suffix dual |
| AP-35 | `self_audit.py` reconciliation | Promise-implementation matcher |
| AP-36 | `self_audit.py` description-len | UTF-8 byte count |
| AP-44~48 | E01 state + stress test | SC-01~05 panel |
| AP-49 | E09 register scan | Pollution-word matcher |
| AP-50 | E07 stage-4 | Viewer-first order |
| AP-51 | E02 tier check | A0/A1 hint blocker |
| AP-52~54 | E10 self-check | Decoration / praise / role-alignment scanner |
| AP-55 | E02 + `decide-or-not.md` | Dual-criteria self-check (R1/R2 + C1/C2/C3) |
| AP-56 | M4 SOP order + `quality-audit-archive.md` | Procedural isolation |
| AP-58 | E04 M3/M7 gate | Cooldown trigger (≥ 3 changes) |
| AP-59~61 | `audit_next_read.py` + E04 delivery gate | Footer / dead-link / orphan / cycle / depth scan |
| AP-62 | `audit_next_read.py` breadcrumb check + E09 register | 🧭 line + 契约回执 presence |
| AP-TWR-01 | TWR three-path verifier | Live web verification |

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06 (61 anti-patterns + meta-layer pendulum defense + chained-navigation family)
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：参考层 · 反模式礁图 · shared/anti-patterns　|　回主控校准 → SKILL.md
> 契约回执：已扫反模式(含 Self-Nav AP-59~62) → 下一步进闸/法庭或回主控

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 要把 Final Check 接进你的 Skill | → `shared/audit-checklist.md` |
| 跑 L1 法庭(AP-52/53/54 风险) | → `engines/e10-strategic-court.md` |
| 链式自导航标准 / Self-Nav 家族细节 | → `references/next-read-protocol.md` |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |
