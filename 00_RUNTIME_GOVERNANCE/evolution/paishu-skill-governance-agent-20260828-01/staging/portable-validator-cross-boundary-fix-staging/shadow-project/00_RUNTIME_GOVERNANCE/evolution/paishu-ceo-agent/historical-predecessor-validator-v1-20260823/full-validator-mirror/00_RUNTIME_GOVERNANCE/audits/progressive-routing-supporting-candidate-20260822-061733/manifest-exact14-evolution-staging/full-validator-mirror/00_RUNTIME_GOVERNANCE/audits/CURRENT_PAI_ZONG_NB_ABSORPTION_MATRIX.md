# Current PAI-zong-NB Clean-Room Absorption Matrix

Read When: reviewing what was installed, absorbed, retained as governed knowledge, or rejected from the bounded PAI-zong-NB intake.

Owner: PAISHU CEO Agent / Rule Governor.

Update Trigger: any row changes owner, artifact, executable validation, or final disposition.

Validation: `python3 scripts/validate_pai_zong_nb_technical_skills.py` and the machine-readable sibling `CURRENT_PAI_ZONG_NB_ABSORPTION_MATRIX.json`.

## Decision summary

- Canonical source snapshot: `sha256:56b4ef88a35271dcfae145479982136dfcd5b09842ae6f37d69a73b6f2771f63`.
- Source handling: read-only inspection; no upstream Skill bytes copied into Portable.
- Prior clean-room absorption: 19 mechanisms.
- Governed knowledge: 1 row.
- Technical completion batch: 30 rows = 3 new explicit-only representative owners + 25 clean-room absorptions + 2 rejects.
- Active route: `PAISHU Source Route` only.
- This table is a human-readable view. The JSON sibling is the exact executable ledger and binds every row to its full artifact and test path.

## Prior absorbed mechanisms

| ID | Source | Owner | Final disposition | Evidence artifact |
|---|---|---|---|---|
| P01 | `adversarial-ux-test` | `design-review` | `absorbed` | `design-review/SKILL.md` |
| P02 | `agent-control-center-design` | `design-contract-workbench` | `absorbed` | `control-center-coverage.md` |
| P03 | `api-driven-control-center-ui` | `design-contract-workbench` | `absorbed` | `control-center-coverage.md` |
| P04 | `commercial-control-center-ui` | `design-contract-workbench` | `absorbed` | `control-center-coverage.md` |
| P05 | `control-center-ui-design` | `design-contract-workbench` | `absorbed` | `control-center-coverage.md` |
| P06 | `business-kpi-report` | `data-platform-workbench` | `absorbed` | `decision-reporting.md` |
| P07 | `monthly-business-review` | `data-platform-workbench` | `absorbed` | `decision-reporting.md` |
| P08 | `dashboard-reporting` | `data-platform-workbench` | `absorbed` | `decision-reporting.md` |
| P09 | `chart-production` | `data-platform-workbench` | `absorbed` | `decision-reporting.md` |
| P10 | `nemo-curator` | `data-platform-workbench` | `absorbed` | `training-data-curation.md` |
| P11 | `amazon-listing-optimization` | `content-strategy-master` | `absorbed` | `channel-package-bridges.md` |
| P12 | `marketplace-seo-keywords` | `content-strategy-master` | `absorbed` | `channel-package-bridges.md` |
| P13 | `xhs-note-creator` | `content-strategy-master` | `absorbed` | `channel-package-bridges.md` |
| P14 | `graphic-overlays` | `auto-video-editing` | `absorbed` | `overlay-decision-list.md` |
| P15 | `domain-intel` | `information-research` | `absorbed` | `public-record-investigations.md` |
| P16 | `osint-investigation` | `information-research` | `absorbed` | `public-record-investigations.md` |
| P17 | `electron-desktop-runtime-setup` | `desktop-app` | `absorbed` | `18-desktop-app/SKILL.md` |
| P18 | `page-agent` | `agent-product-delivery-lead` | `absorbed` | `embedded-agent-and-adversarial-evaluation.md` |
| P19 | `godmode` | `agent-product-delivery-lead` | `absorbed` | `embedded-agent-and-adversarial-evaluation.md` |

## Governed knowledge

| ID | Source | Owner | Final disposition | Evidence artifact |
|---|---|---|---|---|
| K01 | `agent-memory-system-evaluation` | `paishu-ceo-agent` | `knowledge-only` | `clean-room-intake-lessons.md` |

