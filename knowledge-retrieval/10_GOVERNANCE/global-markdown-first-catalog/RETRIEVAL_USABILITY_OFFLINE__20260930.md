# 知识检索离线可用性检查与本地投影准入修复

- 时间：2026-09-30T06:32:12+08:00。
- 本轮是治理闭环后的使用验收；未执行在线检索、数据库操作、Provider调用或真实投影构建。

## 当前资料与引用

- 80份当前活动internal资料均通过真实上下文编译器的离线引用字段检查：知识ID、当前文件、SOURCE ID与来源定位可关联。此处直接输入目录适配行，不等同于在线检索命中。
- 当前80项发布清单没有非internal条目。独立复核确认763份正式知识文件字节保持。

## 8个真实问法的离线目录定位

- 问法及预定目标由CIO先读当前active/internal原文后冻结；不是盲测人工标注。
- 使用既有标题/标签/路径scorer，在当前80项集合中排名；预定目标前5命中4/8。该结果不能推导线上SQL、向量或混合检索准确率。

| 问法 | 预定目标排名 | 前5命中 |
| --- | ---: | --- |
| 商品加购不少，但付款的人很少，应该优先排查哪些交易阻力？ | 4 | 是 |
| 一个品类已经成熟，我们刚推出的新产品和SKU能直接按成熟阶段管理吗？ | 12 | 否 |
| 老品牌进入一个新平台，为什么不能沿用原来的增长阶段判断？经营计划要分别记录什么？ | 2 | 是 |
| 在微信里做生意，必须先把客户加到个人微信再私聊成交吗？标准交易链应该怎么安排？ | 12 | 否 |
| 教AI搭知识库时，产品参数、客户故事和选题取舍规则该放在一起吗？ | 2 | 是 |
| 学员从客户评论里发现了痛点，但自己还没有交付能力，这个方向能直接进入内容和销售吗？ | 10 | 否 |
| 会不少AI工具，但不知道先卖什么服务，怎样选第一个能收钱又能兑现的小项目？ | 6 | 否 |
| 一家门店加了直播和送货到家，能直接叫新业态吗？这和自己开工厂有什么区别？ | 3 | 是 |

## 已修复的本地风险

- 旧投影生成脚本的all-active筛选可在当前目录选入93项，其中13项confidential，而生成manifest固定标记internal。仅在内存评估实际筛选表达式确认，未执行旧构建路径；不是已经泄漏的证据。
- 修复：自动选择限定internal；所有显式activation/additional选择在读取或复制任何正文前拒绝非internal，缺失和未知tier失败关闭。
- 当前源码筛选表达式实测80项、非internal为0；测试只使用临时虚构资料。新增2组测试，含两个显式入口的12个拒绝子场景；总5个unittest通过，独立源码复核通过。
- 源码前SHA：`sha256:ba7170b95202d3dd6b17c44649ac618546070baa61f6bc4e0df85262bd57908b`；后SHA：`sha256:4bb8602f7f74369f9048d41b7375cfdb9fd9fd290fe310946b1439d84e89a261`。

## 验收界限

- 旧目录检索器不承担线上权限过滤，不能把它检索到review资料解释成线上泄漏。
- 在线搜索/上下文请求会追加读取审计事件；本轮没有发出请求，线上自然语言召回与权限门仍标not_run。
- 本轮只修项目脚本，没有安装、发布、同步Live/Current或改动现有向量。

- [冻结的8个问法](RETRIEVAL_USABILITY_OFFLINE_CASES__20260930.json)
- [离线结果](RETRIEVAL_USABILITY_OFFLINE__20260930.json)
- [代码修复收据](INTERNAL_PROJECTION_GUARD_REPAIR__20260930.json)
- [修复脚本](</Users/hinchamtsang/GPT Codex PAISHU HONE /scripts/build_markdown_first_vector_projection.py>)
- [隔离测试](</Users/hinchamtsang/GPT Codex PAISHU HONE /tests/test_build_markdown_first_vector_projection.py>)

<!-- PAISHU_META created_at=2026-09-30T06:32:12+08:00 updated_at=2026-09-30T06:32:12+08:00 last_verified_at=2026-09-30T06:32:12+08:00 authority_scope=project-governance-evidence source_hash=sha256:37d224c57f9b06596b81c4a2c86a3b12d48379d168c8c73cfff06960c7c9338f freshness_status=current supersedes=none superseded_by=none -->
