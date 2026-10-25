# Root-owned Agent asset create-only promotion

Read When: Installing the three new post-failure acceptance assets through an independent Root transaction.
Owner: Independent Root Rule Governor; CTO produces isolated candidates only.
Update Trigger: Create-only schema, exact target set, publication or evidence checks change.
Validation: Root frozen 36-case evaluation, independent holdouts, new module tests and unchanged legacy promoter tests.

This is an independent additive Root governance contract, not an EVOLVE_AGENT v1/R4 promotion or substituted waiting history. Existing evolution_engine.py and all old promotion validation rules remain unchanged. The project promoter exposes create-inspect, create-apply and create-verify as explicit commands delegated to agent_asset_create_promotion.py.

Only these files may be created beneath portable-runtime/.codex/agents/paishu-ceo-agent: scripts/post_failure_acceptance.py, contracts/post-failure-acceptance.md, tests/test_post_failure_acceptance.py. All three must be missing. Parent directories must already exist, be real directories and contain no symlink ancestors. Existing targets, including broken symlinks, make whole-batch preflight fail without target writes. No placeholders, replacement, target deletion, Live sync, Current build, Host memory mutation or provider execution is allowed.

Root supplies externally verified bundle and authorization SHA-256 values. These values authenticate the locally reviewed input bytes only; they do not authenticate an actor cryptographically or grant platform filesystem permission. Authorization binds exact targets, bundle, source candidate, independent evaluation, frozen specification, provenance, dispatcher/module hashes and receipt path, with a UTC validity window. The candidate cannot authorize or install itself.

The exact JSON fields are defined by BUNDLE_KEYS, AUTH_KEYS, ARTIFACTS and TARGET_KEYS in the module. Schema prefix is paishu-rule-governor/agent-asset-create-. Inventory digests use UTF-8 JSON, sorted keys, compact separators and ensure_ascii=False. Root candidate/evaluation/provenance schema suffixes are candidate-v1, evaluation-v1 and provenance-v1. No R3/R4 history fields are accepted. The independent evaluation must match the frozen specification's complete case IDs with boolean true results, zero critical failures and a genuine frozen-before-candidate ordering.

The module performs a second full preflight before exclusive receipt creation. A private mode-0700 temporary directory under the transaction root holds fully written, mode-correct, fsynced candidate bytes. os.link publishes each exact target atomically without overwrite using anchored no-follow target-directory descriptors. Only the private temporary name is then removed, leaving target link count one. Parents, source hashes and authorization lifetime are rechecked before each publication; target bytes and parent identity are checked afterwards.

There is no multi-file atomicity or rollback guarantee. The PREPARED/APPLYING receipt records exact created paths, device/inode and posthash. A fault after one or more publications returns FAILED_MANUAL_CHECK and never deletes a canonical target, including a third-party replacement. Private temporary cleanup does not touch canonical paths. A process crash can interrupt receipt writing; such a receipt requires independent reconstruction from external execution evidence, never automatic replay. Replay refuses existing targets or receipt files.

Successful state is PORTABLE_CREATED_VERIFIED_AWAITING_A2. create-verify rechecks exact receipt fields, UTC timing, all original input bindings, target identity/hash/mode and denied mutation flags. This does not claim Live or Current settlement. New installation invalidates any old binding that pins dispatcher/source bytes; construct a newly reviewed binding and fresh acceptance evidence. Never rewrite an old accepted receipt or frozen Queue to keep it current.

```sh
python3 -B scripts/apply_agent_evolution_promotion.py create-inspect --project-root "$PROJECT" --bundle "$BUNDLE" --bundle-sha256 "$BUNDLE_SHA"
python3 -B scripts/apply_agent_evolution_promotion.py create-apply --project-root "$PROJECT" --bundle "$BUNDLE" --bundle-sha256 "$BUNDLE_SHA" --authorization "$AUTHORIZATION" --authorization-sha256 "$AUTHORIZATION_SHA" --receipt "$RECEIPT"
python3 -B scripts/apply_agent_evolution_promotion.py create-verify --project-root "$PROJECT" --bundle "$BUNDLE" --bundle-sha256 "$BUNDLE_SHA" --authorization "$AUTHORIZATION" --authorization-sha256 "$AUTHORIZATION_SHA" --receipt "$RECEIPT"
```
