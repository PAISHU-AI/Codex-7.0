# 治理说明

- Source: `/Users/hinchamtsang/Desktop/客户素材需求清单.docx` 及其修订交付版。
- Owner: PAISHU 项目助手维护结构；内容生产负责人维护行业字段与验收标准；客户最终确认产品、价格、功效、认证、案例和授权口径。
- Update Trigger: 图片/视频制作流程、平台规格、合规要求、授权边界、交付验收规则或清单字段发生变化。
- Validation: README、metadata、`kb/checklist-schema.md`、`kb/rag-cards.md` 与 SQLite 数据库字段保持一致；数据库可用查询脚本重建。
- Review Cycle: 每季度复审；平台规格或行业合规要求变化时即时复审。
- Status Rules: 模板规则可为 `active`；客户尚未提供的值只能写 `待补充`；推断或来源冲突写 `待审核`，不得写成已确认事实。
- Access: 本模板为 `internal`；客户项目数据应独立存储，按项目授权访问，不直接写入公共知识条目。
- Privacy: 不保存 secrets、token、账号登录状态、个人敏感信息或未经授权的第三方素材。
