# 活动知识检索复核门：7 ID 有界验收

- Owner: PAISHU
- Scope: 6 份 `ai-content-engineering-course` active/internal 正式知识，以及 `KB-51-ECOMMERCE-OPERATING-SYSTEM-00-KNOWLEDGE-MAP-61F51670BCD1`；其余课程 review 卡不计入这 7 项。
- Frozen corpus: r22 JSON SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；正式向量清单 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。
- Action class: local source-code correction and read-only retrieval QA; **no** formal KB, SOURCE, four indexes, vector, database, installed service, Provider, Live or Current mutation.

## 本机实测与范围判定

2026-09-29 在本机 `paishu-global-v4-siliconflow-qwen3-text06b`、`internal`、`as_of=2026-09-29` 做三路只读检索：

| 查询与模式 | 实测 | 结论 |
| --- | --- | --- |
| `养号三天 500播放 官方规则` / exact | 0 结果 | 该自然语句不是可稳定 exact 命中的标识符；仅能记召回空，不是错误答案。 |
| `养号三天 500播放 是否平台官方规则` / hybrid | 首位为 `KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-KNOWLEDGE-E93DA061578A`；命中块明确说课程数字是经验阈值、不是平台官方规则。 | 当前该块有必要限定，不为凑版本号重写六份 active MD。 |
| 同一语句 / semantic | 首位仍是上述课程父级知识块。 | 语义检索可召回，不能推定所有问法或生成答案安全。 |
| `课程说养号三天和500播放，这是不是现行平台官方规则？` / context hybrid | 上述限定进入上下文；`review.required=false`、`reason_codes=[]`。 | 这是**文档级**当前元数据的预期结果：该 active MD 的 `review_due_at=2027-03-23`。不能把它解释为登记 `ACE-CLAIM-004/005/006` 命题级短周期已复核。 |
| `PAISHU现在没有真实电商业务输入吗？` / context hybrid | top 3 未召回该经营总图快照；`review.required=false`。 | 相关性未命中，不能据此肯定今日经营状态；这不是生成错误的证据。 |

原登记的动态平台命题带 `needs-refresh` / 短周期复核提示，但现行向量元数据只有整篇 `review_due_at`，没有可供服务判定的命题级复核字段。若要让该门自动工作，须先做正式知识版本、索引和向量元数据的精确事务；本轮未伪造这一能力。经营状态同理只能作为有日期的历史快照，不能从 `active` 推为今天事实。

## 已完成的本地最小修正

`services/paishu-vector-knowledge-service/app/paishu_kb/knowledge_os.py` 原先只读取旧字段 `valid_from/valid_until`，未读取正式 Markdown 投影中的 `effective_from/effective_until/review_due_at`。现于**项目源码**中加入兼容读取：

- `review_due_at < as_of` 产生 `review_overdue`，使 context pack 要求人审；它不使 `governance_eligible` 为 false，不等同正式失效。
- `effective_until < as_of` 仍产生 `expired` 并使来源不适格；兼容旧 `valid_until`。生效日亦兼容新旧字段。
- 等于复核日当天不按“超过复核日”处理。

对应单元测试覆盖逾期与失效区别。用已安装服务的 Python 依赖、项目源码优先路径执行 `PYTHONPATH=app ... -m unittest discover -s tests`，结果 **19/19 通过**。项目源码 SHA-256：`knowledge_os.py` = `3c6353b7443eef863a93745492f1ed93ccd34983e223d35dd66957de93d7d818`；测试文件 = `794e80b59e6fe72a7e64e57eaa3769273f7834632981129829e295b36af9db59`。

本机 `paishu-kb` 实际从 `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/venv/lib/python3.12/site-packages/paishu_kb/knowledge_os.py` 导入，**不是**本轮修改的项目源码。没有安装、重启或改写服务，故不能宣称运行中 context 已采用修正。上线仍需精确目标、现时前态、安装／运行权限和回归验收。命题级短周期、经营状态召回也未被此修正解决。

写后只读验收：Markdown-first 全库 `ok=true`、0 error；知识 Skill 闭环 `ok=true`，80 资产／853 SOURCE／1148 正式 MD／320 索引；G10 在线审计 `ok=true`、0 Finding、0 mutation、80 条发布记录；r22 JSON 真 SHA 与写前一致。独立安装服务的 80 份向量没有被项目源码编辑改变。

<!-- PAISHU_META created_at=2026-09-29T16:27:00+08:00 updated_at=2026-09-29T16:27:00+08:00 last_verified_at=2026-09-29T16:27:00+08:00 authority_scope=project-knowledge-governance source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->
