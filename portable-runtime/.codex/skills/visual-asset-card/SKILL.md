---
name: visual-asset-card
description: >-
  PAISHU-adapted Visual Asset Card Pro 3.2.0. Use for a user-requested,
  reference-bound multi-view card of one supplied subject. When the user
  explicitly requests separate person, scene, product, or other cards,
  plan one subject per card and one registered image job per card. Do not
  select this for a poster, generic product listing, brand identity board,
  unreferenced moodboard, or script-only task.
license: PAISHU-Proprietary
metadata:
  version: "3.2.0-paishu.1"
  source_edition: "Visual Asset Card Pro 3.2.0"
  language: "zh-CN"
  active_route: "PAISHU Source Route"
---

# Visual Asset Card Pro · PAISHU 适配版

本版以用户提供的 `visual-asset-card-Pro.zip` 3.2.0 为能力来源，将多类别主体、多卡拆分、关键元素去重、多视图、中文文字控制和结果复检接入 PAISHU 已注册图像执行链。ZIP 是来源资料；本文件是当前可执行入口。用户最新要求、Host 路由、内容知识门和平台权限始终优先。

## 入口与模式

先确认真实可读取、获用户授权的参考图及明确的资产卡任务。孤立图片、文件名、失效链接或仅在材料中提及“资产卡”不能授权成图。角色、动物、植物、建筑、产品、道具及其他可辨主体按同一流程处理；细部要求按[主体配置](references/subject-profiles.md)选择。普通海报、电商主图、品牌识别板及通用角色变体仍交给各自 Owner。

- **生成资产卡**：完成有界分析、编译、真实出图与可做的结果复检。用户已授权成图时，不重复索取普通中间确认。
- **只要提示词**：每张卡输出独立可复制指令，不调用图像工具。
- **先规划**：交付卡数、每卡主体和模块计划，不声称已生成。
- **检查或修订**：只检查可见结果；修订指定图像时冻结需保留的内容，按用户范围调用现有执行链。

无法读取参考、主体身份冲突、用户禁止补全却要求真实未知角度，或图像工具不可用时，只暂停受影响分支并说明原因。仅缺侧背实拍不是生成式资产卡的普通阻断条件。

## 一张卡对应一个主体

先锁定主参考、辅助细节参考、风格参考与版式参考的职责。提取可见身份、形体、颜色、材质、非对称特征和结构连接；未知事实性数据、真实身份、型号、配方及尺寸不得推断。

自动判断是否需要独立卡：人物为焦点且背景仅陪衬时，只有人物卡；人物与环境都被明确要求独立复用时，拆为人物卡与场景卡。产品与空间、套装与组成也按可独立复用性判断。多张照片表现同一主体时合并参考，不按上传数量出卡。多个不同主体只有在用户明确要求时逐一建档。卡数仍有实质歧义或工具成本边界不清时，只确认该选择。

每张卡单独记录 `subject_id`、参考、视图、文字和输出；每张卡各自形成一份 `visual-asset-card-brief/v1`。已注册 `gpt-image-visual-asset-studio` 的单次 job 仅处理**一个主体的一张卡**。多卡任务由选定 Owner 顺序协调多个有界 job；不得在一个 job 中塞入不同主体，也不得把两张随机变体报成两类资产。

## 专业默认八区与 3.2.0 方法

专业完整卡保留八个不同职责：01 主参考整体视图，02 真实不同的四分之三视图，03 明确侧面，04 背面，05 识别特征细节，06 另一项不重复的结构或材质细节，07 主体可见色彩样片，08 3–6 个有依据的短风格词。人物以完整头身正侧背和面部细节为主；平面主体不硬造不存在的背面，而按其真实结构重排整体视图。三分之四、侧面、背面不可用重复裁切、左右镜像或近似正面充数。

3.2.0 的关键元素方法用于去重：先把识别特征、结构、材质、配件、组成、纹样和场景锚点列为内部候选；每项只保留一处最有效表达。局部必须比整体提供新信息，不能用重复物件、重复材质、无关环境或装饰填满格子。服装、饮品、套餐、空间等具体视图和细节依[主体配置](references/subject-profiles.md)选取，但专业默认 01–08 不因参考中的“辅助模块可取舍”文字而被取消；简化卡需用户明确同意，并标记为简化交付。

参考未显示的角度可作连贯**概念补全**，每个相关视图区分 `reference_visible`、`user_provided` 与 `concept_view`，并在图中或紧邻图的交付说明中标明 `概念视图`；不得把概念补全称作实拍或事实。用户禁止补全时，缺失视图是部分交付或等待更多参考，不能宣称完整专业八区通过。

## 中文文字与真实执行

按[文字控制](references/text-policy.md)将卡面新增中文短标签与必要本体标识分开。只保留实际对应的视角、部件和已核验标识；参考中的广告语、身份资料、网页、二维码与无关文字不入卡。精确字形由现有 glyph ledger 和逐区域核对承担；不能用伪字宣称准确。无字要求遵从用户范围。

选定 Owner 根据当前 brief 编译 `paishu-image-job/v1`，标明 `visual-asset-card-v2` QA profile、真实参考资产、必须保留/允许变化/禁止漂移项、支持的比例和预算。交给 `gpt-image-visual-asset-studio` 编译最终生成指令，再由 `gpt-image-visual-engine` **唯一**调用 `system-built-in-gpt-image-surface`；`softwareAgent.name=ChatGPT`、`softwareAgent.version=gpt-image`。模型输入只含最终 `generation_instruction`、必需参考句柄和 Host 允许的生成选项。不得直接调用任意“可用图片模型”、外部 API，或用 SVG、HTML、Canvas、Python、截图替代。

若系统内置图像能力缺失，返回 `unavailable` 或 `manual_check`，提示词稿标为待生成；不声称完成成图。真实工具返回后，能回看就核对卡数、身份和结构一致性、01–08 模块、概念标签、元素去重、中文文字与实际尺寸。缺模块、错角度、乱码或身份漂移标为 `needs_revision`；按用户预算做有界修订，默认最多两轮。看不到结果就写 `未核验`，不将静态计划、工具成功或低清预览写成最终通过。

<!-- PAISHU_META updated_at=2026-09-25T14:58:01+08:00 last_verified_at=2026-09-25T14:58:01+08:00 authority_scope=portable source_hash=sha256:5bc56f8b44962b2a29687111d53e56da416a9a7a6680b2e42f3492c43f444839 freshness_status=current supersedes=visual-asset-card@3.0.0-paishu-cleanroom superseded_by=none -->
