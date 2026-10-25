---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-51-PAISHU-BUSINESS-METHODOLOGY-06-PARAGRAPH-EVIDENCE-INDEX-FF501D657F42"
knowledge_id: "KB-51-PAISHU-BUSINESS-METHODOLOGY-06-PARAGRAPH-EVIDENCE-INDEX-FF501D657F42"
title: "逐段证据索引"
version: "1.0"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01", "SRC-20260917-001-02", "SRC-20260917-001-03", "SRC-20260917-001-04", "SRC-20260917-001-05", "SRC-20260917-001-06", "SRC-20260917-001-07", "SRC-20260917-001-08", "SRC-20260917-001-09"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-17"
last_verified_at: null
last_reviewed: "2026-07-22"
review_due_at: "2026-09-17"
effective_until: null
tags: ["JD-51", "internal", "待复核"]
supersedes: null
superseded_by: null
---

# 逐段证据索引

## Applicable scope

- Proposed mapping: `50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology`
- Mechanical candidate conversion only; owner review and acceptance are pending.

## Core knowledge

# 逐段证据索引

## Read When

需要追溯《PAISHU商学方法论》的段落级来源、执行 RAG 调试、向量发布复核或公开使用前事实核验时。

## Owner

Knowledge Base Architect + PAISHU Knowledge Steward.

## Update Trigger

新增源文件、重跑段落抽取、修正清洗规则、或刷新 `paishu-global-v2` 派生投影时。

## Validation

解析 `source/paragraph-evidence/paragraph-evidence-manifest.yml` 与 JSONL；运行禁用词扫描、知识治理审计、向量服务 health 和 source-backed search。

## Summary

- 状态：`active`，仅代表内部检索可用。
- 总段落数：940
- 原始全文复制：否。
- 旧机构、课程批次、相关人员和参与者反馈：已排除或泛化。
- 对外使用：仍需事实、数字、公司案例和授权边界核验。

| Family | Paragraphs |
|---|---:|
| global | 153 |
| philosophy | 301 |
| strategy | 183 |
| supplement | 303 |

## Files

- `source/paragraph-evidence/paragraph-evidence-manifest.yml`
- `source/paragraph-evidence/paragraphs.jsonl`
- `source/paragraph-evidence/philosophy.jsonl`
- `source/paragraph-evidence/global.jsonl`
- `source/paragraph-evidence/strategy.jsonl`
- `source/paragraph-evidence/supplement.jsonl`
- `source/paragraph-evidence/rejected-spans-summary.yml`
- `knowledge-retrieval/10_GOVERNANCE/vector-publish/30_PAISHU商学方法论_逐段证据级知识库.md`

## Evidence and source mapping

- Legacy KB: `kb/06-paragraph-evidence-index.md`
- Candidate source: `SRC-20260917-001-01, SRC-20260917-001-02, SRC-20260917-001-03, SRC-20260917-001-04, SRC-20260917-001-05, SRC-20260917-001-06, SRC-20260917-001-07, SRC-20260917-001-08, SRC-20260917-001-09` at `00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml`

## Conflicts, uncertainty, and missing information

- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending.

## Usage boundary

- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.
