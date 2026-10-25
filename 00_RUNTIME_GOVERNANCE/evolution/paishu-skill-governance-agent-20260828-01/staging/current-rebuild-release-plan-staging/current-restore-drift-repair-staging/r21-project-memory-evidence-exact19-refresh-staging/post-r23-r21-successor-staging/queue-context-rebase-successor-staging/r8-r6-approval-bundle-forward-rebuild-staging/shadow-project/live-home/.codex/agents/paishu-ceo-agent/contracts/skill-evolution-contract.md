# Repeated Work And Skill Evolution Contract

Read for `SKILL_FACTORY`. This mode observes repeated work, decides the right
asset class, and executes the complete Agent-owned Skill Factory. It does not
turn this Agent into a Skill, dispatch another Skill as the factory owner, or
install unreviewed code.

## Redacted Repetition Evidence

Only structured fingerprints may enter `scripts/repetition_store.py`:

- slug-like goal class and output type;
- ordered slug-like workflow steps and owner capabilities;
- observable validation status and optional failure category;
- independent run ID, UTC observation time, and SHA-256 source reference;
- `sensitive_data_included: false`.

Never store raw conversation text, prompt text, attachments, customer/user
identity, email, phone, credentials, absolute paths, hidden instructions, terminal
logs, source content, or private tool output. The database is a PAISHU-owned
derived index, not a conversation archive.

An automatic or inferred candidate needs at least three supported occurrences
across at least two independent runs. Counts are necessary but not sufficient.
The automatic threshold is exactly three occurrences and at least two independent
runs; one run can never qualify. The user-sponsored path below never contributes
an occurrence, fabricates evidence, lowers these values, or changes the automatic
query.

## User-Sponsored Direct Qualification

The PAISHU owner may explicitly sponsor creation of one exactly named PAISHU
Skill in the current foreground task. This is an independent qualification path,
not an exception inside repetition evidence. Validate its redacted structured
packet with `scripts/repetition_store.py validate-direct-request`.

The packet must bind the explicit owner intent, exact Skill slug, exact
`skill:<name>` scope, exact future
`portable-runtime/.codex/skills/<name>` target, source reference hash, and
current run. It must state that automatic qualification was not used, preserve
the 3/2 values exactly, retain no raw text or session content, and deny runtime
Skill dispatch and implicit promotion authority.

Qualification authorizes only isolated candidate staging and evaluation. The
same owner search, frozen corpus, deterministic tests, shadow evaluation,
security and lifecycle review, explicit-only default, Portable-first sequence,
separate A3/A4 approvals, Live parity, fresh-session discovery, Current build,
and full release gates remain mandatory. A direct request cannot install,
promote, synchronize, rebuild, or finally validate its own candidate.

## Asset Decision

Search current Skills and owners by capability, not wording, then choose one:

- `extend-existing`: a bounded improvement belongs to an existing owner;
- `new-skill`: distinct repeatable capability with a narrow trigger;
- `knowledge-only`: facts, SOP, evidence, or examples belong in knowledge;
- `automation-only`: deterministic implementation belongs in scripts/automation;
- `reject`: duplicate, unstable, unsafe, sensitive, low-value, or unmeasurable.

Prefer extend-existing and knowledge/automation assets over parallel Skills.

## Owner And Authority Boundary

Every candidate must bind one registered Domain Owner as department director.
After promotion, a Skill remains a subordinate capability for exactly one Owner
per active dispatch. The execution direction is `CEO -> Owner -> Skill`; there is
no direct CEO-to-Skill bypass, reverse privilege, direct Skill escalation, or
unregistered cross-owner interference. A generated Skill cannot become a second
startup router, global router, Agent, Owner, approval authority, or third active
route.

Canonical Portable remains the sole source authority. Candidate staging is A2;
promotion into Portable requires the current audited, exact-target, plan-bound A3
gate and independent host/platform permission. Live and Current remain separate
A4-derived surfaces. Neither a candidate nor a promoted Skill can authorize its
own mirror, installation, discovery claim, or package release.

## Frozen Evaluation

Before editing, freeze task IDs, train/tuning/held-out split, positive/negative/
adversarial cases, deterministic scoring, baseline hash, candidate hash, harness
assumptions, protected metrics, minimum effect, critical cases, and stop condition.

