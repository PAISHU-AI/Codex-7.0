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
