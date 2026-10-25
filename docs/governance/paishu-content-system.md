# PAISHU Content System

## Read When

Before evolving, validating, promoting, routing, or packaging the PAISHU content
ecosystem system.

## Owner

Rule Governor + Project assistant + Runtime Agent Expert.

## Update Trigger

The ecosystem registry, content-to-image handoff, Content OS boundary,
content/office suite membership, ecommerce pipeline boundary, or GPT-Image
integration boundary changes.

## Validation

Run the content system validator under
`portable-runtime/.codex/skills/paishu-content-system-engine/`, then focused
suite validators before any A2 plan.

## Status

`PAISHU Content System` completed narrow Portable promotion, authorized Live sync, and authorized Current rebuild for `paishu-content-system-engine`. It is now present under `portable-runtime/.codex/skills/paishu-content-system-engine`, `$HOME/.codex/skills/paishu-content-system-engine`, and `PAISHU-Codex-Current/portable-runtime/.codex/skills/paishu-content-system-engine` as an explicit-only support Skill.

It upgrades the existing `PAISHU Content OS` concept into an ecosystem-level content production system while preserving:

- one final-delivery content owner;
- the sole `PAISHU Source Route`;
- support-only engine behavior;
- the unchanged GPT-Image still-image system.

## Architecture

```text
PAISHU Content System
  -> content registry and support gate
  -> writing stack / human-voice support component
  -> content-file design and cross-format implementation hooks
  -> selected content final owner
  -> optional paishu-content-visual-brief/v1
  -> optional paishu-content-to-image-handoff/v1
  -> selected GPT-Image vertical owner
  -> existing paishu-image-job/v1 and gpt-image-visual-engine
```

The content system may create a visual brief and handoff packet. It may not call
`gpt-image-visual-engine` directly, edit the image registry, use an external
still-image model, or treat code-rendered output as a GPT-Image result.

## Absorbed Components

The following formerly separate system labels are now treated as subordinate
components of `PAISHU Content System`, not independent top-level systems:

- Writing stack / human-voice support: `compact-article-writer`,
  `master-voice-writer`, `human-voice-polisher`, and the lightweight
  `communication-style.md` human-voice gate. These components preserve the
  one-final-owner rule: article owners may call `human-voice-polisher` as
  support, but polishing never creates a second user-facing final.
- Former PPT / PDF / HTML implementation annex: the qualified duties from the
  former hook were absorbed into `final-output-rule.md`,
  `document-visual-design-contract.md`,
  `skill-router-style.md`, and the native carrier QA rules on 2026-07-28. The
  old hook file is removed from the active readable path and must not be used as
  a trigger checklist, implementation annex, or output-scope decider.

## Portable Promotion

Historical A3 promotion source root:

```text
00_RUNTIME_GOVERNANCE/evolution/paishu-content-system-v1-20260721/
```

The promoted engine includes an ecosystem registry, owner routing matrix, two interface schemas, four handoff examples, frozen routing cases, deterministic validation, focused tests, source/security/lifecycle review, a Content OS supersession note, and digest-bound A3 plan/approval records.

A3 scope was narrow: promote only `paishu-content-system-engine` as an explicit-only support Skill first. A4 then added only the lookup-only compatibility-index row, exact Live mirror, and Current package replacement. Broad router hooks and the twelve content vertical owner hooks remain deferred until runtime call-path evidence is separately proven and approved. The former project-level PPT / PDF / HTML implementation hook is no longer a deferred broad router hook or active annex; its qualified rules were absorbed into the unique final-output rule and native carrier validation path.

The current source, Portable target, and Live mirror tree hash is `sha256:76e65cd1f7b9f207714efe050a06c21986afed540f099905a65fe3ff6ab061d3` across 18 files, including the PAISHU proprietary `LICENSE`. Fresh-session control testing showed that `Available Skills` omits same-class explicit-only support/workbench engines such as `gpt-image-visual-engine`, `structured-output-workbench`, `vector-retrieval-workbench`, and `llm-training-workbench`; this is not treated as a content-system install failure when files are readable, policy is explicit-only, and validators pass. The rebuilt Current ZIP checksum is recorded only in `PAISHU-Codex-Current.SHA256.txt`, which remains the checksum authority.

A4 validation passed for package content, checksum, restored-runtime guard, and package freshness. The full final release gate remains blocked by pre-existing global `audit_portable_runtime.py` memory drift and sensitive-name hits, not by `paishu-content-system-engine`, skill parity, routing, Current freshness, or GPT-Image drift.

<!-- PAISHU_META updated_at=2026-09-26T03:15:09+08:00 last_verified_at=2026-09-26T03:15:09+08:00 authority_scope=project source_hash=sha256:62ea5a35e3655ef0d7f8fb25605f9e1a68ed004527c3f8c861ca55d2d3c14aa5 freshness_status=current supersedes=content-system-pending-a3-wording superseded_by=none -->
