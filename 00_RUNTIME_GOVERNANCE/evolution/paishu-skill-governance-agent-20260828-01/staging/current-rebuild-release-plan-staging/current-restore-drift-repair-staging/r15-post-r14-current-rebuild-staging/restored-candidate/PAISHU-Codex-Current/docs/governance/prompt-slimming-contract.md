# Prompt Slimming Contract

## Read When

Before changing the active runtime prompt, full prompt, project `AGENTS.md`,
startup boot rules, or any machine-checkable runtime fact currently expressed
as prose.

## Owner

Rule Governor + Runtime Agent Expert + Project assistant.

## Update Trigger

The prompt size budget, active prompt files, runtime-version contract,
machine-checkable facts, validators, or startup boot contract changes.

## Validation

Run:

```bash
python3 -B scripts/validate_prompt_slimming_contract.py --format json
python3 -B -m unittest tests/test_validate_prompt_slimming_contract.py
```

## Contract

The machine-readable source is:

```text
00_RUNTIME_GOVERNANCE/state/prompt-slimming-contract.json
```

It has:

```text
mutation_authority=false
direct_dispatch=false
```

The prompt-slimming work does not directly edit Portable, synchronize Live,
rebuild Current, create a Queue, clean files, install Skills, or call providers.
It defines what belongs in compact prompts versus contracts and validators.

## Rule

Keep prompts for human/task orchestration and safety boundaries. Move
machine-checkable facts into contracts or validators:

- active prompt filenames -> `runtime-version.json`;
- score bands -> score review system;
- current parity/package status -> runtime health dashboard;
- A1/A2 authority -> action authority levels;
- routing positive/negative controls -> runtime routing controls;
- release-blocking error-code families -> release error-code validator.

## Phase 2 Acceptance

Phase 2 prompt-slimming is acceptable when:

- the contract JSON exists and declares no mutation authority;
- runtime, full, and project prompt files stay under declared line budgets;
- all required contracts exist;
- all required validators exist;
- the validator and tests pass.

Actual prompt deletion or rewrite is a separate future change and must follow
the normal runtime prompt authority gates.
