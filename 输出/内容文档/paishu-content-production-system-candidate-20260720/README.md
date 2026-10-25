# PAISHU Content OS 候选架构

状态：`candidate-design / A2 staging only`

## 一句话结论

顶级内容系统不应该按“舒老师、海明威、维特根斯坦”切成多个互相竞争的 Skill。

正确的切法是：

```text
方法流派 -> 可组合的方法内核
内容类型 -> 有明确交付合同的垂直 Skill
全局一致性 -> 一个共享内容生产引擎
跨模块协作 -> paishu-content-job/v1
最终出货 -> 统一 50 分质量门 + 硬阻断
```

系统正式名称：`PAISHU Content OS`

主引擎候选：`paishu-content-production-engine`

统一协议：`paishu-content-job/v1`

垂直注册表：`paishu-content-vertical-registry/v1`

## 核心顿悟

内容生产的最小单位不是句子、平台或流派，而是一次读者状态迁移：

```text
读者原来如何理解 -> 为什么愿意停留 -> 凭什么相信 -> 形成什么新判断 -> 下一步做什么
```

舒老师解决读者价值、人格、情绪和商业承接；海明威解决真实句子、动作、细节、克制和省略；维特根斯坦解决概念如何在真实语境中被使用；AI 自媒体资产解决平台、分发、样本研究和内容工业化；“文案去水”升级资产解决命题、证据、心理结构、语域、传播和行动门。

这些能力应该被引擎按任务装配，不应该各自成为全局写作入口。

## 系统链路

```text
用户任务
  -> Host 识别内容产物与知识门
  -> content-vertical-registry/v1 选择恰好一个垂直负责人
  -> 垂直 Skill 编译 paishu-content-job/v1
  -> paishu-content-production-engine 装配方法内核并产出候选稿/诊断
  -> 垂直 Skill 进行场景校准并持有最终稿责任
  -> 50 分质量门 + 硬阻断
  -> 发布、排版、图片或多平台流程按需后接
```

## 角色边界

- `paishu-content-production-engine`：共享执行内核，支持层，不争夺最终稿所有权。
- 垂直 Skill：按交付物和使用场景划分，恰好一个是最终稿负责人。
- 方法内核：可组合写作机制，不是 Skill，不参与路由。
- 证据、品牌、人味、搜索、跨语言：支持层或质量门，不产生第二份最终稿。
- 本地知识库：事实和方法的来源层；检索结果只用于定位，必须回读源文件。

## 为什么不重造一批 Skill

现有能力已经覆盖长文、短文、个人 IP、营销、演讲、商业叙事、白皮书、案例、电商、制度、标书和书稿。缺口不在垂直数量，而在统一协议、共同方法内核、跨垂直质量基线和发布前失败关闭。

因此当前资产决策是：

```text
主引擎：候选新建，默认 explicit-only + support-only
垂直 Skill：优先登记和扩展现有 owner
方法资产：knowledge-only，按任务加载
确定性校验：后续可编译成 validator，不写进方法 Skill
```

## 当前状态

本目录是设计候选，不是已安装 Skill，也不是 Portable、Live 或 Current 的运行时证据。

正式晋升目前失败关闭，原因：

1. 尚无满足“三次、至少两个独立 run”的脱敏重复证据；
2. 冻结评测矩阵尚未实际执行；
3. 尚未生成通过 `skill_factory.py` 的正式候选包；
4. 未获得修改 Portable 的 A3 计划批准；
5. 未获得同步 Live、重建 Current 的 A4 精确目标批准。

## 文件索引

- `main-skill-contract.md`：主引擎职责、模式、流水线和失败关闭规则。
- `paishu-content-job-v1.schema.json`：统一内容任务协议草案。
- `example-content-job.json`：已通过 Schema 校验的真实任务示例。
- `vertical-registry-v1.json`：首批 12 个垂直产物负责人和支持层。
- `method-kernel-map.md`：本地知识方法如何被编译为可组合内核。
- `content-quality-gate-v1.md`：50 分质量门和硬阻断。
- `frozen-evaluation-and-promotion-plan.md`：冻结测试集、指标、晋升门和批准边界。
