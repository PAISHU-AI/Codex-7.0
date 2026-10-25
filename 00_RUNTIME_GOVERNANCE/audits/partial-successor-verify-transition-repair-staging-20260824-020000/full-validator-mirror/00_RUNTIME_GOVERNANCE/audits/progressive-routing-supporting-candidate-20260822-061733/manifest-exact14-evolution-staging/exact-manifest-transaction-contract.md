# Exact-14 Manifest Transaction Contract

The transaction binds exactly fourteen existing project files, their SHA-256 and modes, the generator SHA-256, project identity, and the required absence of `00_RUNTIME_GOVERNANCE/skills/installed-by-route`.

The original generator is loaded with its input constants unchanged but its `OUT` root redirected to a new transaction staging directory. It never runs against the real governance output root. Generated staging inventory must contain exactly the fourteen declared files, no symlinks, special entries, extra files or extra output directories beyond their required parents. JSON outputs must parse and every output must be non-empty.

Before publish, the transaction revalidates all fourteen preimages, modes, parents and legacy-path absence. Publish uses same-directory temporary files, file fsync, `os.replace`, and parent-directory fsync. All fourteen original bytes/modes are held in process memory. A replace, fsync, posthash or validation failure restores every touched target from its preimage. No unbound directory is created in the real project.

The appearance of `installed-by-route` is always a hard failure; it is never deleted. Transaction staging cleanup may remove only the random staging directory created by the current process.

Plan and preview are read-only. Apply requires a mode-0600 exact authorization. The wrapper grants no Live, Current, Memory, Skill, provider, publication, permission or cleanup authority.
