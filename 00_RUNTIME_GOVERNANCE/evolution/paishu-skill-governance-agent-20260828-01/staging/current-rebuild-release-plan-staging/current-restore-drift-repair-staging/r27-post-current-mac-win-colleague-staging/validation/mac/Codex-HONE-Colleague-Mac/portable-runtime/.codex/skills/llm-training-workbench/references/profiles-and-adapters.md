# Profiles And Versioned Adapter Cards

Verified against official first-party documentation and releases on 2026-07-19. These are
command previews, not executed setup. Effects: `D=DOWNLOAD`, `G=GPU`, `A=AUTH`, `$=SPEND`,
`R=REMOTE_MUTATION`.

## Core and data

### `llm-training` semantic replacement

Use the current [PyTorch optimization loop](https://docs.pytorch.org/tutorials/beginner/basics/optimization_tutorial/)
as the minimum local correctness pattern. A CPU smoke test proves only the loop, never LLM
quality. Pin PyTorch and hardware evidence for a real run.

### `huggingface-tokenizers`

Current official docs: [Tokenizers](https://huggingface.co/docs/tokenizers/index). Local file
read; no network when the file already exists:

```python
from tokenizers import Tokenizer
tokenizer = Tokenizer.from_file("tokenizer.json")
encoding = tokenizer.encode("<UserName> test")
assert len(encoding.ids) == len(encoding.offsets)
```

Test Unicode/CJK/emoji, offsets, special-token IDs, UNK rate, truncation, padding,
normalization, and serialization hash.

## Distributed profile

### `huggingface-accelerate`

Official docs: [Accelerate](https://huggingface.co/docs/accelerate/index).

```bash
accelerate launch train.py
```

The launcher is local, but `train.py` may cause `D/G`. Validate single-process parity,
gradient accumulation, mixed precision, unique samples per rank, and resume.

### `pytorch-fsdp`

Official API: [FSDP2 fully_shard](https://docs.pytorch.org/docs/stable/distributed.fsdp.fully_shard.html).

```python
from torch.distributed.fsdp import fully_shard
for block in model.blocks:
    fully_shard(block)
fully_shard(model)
```

```bash
torchrun --standalone --nproc_per_node=2 train.py
```

Effect `G`. Shard bottom-up, create the optimizer after sharding, and test world-size-aware
checkpoint load.

### `distributed-llm-pretraining-torchtitan`

Official source: [TorchTitan](https://github.com/pytorch/torchtitan). Interfaces track
specific PyTorch builds; do not mix nightly examples with a stable stack.

```bash
MODULE=llama3 CONFIG=llama3_8b ./run_train.sh
```

Effects `D/G`, often multi-GPU. Validate loss trend, tokens/s, MFU, memory, checkpoint,
resume, and single-/multi-rank numerical trend.

### `pytorch-lightning`

Official docs: [Trainer](https://lightning.ai/docs/pytorch/stable/common/trainer.html) and
[FSDP](https://lightning.ai/docs/pytorch/stable/advanced/model_parallel/fsdp.html).

```python
trainer = L.Trainer(accelerator="gpu", devices=2, strategy="fsdp", deterministic=True)
trainer.fit(model, train_loader, val_loader)
```

Effect `G`. Run `fast_dev_run`, validate/test, deterministic seed, checkpoint resume, and
strategy parity before scaling.

## Post-training profiles

### `peft-fine-tuning`

Official docs: [PEFT quicktour](https://huggingface.co/docs/peft/quicktour).

```python
from peft import LoraConfig, TaskType, get_peft_model
cfg = LoraConfig(task_type=TaskType.CAUSAL_LM, r=8, lora_alpha=32,
                 lora_dropout=0.1, target_modules="all-linear")
model = get_peft_model(model, cfg)
model.print_trainable_parameters()
```

Model loading normally causes `D/G`. Verify trainable parameters, base-model immutability,
held-out quality, memory, and adapter save/load/merge.

### `fine-tuning-with-trl`

Official docs: [TRL quickstart](https://huggingface.co/docs/trl/quickstart). Experimental
APIs are explicitly unstable.

```bash
trl sft --model_name_or_path Qwen/Qwen2.5-0.5B --dataset_name trl-lib/Capybara
```

Effects `D/G`. Freeze dataset and tokenizer revisions; inspect reward, KL, entropy, length,
and independent held-out quality for preference or RL work.

### `axolotl`

Official docs: [Axolotl quickstart](https://docs.axolotl.ai/docs/getting-started.html).

```bash
AXOLOTL_DO_NOT_TRACK=1 axolotl train examples/llama-3/lora-1b.yml
```

Effects `D/G`. Freeze YAML and all revisions. The environment flag disables optional
anonymous tracking; never rely on a default telemetry assumption.

### `unsloth`

Official docs: [Unsloth fine-tuning](https://unsloth.ai/docs/models/qwen3.5/fine-tune).
Only the training adapter is in scope; Studio, web search, code execution, provider keys,
and `curl | sh` installers are excluded. Effects `D/G`.

Validate loss/output parity against native TRL, held-out quality, speed, memory, adapter
merge/export, chat template, and no silent CPU fallback.

### `simpo-training`

Official source and paper: [SimPO repository](https://github.com/princeton-nlp/SimPO),
[NeurIPS 2024 paper](https://arxiv.org/abs/2405.14734). Treat its reproduction stack as
historical and version-sensitive.

```bash
ACCELERATE_LOG_LEVEL=info accelerate launch scripts/run_simpo.py training_configs/llama-3-8b-instruct-simpo-v2.yaml
```

Effects `D/G`. Compare preference benchmarks, output length, readability, and general
capability regression; preference loss alone is insufficient.

### `slime-rl-training`

Official source: [slime quick start](https://github.com/THUDM/slime/blob/main/docs/en/get_started/quick_start.md).
Container pulls, model/data conversion, Ray, rollout services, and GPU placement are all
separately gated.

```bash
docker pull slimerl/slime:latest
```

Effects `D/G` and `$` on paid infrastructure. This mutable tag is documentation evidence,
not an approved production pin. A real plan must replace it with a reviewed digest.

## SAE interpretation profile

### `sparse-autoencoder-training`

Official docs: [SAELens training](https://decoderesearch.github.io/SAELens/training_saes/).

```python
from sae_lens import LanguageModelSAERunnerConfig, LanguageModelSAETrainingRunner
sae = LanguageModelSAETrainingRunner(cfg).run()
```

Effects `D/G` and potentially large local activation storage. Validate reconstruction,
sparsity, dead features, model loss recovered, cross-seed stability, blind semantic review,
and causal interventions. Do not infer monosemantic truth from one feature label.

