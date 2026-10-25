# CHANGELOG

## Pro (2026-04-22) · 军师论重构 + 渐进式加载架构 [含发布后 3 项 bug 修复]

### Pro 版发布后 · 全局审计 bug 修复（2026-04-22 当日）

Pro 版发布后立即做 9 维度全局审计，发现并修复 3 个 bug：

| Bug | 症状 | 修复 |
|-----|------|------|
| **B1 · description 超限** | frontmatter 里 description 字段 1052 字符，超出 Claude Skill 格式的 1024 硬限制 | 精简至 826 字符（留 198 余量），保留全部关键触发词（经营/情报/战略/哲学/方法论类 80+ 个关键词） |
| **B4 · 占位符被误识为路径** | `shared/protocols/README.md` 里用 `0X-xxxx.md` 作文件名占位符说明，被路径扫描器误报为"引用缺失" | 改写为"协议文件编号 01 至 08"的自然语言表述，避免再被当成字面路径 |
| **B6 · 旧定位残留** | `shared/protocols/02-command-philosophy.md` 里仍有 v2.1 时代的"宗师法度层（所有引擎之上·终极核心·高阶武器）""比 engines/ 更高""让所有兵器都锋利的磨刀石" 等"天上派"语言，与 Pro 版"军师殿后"秩序冲突 | 全部升级为军师论语言：章节标题改为"军师殿后·道器合一·Pro 版秩序升级"，内文改为"前三层司令部 · 冲锋陷阵 / 背后军师 · 殿后拍板"，补充顺序铁律"情报 × 哲学 × 武器 × 宗师——军师站在最后，军师盖章" |

**9 维度审计结果**：

```
▍ B1 description 字符数: 826/1024 ✓
▍ B2 协议文件内容完整性: 8/8 ✓
▍ B3 主控引用路径可达性: 16/16 ✓
▍ B4 占位符残留: ✓（已修复）
▍ B5 版本号一致性: SKILL.md/README.md/CHANGELOG.md 均含 Pro ✓
▍ B6 军师论秩序一致性: 3/3 文件均已切换到殿后定位 ✓
▍ B7 m1/m2/m3 旧路径残留: 仅 CHANGELOG 历史记录（合法） ✓
▍ B8 协议索引对账: ✓
▍ B9 8 份按需加载协议完整性: 全部到位 ✓
```

---

## Pro (2026-04-22) · 军师论重构 + 渐进式加载架构

本次升级从"道器观"升级到"道器合一"，同时完成 SKILL.md 骨肉分离。

### 核心升级 1：军师论 —— doctrine 从"天"降到"地"

**v2.1 定位**：doctrine 在"所有引擎之上"，高高在上。
**Pro 定位**：doctrine 是"背后的军师"，殿后拍板。

- ✅ 顺序铁律确立：**情报 × 哲学 × 武器 × 宗师**——军师站在最后，军师盖章
- ✅ 语义升级：从"事事请示"→"关键时刻拍板"，更贴近真实作战
- ✅ 军师四时现身协议：
  - **出征前**：校道（起心动念对不对？理念四维度立住了没？）
  - **激战中**：扫雷（AP-09/14/28/30 反模式警戒）
  - **关键决策**：拍板（回 m1/04、m1/06、m3/01 拍板）
  - **交付前**：盖章（每份交付必含 doctrine 板块锚定）
- ✅ 军师禁令四条：不替前线开口 · 不做参考资料（是判据） · 不越权 · 不粉饰
- ✅ 新增 `doctrine/README.md` 军师纲要（6.7 KB）——20 板块分工表 + 军师常用典故

### 核心升级 2：渐进式加载架构 —— SKILL.md 瘦身 68%

**v2.1**：SKILL.md 980 行 / 29.8K 字符（每次触发全量加载）
**Pro**：SKILL.md 310 行 / 9.2K 字符（主控仅骨架 + 路由 + 索引）

主控保留：
- 场域宣言精简版 · 四层架构简图 · 军师层简述
- 硬路由决策树**主骨架**（阶段 0-4）
- 三级输出简表 + 交付载体简表
- 协议索引（按需加载表）
- 十八铁律 + 绝对禁止速查
- 初始化与使用示例

拆出到 `shared/protocols/` 的 8 份协议：
- `01-architecture.md` —— 架构蓝图完整版
- `02-command-philosophy.md` —— 指挥哲学 + 军师论
- `03-routing.md` —— 硬路由 + 武器映射详细版
- `04-output-style.md` —— 输出风格协议（BMA × ESA × MIE）
- `05-linking.md` —— 跨模块联动协议
- `06-gates-and-tiers.md` —— 信息充分度门 + 三级输出详细版
- `07-final-check.md` —— Final Check 14 条详解
- `08-archive-and-principles.md` —— 经营档案 + 十八铁律 + 绝对禁止 + 联网增强 + 市场规模测算

