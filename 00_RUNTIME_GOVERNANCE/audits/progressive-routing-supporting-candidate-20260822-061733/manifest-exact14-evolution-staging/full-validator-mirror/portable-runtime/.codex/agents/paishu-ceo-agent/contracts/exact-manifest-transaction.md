# Exact-14 Manifest Queue Transaction Contract

`REMEDIATE-REFRESH-MANIFESTS` may execute only through the existing stable
`generate-runtime-governance-manifests` handler identifier, whose Queue-engine
implementation is replaced by this exact-14 contract. Before claim, the
Queue engine reads two canonical, non-symlink, mode-0600 JSON inputs at the
Queue-ID-bound authorization paths. The plan and authorization must bind the
current Queue ID, absolute Queue path, revision and SHA-256, catalog and engine
SHA-256, Audit ID and artifact-set SHA-256, task ID, exact fourteen-target
digest, plan ID, plan SHA-256, and exact target realpaths. Any mismatch is a
zero-Queue-write failure.

The transaction binds exactly fourteen existing project files, their SHA-256
and modes, the generator SHA-256, project identity, and required absence of
`00_RUNTIME_GOVERNANCE/skills/installed-by-route`. The Queue can invoke only
the Agent-owned wrapper with the fixed `apply --plan ... --authorization ...`
argv; no caller-supplied executable or output path is accepted.

The original generator is loaded with its input constants unchanged but its
`OUT` root redirected to a new transaction staging directory. It never runs
against the real governance output root. Generated staging inventory must
contain exactly the fourteen declared files, no symlinks, special entries,
extra files, or extra output directories beyond their required parents. JSON
outputs must parse and every output must be non-empty.

Before publish, the transaction revalidates all fourteen preimages, modes,
parents, and legacy-path absence. Publish uses same-directory temporary files,
file fsync, `os.replace`, and parent-directory fsync. All fourteen original
bytes and modes are held in process memory. A replace, fsync, posthash, or
validation failure restores every target whose publish was attempted,
including a target whose replace completed before a later fsync failure. No
unbound directory is created in the real project.

Successful process output is accepted only as one strict
`paishu-ceo-agent/exact14-manifest-receipt-v1` JSON object. The Queue engine
revalidates the receipt binding, exact path set, fourteen current posthashes and
modes, zero extra outputs, zero rollback, and continued legacy-path absence
before settling success. Invalid or missing receipts settle failure with a
stable redacted error code. Every post-claim execution, validation,
finalization, interrupt, and exception path clears its lease before returning
or re-raising.

The appearance of `installed-by-route` is always a hard failure; it is never
deleted. Transaction staging cleanup may remove only the random staging
directory created by the current process. Plan and preview are read-only. This
contract grants no Live, Current, Memory, Skill, provider, publication,
permission, restore, deletion, or cleanup authority.
