# RAG 问答卡

## Read When

需要让 AI 检索并回答第二大脑、CODE、PARA、渐进式总结和 PAISHU 知识库适配问题时。

## Owner

Knowledge Base Architect.

## Update Trigger

新增读书笔记、公开来源、PAISHU 工作流或向量同步策略变化时。

## Validation

每张卡必须自包含、只回答一个问题、包含同义问法、元数据和来源。

---
Q：第二大脑到底是什么？
A：第二大脑是一个外部数字知识系统，用来保存、组织、蒸馏和复用个人最有价值的信息。它的目的不是让你收藏更多资料，而是让知识在未来项目、内容生产、决策和复盘中能被重新调用。
标签：[第二大脑]，[个人知识管理]，[知识资产]
同义问法：什么是第二大脑？第二大脑是不是笔记软件？为什么要打造第二大脑？第二大脑和知识库有什么区别？
置信度：中
元数据：{id: BASB-QA-001 | owner: PAISHU Knowledge Steward | status: review | source_ref: src-001, src-003, src-005 | tier: internal}
---

---
Q：CODE 方法怎么用？
A：CODE 是四步知识流：Capture 捕捉有共振的信息；Organize 按行动位置组织；Distill 把材料压缩成未来能快速理解的精华；Express 把知识表达为文章、方案、SOP、决策或项目成果。PAISHU 使用时要给每一步挂来源、状态和复用场景。
标签：[CODE]，[知识蒸馏]，[内容生产]
同义问法：CODE 四步是什么？怎么把资料变成输出？第二大脑怎么从输入到输出？Capture Organize Distill Express 是什么？
置信度：中
元数据：{id: BASB-QA-002 | owner: PAISHU Knowledge Steward | status: review | source_ref: src-003 | tier: internal}
---

---
Q：PARA 和普通文件夹分类有什么不同？
A：PARA 按行动关系组织信息，不按学科或兴趣大类堆放。Projects 是有结束条件的项目，Areas 是长期责任领域，Resources 是未来可用资源，Archives 是暂时不用的归档。它让资料跟下一步行动保持连接。
标签：[PARA]，[信息架构]，[Obsidian]
同义问法：PARA 是什么？Projects Areas Resources Archives 怎么分？资料应该按主题放还是按项目放？Obsidian 怎么用 PARA？
置信度：中
元数据：{id: BASB-QA-003 | owner: PAISHU Knowledge Steward | status: review | source_ref: src-004 | tier: internal}
---

---
Q：渐进式总结解决什么问题？
A：渐进式总结解决“保存了但未来看不懂、用不上”的问题。它不要求第一次就完美整理，而是在每次复用时逐层提炼重点，让笔记越来越可扫描、可判断、可输出。
标签：[渐进式总结]，[读书笔记]，[RAG]
同义问法：Progressive Summarization 是什么？为什么笔记以后看不懂？读书笔记怎么压缩？怎么让笔记以后还能用？
置信度：中
元数据：{id: BASB-QA-004 | owner: PAISHU Knowledge Steward | status: review | source_ref: src-005, src-006 | tier: internal}
---

---
Q：PAISHU 的知识库应该怎么吸收一本书？
A：先把书籍信息和来源边界记录到 `source/`；再把核心模型蒸馏成概念卡、SOP、术语表和 RAG 问答；然后在 `metadata.yml` 标注状态、owner、review cycle 和 access_tier；最后按需要决定是否同步到向量库或编译成 skill。
标签：[书籍蒸馏]，[knowledge-retrieval]，[知识库治理]
同义问法：一本书怎么进知识库？读书笔记怎么做成 RAG？书籍方法论怎么沉淀？怎么把书变成知识资产？
置信度：高
元数据：{id: BASB-QA-005 | owner: PAISHU Knowledge Steward | status: review | source_ref: local-knowledge-workflow, knowledge-base-architect | tier: internal}
---

---
Q：第二大脑和 RAG 向量库是什么关系？
A：第二大脑是源知识和复用流程，RAG 向量库只是派生检索投影。PAISHU 的权威源应保存在 `knowledge-retrieval/`；`paishu-global-v2` 负责召回和检索，不应反向覆盖源文件或替代 source_ref 复核。
标签：[RAG]，[向量库]，[源资产]
同义问法：第二大脑是不是向量数据库？RAG 能不能当第二大脑？向量库和知识库谁是权威？paishu-global-v2 是源吗？
置信度：高
元数据：{id: BASB-QA-006 | owner: PAISHU Knowledge Steward | status: review | source_ref: project-knowledge-workflow | tier: internal}
---

---
Q：这次需要优化 skill 吗？
A：暂时不需要。当前需求是把单本书蒸馏为本地知识资产，`knowledge-base-architect` 已覆盖这个任务。只有当书籍蒸馏成为高频重复流程、需要可安装共享、或用户明确授权修改 Portable/Live runtime 时，才进入 skill 优化或编译流程。
标签：[skill治理]，[knowledge-base-architect]，[Portable]
同义问法：要不要把第二大脑做成 skill？这本书需要优化 skills 吗？什么时候知识库要变成 skill？能不能直接改 runtime？
置信度：高
元数据：{id: BASB-QA-007 | owner: Rule Governor | status: review | source_ref: skill-lifecycle-governance, BASB-SKILL-001 | tier: internal}
---

---
Q：怎样判断一条信息该不该捕捉？
A：优先捕捉和当前项目、长期领域、未来输出或反复问题产生共振的信息。可用标准是：它是否解释了一个问题、改变了判断、能用于内容或方案、会在未来某个场景再次出现。只因焦虑或“看起来有用”而保存，通常会制造信息负债。
标签：[捕捉]，[共振]，[信息筛选]
同义问法：什么资料值得保存？读书划线怎么选？收藏太多怎么办？怎么避免信息囤积？
置信度：中
元数据：{id: BASB-QA-008 | owner: PAISHU Knowledge Steward | status: review | source_ref: src-006, PAISHU-synthesis | tier: internal}
---

---
Q：第二大脑在内容生产里怎么用？
A：把资料拆成可复用组件：观点卡、案例卡、术语卡、证据卡、脚本段落和 SOP。写文章、PPT 或方案前先检索相关知识资产，回读源文件，确认状态和边界，再组合成输出。输出后把新判断和失败点回流知识库。
标签：[内容生产]，[中间成果包]，[知识回流]
同义问法：第二大脑怎么帮我写文章？知识库怎么变成内容？内容生产怎么复用资料？写完文章怎么回流知识库？
置信度：中
元数据：{id: BASB-QA-009 | owner: PAISHU Knowledge Steward | status: review | source_ref: src-003, PAISHU-synthesis | tier: internal}
---

---
Q：为什么本资产是 review 状态？
A：因为本次没有用户提供的完整原书笔记或章节级来源，只使用官方公开信息、作者公开文章和 PAISHU 原创适配进行蒸馏。它适合内部学习和工作流设计；公开引用或章节级讲解前需要补充来源并复核版权边界。
标签：[治理状态]，[review]，[版权边界]
同义问法：为什么不是 active？这份知识库能不能公开用？这是不是完整书摘？还缺什么来源？
置信度：高
元数据：{id: BASB-QA-010 | owner: PAISHU Knowledge Steward | status: review | source_ref: governance.md, source-manifest.yml | tier: internal}
---

