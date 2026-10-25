# 来源与编译边界

## 原始来源

- 文件：`knowledge-retrieval/02_SOP/ecommerce-six-blades/source/电商内容组合拳.md`
- 类型：用户提供的 Markdown Prompt 原型。
- SHA-256：`d69fda9513a05ac1266c2a36ada99b8a0edd0fc4044312839eb89475fbf6ac2b`
- 用途：逐字保留的来源证据，不直接作为运行时指令。

## 语义权威

- 文件：`knowledge-retrieval/02_SOP/ecommerce-six-blades/kb/ecommerce-six-blades-spec.md`
- 公共契约：`knowledge-retrieval/02_SOP/ecommerce-six-blades/kb/pipeline-contract.md`
- 合规边界：`knowledge-retrieval/02_SOP/ecommerce-six-blades/kb/compliance-reference.md`

原始 Prompt 中有价值的方法、门禁、格式与反作弊要求已经编译为可验证的 Skill 指令和 artifact contract。
角色表演、隐藏思维链要求、无来源体验、错误类比、静态“已合规”承诺及任何无法证实的事实不得进入运行时输出。

## 权威顺序

1. 用户当次明确指令与当次提交的真实资料。
2. 当前项目规则与 `ecommerce-six-blades-spec.md`。
3. canonical portable Skill：`portable-runtime/.codex/skills/<skill-name>/`。
4. 编译的 `.skill` 分发包。
5. live runtime 镜像。

事实或契约变更必须先更新知识资产，再重编 Skill 与分发包；不得从 `.skill` 反向覆盖语义权威。