New complex Skills need at least six forward cases and three negative controls.
Existing improvement requires at most four rule-level edits per round, strict held-out gain greater than the frozen minimum effect, no protected-metric
regression, no new critical failure, a rejected-edit log, a three-gated-round
held-out reuse limit, and an explicit stop condition. Ties, noise-level gains,
incomplete evidence, changed scoring, or inconclusive variance are rejects. Use
the Agent-owned `scripts/skill_factory.py`; no professional Skill is a runtime
owner or dependency inside `CEO_SCOPE_V1`.

## Promotion Gates

Required applicable gates, in order. Gates 1-7 are candidate gates.
They are A3 Portable-only gates; the A3 plan is Portable-only. Gates 8-10 are later
derived-surface gates and cannot run under the A3 plan:

1. Agent-owned `scripts/skill_factory.py validate-folder` structure validation;
2. strict frontmatter, concise progressive disclosure, and focused tests;
3. positive, negative, adversarial, and held-out evaluation;
4. lifecycle and security scan;
5. source review and execution-tier verification;
6. compatibility-index and sole-route verification;
7. canonical Portable audit;
8. after a separate exact-target A4 approval and independent host/platform
   permission, exact Portable-to-Live mirror and byte parity;
9. fresh-session registry/discovery check after the authorized Live mirror;
10. after any separately required exact-target A4 approval and independent
    host/platform permission, package/profile/release validation once
    pre-existing blockers close.

An automatic-path final candidate packet uses
`paishu-ceo-agent/skill-factory-candidate-v1` and is validated by
`scripts/skill_factory.py validate-candidate`. It binds redacted repetition
evidence, source/candidate/evaluation hashes, the frozen case counts and scores,
bounded edits, rejected-edit memory, protected metrics, critical cases, stop
condition, every promotion gate, and `runtime_skill_dispatch: false`.

Default generated Skills to explicit-only. Implicit routing, active owner behavior,
router/role/prompt changes, executable code, external dependencies, network/MCP/
Plugin behavior, authentication, remote writes, deletion, permissions, automation,
or background persistence are never automatic promotions.

A user-sponsored direct candidate must additionally carry the validated direct
request digest and `qualification_path=user-sponsored-direct`. It must not carry
an automatic repetition signature or represent owner sponsorship as threshold
evidence.

## Approved Safe Portable Promotion

Inside a host-routed or explicitly invoked `SKILL_FACTORY` run, a user-approved A3 plan may
authorize automatic completion of one narrowly bound Portable-only promotion when the
candidate is PAISHU-owned, local-only, dependency-free, code-free, binary-free,
network-free, authentication-free, explicit-only, and every frozen promotion gate
passes. The approved plan must bind candidate hash, canonical Portable target,
Portable pre-hash, validation set, and cleanup scope limited to staging and the
canonical Portable target. It must not bind a Live or Current target, pre-hash,
approval, or mutation. The same A3 run may promote and verify only canonical
Portable, then must stop with Live and Current pending. No A3 plan can authorize
Live or Current.

A later, separate foreground transaction may mirror the reviewed Portable bytes
to the exact Live target only after a separate exact-target A4 approval and
independent host/platform permission. Byte parity and fresh-session discovery run
only after that authorized Live mirror. Any Current build or replacement likewise
requires its own applicable exact-target A4 approval and independent host/platform
permission; neither derived-surface action inherits the A3 plan.

Any executable code, external dependency, network/MCP/Plugin action, broad trigger,
existing active Skill behavior change, router/role/prompt/AGENTS/policy change,
permission expansion, remote action, delete/overwrite outside the bound targets,
or failed/inconclusive gate stops at Candidate or requires a new A3/A4 approval.
Automatic completion never means background installation.

A user-approved local Web/HTML Skill may include bounded `.html`, `.js`, `.mjs`,
and `.css` files under `assets/`, `scripts/`, or the explicitly authorized
top-level `tests/` directory contract.
Those suffixes grant no execution, network, provider, authentication, permission,
implicit-routing, Live, or Current authority. The no-overwrite promoter must still
enforce manifest equality, file/tree bounds, allowed directories, safe modes,
hidden/secret-adjacent/symlink/special-file rejection, target absence, and atomic
no-replace publication; unsupported executable types such as `.sh` remain denied.

The Agent, its TOML, runtime contract, validators, repetition thresholds, approval
policy, and route policy are protected from self-modification in a candidate
transaction. Two rejected rounds trip the circuit breaker. Installation on disk is
not discovery; report restart/new-session requirements until a fresh registry
surface verifies the candidate.
