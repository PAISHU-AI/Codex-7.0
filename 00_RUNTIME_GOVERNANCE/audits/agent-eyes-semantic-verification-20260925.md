# Agent Eyes Global Skill Recognition Verification — 2026-09-25

Read When: Reviewing `agent-eyes` discovery, semantic selection, or observation-validator readiness.
Owner: Runtime integration + Rule Governor.
Scope: The user-managed `agent-eyes` Skill in Canonical Portable and its Live mirror. This is a bounded verification record, not a release or mutation approval.
Mutation Authority: `false`.

## Result

- The Skill remains `intent-routed`; `agents/openai.yaml` has `policy.allow_implicit_invocation: true`. Portable and Live have the same 23 governed files and no content differences when derived `__pycache__` is excluded.
- Two distinct fresh, ephemeral, read-only Codex sessions selected the Skill by task intent without its name in the request: synthetic log-error observation and two-snapshot task-state comparison. Their command events each read Live `agent-eyes/SKILL.md` and the specified synthetic source files.
- A third unnamed log-observation session read the Skill and source, returned a JSON snapshot, and passed `scripts/validate_observation.py` from both Portable and Live with `ok=true` and no structural errors. This validates structure and internal consistency, not the truth of every observation.
- One earlier simple file-existence/content request was answered correctly without an observed Skill-file read. It remains a task-selection boundary, not evidence that global discovery or the intent route is broken. No broadening of the Skill description or trigger is justified by these samples.

## Validator Environment

- Ambient Python lacked `jsonschema`. An isolated `/private/tmp` virtual environment used Python 3.12.14 and the Skill's pinned `jsonschema==4.26.0`; it was not installed into global Python or the Live Skill.
- The Portable Skill passed 62 unit tests. Its observed, changed-with-baseline, partial, and blocked example snapshots passed the official validator. The real generated JSON snapshot passed the Portable and Live validators.
- The Skill already declares this optional validator dependency in `requirements.txt` and its README. There is no missing package declaration to repair.

## Boundaries

- The 16 bundled model-evaluation cases remain `not_run`: their complete preconditions and assertions were not executed by these narrower probes. Do not convert these results into a 16-case pass rate.
- Current-package behavior, plugin Skills, broad cross-Skill routing, and future-session selection reliability were not established here.
- No Skill source, Live mirror, Current package, Host memory, global Python environment, or cleanup target was changed. Synthetic inputs and raw CLI event streams stayed under `/private/tmp` and are not part of this record.

## Source fingerprints

- `SKILL.md`: `sha256:6920cb90e05adb96421e4019d812652038518c30f988f988fec7d55f9936202d`
- `agents/openai.yaml`: `sha256:32a436825f65428db4ffc0a9c763dd367c4a7ee5039ac2c23a20299414955e73`
- `requirements.txt`: `sha256:f9254183cabfb45be4aa9e9b2b02840c2947fd8391c09bb9e7d65e6e4dd1be34`
- `scripts/validate_observation.py`: `sha256:4761151aa48d381ed857e7c45c4d94d9b51bb5394a6a094881c565c717897635`

<!-- PAISHU_META updated_at=2026-09-25T11:56:12+08:00 last_verified_at=2026-09-25T11:56:12+08:00 authority_scope=project source_hash=sha256:6920cb90e05adb96421e4019d812652038518c30f988f988fec7d55f9936202d freshness_status=current supersedes=none superseded_by=none -->
