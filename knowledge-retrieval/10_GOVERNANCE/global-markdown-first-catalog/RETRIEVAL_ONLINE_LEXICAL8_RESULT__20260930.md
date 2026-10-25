# 8 个冻结问法的线上 lexical 验收

日期：2026-09-30；范围：已冻结的 8 个问法各执行一次。

## 结论

**执行完成，检索可用性验收未通过：expected Hit@5 = 0/8。**
8 次 CLI 均正常返回，但全部为空。该结论仅限本轮 lexical 样本，
不代表全库准确率，也不评价尚未测试的 semantic/hybrid 模式。
本轮属于格式治理完成后的检索可用性验收，不改写既有 review/hold 治理终态。

## 真实执行与对账

- endpoint：本机 127.0.0.1:8765。
- collection：paishu-global-v4-siliconflow-qwen3-text06b。
- mode=lexical，top_k=5，tier=internal，as_of=2026-09-30。
- 8 个问法各尝试 1 次；返回 chunk 总数 0。
- 读取审计 328 → 336，恰新增 8 条 knowledge.read.succeeded，结果数均为 0。
- documents 与 collections 前后摘要一致；数据库 chunks 总数保持 29847；enabled 文档保持 80。
- 响应 requires_embedding=false；内部 channels 为 lexical/exact，未额外发送 exact 请求。
- 未请求 Provider、未重建向量、未改动知识状态或 SOURCE。
- 首次审计 JSON 后处理遇到多行解析错误；已用只读查询修复解析，没有重放搜索。
- 空结果不能证明权限隔离通过；日期与权限过滤的正确性未由本轮单独证明。

## 只读诊断

8 个预期 knowledge_id 均有 active/internal chunks，每个 2–10 个。
对当前集合 active/enabled/internal 候选超集计算整句与 title+content 的
pg_trgm 相似度，各问法的候选最高值约为 0.004287–0.018939。
诊断 SQL 连接测得 similarity_threshold=0.3，8 题阈值通过数均为 0。

该候选超集未增加生效日期过滤；超集已无阈值通过者，增加日期过滤也无法
恢复候选。此结果支持整段相似度门足以解释空召回，目标资料没有因此消失。
**0.3 是诊断连接阈值，尚非运行服务连接阈值的直接测量。**
完整因果确认仍需绑定服务实际 SQL、参数、预处理及连接配置。

## 独立复核及下一修复边界

CIO Owner 已只读复核计分、8 条审计对账和诊断限制，接受执行证据；
没有将请求成功等同于检索验收通过。

下一修复应先完成本地代码候选：确认服务实际相似度门，改进中文问句候选召回，
保留集合、状态、访问级别及日期过滤；固定本轮 8 题，并加入无关问题、短词、
中文长问句、非 internal、非 active 和超日期负例。不能仅降低全局阈值凑命中。
本轮未修改或部署服务代码。后续部署及新线上测试须绑定其精确执行范围，
新请求的读取审计不能复用本轮 8 次计数。

## 证据指纹

- [RETRIEVAL_ONLINE_LEXICAL8_PLAN__20260930.json](RETRIEVAL_ONLINE_LEXICAL8_PLAN__20260930.json)
  SHA-256：`7af8f7067584626fa783d6254d5f13b06b57f2deb6f01b84528ab0140abc6db1`
- [RETRIEVAL_ONLINE_LEXICAL8_RESULT__20260930.json](RETRIEVAL_ONLINE_LEXICAL8_RESULT__20260930.json)
  SHA-256：`d9daa4cc975e6f397f82ed4d273acc7dd0e4589fdc0ff0ed1a28c2351dc1a134`
- [RETRIEVAL_ONLINE_LEXICAL8_DIAGNOSIS__20260930.json](RETRIEVAL_ONLINE_LEXICAL8_DIAGNOSIS__20260930.json)
  SHA-256：`04481e4ef1434049b2adb0dee6b1076da67b4e8d3580739a199c373e86c42be2`
