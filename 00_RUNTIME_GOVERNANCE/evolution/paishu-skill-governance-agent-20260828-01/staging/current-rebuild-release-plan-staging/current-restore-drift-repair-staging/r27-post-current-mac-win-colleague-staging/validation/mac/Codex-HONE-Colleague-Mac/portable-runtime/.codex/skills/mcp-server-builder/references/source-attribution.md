# Source Attribution

Read When: Auditing this skill's origin, license, exclusions, or future upstream refreshes.
Owner: <UserName> Rule Governor.
Update Trigger: The source repository is reviewed again or the adapted workflow changes materially.
Validation: Confirm the pinned commit and bundled Apache-2.0 license remain present.

## Reviewed Source

- Repository requested: `https://github.com/ComposioHQ/awesome-codex-skills`
- Canonical repository after redirect: `https://github.com/composio-community/awesome-codex-skills`
- Reviewed commit: `9c9da64cf1bbea611d43dd14a10788d55369b353`
- Reviewed path: `mcp-builder/`
- Source license: Apache License 2.0 in the source skill folder
- Review date: 2026-07-17

## <UserName> Adaptation

This is a modified, provider-neutral adaptation named `mcp-server-builder`.

Retained mechanisms:

- workflow-first MCP primitive design;
- bounded context and actionable errors;
- strict typed tool contracts and operation annotations;
- safe transport testing;
- protocol, host, security, and realistic agent-use evaluation layers.

Changed or added:

- current-official-documentation gate for protocol and SDK selection;
- <UserName> owner, authority, mutation, secret, and provider boundaries;
- explicit tools/resources/prompts separation;
- SSRF, path, arbitrary-execution, output-bound, cancellation, and host-security checks;
- current Python/TypeScript stable-line warning and dependency-bound requirement;
- concise progressive disclosure instead of multi-thousand-line bundled framework guides.

Excluded from the adaptation:

- the upstream OpenAI-powered evaluation harness;
- scripts that read model credentials or call external models;
- bundled dependency installers and unconstrained package commands;
- stale static SDK examples that should be verified from official sources;
- Composio/Rube setup, authentication, provider catalogues, and remote execution behavior.

The modified files carry this notice as required by Apache-2.0 redistribution terms.

