# Training Evaluation Protocol

## Shared controls

- Freeze data revisions, split hashes, preprocessing, tokenizer, seed, hardware, precision,
  batch/accumulation math, checkpoint, inference settings, and scoring code.
- Compare against an unmodified baseline under the same configuration.
- Keep train, tuning/dev, forward-test, and protected regression cases separate.
- Report uncertainty, failed runs, excluded samples, length effects, and cost.

## Profile metrics

| Profile | Minimum evidence |
|---|---|
| `CORE_TRAIN` | held-out loss/perplexity or task metric, checkpoint roundtrip, throughput, memory |
| `DISTRIBUTED` | single-process parity, all-rank completion, batch math, tokens/s, memory, resume/reshard |
| `POST_TRAIN` | baseline/candidate task metric, adapter parameter count, save/load/merge roundtrip, capability regression |
| `RL_POST_TRAIN` | reward/verifier validity, KL/entropy/length, rollout/train log-prob consistency, independent held-out judgment |
| `SAE_INTERPRET` | reconstruction MSE/FVE, L0/L1, dead features, model loss recovered, cross-seed stability, causal intervention |

## Reject conditions

Reject a result for data leakage, changed metrics, missing baseline, no held-out set, failed
resume, silent CPU fallback, unstable seed sensitivity, regression below a protected floor,
or a speed/quality claim that cannot be reproduced from the locked packet.

