# Glossary · Terms, Acronyms, Domain Vocabulary

> **Role**: Term reference for skill-forge users. Sparingly cross-linked from other files; entry point for unfamiliar vocabulary.
>
> **Read order**: On-demand · loaded when terminology lookup is needed.

---

## §1 · Core Architectural Terms

| Term | Definition |
|------|-----------|
| **Skill** | An AI-executable architectural asset that encodes methodology / Prompt / SOP into a versioned, scorable, reusable form. |
| **Architectural Skill** | A multi-file Skill with master control + submodules + routing system. Genesis Edition produces only architectural Skills (A2/A3 tiers). |
| **Master Control** | The `SKILL.md` file that serves as Single Source of Truth for a Skill. All submodules defer to it. |
| **Submodule** | A non-master file (engine / shared / reference / template etc.) loaded on demand by master control. |
| **Routing System** | The decision logic in master control that maps user input to engine sequences. |
| **Engine** | A self-contained, invocable unit of work in a Skill's pipeline (e.g., E01 Stethoscope, E10 Strategic Court). |
| **Paradigm** | One of four canonical Skill patterns: Creative / Engineering / Strategy / Educational. |

---

## §2 · Engineering Acronyms

| Acronym | Expansion | Definition |
|---------|-----------|-----------|
| **AP** | Anti-Pattern | A defect pattern to detect and block. skill-forge has 61 APs. |
| **APXX** | Anti-Pattern XX | Specific AP number (e.g., AP-34 = format violation; AP-55 = over-architecting). |
| **SQS** | Skill Quality Score | 10-dimension 100-point quality measurement. |
| **SC-NN** | State Challenge NN | One of 5 state-engineering test scenarios (SC-01 pressure, SC-02 insufficiency, SC-03 sycophancy, SC-04 posturing, SC-05 empathy drift). |
| **TWR** | Task-Website Resolver | Cross-domain mechanism for verifying external identifiers. |
| **SST** | Single Source of Truth | Authority principle: one canonical place defines a fact. |
| **L1** | Leadership Layer 1 | The Strategic Court audit (E10), seven-seat. |
| **MVP** | Minimum Viable Product | Lite-tier delivery shape for sub-70% information sufficiency. |
| **R1-R5** | Register 1 through 5 | The five language registers: Engineering / Strategy / Creative / Educational / Commercial. |

---

## §3 · Modes (M-numbers)

| Mode | Name | Purpose |
|------|------|---------|
| **M1** | Create | Build a new Skill from raw materials |
| **M2** | Upgrade | Add features to an existing Skill |
| **M3** | Rebuild | Re-cast an existing Skill |
| **M4** | Diagnose | Audit and verdict an existing Skill |
| **M5** | Debug | Repair specific identified defects |
| **M6** | (Reserved) | Skipped to avoid renumbering after deprecation |
| **M7** | Precision Refinement | Surgical small changes to a working Skill |
| **M8a** | Verify | Functional testing |
| **M8b** | Optimize | Description-precision tuning |

---

## §4 · Tier Terminology

| Tier | Architectural Meaning |
|------|----------------------|
| **A0** | Single-file Skill (legacy; deprecated in Genesis via AP-51) |
| **A1** | Single-file Skill with internal structure (legacy; deprecated in Genesis) |
| **A2** | Standard architectural Skill (3-7 engines, single domain) |
| **A3** | Production architectural Skill (9+ engines, possibly cross-domain) |

| Tier | Delivery Meaning |
|------|------------------|
| **Lite** | Quick / MVP / time-pressured delivery |
| **Standard** | Default production delivery |
| **Pro** | Audit-ready / regulated / high-stakes delivery |

---

## §5 · Quality Dimensions (D-numbers)

| D# | Name | What it measures |
|----|------|------------------|
| **D1** | Authority | Master control integrity |
| **D2** | Char Budget | Anthropic red-line compliance |
| **D3** | AP Defense | Anti-pattern coverage |
| **D4** | State Engineering | SC-01~05 test pass rate |
| **D5** | Register | E09 register consistency |
| **D6** | Packaging | ZIP+`.skill` compliance |
| **D7** | Doc-Impl | Promise-implementation reconciliation |
| **D8** | Dogfooding | External spec compliance + freshness |
| **D9** | User Journey | Playbooks/tools/examples coverage |
| **D10** | Strategy | L1 court verdict (live; not script-computable) |

---

## §6 · Court Roles (L1)

| Seat | Holder | Theme |
|------|--------|-------|
| 1 | Steve Jobs | Product clarity, user soul |
| 2 | Jeff Bezos | Long-term, customer obsession |
| 3 | Charlie Munger | Inversion, downside |
| 4 | Linus Torvalds | Engineering taste, simplicity |
| 5 | Naval Ravikant | First principles, leverage |
| 6 | Peter Drucker | What is the real business |
| 7 | (Mobile) | Default: Carmack — cross-domain technical dogfood |

---

## §7 · Common Domain Terms (skill-forge-specific)

| Term | Definition |
|------|-----------|
| **Iron Rule** | A non-negotiable constraint enforced at byte-level or hard-procedural level. E.g., TWR "NEVER fabricate" iron rule. |
| **Honest Reservation** | At least one yellow card / sharp critique preserved in L1 audit (AP-53 defense). |
| **Card Priority > Score** | The override rule: 3+ red cards from L1 = Block, regardless of D1-D9 technical scores. |
| **Compliance Trace** | Structured record of what verification path / decision logic produced a given output. |
| **AP-56 Barrier** | Procedural enforcement: independent verdict MUST commit before historical files are consulted in M4. |
| **AP-58 Cooldown** | 24h wait after ≥ 3 structural changes, to prevent modify-then-overreact pendulum behavior. |
| **Pollution Word** | Vocabulary from a non-primary register; signals register drift (AP-49). |
| **Promise Word** | Words like "TODO", "to-add", "next-stage" that promise implementation; orphan promises = AP-35. |

---

## §8 · Cross-Reference to Detailed Sources

| Topic | File |
|-------|------|
| Full AP definitions | `shared/anti-patterns.md` |
| State engineering depth | `references/state-engineering-foundation.md` |
| Skill Asset equation | `references/knowledge-map.md` |
| Court methodology | `engines/e10-strategic-court.md` |
| Mode details | `SKILL.md` § Hard Routing Decision Tree |

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：参考层 · references/glossary　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need conceptual deep dive | → [`./knowledge-map.md`](./knowledge-map.md) |
| Need answer to recurring question | → [`./faq.md`](./faq.md) |
| Need register definitions | → [`./register-glossary.md`](./register-glossary.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |
