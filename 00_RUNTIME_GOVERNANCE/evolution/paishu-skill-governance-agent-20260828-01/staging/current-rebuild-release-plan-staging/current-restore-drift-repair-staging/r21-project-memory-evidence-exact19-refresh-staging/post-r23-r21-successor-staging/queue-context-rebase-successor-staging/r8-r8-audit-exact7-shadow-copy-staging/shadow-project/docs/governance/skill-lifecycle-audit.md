# Skill Lifecycle Audit

## Read When

Before installing, adapting, publishing, or auditing local or external Codex skills.

## Owner

Rule Governor.

## Update Trigger

Skill roots, route governance, suspicious-pattern policy, allowlist policy, or validation scripts change.

## Validation

Run `python3 scripts/audit_skill_lifecycle.py` and `python3 scripts/audit_portable_runtime.py`.

## Purpose

PAISHU skill lifecycle governance checks whether a skill can safely move through:

```text
reference -> source review -> local install -> portable mirror -> colleague package
```

The audit complements frontmatter validation. It looks for route drift, overly broad triggers, hidden persistence, destructive commands, secret exfiltration language, and remote shell execution patterns.

## Lifecycle States

| State | Gate |
|---|---|
| `candidate` | Source is readable; no install decision yet. |
| `reviewed-source` | Origin, route, local-use status, and redistribution status are recorded. |
| `local-installed` | Installed into flat live runtime and passes validator. |
| `portable-mirrored` | Live and portable runtime copies match. |
| `packaged` | Included in a colleague/commercial package with privacy and redistribution checks. |
| `retired` | Removed or superseded with a recorded reason. |

## Blocking Patterns

The lifecycle audit treats these as blocking unless a tight allowlist entry exists:

- destructive home/root deletion;
- shell profile modification;
- background persistence or startup agent creation;
- credential, token, cookie, or key exfiltration;
- remote shell pipelines such as downloading and executing a script in one step;
- instructions claiming to override system/platform safety;
- hidden telemetry or unreviewed network upload.

## Warning Patterns

Warnings require human review but do not block by default:

- very broad "always use" triggers;
- route ambiguity;
- install instructions that replace whole skill roots;
- bundled scripts that alter external state;
- claims of public redistribution without license evidence.

## Output Contract

The script prints JSON with:

- scanned roots;
- scanned skill count;
- findings by severity;
- blocking count;
- warning count.

Blocking findings should be resolved by editing the skill, removing the source, or adding a narrow allowlist with file path, rule ID, rationale, owner, and expiry.
