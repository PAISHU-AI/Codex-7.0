# Knowledge Refresh Three-Asset Pilot Preflight

## Status And Boundary

- Business date: `2026-09-17`
- Packet status: `landing_complete_no_cutover`
- Mutation authority: `false`
- Candidate build: `validated_in_isolated_temp`
- Current-selection cutover: `not_authorized_and_not_performed`
- Provider/vector write: `not_authorized`
- Source/KB mutation performed: three new review assets only; legacy unchanged

This packet freezes the current prestates for the proposed three-asset pilot.
It is not an apply plan and does not assign final JD entries, stable knowledge
IDs, target sibling paths, current-selection changes, or vector operations.

The isolated candidates are available at
`/private/tmp/paishu-kb-refresh-pilot-candidates-20260917`. Their deterministic
tree digest is
`sha256:80cf9c67f680190f9a6669a6c6a6e8bb2fcb07dbfafe74e3c72562bfcf6fe9d5`.
This location is review evidence only and is not the registered knowledge root.

## Frozen Ledger

- Ledger: `knowledge-refresh-ledger__20260917.md`
- Ledger digest:
  `sha256:12b40ffea3055980f4a0e42abaf5330ba0a1f6da2340819bfa384967d0b1040e`
- Generator SHA-256:
  `sha256:210dd650098320feb82aaf674f41b75ebd218c40ab493db3c98b6fec9da012df`
- Test SHA-256:
  `sha256:959c4a4cd741fa1ed639173aea5410c21795e536020b20c3095f55c5ad13ae22`
- Verification: 20/20 unit tests passed; Python compilation passed; two
  independent JSON processes were byte-identical.

## Exact Pilot Prestates

| Legacy asset | Class | Status / access | Source / KB | Asset tree SHA-256 | Batch ID | Current projection |
|---|---|---|---:|---|---|---|
| `02_SOP/agent-system-prompt-intake-sop` | A | `review` / `confidential` | 1 / 1 | `sha256:58d784a5c0709ebb253655d57011daf72e901c0b80cf31cc5cbc6c2361f85110` | `W0-A-bef3fdf7373c` | review, non-retrievable, publish hash matches |
| `02_SOP/ai-project-proposal-review-sop` | A | `review` / `confidential` | 2 / 2 | `sha256:0d2d36741186212c283a1518c84f8551bf87a5bfd35ac19a79785d76c76d0d83` | `W0-A-4ea93dbf1500` | review, non-retrievable, publish hash matches |
| `01_FAQ/ecommerce-operations-faq` | A | `active` / `internal` | 1 / 1 | `sha256:ec8c5d511b9f021dacd664abc90e4bddcf1e13fcb851958154b24ca8c2844f02` | `W0-A-114cf499bf83` | active-default-retrieval, publish hash matches |

### Source and KB hashes

`02_SOP/agent-system-prompt-intake-sop`

- SOURCE `source/source-reference.md`:
  `sha256:1ecc1ae6534681fb3f54c373108b641fa0659b313cb10cc930fb9b35ea965482`
- KB `kb/agent-system-prompt-intake.md`:
  `sha256:688817e7884d8f391a86f2264decff4a311db64798bd7960edbe32df46ae4bc4`

`02_SOP/ai-project-proposal-review-sop`

- SOURCE `source/extraction-pack-reference.md`:
  `sha256:c244f80bc4ca69b9e1242681ae105ca21124a553e7264a16ebd511b155c46f87`
- SOURCE `source/source-reference.md`:
  `sha256:31ffae87c3778f20540a9a75a3a4a339169f2b9e3d9a8c6b973e7df9a17d3c22`
- KB `kb/ai-project-proposal-review-sop.md`:
  `sha256:1ffc408915f193a87aece621edd43344914f5451277caa43c225f7450f385394`
- KB `kb/rag-cards.md`:
  `sha256:34ca05f3a713d438c7010058d0ec696b2ecce40ddabda20dec180764cc0e16b8`

`01_FAQ/ecommerce-operations-faq`

- SOURCE `source/source-register.md`:
  `sha256:f0c2ad04dcf556e40b0793205727fe279656b161acbfc0b17181388dd4329c72`
- KB `kb/faq.md`:
  `sha256:b2a999d43d804287d8a1c960aedfd5b9028f61c4a2579b111820198b420f7016`
- The legacy metadata also cites `kb/faq.md` as a source. The pilot must split
  that self-reference into provenance plus a typed knowledge relationship.

## Owner Decisions Required Before Apply

1. Accept one semantic home for each asset. Current bounded proposals are:
   `65` for the Agent prompt-intake workflow, `51.03` for the project-review
   operating SOP, and `53` or a reviewed ecommerce-domain FAQ home for the
   ecommerce FAQ. These are proposals, not assigned JD entries.
2. Assign final JD entries and stable `knowledge_id` values; do not derive them
   from `02_SOP`, `01_FAQ`, or vector publication numbers.
3. Freeze the exact new sibling target paths and filenames after those identity
   decisions. All candidates initially remain `review` and non-current.
4. Approve whether the active ecommerce FAQ may later switch current selection.
   That cutover is A2 and does not imply vector reingestion.
5. Give each of the eight manifest-unmapped assets in the Phase 0 receipt an
   explicit `intentional_exemption`, `projection_pending`, or another reviewed
   disposition. No vector record is created by this decision packet.

Any source/tree hash drift, target-path change, ownership conflict, or need for
provider/vector access invalidates the apply binding and requires a refreshed
packet.

<!-- PAISHU_META updated_at=2026-09-17T15:33:39+08:00 last_verified_at=2026-09-17T15:33:39+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
