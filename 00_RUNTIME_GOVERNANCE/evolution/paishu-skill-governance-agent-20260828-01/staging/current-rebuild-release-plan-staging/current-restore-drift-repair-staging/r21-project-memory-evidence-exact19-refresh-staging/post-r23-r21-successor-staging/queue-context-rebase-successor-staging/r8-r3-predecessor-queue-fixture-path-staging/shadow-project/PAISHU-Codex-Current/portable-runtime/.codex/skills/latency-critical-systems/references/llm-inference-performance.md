# LLM Inference Performance Adapters

Verified from official first-party sources on 2026-07-19. Commands are evidence-backed
previews and were not executed. Effects: `D=DOWNLOAD`, `G=GPU`, `R=LOCAL/REMOTE SERVICE`.

## FlashAttention

Official source: [Dao-AILab/flash-attention](https://github.com/Dao-AILab/flash-attention).
The classic package and newer FlashAttention generations have different hardware/software
matrices; bind the exact release, PyTorch, CUDA/ROCm, GPU architecture, dtype, head dimension,
sequence length, causal mode, and dropout.

```bash
python3 -m pip install flash-attn --no-build-isolation
pytest -q -s tests/test_flash_attn.py
```

Effects `D/G`; installation compiles native GPU code. Do not run from this reference.
Acceptance requires forward and gradient comparison with PyTorch SDPA, correctness under all
target shapes/modes, warmups, p50/p95/p99, throughput, and peak memory. A claimed multiplier
without these conditions is marketing evidence, not a result.

## TensorRT-LLM

Official command docs: [trtllm-serve](https://nvidia.github.io/TensorRT-LLM/commands/trtllm-serve/index.html).

```bash
trtllm-serve TinyLlama/TinyLlama-1.1B-Chat-v1.0 --host 127.0.0.1 --port 8000
```

Effects `D/G/R`; it may download a model and starts a local service. Bind TensorRT-LLM,
NVIDIA driver, CUDA, GPU, model support, precision/quantization, build/runtime config, and
shutdown. Compare logits or generated outputs to a frozen reference, then measure TTFT,
TPOT/ITL, end-to-end latency, throughput, concurrency, memory, startup, and failure recovery.
Quantization cannot pass on latency alone; its quality floor is protected.

## Shared benchmark contract

Use identical model/revision, tokenizer, requests, lengths, sampling, batch/concurrency,
hardware, precision, warmup, power state, and correctness scoring. Report unsupported cases,
compilation/build time, cache effects, variance, and failures. Never install, start, deploy,
or spend from a Skill example without exact current approval.