各协议按路由需要按需加载——符合 skill-builder-agent 方法论的"三级渐进式加载"原则：
> 元数据层（frontmatter）· 主控层（<500 行理想值）· 资源层（无上限，按需加载）

### 核心升级 3：协议索引 + 独立协议分类

新增 `shared/protocols/README.md` 协议索引文件，明确：
- **主控级协议**（按需加载）：8 份 `shared/protocols/0X-xxx.md`
- **独立协议**（根目录）：`delivery-protocol`、`quality-gates`、`anti-patterns`、`formula-index` 等
- **军师专属协议**：`doctrine/README.md`
- **情报专用协议**：`shared/intel-kits/` 下 5 份

### 变更统计

| 项目 | v2.1 | Pro | 变化 |
|------|------|-----|------|
| SKILL.md 行数 | 980 | 310 | **-68%** |
| SKILL.md 字符 | 29,799 | 9,154 | **-69%** |
| 协议文件数 | 0（全部内嵌主控） | 8（`shared/protocols/`）+ 1（`doctrine/README.md`）| 拆分完成 |
| 军师层协议 | 内嵌 SKILL.md 的"宗师法度层"章节 | 独立 `doctrine/README.md` | 独立成文 |
| 架构层数 | 4 层（天 · 情报 · 哲学 · 武器 + 配套） | **3+1**（情报×哲学×武器 × 宗师殿后 + 配套） | 秩序重排 |

### 向后兼容

- 所有原路径（`doctrine/m1/` `engines/intel/` 等）不变
- `shared/m1/ m2/ m3/` 残留路径 v2.1 已全部替换为 `doctrine/`
- 旧引用 `SKILL.md` 路径的文档自动沿用（Pro 主控是无损瘦身，内容全部迁移到协议文件）
- 回滚保险：v2.1 之前的备份文件保留在目录中

---

## v2.1 (2026-04-22) · 宗师法度层独立 + 交付载体协议

本次升级完成两个架构级改造，让体系从"器"的完整走向"道器合一"。

### 1. 宗师法度层独立提层（doctrine/）

**改造前**：模块一/二/三的 20 板块方法论藏在 `shared/m1/ m2/ m3/` 下，与其他参考资料并列，地位未凸显。

**改造后**：物理迁移至 `doctrine/` 独立顶层目录，定位为"**终极核心武器·高阶武器**"——所有引擎之上的"道"，不与任何 `engines/` 引擎并列，而是**判据**本身。

```
doctrine/                ← 宗师法度层（新）
├── m1/ 哲学经营 8板块    ← 为什么经营
├── m2/ 全局经营 7板块    ← 全貌在哪里
└── m3/ 战略经营 5板块    ← 事业定义与定位
```

- ✅ 物理迁移：`shared/m1/ m2/ m3/` → `doctrine/m1/ m2/ m3/`
- ✅ 路径全局替换：37 处完整路径引用（跨 5 个文件）全部更新
- ✅ SKILL.md 新增"**宗师法度层（所有引擎之上·终极核心·高阶武器）**"独立章节，阐释"道器之别"
- ✅ SKILL.md 架构蓝图重绘，`doctrine/` 跃升为顶层目录，独立于 `engines/` 和 `shared/`
- ✅ 定义四条调用规则：
  - 核心引擎 C01-C05 每次输出必须引用至少 1 个 doctrine/ 板块作为"道的锚定"
  - 武器引擎 W01-W18 每次使用必须接受 doctrine/ 反模式扫描
  - 情报引擎 I01-I06 每次判断必须回到 doctrine/m1/05 确认经营理念四维度
  - 与 doctrine/ 冲突的建议——即使数据漂亮、模型精致——也必须退回重来

### 2. 交付载体协议新增（shared/delivery-protocol.md）

**动因**：原三级输出协议（Lite/Standard/Pro）只管深度，不管载体——导致"什么时候做 PDF / PPT / Word / Excel / HTML"缺乏统一决策标准。

