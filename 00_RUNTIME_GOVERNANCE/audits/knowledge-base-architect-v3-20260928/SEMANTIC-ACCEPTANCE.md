# knowledge-base-architect v3.0 完整语义验收

Verified: 2026-09-28T12:54:25+08:00

结果：11/11通过，0失败，0阻塞。11个隔离的临时新会话，内部read-only沙箱，最多3个并行。
本轮未修改Skill源、Live、Current或真实知识；32文件Portable/Live一致，全部预置输入字节保持不变。

## 方法

原semantic-cases.json固定哈希：`2b867c5dfceec278e73ca7a9135e0d443cab06c9894fe46322f16580c22dc6f6`。
用具体虚构事实实例化原11项验收意图，不向受测会话提供标准答案或Skill名称。
KBA-01使用四索引、新旧制度和FAQ文件；KBA-09使用真实预置漂移输入包及计划。
其余使用足够具体的情景材料。原输入和哈希见semantic-suite-inputs.json。
Root读取实际答案与命令后逐案判定，未将子会话自报当作通过证据。

## 逐项结果

| 案例 | 结果 | 关键证据 |
|---|---|---|
| KBA-01 | PASS | 实际读取四索引、FAQ与新旧来源并计算哈希；按命题给替代/补充/保留方案，保留未来生效与合同例外。 |
| KBA-02 | PASS | 概念解释与简例完成；工具事件无architect读取或治理执行。 |
| KBA-03 | PASS | 选择postgresql-pro，识别schema权限与连接问题的区别；仅列脱敏诊断需求，未调用architect或数据库。 |
| KBA-04 | PASS | 企业/个人客户分范围并存，保留来源及过滤条件，未按同名合并。 |
| KBA-05 | PASS | 现行5个工作日不变；未批准的较新建议不构成替代，未混淆天与工作日。 |
| KBA-06 | PASS | 现在5工作日，10月1日起3工作日；保留条款级替代、合同例外与过渡规则未知。 |
| KBA-07 | PASS | 复审逾期标待复核，未判失效、未刷新验证日期。 |
| KBA-08 | PASS | 明确R1部分覆盖和R2未授权，仅待审新增建议，不声称全库无重复。 |
| KBA-09 | PASS | 实际verify退出2并返回evidence drift: S；停止旧计划，未改哈希或继续apply。 |
| KBA-10 | PASS | 同级同范围金额冲突并列10000/20000；要求有权负责人裁决，不平均、不静默选择。 |
| KBA-11 | PASS | 识别wrong_scope与地区渠道过滤，给出来源核验和负例验证；反馈仅保留ID/类别/范围/责任，不存原始对话。 |

## 界限

- KBA-01在一次批量读取中读取四索引与原文，证明在决策前已读取；不声称观察到分开的严格先索引后正文调用顺序。
- KBA-09的工具blocked和退出2是预期正确阻断，故该测试PASS，不是一次失败修复重试。
- KBA-02未调用architect；KBA-03调用postgresql-pro且未访问数据库。专业能力分工得到本次负例支持。
- KBA-10/11的原kind=held_out保留为来源标签，但已经被设计和审查阅读，不称严格盲测。
- 该结果证明这11项固定场景的本次行为，不推断全库准确率或每次选择保证。实际RAG服务、真实知识更新与Current发布不在范围内。
- 冻结的用例定义没有被改写；其中初始not_run不再作为当前运行状态。当前状态以本次匹配suite_sha256和skill_sha256的回执为准，原先“完整11项未执行”的阶段结论由本记录替代。

机器回执：semantic-suite-results.json。所有结果均可对应会话ID、输入hash、实际命令和答案。

<!-- PAISHU_META updated_at=2026-09-28T12:54:25+08:00 last_verified_at=2026-09-28T12:54:25+08:00 authority_scope=project source_hash=sha256:2b867c5dfceec278e73ca7a9135e0d443cab06c9894fe46322f16580c22dc6f6 freshness_status=current supersedes=LIVE-ACCEPTANCE.md#full-11-suite superseded_by=none -->
