# 第二阶段向量治理文字修正计划

- 修正计划摘要：`6056ede1ec9ec862a46f319fc55e0ece7f0029e9529b1dc89adf87529373902e`
- 来源向量计划：`7f85a4d9c84bd1dc1aa453754e01645219b00760f5c82e1150e437716ff3106a`
- 精确目标：3 份 internal 文档
- 原因：检索验收发现迁移期治理说明与当前 active/vector 状态矛盾。
- 核心知识变化：`false`
- enabled 前后态：`52 → 52`
- 当前状态：只冻结计划，尚未修改文件或再次写入向量。

## 目标

| knowledge_id | pre SHA-256 | post SHA-256 |
|---|---|---|
| KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-01-WORKBENCH-METHOD-25C7F0690F68 | `9266a1f09c8e700ebde96812d75f2da87becc4c84830e5f393a160b5436e0b96` | `159f163aff7e507b75cff47b34b18c4207a7936c7ab843ff149232ee483d564c` |
| KB-52-AI-CONTENT-ENGINEERING-COURSE-EXECUTION-PLAYBOOK-D60FAEE4BC54 | `aebe6df0cebadd18ca5ed66faf8d1ea08cc91167627a2505423ffb1b5b73389b` | `567754eaef4d8c9046cb13c4ae2da342a753f112f59b44cfa73f8d6dabf387a7` |
| KB-65-ECOMMERCE-SIX-BLADES-ECOMMERCE-SIX-BLADES-SPEC-40B4F9577FA6 | `0ceb9d22c08168a8076a18be832a1207a2078f63f4f8ed0681889ad97e31e39f` | `2a00046454dd47541bccb6644854a12133c40793cb2bd50b1f83d98c6d8aa2ec` |

只允许替换三条迁移期治理说明，并对同一 external_id 生成新 revision。禁止新增文档、改变 access tier、禁用或删除文档、修改集合、模型、维度或 Schema。