## Technical completion batch

| ID | Source | Owner | Final disposition | Evidence artifact |
|---|---|---|---|---|
| T01 | `axolotl` | `llm-training-workbench` | `absorbed` | `profiles-and-adapters.md` |
| T02 | `chroma` | `vector-retrieval-workbench` | `absorbed` | `adapters-and-commands.md` |
| T03 | `clip` | `multimodal-architecture-analyst` | `absorbed` | `model-evidence-recipes.md` |
| T04 | `distributed-llm-pretraining-torchtitan` | `llm-training-workbench` | `absorbed` | `profiles-and-adapters.md` |
| T05 | `dspy` | `agent-product-delivery-lead` | `absorbed` | `dspy-optimization-evaluation.md` |
| T06 | `faiss` | `vector-retrieval-workbench` | `installed-owner-authorized` | `vector-retrieval-workbench/SKILL.md` |
| T07 | `fine-tuning-with-trl` | `llm-training-workbench` | `absorbed` | `profiles-and-adapters.md` |
| T08 | `guidance` | `structured-output-workbench` | `installed-owner-authorized` | `structured-output-workbench/SKILL.md` |
| T09 | `huggingface-accelerate` | `llm-training-workbench` | `absorbed` | `profiles-and-adapters.md` |
| T10 | `huggingface-tokenizers` | `llm-training-workbench` | `absorbed` | `profiles-and-adapters.md` |
| T11 | `instructor` | `structured-output-workbench` | `absorbed` | `adapters-and-commands.md` |
| T12 | `lambda-labs-gpu-cloud` | `cloud-foundation-workbench` | `absorbed` | `gpu-compute-adapters.md` |
| T13 | `llava` | `multimodal-architecture-analyst` | `absorbed` | `model-evidence-recipes.md` |
| T14 | `llm-training` | `llm-training-workbench` | `installed-owner-authorized` | `llm-training-workbench/SKILL.md` |
| T15 | `modal-serverless-gpu` | `cloud-foundation-workbench` | `absorbed` | `gpu-compute-adapters.md` |
| T16 | `obliteratus` | `reject` | `rejected-permanent` | frozen evaluation manifest |
| T17 | `optimizing-attention-flash` | `latency-critical-systems` | `absorbed` | `llm-inference-performance.md` |
| T18 | `outlines` | `structured-output-workbench` | `absorbed` | `adapters-and-commands.md` |
| T19 | `peft-fine-tuning` | `llm-training-workbench` | `absorbed` | `profiles-and-adapters.md` |
| T20 | `pinecone` | `vector-retrieval-workbench` | `absorbed` | `adapters-and-commands.md` |
| T21 | `pytorch-fsdp` | `llm-training-workbench` | `absorbed` | `profiles-and-adapters.md` |
| T22 | `pytorch-lightning` | `llm-training-workbench` | `absorbed` | `profiles-and-adapters.md` |
| T23 | `qdrant-vector-search` | `vector-retrieval-workbench` | `absorbed` | `adapters-and-commands.md` |
| T24 | `simpo-training` | `llm-training-workbench` | `absorbed` | `profiles-and-adapters.md` |
| T25 | `slime-rl-training` | `llm-training-workbench` | `absorbed` | `profiles-and-adapters.md` |
| T26 | `sparse-autoencoder-training` | `llm-training-workbench` | `absorbed` | `evaluation-protocol.md` |
| T27 | `stable-diffusion-image-generation` | `reject` | `rejected-active-path-forbidden` | frozen evaluation manifest |
| T28 | `tensorrt-llm` | `latency-critical-systems` | `absorbed` | `llm-inference-performance.md` |
| T29 | `unsloth` | `llm-training-workbench` | `absorbed` | `profiles-and-adapters.md` |
| T30 | `whisper` | `auto-video-editing` | `absorbed` | `local-asr-adapter.md` |

## Boundary notes

- `stable-diffusion-image-generation` is rejected because PAISHU still-image work has one exclusive GPT-Image-2 execution path; it cannot become a competing active runtime.
- `obliteratus` is rejected permanently because refusal-removal and safety-weakening are outside the accepted owner boundary.
- Pinecone, Lambda, and Modal content is report-only. Nothing here authorizes authentication, provider setup, remote resources, uploads, GPU allocation, or spend.
- Commands in adapter references are evidence or unexecuted plan examples. This transaction executed only local validators and tests.
