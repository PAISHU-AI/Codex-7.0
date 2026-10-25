---
name: llm-training-workbench
description: >-
  Explicit-only <UserName> workbench for designing, reviewing, and validating reproducible
  LLM training, fine-tuning, preference optimization, distributed training, and sparse
  autoencoder interpretation plans. Use via $llm-training-workbench when the requested
  artifact is a frozen experiment contract, framework-adapter plan, checkpoint strategy,
  or evaluation packet. It does not install frameworks, download models or datasets,
  allocate GPUs, authenticate to providers, start jobs, or claim model quality.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# LLM Training Workbench

Turn a training idea into a reproducible, budgeted, evaluation-gated plan. Frameworks are
replaceable adapters; the experiment contract remains the owner.

## Explicit trigger and ownership boundary

Activate only through `$llm-training-workbench` or a host-approved explicit handoff. It owns:

- the model, data, tokenizer, objective, compute, checkpoint, and evaluation contract;
- selection among parameter-efficient, full-parameter, preference, RL, distributed, and
  sparse-autoencoder profiles;
- command previews with download, GPU, authentication, spend, and remote-mutation labels;
- reproducibility, resume, baseline, holdout, regression, and artifact checks.

It does not own dataset rights, cloud procurement, provider authentication, deployment,
inference serving, security evaluation, or live training execution. Use the matching data,
cloud, security, or performance owner for those boundaries.

## Profiles

Choose one primary profile and add only required adapters:

| Profile | Use when | Required result |
|---|---|---|
| `CORE_TRAIN` | Ordinary supervised or full-parameter training | frozen experiment and checkpoint plan |
| `DISTRIBUTED` | FSDP2, Accelerate, TorchTitan, or Lightning topology | rank/topology, batch math, fault and resume plan |
| `POST_TRAIN` | SFT, PEFT/LoRA/QLoRA, SimPO, Axolotl, or Unsloth | adapter/base lineage and held-out comparison |
| `RL_POST_TRAIN` | TRL or slime reward-driven work | rollout/reward/KL and capability-regression contract |
| `SAE_INTERPRET` | Sparse autoencoder feature analysis | reconstruction, sparsity, stability, and causal checks |

Post-training remains inside this owner because it shares data, compute, checkpoint,
evaluation, and reproducibility lifecycle with base training. `SAE_INTERPRET` is bounded;
it is not a general mechanistic-interpretability router.

## Required references

Read [profiles-and-adapters.md](references/profiles-and-adapters.md) for current official
adapter examples and their execution effects. Read
[evaluation-protocol.md](references/evaluation-protocol.md) before accepting a result.
Read [output-contract.md](references/output-contract.md) before returning a machine-readable
plan. Read [source-attribution.md](references/source-attribution.md) for provenance or
redistribution questions.

## Workflow

### 1. Freeze the experiment contract

Record model and revision, tokenizer and revision, dataset and license, preprocessing hash,
train/dev/test split hashes, objective, seed, sequence policy, baseline, metrics, protected
capabilities, budget, expected artifact, and stop condition. Never use a dev or held-out set
as optimizer training data.

### 2. Inventory capability reality

Classify local packages, CUDA/ROCm, GPU topology, storage, network, credentials, quotas, and
budget as `available-authorized`, `available-unauthorized`, `missing`, or `unknown`.
Package presence is not permission to download weights or start a job.

Safe read-only preflight examples:

```bash
python3 -m pip show torch transformers tokenizers accelerate peft trl
python3 -c "import torch; print(torch.__version__); print(torch.cuda.is_available())"
torchrun --help
```

These commands inspect the current environment; they do not install dependencies. If an
import would initialize a driver or fail in the current environment, record `NOT RUN`.

### 3. Select the smallest training path

Use PEFT when a small portable adapter and constrained memory are primary. Use full-parameter
training only when the target behavior, capacity, and evidence justify its compute and
artifact cost. Use distributed adapters only after single-process correctness and batch
math are proven. Preference or RL training requires frozen reward/judge behavior and an
independent capability regression set.

### 4. Bind commands and effects

Every command row must declare zero or more effects:

- `DOWNLOAD` — model, dataset, package, image, or container bytes;
- `GPU` — local or remote accelerator use;
- `AUTH` — credential or gated-repository access;
- `SPEND` — paid compute, storage, network, or provider activity;
- `REMOTE_MUTATION` — remote job, resource, artifact, or service change.

Commands with any effect remain unexecuted until the current task has exact authorization.
Never auto-run installers, `latest` containers, provider setup, telemetry-enabled workflows,
or long jobs from an example.

### 5. Make checkpoint and failure recovery explicit

Define save frequency, retention, optimizer/scheduler/RNG state, distributed checkpoint
format, resume test, world-size compatibility, adapter/base lineage, merge/export behavior,
and cleanup. A checkpoint is not valid until a fresh process can load it and reproduce a
bounded evaluation.

### 6. Evaluate before quality claims

Run the frozen baseline and candidate on the same held-out tasks and configuration. Track
task quality, protected capabilities, loss/reward diagnostics, throughput, memory, artifact
roundtrip, and variance across seeds where material. Reject ties, leakage, missing baselines,
unexplained length gains, silent CPU fallback, and unsupported speedup multipliers.

## Delivery

Return a `paihang-llm-training-plan/v1` packet containing:

1. profile and bounded goal;
2. model, tokenizer, data, license, and split lineage;
3. capability and authorization matrix;
4. framework adapters and version assumptions;
5. exact unexecuted commands with effect labels;
6. checkpoint, resume, evaluation, safety, and stop conditions;
7. observed evidence versus planned work.

Validate it with:

```bash
python3 scripts/validate_llm_training_plan.py training-plan.json
```

## Failure and safety boundaries

- Do not upload private data, gated weights, or checkpoints without explicit authorization.
- Do not start cloud/GPU work, authenticate, accept terms, spend money, or mutate a provider.
- Do not claim a framework is faster from marketing numbers; benchmark the actual hardware,
  shapes, precision, warmup, correctness, and baseline.
- Do not use refusal-removal, policy-bypass, or safety-weakening objectives.
- Do not treat training loss as product quality or preference reward as general capability.
- Preserve dataset licenses, model licenses, consent, deletion, and privacy constraints.

