# Skill 架构模式 RAG 卡片

## Card 1：Skill 的主控制器是什么？

Q：Skill 里的 `SKILL.md` 应该负责什么？  
A：`SKILL.md` 是主控制器，负责入口、触发、路由、边界、工作流和质量门禁。方法论、引擎、模板、示例和重参考资料可以放到次级文件，由主入口按需引用。  
同义问法：SKILL.md 要写什么？Skill 主入口怎么设计？Skill 主控制器和参考文件怎么分工？  
元数据：{id: GOV-SKILL-ARCH-RAG-001 | owner: PAISHU | status: review | source: GOV-SKILL-ARCH-001 | tier: confidential}

## Card 2：什么时候用多文件 Skill？

Q：Skill 什么时候应该拆成多个文件？  
A：当内容包含大量参考资料、场景模板、案例库、引擎模块或质量体系时，应拆成多文件结构。主入口保持短而清晰，次级文件承载重内容，并用 Read When 控制按需读取。  
同义问法：Skill 要不要拆文件？什么时候用 references 或 engines？多文件 Skill 有什么好处？  
元数据：{id: GOV-SKILL-ARCH-RAG-002 | owner: PAISHU | status: review | source: GOV-SKILL-ARCH-001 | tier: confidential}

## Card 3：ZIP 和 Skill 文件夹有什么区别？

Q：ZIP 格式和 Skill 文件夹有什么区别？  
A：ZIP 是传输方式，文件夹是展开后的内容结构。两者可以承载同一套 Skill 架构。不能因为 ZIP 方便下载，就把它理解成新的架构类型；也不能因为用户不想解压，就把本应多文件的 Skill 强行合并成单文件。  
同义问法：.skill 包和文件夹一样吗？Skill ZIP 是架构吗？能不能把多文件 Skill 合并成一个文件？  
元数据：{id: GOV-SKILL-ARCH-RAG-003 | owner: PAISHU | status: review | source: GOV-SKILL-ARCH-001 | tier: confidential}

## Card 4：Skill 升级时怎么选架构？

Q：Skill 从 v1 升级到 Pro/Max 时怎么选结构？  
A：先诊断旧 Skill 是否主入口过长、路由混乱、方法论和示例混杂、缺少质量门禁或含过时平台事实。内容少用单文件；参考资料重用主控+references；子场景差异大用 engines；高度依赖示例用 examples；复杂能力用混合 Pro 架构。  
同义问法：Skill Pro 版怎么重构？旧 Skill 怎么升级？Skill 文件结构怎么选？  
元数据：{id: GOV-SKILL-ARCH-RAG-004 | owner: PAISHU | status: review | source: GOV-SKILL-ARCH-001 | tier: confidential}

## Card 5：外部 AI 生成的 Skill 可以直接安装吗？

Q：另一个 AI 生成的 Skill 能不能直接装？  
A：不能直接装。应先做来源、许可、重叠、生命周期、平台事实和 Portable 权威审查。可复用方法可以提炼为 review 知识资产；真正安装、Portable promotion、Live mirror 或 Current 重建需要单独授权和验证。  
同义问法：外部 skill 怎么吸收？AI 生成的 skill 能不能直接放进 runtime？Skill 安装前要审什么？  
元数据：{id: GOV-SKILL-ARCH-RAG-005 | owner: PAISHU | status: review | source: GOV-SKILL-ARCH-001 | tier: confidential}
