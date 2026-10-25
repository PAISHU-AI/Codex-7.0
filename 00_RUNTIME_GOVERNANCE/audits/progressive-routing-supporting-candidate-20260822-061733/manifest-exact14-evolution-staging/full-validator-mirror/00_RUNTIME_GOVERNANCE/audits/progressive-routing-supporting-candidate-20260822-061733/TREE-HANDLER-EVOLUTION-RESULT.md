# Tree Handler Evolution Result

Status: `partial_blocked_on_catalog_registry_hash_binding`; `mutation_authority=false`.

The approved four-target isolated candidate was implemented under `tree-handler-evolution-staging/paishu-ceo-agent/`:

- Registry candidate: `e9e78877628029f2284db5674465b598aeed2681a9d0064636db5408cabcf240`
- Contract: `edd94191aa350a2ba3a59287eca15447f68fe767168490d452db6fd9a831903d`
- Handler: `0c3c77a0fec7e962aba95a06a0d41b0c9862c474c7f7249b3edfec03b5700fca`
- Focused tests: `25cec26bb17ec785fb114a77d94d2f2a735c2283ff24a3bb0f5d4648361ad4be`

Validation: 16/16 frozen cases passed, including 3 positive, 6 negative, 5 adversarial and 2 held-out; syntax passed; secret scan found zero hits. The handler enforces personal-only rights, exact eight-file inventory/tree digest, symlink/extra/traversal/case-conflict rejection, same-parent staging, no-overwrite, fsync, atomic no-replace publish and staging-only pre-publish cleanup.

The full isolated Agent overlay validator then failed closed with `catalog registry hash mismatch`. The executable catalog pins `capability_registry.sha256`; therefore the approved four-target candidate cannot become promotable without a fifth target updating that single hash pointer. No catalog candidate was created because the approved transaction prohibited catalog modification.

New Rule Governor proposal: `TREE-HANDLER-RULE-GOVERNOR-PROMOTION-PROPOSAL.json`.

- Five-target digest: `88b141b48c0fca088b41013daf7dd758b3dc9e5e7808deb099ee12fa7f911768`
- Plan digest: `2858c29adb99ea17f361c168f14d12da9fef2ca92bb05f1ad29aef399cec83af`
- Proposal SHA-256: `46fe6827595bd06745957cdbe86b6f28dcecd1c5a26c8fdc605b17dd3fa6f135`
- Expected catalog posthash after the one allowed pointer replacement: `e929f115e06faef82971b399d70ce8504c8f47c178a0284637d7749b2d238441`

Portable Agent, catalog, task_queue, runtime-version, global Queue rev111, Portable Skills, Live and Current remain unchanged.
