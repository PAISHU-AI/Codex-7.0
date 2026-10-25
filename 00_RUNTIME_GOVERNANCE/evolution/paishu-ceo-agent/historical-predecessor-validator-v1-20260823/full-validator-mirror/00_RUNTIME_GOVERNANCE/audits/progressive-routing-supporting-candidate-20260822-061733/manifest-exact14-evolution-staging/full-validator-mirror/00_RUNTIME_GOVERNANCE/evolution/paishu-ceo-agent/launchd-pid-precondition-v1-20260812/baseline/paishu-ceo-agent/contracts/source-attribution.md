# Source Attribution

This PAISHU-owned personal custom Agent was synthesized from the owner's explicit
CEO Agent request, the supplied G01-G15 categories, current PAISHU governance, and
the current official Codex custom-agent and app-server contracts.

The carrier is a standalone Codex custom Agent TOML, not a Skill. The conversation
helper uses the supported app-server `thread/list` and `thread/read` surfaces. The
desktop host `list_threads` and `read_thread` capabilities are documented as an
equivalent host-controlled source; neither path authorizes raw session copying.

The Agent-owned capability families are defined in
`contracts/internal-capability-registry.json`. The former package operator,
generic production audit, system Skill creator, measured instruction optimizer,
and Agent-product delivery Skill are provenance sources only. Their selected
mechanisms were rewritten into Agent contracts, deterministic scripts, queue
owners, and validators; every source has `runtime_dependency=false` and cannot be
dispatched inside `CEO_SCOPE_V1`.

Canonical Portable is the sole runtime source authority. Bounded execution and
governance participants include `paishu-ceo-agent`, its five internal capability
IDs, the independent Rule Governor/security/runtime/project roles, current
project rules, the runtime-version contract, manifests, and deterministic
release gates. These participants enforce or validate the canonical source; they
do not become additional source-authority owners. Source attribution never
creates a second entrypoint or runtime dependency.

No third-party Skill body, binary, dependency, credential, hidden prompt, raw
conversation, or private tool output is bundled. Python helpers use only the
standard library.