**新增内容**：
- ✅ 四条铁律（载体服从用途/不给对话做文件/一次一个主件/先骨架后美化）
- ✅ 三步决策树（对话 vs 交付物 → 下一步用途 → 深度匹配）
- ✅ 八种载体适用场景矩阵（inline/MD/PDF/DOCX/PPTX/XLSX/HTML/SVG-PNG）
- ✅ 六大司令部任务 × 载体推荐表（C01-C05 + I01-I06 情报模式全覆盖）
- ✅ Pro 模式"主件+附件"组合交付规则
- ✅ 8 项载体反模式（DP-01~DP-08：对话做成文件/Word 当 PDF 用/PPT 做成 Word...）
- ✅ 与公共 skills 联动规则（`pdf`/`docx`/`pptx`/`xlsx`/`html-design-artisan`）
- ✅ 经营战略总司令风格的载体气质指南（PDF/PPT/Excel/MD 四种美学锚点）
- ✅ SKILL.md 主控新增"**交付载体协议**"章节，高阶引用 `shared/delivery-protocol.md`

### 本次变更影响统计

- 主 SKILL.md 字符数：27,193 → 29,799（+2,606，+9.6%）
- 主 SKILL.md 行数：882 → ~960
- 新增目录：`doctrine/`
- 新增文件：`shared/delivery-protocol.md`
- 修改文件：SKILL.md · README.md · 5 个核心引擎文件（路径更新）
- 物理迁移：20 个方法论板块文件从 shared/ 迁至 doctrine/

### 向后兼容

- 简写路径 `m1/xx` `m2/xx` `m3/xx` 保持不变（152 处），语义上继续指向 `doctrine/` 下子目录
- 所有原有引擎、工具、模板、案例库位置不变
- SKILL.md 增加了"文中 `m1/xx` `m2/xx` `m3/xx` 简写均指 `doctrine/` 下对应目录"的约定

---

## v2.0.1 (2026-04-22) · 全局审计精修 · 质量熔炉通过

经 skill-builder-agent 方法论驱动的 M4 诊断 + M7 精修双模式全局审计，修复 v2.0 融合后的 8 类残留 bug。

### 修复清单

| # | 问题 | 影响范围 | 修复方式 |
|---|------|---------|---------|
| 1 | 迁移的情报引擎文件里残留原 `E01-E06` 命名 | `engines/intel/` 6 个文件 + `shared/intel-kits/analytical-frameworks.md`，共 46 处 | 批量替换为 `I01-I06` |
| 2 | C01-C05 核心引擎自述"双层指挥系统" | 5 个文件 | 批量改为"三层指挥系统" |
| 3 | C03/C04 残留"<UserName>"表述 | 2 个文件 3 处 | C03 改为"用户企业"，C04 改为"经营者" |
| 4 | C01-C05 全部未告知可向下调用情报层 | 5 个文件的"权力范围"行 | 逐一精确补充情报调用权力声明 |
| 5 | W01-W18 武器引擎自述"双层指挥系统" | 18 个文件 | 批量改为"三层指挥系统" |
| 6 | W18 情境校准引擎里残留原 ESA 旧编号 `E01-E18` | `w18-calibration.md`，13 处 | 映射替换为 `W01-W18` |
| 7 | `shared/anti-patterns.md` 情报块位置错乱 | v2.0 追加块被写到版权行之后 | 重排版，情报块移到版权行之前，签名升级到 v2.0 |
| 8 | `shared/quality-gates.md` 仍是 v1.0 单门结构 | 只有 SQS 无 MIQ，且含 `E01` 引用 | 全面重写为 v2.0 双门版（SQS + MIQ），修正所有引擎引用 |
| 9 | `scripts/package_skill.py` 依赖外部 `scripts.quick_validate` | 打包时会 `ImportError` | 移除外部依赖，内嵌轻量 `validate_skill` 函数；补充 `*.backup.md`/`*.original.md` 排除规则 |

### 审计质量

- **扫描覆盖**：81 个 `.md`/`.py` 文件
- **修复维度**：9 大维度 × 6 类残留检测（双层/<UserName>/私人/E0X旧编号/旧路径/旧模式代码）
- **核心引擎感知测试**：C01-C05 全部通过"已感知情报层"检查
- **最终残留**：0 处真实 bug（3 处"双层"残留均为 CHANGELOG 合法历史描述）

### 架构完整性保证

- 文件清单 vs 架构蓝图对账：80 个声明文件 100% 存在，0 孤儿文件
- 引擎交叉引用：I01-I06、C01-C05、W01-W18 命名空间独立且全局一致
- 双质量门协同：SQS（战略）+ MIQ（情报）双轨，混合任务双过
- 打包脚本可独立运行，无外部依赖

---

## v2.0 (2026-04-22) · 融合市场情报专家 · 升级为三层架构

