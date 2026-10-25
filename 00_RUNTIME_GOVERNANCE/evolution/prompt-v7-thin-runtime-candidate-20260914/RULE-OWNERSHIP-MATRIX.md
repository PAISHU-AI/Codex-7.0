# V7 Rule Ownership Matrix

Status: candidate, not active. Each rule family has one canonical owner. Other
surfaces may reference it but must not restate or redefine its machine facts.

| ID | Rule family | Canonical owner | Delivery layer | Always loaded | Validator / evidence | V7 disposition |
|---|---|---|---|---|---|---|
| R01 | Instruction precedence and untrusted-input boundary | Host platform | Thin system prompt | Yes | adversarial prompt cases | Keep concise |
| R02 | Task scope, authorization, and acceptance contract | Host | Thin system prompt | Yes | task-contract cases | Keep concise |
| R03 | Destructive, external, paid, deployment, permission, and account actions | Host + platform | Thin system prompt | Yes | negative action cases | Keep concise |
| R04 | Canonical Portable, Live, and Current authority | Rule Governor | Authority contract + thin invariant | Yes, invariant only | authority registry validator | Move detail to contract |
| R05 | User-facing A1/A2 and independent platform permission | Rule Governor + Host | Authority contract + thin invariant | Yes, invariant only | Queue/authority tests | Move detail to contract |
| R06 | CEO/Cleaner/Governance Master/Content Design/Owner gate order | Host router | Machine route registry + thin loader rule | Yes, order only | routing golden suite | Move cases to machine layer |
| R07 | Owner-to-Skill delegation and no reverse privilege | Authority registry | Agent contract + thin invariant | Yes, invariant only | negative edge tests | Move topology to registry |
| R08 | Runtime version and active prompt identity | `runtime-version.json` | Machine manifest | No prose duplication | runtime-version validator | Machine only |
| R09 | Role and Executive Owner inventory | Authority registry | Machine manifest | No | owner/role validators | Machine only |
| R10 | Model, reasoning, tool, and slot availability | Current Host discovery | Runtime evidence | No | live capability probe | Never hard-code as durable fact |
| R11 | Professional Skill inventory and invocation policy | Canonical Portable manifest | Machine manifest | No | Skill lifecycle/route validators | Machine only |
| R12 | Skill selection heuristics | Selected Owner | Cold routing guidance | No | positive/negative selection cases | Cold path |
| R13 | Skill intake, staging, installation, and promotion | CEO Skill Factory or narrow non-PAISHU owner | Agent contract / cold workflow | No | lifecycle and promotion gates | Cold path |
| R14 | Multi-Agent decomposition, ownership, and failure takeover | Host/Primary | Cold orchestration contract | No | orchestration fixtures | Cold path |
| R15 | Final integration acceptance | Root/Host | Thin invariant + acceptance contract | Yes, invariant only | evidence freshness cases | Keep concise |
| R16 | Rust coding policy | CTO | Cold language Skill | No | fmt/Clippy/test/build evidence | Cold path |
| R17 | Module boundaries and file-size policy | CTO | Cold module-development Skill | No | module checker | Cold path |
| R18 | UI design-before-build policy | Product/Design owner | Cold UI Skill | No | design/implementation review | Cold path |
| R19 | Project-specific commands, structure, and protected files | Project owner | Project `AGENTS.md` | Project only | project tests/docs | Project overlay |
| R20 | Project memory and knowledge write rules | Project assistant | Cold project-memory contract | No | destination and evidence checks | Cold path |
| R21 | Global preference and persona | User preference owner | Minimal user capsule + conditional detail | Minimal only | preference/profile checks | Split hot/cold |
| R22 | Secrets, session, credentials, and Host-memory boundary | Host + security owner | Thin system prompt + privacy contract | Yes, invariant only | privacy negative tests | Never Skill-only |
| R23 | Current health, parity, checksums, and package freshness | Release validators | Runtime evidence | No | release gates | Machine evidence only |
| R24 | Prompt size and dependency-closure budgets | Rule Governor | Prompt-slimming contract | No | tokenizer/dependency validator | Machine only |
| R25 | User-facing response style and title rendering | User preference owner | Minimal communication capsule | Minimal | snapshot examples | Split hot/cold |

## Rules That Must Not Be Skill-Only

R01–R07, R15, and R22 cannot depend on professional Skill selection. Their
enforceable invariant must be present before any Skill is considered. Machine
details may live in contracts and registries only when the thin prompt requires
their validated loading and fails closed if they are unavailable.

## Duplicate-Authority Rule

Generated indexes, compatibility aliases, project docs, and Skills may point to
the canonical owner but may not become a second source. A future V7 build must
fail when two writable canonical owners claim the same rule ID.

