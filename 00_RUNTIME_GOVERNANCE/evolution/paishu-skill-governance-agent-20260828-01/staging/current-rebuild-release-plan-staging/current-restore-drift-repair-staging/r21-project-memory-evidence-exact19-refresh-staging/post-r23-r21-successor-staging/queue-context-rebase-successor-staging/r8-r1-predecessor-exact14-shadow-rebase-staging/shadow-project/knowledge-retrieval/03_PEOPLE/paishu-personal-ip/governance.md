# PAISHU 个人 IP 知识库治理说明

## Read When

- 更新 PAISHU / 曾宪泽个人 IP 知识资产、公开展示字段、案例证明、联系方式或检索状态前读取。

## Owner

- 内容负责人：曾宪泽 / PAISHU。
- 治理负责人：PAISHU 本地知识库。

## Update Trigger

- 新增公开案例、媒体报道、课程/产品页、商务物料、项目链接、联系方式变化或公开授权变化。

## Validation

- 核对 `metadata.yml` 的状态、来源、权限等级和待补充项。
- 核对 `kb/profile-card.md` 与 `source/user-corrected-profile.md` 一致，没有把推断写成事实。
- 核对 `kb/ip-commercial-loop.md` 中的商业闭环只作为方法论适配，不把未验证收入、成交、客户结果或合作背书写成事实。
- 当前资产不包含原图。

## 决策

本资产正式落入 `knowledge-retrieval/03_PEOPLE/paishu-personal-ip/`，属于人物/个人 IP 实体目录型知识库。当前来源为用户校正后的文字稿，不是外部爬取，不是运行时 user profile 的自动覆盖来源，也不是可直接公开分发的商业证明包。

## 使用边界

- 可用于生成个人简介、课程介绍、招商页、海报文案、短视频口播、PPT 人物介绍页、商务合作话术和案例索引。
- 可用于设计 PAISHU 个人 IP 的资源对接卡、一页服务单、内容获客表达、客户对话提纲、7 天市场测试和复盘字段。
- 用户校正稿中明确出现的身份、职业定位、业务方向、合作单位名称和技能清单可以作为本地内容生产事实使用。
- `kb/ip-commercial-loop.md` 是从 `06_RESEARCH/ai-monetization-minimum-loop/` 派生的个人 IP 方法论模块，属于内部执行框架，不是收益、成交或案例证明。
- 未给链接、合同、报道 URL、作品页或验收证明的案例，不得写成“官方认证”“独家合作”“已验证业绩”或“保证效果”。
- 相对时间“今年3月12号”必须保留原文或标记为【待补充：年份】，不得自动换算成当前年份。
- 微信号码 `AGI-PAISHU` 默认 `access_tier: internal`；公开发布、批量分发或第三方交付前需由用户确认是否展示。
- 本资产不包含登录凭据、token、账号密码或运行时 secret。

## 复审清单

- 【待补充】“今年3月12号印尼展会上线”的准确年份、展会名称、上线链接或公开证明。
- 【待补充】自研视觉批量生成系统、人工智能真人文章系统、AI 户型图智能渲染的产品名称、官网/演示链接、客户案例和可公开描述。
- 【待审核】媒体单位、政企国企和培训单位名单的合作类型、授权口径与可公开程度。
- 【待补充】可公开的标准 50 字、100 字、300 字个人简介版本。
- 【待补充】PAISHU 个人 IP 商业闭环中的真实资源对接卡、一页服务单、客户对话样本和 7 天测试复盘。
- 【待审核】公开物料中所有收益、增长、成交、转化和客户结果表达。

## 向量投影状态

- 源资产状态：`active_internal`。
- 派生向量投影：已于 2026-08-02 刷新到 `paishu-global-v2`；新增 `kb/ip-commercial-loop.md` 后，`31_PAISHU个人IP知识库.md` 已重建并增量同步。
- 同步边界：本次只执行 governed publish root upsert，不执行 `enable_document`、`disable_document`、`delete_document`、`create_collection` 或 `delete_collection`。
- 说明：`paishu-global-v2` 是派生检索层，不能反向覆盖本目录；投影时必须保留本资产的权限边界和 review state。

<!-- PAISHU_META updated_at=2026-08-02T21:45+08:00 last_verified_at=2026-08-02T21:45+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
