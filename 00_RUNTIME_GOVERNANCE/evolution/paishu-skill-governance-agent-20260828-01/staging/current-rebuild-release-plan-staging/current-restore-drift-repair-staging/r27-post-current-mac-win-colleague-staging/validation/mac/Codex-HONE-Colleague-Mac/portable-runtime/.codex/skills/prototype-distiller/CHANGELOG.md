# CHANGELOG · prototype-distiller

本文件记录 `prototype-distiller` 的版本演进。归档文件,不挂导航 footer。

格式遵循 [Keep a Changelog](https://keepachangelog.com/) 精神;版本号沿 <UserName> skill-forge 谱系编号。

---

## [v1.0 · Genesis Edition] — 2026-06

> 创世版。由 skill-forge M1(upgrade-conversion)从「原型解构与方法论沉淀专家」Prompt 锻造成 A2-Standard 架构技能。

### Added · 新增
- **五引擎流水线**:E01 解码器 / E02 原型镜 / E03 方法论锻台 / E04 固化器 / E05 迁移性质量门(审计型)。
- **五模式硬路由**:M1 FULL(三步全案)/ M2 STEP(单步·断点续跑)/ M5 CONVERT(形态转换)/ M3 DIAGNOSE(诊断既有解构)/ M4 BATCH(同类批量+横向抽象)。
- **可互转形态三元组**:三种知识形态(原型/方法论/知识库)沿四条声明转换边互转 —— ① 原型→方法论(E03 正向) ② 方法论→知识库(E04 正向) ③ 原型→知识库(E04 §4.6 直推子协议·跳方法论层·强制标注未经提炼) ④ 知识库→方法论(E03 §4.5 反向抽象子协议·从条目归纳·须回指)。未开放方向(→原型)不强转。
- **链路诚实铁律**:FULL 全程强制输入链、禁止跳步(AP-01);CONVERT 只走声明边、禁止伪造跳过的中间产物(AP-01 在 CONVERT 下的判式)。
- **TQS 六维 30 分质量门**:原型纯度 / 变量特异性 / 结构清晰度 / 迁移性(硬判·一票否决)/ 可操作性 / 防幻觉。
- **三步产出 Schema**:原型卡片 / 方法论框架 / 知识库条目,字段化协议落在 `schemas/`。
- **可填空模板**:`templates/knowledge-base-entry.template.md`。
- **反模式礁图 14 项**:5 条源 Prompt 守则(AP-01~05,其中 AP-01 升级为模式感知:FULL 跳步 / CONVERT 伪造跳层)+ 继承格式/导航类(AP-34/59/60/61)+ 专业深度类(AP-06/07/08/11/12)。
- **迁移性地基 + 状态纪律**:`references/transferability-foundation.md`(迁移判则 + SC-01~05 抗压/抗信息不足/抗奉承/抗身份/抗情绪)。
- **认知地基**:`references/knowledge-map.md`(核心公式 + 三信念 + 与 knowledge-base-architect 的边界)。
- **应急全量目录**:`references/loading-router.md`(三层加载 + mode→path + file→inbound 表)。
- **端到端流程图**:`workflows/full-pipeline.md`(Mermaid)。
- **交付前终检单**:`checklists/delivery-final-check.md`(链路 / 迁移防幻觉 / 结构 / 语域 / 资产格式)。
- **零依赖工具链**:`scripts/self_audit.py` · `scripts/package_skill.py` · `scripts/audit_next_read.py`(Python 3.10+)。

### Design Decisions · 关键决策
- 引擎数定档 **5**(A2-Standard):双判据(高频使用 + 模型先验 < 80%)双过,投票层 C1(承诺 ≤200 字)+ C3(无跨域)→ 从 7 降一档。
- 范式 **工程为主 / 战略为辅**:确定性、schema 约束、按结构正确性与迁移性裁决。
- 正文语言 **中文**(贴合源 Prompt 与 <UserName> 生态),结构标识符英文。
- 打包铁律 **ZIP + .skill**(AP-34),首四字节 `PK\x03\x04`。

---

Copyright © 2026 by <UserName>. All rights reserved.
