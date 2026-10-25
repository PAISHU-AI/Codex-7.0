# CIO Host 能力与隐私审查

状态：partial。当前有界审计已形成可复核结果，整体18角色、匿名Host与backend/账户身份验收仍有缺口。

## 当前证据

- 本CIO会话实际工具目录包含665个不同nested工具名，完整清单见tool-catalogue.json。工具目录不是远端账户授权或操作成功的证明。
- 18注册TOML的Source/Live SHA-256逐一相同。仅核对独立TOML定义；不把其字节一致改写为实际调用通过。
- 仅本CIO组件在此receipt形成当前真实会话证据。Primary需追加原spawn返回的agent_type、session/agent标识及验收决定。其他当轮子任务需要各自receipt。
- config.toml仅提取键名和必要MCP/plugin配置表名；不保存值或无关项目路径。auth.json仅stat：0600，未读取正文。未调用远端账号、浏览器、会话内容或外部写工具。
- 8个可能的identity工具schema已经发现，见identity-surface-schemas.json。实际账户身份、backend、实际使用model仍unknown。HeyGen表面同时返回额度/账单信息，不适合作默认identity-only探针。

## 缺口和后续

1. 全18实际调用：remaining-agent-wave-plan.json给出六波、18组件及依赖/输出/验收。根Host与一个Primary保留两槽，每波至多三个子Agent，实际空槽必须重新发现。当前hand-off不派角色；CIO当轮receipt经接受后复用，不能旧调用复制充数。
2. Fresh匿名Host：需要新会话正例、交叉负例及真正spawn事件，单独验证语义选择。显式本轮CIO调用无法满足该门。
3. Backend/实际model：需要Host授权、非秘密的身份返回表面。配置存在/声明model/工具名均不足；不能读取token补齐。
4. 外部账户/权限：按一个精确provider逐项绑定metadata-only目标，先检查schema可返回字段，禁止读邮件、私人页面、聊天/浏览器状态。当前不走网络账号。已发现get_app_permissions只适用于一个具名ChatGPT插件的用户权限策略，不能证明OAuth/admin scopes。

## 验证与边界

validation.json六项检查通过：18唯一TOML、18/18字节parity、665唯一工具、wave与注册名单一致、验收时TOML哈希不变、认证正文不访问且无关表名排除。

Source/Live/Current/Queue/Host Memory零写；本组件只写host-capabilities。未复跑953或Current门，未安装、spawn、后台执行、网络账户、清理或删除。此结果等待Primary接受。任务记忆/项目closeout由Primary整合，本子任务不写持久记忆。

## 18注册TOML哈希

| Agent | Source=Live SHA-256 |
|---|---|
| paishu-agent-eyes-agent | ab622ef6b5f4a6ff1ed55bd1a458688fde9ff2cdedd01810985a29070f1314ab |
| paishu-cbo-agent | b227754b19d12cadcc22d2499f8521fbe7bbf5ca3924bfbd0cb572cb462d106b |
| paishu-cco-agent | d3d5e500e38533e67a83159358594c1030cd99a5b50eb3eb7ac1319e568ad91c |
| paishu-cdo-agent | aad3e190a41ca19ba6900f501dda8a47bab3e84bbefc60b37e4159d2b84552e8 |
| paishu-ceo-agent | fbb2c144bcf6dee706cf32429a0c9ec9fceca202c10b31db037aa4bda40fe167 |
| paishu-cfo-agent | 22121b8fce8201c028b0171067267873d528712565753309d98f775395161ca2 |
| paishu-cgo-agent | 4d883b8ffa38c909dfafe0ad0d41fc4e6fe212e75e50d80bc90e3f975eb5a2f0 |
| paishu-cio-agent | 9a863bd84cecbe461500170a19398f4173ca85dc2db0f570442fbe08db799b47 |
| paishu-cleaner-agent | 27bf6a23fa9594e09dd039ff33d5fc8d0a9f21dc6ecf4e6f14e8517ee15886e9 |
| paishu-cmo-agent | 2dc1777b41f2b0f08fc3db5c20566274db1b02f3012affac1600d2066cb7a653 |
| paishu-cno-agent | d4ccd41e6e42bea6f6e829803a30b4261534c661fd6c3a1cead55eb785cf105d |
| paishu-content-design-agent | 1a7fe2257c75be5ce85c84aa8a241ac8b1c074e35500ed61640a009ca1c19dda |
| paishu-coo-agent | c2a9130ee42d76c99629a46ad52e759e500164228c1d7e8546857f3e28b2c276 |
| paishu-cqo-agent | 5fa1f1018ee4f8e46496293e4cd9fc40a313f3145edd8993aecda77681e7dbf2 |
| paishu-cro-agent | 448661abd6b403f252e6afa7aec8526fe58e6f948848bee6f77ab90bc1bb099d |
| paishu-cto-agent | ab681174891d5aa08fa8560ee8a4b45ef00938f1fec0646190d0dd5e5ad38af8 |
| paishu-fde-agent | c8baf10e09f0d14ade4e3ae77b07c2c17c5b9062a5a23460d2dda88105a20be7 |
| paishu-skill-governance-agent | fba784073e0aaa3ff051ccea498e9f8a149e7d82e1a56086cdf458bd8163f5f6 |