### 合并来源

- `business-strategy-commander v1.0` —— 哲学领航 × 武器库 双层系统
- `market-intelligence-expert v2.0` —— 六引擎市场情报作战系统

### 架构升级：双层 → 三层

```
第零层 · 情报侦察引擎（I01-I06）—— 眼睛 · 事实输入 ★ 新增
第一层 · 哲学领航引擎（C01-C05）—— 主语 · 意识判断
第二层 · 战略作战武器库（W01-W18）—— 谓语 · 行动执行
```

情报层提供外部事实（市场/竞品/用户/趋势），哲学层做意识判断，武器层做行动执行。
三者形成完整指挥链：**侦察 → 判断 → 出击**。

### 物理融合清单

| 原位置 | 新位置 | 重命名 |
|-------|--------|-------|
| `market-intelligence-expert/engines/e01-market-research.md` | `engines/intel/i01-market-research.md` | e→i |
| `market-intelligence-expert/engines/e02-competitive-analysis.md` | `engines/intel/i02-competitive-analysis.md` | e→i |
| `market-intelligence-expert/engines/e03-consumer-intelligence.md` | `engines/intel/i03-consumer-intelligence.md` | e→i |
| `market-intelligence-expert/engines/e04-strategy-synthesis.md` | `engines/intel/i04-strategy-synthesis.md` | e→i |
| `market-intelligence-expert/engines/e05-trend-forecasting.md` | `engines/intel/i05-trend-forecasting.md` | e→i |
| `market-intelligence-expert/engines/e06-monitoring-system.md` | `engines/intel/i06-monitoring-system.md` | e→i |
| `shared/analytical-frameworks.md` | `shared/intel-kits/analytical-frameworks.md` | — |
| `shared/research-toolkit.md` | `shared/intel-kits/research-toolkit.md` | — |
| `shared/competitive-toolkit.md` | `shared/intel-kits/competitive-toolkit.md` | — |
| `shared/anti-patterns.md`（情报版） | `shared/intel-kits/anti-patterns.md` | — |
| `scripts/web-research-protocol.md` | `shared/intel-kits/web-research-protocol.md` | — |

### 全面去"私人"化

- 系统定位从"<UserName>的私人经营战略总司令"改为"经营战略总司令"
- 所有"<UserName>的私人""<UserName>"等第一人称绑定表述全部清除
- 技能定位为通用经营伙伴，不再绑定特定使用者

### MIE 基因收编

- ✅ 6 情报引擎全量保留（I01-I06）
- ✅ MIQ 六维 30 分情报质量评分 + 3 Blocker 阻断（IB1-IB3）
- ✅ TAM/SAM/SOM 三层漏斗 + 双路径测算 + 交叉验证
- ✅ 20+ 经典分析框架速查（PEST/五力/JTBD/蓝海/价值链/BCG 等）
- ✅ 调研/竞品/联网调研三大工具箱
- ✅ 情报反模式 20 项（MI-01 至 MI-20）
- ✅ 联网调研协议（数据源优先级/交叉验证/搜索策略）

### 融合增值

- ⚡ 主控新增**三层指挥哲学**（情报是眼睛，哲学是主语，武器是谓语）
- ⚡ 主控新增**情报模式硬路由**（I-RESEARCH / I-COMPETE / I-CONSUMER / I-STRATEGY / I-TREND / I-MONITOR / I-FULL 七种模式直达）
- ⚡ 主控新增**情报侦察判断表**（8 种场景信号自动下沉调情报层）
- ⚡ 武器调用映射表增加"情报前置"列，明确每个武器应调哪些情报引擎
- ⚡ 跨模块联动协议新增**情报层联动规则**（六引擎编队）+ **跨层联动**（情报+哲学+武器编队）
- ⚡ 输出风格协议新增 **MIE 基因·情报层**（事实先行/交叉验证/洞察≠描述/反面论证）
- ⚡ Final Check 从 12 条扩为 **14 条**（新增 FC-13 情报前置 / FC-14 来源时效）
- ⚡ 核心原则从 15 条铁律扩为 **18 条**（BMA 7 + ESA 8 + MIE 3）
- ⚡ 质量门双轨并行：SQS（战略）+ MIQ（情报），混合任务两门都过
- ⚡ 三级输出协议扩展：引擎调用上限从"武器 ≤N"升级为"情报 ≤N + 武器 ≤N"
- ⚡ 信息充分度门双轨：战略 5 项 + 情报 6 模式分别设阈值
- ⚡ 联网增强协议扩展：新增 5 个情报层联网触发点 + 数据源优先级 + 交叉验证规则
- ⚡ 经营档案协议扩展：记录"情报引擎 + 方法论板块 + 战略武器"三坐标 + 情报来源 + 监测建议

