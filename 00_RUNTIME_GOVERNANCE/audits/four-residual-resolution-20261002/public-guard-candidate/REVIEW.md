# Public distribution guard code candidate

Owner: paishu-cto-agent under the existing CEO bounded handoff.
Status: candidate complete; Primary acceptance and Root Source approval pending.
Mutation authority and new public grants: false.

The candidate adds one standalone gate and changes two public builder callers, plus one focused test file.
The authoritative source files, v1/v2/v3 selector SDK, restore scripts, Queue,
Live, Current, source-review rights and Memory remain unchanged.

Review `candidate.diff`, `EXACT-TARGETS.json`, `FOCUSED-TESTS.txt`,
`CTO-RECEIPT.json` and `CURRENT-DEPENDENCY-PLAN.json`.

The gate requires paired `PAISHU_PUBLIC_SELECTION` and
`PAISHU_PUBLIC_SELECTION_SHA256` inputs. The policy must use
`paishu/public-distribution-selection-v1`, an exact `public` or `colleague`
scope, a valid UTC interval, the current review-manifest hash, and nonempty
selected Skill entries. Each entry binds the review row, the complete tree
inventory and every file's source, license and notice evidence. Source bytes
must match the mapped component hash. A frontmatter-only license reference,
pending/internal/no-distribute record, missing component, stale evidence or
duplicate entry rejects the build. The policy digest binds a separately reviewed
decision; this code neither verifies the reviewer's identity nor grants rights.
No public policy is issued by this candidate.

Both builders gate before output/staging. Colleague builds require all three
vector-kit Skills in the selected set before staging. Runtime copying includes
only selected Skill trees across `.codex/skills` and `.agents/skills`, with
recheck before copy, per-tree destination inventory verification and recheck
after copy. Other existing profile behavior is preserved.

Twelve focused tests pass, including real candidate builder early-entry calls
against synthetic fixtures and the actual project. The actual valid internal
v3 policy rechecks successfully and is rejected by the public gate. There are
338 actual review records, of which 213 remain manual-review-required. These
negative calls create zero production package outputs. Positive testing covers
bound synthetic trees and their actual selected-copy result; no complete
production positive build, vendor execution or package release gate was run.

The current ZIP contains both builder members and has no new gate member.
The existing raw build_asset Source/ZIP hash difference is brand scrubbing;
that difference alone does not make the baseline Current stale.
Source application therefore requires a new source finality envelope and
Current capture review. Current6 and exact14 data are a plan copied from the
rights owner's dependency snapshot; refresh and obtain exact authorization
before applying them. This candidate executes no Current rebuild.

Prompt trace guard: B0 is the existing caller baseline; B1 is the bounded
business candidate. B2 is a no-op after self-review: no confirmed process traces
require removal. This does not represent independent acceptance.

The clean-code Skill's referenced `.claude` lint/type/i18n helpers are absent;
AST parsing and focused unittest supply the actual available validation.
