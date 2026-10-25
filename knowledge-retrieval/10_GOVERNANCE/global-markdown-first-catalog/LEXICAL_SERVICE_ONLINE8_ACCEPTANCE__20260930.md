# 本机 lexical 部署及线上验收

## 结论

已按用户精确授权完成四个代码文件更新、前态备份、指定服务重启和八次固定检索。
线上 expected Hit@5 为 **7/8**，与本地候选一致；原线上同题为 0/8。
8 次请求均成功，每次返回 5 个 chunk，共 40 个，零空结果。
ECOM-02 固定预期 ID 仍未进前五，保留失败，不改标签、不追加请求。

## 变更和验证

- 部署源码副本与 Python 安装副本的 db.py、lexical.py，共四目标，均与批准候选字节一致。
- 更新前代码 ZIP 已逐项验证；只包含既有目标代码及前态清单。
- 仅重启 gui/501/com.paishu.vector-knowledge-service，命令退出 0。
- 重启后绕过代理直连 /health 返回 ok，当前文档 80；未改代理配置。
- 固定八题各执行一次 lexical/internal/top5，as_of=2026-09-30，无重放或外部 embedding。
- 读取审计 336 → 344，恰新增八条；documents、collections 摘要及 chunk 总数不变。
- 40 个返回均属于现有 manifest 的 active/internal ID，source_traceable=true，无 verification_issues。
  此为这些返回的观察结果，不代表全库权限隔离或所有事实时效性通过。
- SOURCE、知识正文与状态、向量、集合、Provider 配置、Portable、Current 未变更。
- 本轮未修改知识资产，未重跑 G10 或 Markdown-first 全库检查。

## 逐题结果

| 问法 | 固定预期 ID 排名 |
|---|---|
| ECOM-01 | 3 |
| ECOM-02 | 未进前五 |
| ECOM-03 | 1 |
| ECOM-04 | 1 |
| COURSE-01 | 1 |
| COURSE-02 | 1 |
| METHOD-01 | 3 |
| METHOD-02 | 1 |

## 闭合与保留边界

部署、重启、八次验收和审计对账已完成。剩余 ECOM-02 为排序缺口；
7/8 仅是固定回归题结果，不是盲测或全库准确率。未进行 semantic/hybrid 测试。
原有 review/hold 治理终态不因部署改变，也未宣称全部资料事实仍然有效。
任何进一步代码调整或新增线上请求均不复用本轮已消耗的八次验收额度。

## 完整指纹和证据

- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/app/app/paishu_kb/lexical.py`
  前：`absent`
  后：`a7a3413ff44ed7a88b3194886cb5b947ae1abb7c0ea87710682103180f6b8982`
- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/app/app/paishu_kb/db.py`
  前：`67c4c0eabf4b9f6e4d9833abbc7653a245a0a6a26f1cc8da14b7d0cc99e8d412`
  后：`8f20d3165578fcd8759bb113faa4f6417ebcf67269cd22be38c1cbb7aecf0c40`
- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/venv/lib/python3.12/site-packages/paishu_kb/lexical.py`
  前：`absent`
  后：`a7a3413ff44ed7a88b3194886cb5b947ae1abb7c0ea87710682103180f6b8982`
- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/venv/lib/python3.12/site-packages/paishu_kb/db.py`
  前：`67c4c0eabf4b9f6e4d9833abbc7653a245a0a6a26f1cc8da14b7d0cc99e8d412`
  后：`8f20d3165578fcd8759bb113faa4f6417ebcf67269cd22be38c1cbb7aecf0c40`

代码前态备份：`/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/backups/lexical-deploy-preimage-20260930.zip`
SHA-256：`64c7a5307febf9b188302fa133d257fbef64b7a69dd9ee503785ade7b82efac7`

[LEXICAL_SERVICE_DEPLOYMENT_RECEIPT__20260930.json](LEXICAL_SERVICE_DEPLOYMENT_RECEIPT__20260930.json)
SHA-256：`b7dbc0d04743cb1c8ef0cc33ce96d144c295c8f48593fdf4258cec20f8c0cdda`

[LEXICAL_SERVICE_ONLINE8_ACCEPTANCE__20260930.json](LEXICAL_SERVICE_ONLINE8_ACCEPTANCE__20260930.json)
SHA-256：`e1d6d4f662063ca912623534de734a56359f2ceda420b62b335ca1ac47d37057`

## ECOM-02 后续只读定界（2026-09-30）

当前源码下扩大候选观察得到 131 个候选块；固定模板的首个匹配块排名 27，
且块内包含“不得从品类阶段自动推导产品或 SKU 阶段”的规则。
这说明目标存在且能进入 lexical 候选，未进入前五是排序问题。

独立正文复核确认：原返回第 2、5 名有实质支持，第 3 名多模态架构资料偏题。
本地只读复现的第 5 名 chunk_index=1 包含产品验证/试销及 SKU 独立状态。
该复现与原线上收据分开记录，不补造原请求未保存的 chunk 正文证据。

冻结单 ID 计分保持 7/8，ECOM-02 仍失败。不得把相关资料存在改算 8/8，
也不得把该题说成完全没有召回答案资料。
本次数据库审计 344 → 344，未发送线上请求、未改代码或知识。
剩余排序问题以 hold 登记；不做单题特调。重新开启需先冻结多题相关性与
无关负例标准，再验证通用排序候选；不反复重跑当前八题。

[逐块排名、内容指纹及正式文档依据](ECOM02_RESIDUAL_DIAGNOSIS__20260930.json)