### 核心引擎改造（准备就绪的协议层）

- C01 诊断引擎：可下沉调用 I03（流失/不复购）、I02（竞争不过）
- C02 决策引擎：可下沉调用 I01+I05（进新市场）、I01+I02+I03（定价）
- C04 案例引擎：未收录公司 → 必联网 + 调 I02
- C05 实操引擎：涉及竞品/市场参照系 → 先调情报层

### market-intelligence-expert 的处置

- 原 SKILL.md 备份为 `market-intelligence-expert/SKILL.v2.0.original.md`
- `market-intelligence-expert/SKILL.md` 改为**融合重定向 stub**，description 标注 `[已融合·仅向后兼容 stub]`
- stub 不再主动参与 <UserName> 参谋路由，所有原情报触发词由 business-strategy-commander v2.0 接管
- 原目录引擎文件保留作为历史备份与回滚保险

### 规模统计

- 主控 SKILL.md：**881 行**（v1.0 为 615 行，+43%）
- 新增引擎文件：6 个情报引擎（engines/intel/）
- 新增工具箱：5 个情报工具箱（shared/intel-kits/）
- 引擎总量：6 情报 + 5 核心 + 18 武器 = **29 个引擎**
- 反模式总量：30 经营 + 12 战略 + 20 情报 = **62 项**

### 回滚保险

- `SKILL.v1.0.backup.md` 保留在本目录，如需回滚 v1.0 直接覆盖即可
- `market-intelligence-expert/SKILL.v2.0.original.md` 保留原情报专家 SKILL，可独立重新激活

---

## v1.0 (2026-04-17) · 首次发布 · 双层融合

### 合并来源

- `business-management-advisor v2.0`（BMA）—— 经营哲学与方法论体系
- `enterprise-strategy-architect v3.0`（ESA）—— 战略作战工具集

### 架构创新

**「哲学领航 × 武器库」双层引擎架构：**
- 第一层 = BMA 的 5 核心引擎重命名为 **C01-C05（Core）**，作为经营者意识的主入口
- 第二层 = ESA 的 18 战略引擎重命名为 **W01-W18（Weapon/Arsenal）**，作为核心引擎调用的武器
- 核心引擎永远是主语，武器引擎是谓语；禁止武器引擎直接对话用户

### BMA 基因保留（100%）

- ✅ 三模块 20 板块完整方法论（m1×8 + m2×7 + m3×5）
- ✅ 5 核心引擎结构（诊断/决策/教学/案例/实操）
- ✅ 8 大自查工具（经营者等级/事业结构/商品力/冰山/顾客机能/Know-how/团队动力/S曲线）
- ✅ HRD/汇人达课程锚点 + 哲学金句库
- ✅ 跨模块联动协议（20板块相互调用）
- ✅ 30 项经营反模式库（AP-01 至 AP-30）
- ✅ 经营档案协议、输出风格温度层
- ✅ 术语精确度校验（结点/业态/Only-1/久强大/冰山模型）

### ESA 基因收编

- ✅ 18 战略作战引擎全量保留（W01-W18）
- ✅ 7 套作战模板（templates/）
- ✅ SQS 六维 30 分质量门 + 5 Blocker 阻断
- ✅ 三级输出协议（Lite/Standard/Pro）
- ✅ 信息充分度门
- ✅ 认知偏误库、输出模板、质量门
- ✅ 12 项 Final Check 红线（B1-B6 Blocker + W1-W6 Warning）
- ✅ 打包脚本

### 融合增值

- ⚡ 主控新增**双层指挥哲学**说明（禁止跳过核心引擎直接调武器）
- ⚡ 主控新增**武器调用映射表**（18 武器对齐 20 板块，建立跨层联动）
- ⚡ 主控新增**输出风格融合原则**（BMA 温度 + ESA 精度 → 温度>精度>完整度）
- ⚡ Final Check 从 BMA 7 条 + ESA 12 条 → 融合为统一 12 条（7 哲学 + 5 战略）
- ⚡ SQS 第六维从"风险覆盖度"升级为"温度与锋利"——呼应 BMA 伙伴质感
- ⚡ 核心原则从 BMA 7 条 + ESA 12 条 → 融合为 15 条铁律

---

**作者**：<UserName>
**版权**：Copyright © 2026 by <UserName>. All rights reserved.
