# 验证记录

验证时间：2026-08-05（Asia/Shanghai）

## 结果

- Direct request：`validate-direct-request` 通过；digest `sha256:2cfb3b3575600976a48a25c083e4f1cf558b3a08181c6043a1abef205df9954e`。
- Internal capability registry：5 个 capability、17 个 task binding，当前 hash `sha256:73fd39009a4cd0ed556d4ddfaf375c225549f85b92c9905a7134e51f0608fe71`，校验通过。
- Source/case schema：20 个来源、12 个 E2 公开案例、12 个 E0 合成案例；六行业各 2 个；3 组源到 Skill reference 字节映射通过。
- 导航与长度：20 个本地导航链接通过；`SKILL.md` 99 body lines、5,457 bytes；所有 Markdown reference 低于 6,000 字符。
- Frozen evaluation：8 held-out、4 negative、3 adversarial；static contract score 从 baseline 0.0667 到 candidate 1.0，gain 0.9333；关键案例零失败。该结果只证明静态契约覆盖，不证明商业结果或未来模型行为。
- Skill Factory folder validator：通过；`SKILL.md` SHA-256 为 `bdba21530f5cc43b781727f5161147916862e76e3cc56ce3e318fa566118fea6`。
- ZIP：magic、单顶层目录、11 个文件成员字节映射、`unzip -t` 全通过。
- Package SHA-256：`8c944b99e8cab4a50af6cb372696da6148413f2b47765a3c567ec635e7171332`。
- 项目知识闭环文档校验：`knowledge-skill-closed-loop-v1` 通过，errors 为空。
- 初始知识治理只读审计：metadata 85/85 完整、mutations=0；两项 `KG-SOURCE-HASH-MISMATCH` 已归因为既有 `ecommerce-operating-methodology` 与 `paishu-business-methodology`，不是本工作台造成。
- 初始边界证据：Portable、Live、Current 和向量均未修改；后续变更只按 `closure-plan-20260806.json` 与 `external-apply-plan-20260806.json` 的精确授权推进。

## 复现命令

```bash
python3 -B knowledge-retrieval/06_RESEARCH/business-format-strategy-workbench/scripts/validate_asset.py \
  --package knowledge-retrieval/99_COMPILED_SKILLS/business-format-strategy-workbench.skill
python3 -B knowledge-retrieval/06_RESEARCH/business-format-strategy-workbench/skill-source/business-format-strategy-workbench/scripts/validate_workbench.py
python3 -B /Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/skill_factory.py \
  validate-folder knowledge-retrieval/06_RESEARCH/business-format-strategy-workbench/skill-source/business-format-strategy-workbench
unzip -t knowledge-retrieval/99_COMPILED_SKILLS/business-format-strategy-workbench.skill
shasum -a 256 knowledge-retrieval/99_COMPILED_SKILLS/business-format-strategy-workbench.skill
```

## 2026-08-06 授权闭环验证

- Canonical Portable、Live 与候选树哈希三方一致：`7095fba2d16cdeda3ebfc285869d71c4ff7b6ce3484b4427ba6dbbda7241907a`。
- Portable 与 Live 均通过 CEO Skill Factory folder validator；`SKILL.md` SHA-256 为 `bdba21530f5cc43b781727f5161147916862e76e3cc56ce3e318fa566118fea6`。
- 向量写入前创建独立 PostgreSQL 17 custom-format dump，并通过 `pg_restore --list`（TOC 46）；未运行备份保留期删除。
- `paishu-global-v2` 增量 ingest：`ingested=1`、`skipped=86`、`failed=0`；新文档 revision 1、3 chunks。
- 发布源与数据库 normalized content hash 一致：`6fb74d97c495364e825f452f1500267da729face046b9dd8cf14c2e705276e33`。
- 三条检索 smoke 均未返回该文档，符合当前 `review` 状态与服务 `status='active' AND enabled` 的默认检索门禁；这证明未审核资产没有泄漏，不代表 active retrieval 已通过。
- 两项既有 `KG-SOURCE-HASH-MISMATCH` 本事务未修改或修复。
- 真正的新 Codex host 会话发现为 `manual_check/deferred`；独立进程的 Live 文件结构和字节验证不能冒充 host-session discovery。

## 未执行

Current rebuild、restore、freshness、checksum、final release、删除、provider 登录/上传均未执行。项目根不是 Git repository，因此采用精确 pre-hash、计划摘要、目标后哈希与治理审计作为证据。

## 2026-08-06 内容审核与 active retrieval 提升

- Fresh host-session discovery：当前新任务会话的可用 Skill registry 已暴露 `business-format-strategy-workbench`，且 Live Skill 文件可读；Portable 与 Live validator 均通过。
- 内容审核：`validate_asset.py` 通过，12 个 E2 公开案例、12 个 E0 合成案例、六行业各 2 个、20 个导航链接、3 个 source-to-skill 映射、frozen evaluation 门槛与 ZIP 字节映射均通过。
- 执行边界：该资产继续 `explicit-only`；`PUBLIC_RESEARCH` 不输出内部决策、盈利承诺、自动最佳业态、因果结论、医疗建议或法律/政策判断；`INTERNAL_DECISION` 缺 E4 时继续 `WAITING_E4`。
- 向量服务前置检查：`paishu-kb health` 通过，服务为 `paishu-vector-knowledge-service`，collection_count=1，active enabled document_count=70，disabled_document_count=77，chunk_count=851。
- 知识治理审计：本资产 missing=0、changed=0、enabled_extra=0；仍有两项既有 `KG-SOURCE-HASH-MISMATCH`，与本资产无关。
- Active retrieval：87 号发布文档已更新为 `source_status=active`、`vector_publish_status=active`、`retrieval_policy=active-default-retrieval`；数据库 document_id `74edc4b7-6efb-4316-9af2-081e816d12ca`，revision 2，3 chunks，enabled=true。
- 默认检索 smoke：`paishu-kb search "业态战略工作台 公开证据 INTERNAL_DECISION 缺 E4 WAITING_E4" --top-k 3` 前三条均命中 87 号文档，返回 metadata `source_id=business-format-strategy-workbench`、`retrieval_policy=active-default-retrieval`。
- 派生编号修复：`scripts/build_vector_publish_root.py` 固定 `ai-job-efficiency-suite-intake` 为 88、`business-format-and-value-chain-boundary` 为 89，避免新增 review 资产挤占旧 external_id；88/89 已写入数据库但保持 `status=review`、`enabled=false`。
- 最终知识治理审计：`python3 -B scripts/audit_knowledge_governance.py` 通过，findings=0，publish_records=89，database_documents=166，missing=0，changed=0，enabled_extras=0，disabled_extras=77。
- 向量服务最终状态：`paishu-kb health` 通过，collection_count=1，active enabled document_count=71，disabled_document_count=79，chunk_count=866。

<!-- PAISHU_META updated_at=2026-08-06T00:44+08:00 last_verified_at=2026-08-06T00:44+08:00 authority_scope=project source_hash=sha256:7fb8f22c6cb67ddda563a05ccee153cec59d9533cc46f3142d68e4b4bff2898f freshness_status=current supersedes=none -->
