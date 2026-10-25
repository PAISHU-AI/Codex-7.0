# 电商指标与事件契约治理说明

Read When: 接入新平台、数据仓库、报表或实验系统时。
Owner: PAISHU Data Owner + Project assistant。
Update Trigger: 字段、标识、事件语义、隐私或质量规则变化。
Validation: 逻辑 Schema 与真实来源映射分离；敏感标识不进入知识正文；指标定义同步更新。

- 当前状态：逻辑 Schema `active`，真实连接器 `not-configured`。
- 真实接入前必须记录官方接口文档、权限、限流、时间语义、重试、删除和隐私边界。
- 用户、订单和联系方式只保留受控标识或聚合结果，不把个人信息写入知识库。

