# Official Derived Semantics And Delta Attribution

## Outcome

The isolated official-generator run confirms that the promotion should not use
the existing custom derived JSON files wholesale. The safe promotion delta is:

1. add `paishu-srt-whiteboard-animation`;
2. replace `37-skill-distillation-pro` and update its installed-manifest
   description;
3. catch up `print-image-reconstruction` in the stale installed/source/count
   manifests;
4. update only the directly required index, source, tier, review and runtime
   count/group projections.

The assembled tree contained 335 Skills and had normalized tree SHA-256
`sha256:d420dfba9187cfdf1a871016a8ce40772df38929e9323fe87a4b82e57422fe74`.
All official generators ran only in `/private/tmp`; no canonical manifest or
Portable file was written.

## Official semantics used

| Generator | SHA-256 | Relevant semantics |
|---|---|---|
| `generate_skill_source_review.py` | `60f209ec...f632` | shallow top-level frontmatter parser, explicit frontmatter license first, adjacent LICENSE/COPYING recognition, sorted Skill folders |
| `generate_runtime_governance_manifests.py` | `5e9e2ef0...1239` | same shallow description parser, compatibility index mapping, sorted installed/source rows and runtime counts |
| `generate_skill_execution_tiers.py` | `f4e1e77c...0cc9` | sorted names and exact `allow_implicit_invocation:false` detection |

## Required delta versus current targets

| Area | Required change |
|---|---|
| Whiteboard | new installed/source/tier/review/index records and Portable count/group increments |
| Distillation | replace Skill tree and update its installed description only |
| Print image | add the already-canonical Skill to stale installed/source manifests and count/group projections |

`print-image-reconstruction` is not new work from this intake. It already exists
in Portable, the compatibility index, source review and execution tier. Its
absence from `installed-skills-portable.json`, `skill-sources.json`, source
Markdown and the 333-count runtime fields is earlier manifest lag.

## Drift that must not be promoted

The custom promotion builder expands folded YAML descriptions, while the
official runtime parser returns the shallow scalar `>-`. This creates 89 staged
description differences. The current target already matches the official
after-state for the 88 existing affected Skills; only the new Whiteboard record
appears in that 89-name comparison. Therefore the custom staged
`installed-skills-portable.json` must be replaced by a current-target-based
minimal reconstruction.

The custom builder also creates 16 license changes, mostly changing official
`Apache-2.0` recognition to `license-file-present`; it also overrides the
explicit PAISHU frontmatter license for `fpv-camera-path-director`. Current
target records already match the official after-state. Do not promote those 16
changes.

The full Runtime Governance generator output is also out of scope. Besides the
necessary Skill counts and compatibility groups, it refreshes memory counts,
timestamps, Live/custom-Agent manifests, prompts, rules, README files and other
surfaces. The isolated snapshot observed live memory `267 -> 262` and Portable
memory `317 -> 324`; those are unrelated runtime drift, not this promotion.

## Minimal validator-consistent construction

- Use the staged compatibility index: its only substantive new capability row is
  Whiteboard; print-image is already present.
- Rebuild `installed-skills-portable.json` from the current target, then insert
  the official print-image and Whiteboard records and replace the Distillation
  record. This reconstruction was proven byte-semantically equal to the official
  335-record after-state.
- Rebuild `skill-source-review.json` from the current target plus the official
  Whiteboard record. Freeze `generated_at` to the plan time; the official check
  does not compare that field.
- The existing staged tier JSON, source-review Markdown and source Markdown are
  exact matches to the isolated official outputs.
- The staged source JSON is semantically equal to official output; normalize
  formatting only if exact byte identity is required.
- Keep the staged runtime governance manifest only as a minimal current-target
  projection: change the three Portable Skill counts and the live/Portable
  compatibility-group counts. Preserve memory counts, actual project paths and
  unrelated fields.

Do not invoke the full Runtime Governance generator during this bounded
promotion. Do not include Berkshire, Live, Current, memory reconciliation,
provider, cleanup, deletion, prompt, Agent or rules changes.
