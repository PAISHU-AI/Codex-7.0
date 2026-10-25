# Release-Blocking Error Codes

## Read When

Before interpreting Queue validation failures, restore retry failures,
package/freshness blockers, permission denials, or release-critical runtime
errors.

## Owner

Runtime Agent Expert + Rule Governor + Project assistant.

## Update Trigger

The Queue engine, restore retry preflight, Current package contract, release
freshness checks, or stable redacted error-code policy changes.

## Validation

Run:

```bash
python3 -B scripts/validate_release_error_codes.py --format json
python3 -B -m unittest tests/test_validate_release_error_codes.py
```

## Contract

Release-blocking errors must use stable redacted families. Reports may include
`error_class`, `error_code`, output hashes, byte counts, task ids, and bounded
event windows. They must not include raw command output, raw exception text,
secrets, tokens, private account data, or unbounded session content.

## Required Families

| Family | Required Code Prefix / Codes | Blocks |
|---|---|---|
| Queue ledger validation | `QUEUE_*` | Queue continuation, cancellation, supersede, or release claims when schema, catalog hash, state, fixed task definition, authority path, post-audit binding, or failure summary is invalid. |
| Restore retry | `RESTORE_RETRY_*` | Generic retry of restore readiness; only the dedicated restore preflight may reset a restore task. |
| Handler input and manifest preflight | `HANDLER_INPUT_*`, `MANIFEST_WRITE_*` | Claim or command execution when inputs or write roots are missing, unreadable, symlinked, outside root, or not regular/directories. |
| Permission and filesystem | `FILESYSTEM_PERMISSION_DENIED`, `FILESYSTEM_OPERATION_FAILED`, `COMMAND_PERMISSION_DENIED` | Filesystem/tool actions that lack platform permission or fail at the filesystem layer. |
| Command execution | `COMMAND_TIMEOUT`, `COMMAND_EXIT_*`, `VALIDATOR_EXIT_*` | Command timeout, non-zero command failure, or validator failure after claim. |
| CLI/input | `JSON_UTF8_INVALID`, `CLI_ARGUMENT_INVALID`, `TASK_NOT_FOUND` | Invalid JSON, CLI argument, or task selection input. |

Minimum exact codes currently required by the validator:

```text
QUEUE_CATALOG_HASH_DRIFT
QUEUE_SCHEMA_MISMATCH
QUEUE_LEDGER_INVALID
RESTORE_RETRY_PREFLIGHT_REQUIRED
RESTORE_RETRY_PREFLIGHT_NOT_READY
RESTORE_RETRY_PREFLIGHT_MUTATED_STATE
HANDLER_INPUT_NOT_FOUND
HANDLER_INPUT_OUTSIDE_ROOT
HANDLER_INPUT_SYMLINK
MANIFEST_WRITE_PARENT_SYMLINK
MANIFEST_WRITE_ROOT_NOT_WRITABLE
FILESYSTEM_PERMISSION_DENIED
FILESYSTEM_OPERATION_FAILED
COMMAND_PERMISSION_DENIED
COMMAND_TIMEOUT
COMMAND_EXIT_
VALIDATOR_EXIT_
JSON_UTF8_INVALID
CLI_ARGUMENT_INVALID
TASK_NOT_FOUND
```

## Scoring And Release Use

- A release-critical current failure in any required family is X evidence for
  the score review until resolved.
- A missing error-code mapping is itself a P1 maintainability issue; if raw
  output or secret-bearing details are persisted, it becomes P0.
- Error codes do not authorize remediation. They only classify failure.
- A successful health dashboard, checksum match, or score report does not clear
  an error-code blocker without the owning validator or Queue gate passing.
