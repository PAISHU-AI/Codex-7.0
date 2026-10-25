# Ecommerce Validator PyYAML Independence Debug Report

## Read When

When `final_release_check.sh` or `validate_ecommerce_six_blades.py` fails in `quick_validate.py` with `ModuleNotFoundError: No module named 'yaml'`.

## Owner

Debugger + Rule Governor.

## Update Trigger

The ecommerce six-blades validator, strict Skill frontmatter parser, or release Python runtime changes.

## Validation

Run `python3 -B scripts/validate_ecommerce_six_blades.py`, `python3 -B -m unittest tests.test_skill_frontmatter_yaml -v`, and `bash scripts/final_release_check.sh --package PAISHU-Codex-Current`.

## Symptoms and Reproduction

- The six ecommerce Skills and all 95 artifact tests were present, but the permanent release gate stopped before later package checks.
- Running `python3 -B scripts/validate_ecommerce_six_blades.py` reported six identical failures from the Codex system `quick_validate.py`: `ModuleNotFoundError: No module named 'yaml'`.
- Both the default Python and the bundled workspace Python lacked ambient PyYAML, so changing interpreters did not resolve the gate.

## Root Cause

`validate_ecommerce_six_blades.py` delegated frontmatter validation to a system-skill helper whose process imports PyYAML. The project release contract did not own that dependency, even though the project already had a stricter standard-library YAML-safe frontmatter parser and validator in `audit_portable_runtime.py`.

## Fix

- Replaced the external `quick_validate.py` subprocess call with the project-owned `validate_skill()` function from `audit_portable_runtime.py`.
- Kept validation fail-closed: required fields, allowed top-level keys, YAML-safe scalar parsing, name rules, description rules, and malformed mapping-separator rejection remain enforced.
- No package dependency was installed, no network request ran, and no Skill content was weakened.

## Verification

- Ecommerce six-blades: `ok=true`, six business Skills, zero orchestrator Skills, one orchestration contract, 95 unit tests, six compiled packages.
- Strict frontmatter regression: 2/2 tests pass, including rejection of an unsafe plain mapping separator.
- Project evidence audit: zero errors and zero warnings after recapturing the validator hash.
- Final V5.5 release gate: PASS after rebuilding the Current package.

## Regression Risk and Prevention

- Importing project validation logic couples the ecommerce validator to `audit_portable_runtime.py`; changes to that parser must continue to run its focused tests and the full release gate.
- Do not reintroduce an ambient `yaml` dependency into permanent package gates unless it is explicitly owned and provisioned by the project runtime.
- Keep one canonical strict frontmatter implementation for Portable audits and focused Skill-suite validators.
