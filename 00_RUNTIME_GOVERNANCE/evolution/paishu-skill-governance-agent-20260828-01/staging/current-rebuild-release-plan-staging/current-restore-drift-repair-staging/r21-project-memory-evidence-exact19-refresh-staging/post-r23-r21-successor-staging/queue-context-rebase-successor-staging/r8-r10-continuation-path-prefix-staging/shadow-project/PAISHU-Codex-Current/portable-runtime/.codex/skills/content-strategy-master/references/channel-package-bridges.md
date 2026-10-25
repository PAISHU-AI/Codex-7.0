# 渠道成套包桥接

Read When: 用户需要 Amazon/海外 marketplace listing，或小红书笔记、封面文案、内页卡片与发布准备的一体化交付。
Owner: `content-strategy-master` E02/E04。
Update Trigger: 平台、受众、产品事实、素材、主张或输出载体变化。
Validation: 受控事实逐项可追溯；平台词数/版位/卡片结构由当前证据或用户要求确认；不得声称已发布或已修改账号后台。

## Marketplace Listing 桥接

1. 锁定产品、类目、目标买家、搜索意图、可证实卖点、反对理由和合规边界。
2. 输出标题、要点、描述、搜索词主题与图片版位任务；关键词按核心词、属性词、场景词、问题词和长尾词分组，每个主张绑定证据或标为待卖家确认。
3. 区分内容方案与 Seller Central/店铺后台操作；没有可用且已授权的连接器时只交付文本与实施清单。

## 小红书笔记与卡片桥接

1. 从同一事实底稿生成标题、正文、结尾、标签、封面文案和卡片 Markdown。
2. 每张卡只承载一个核心观点，保留真实体验与营销主张的边界。
3. 将卡片视觉交给 `paishu-social-card-skill` 或匹配的 GPT-Image-2 垂直；本桥接不声称图片已生成或内容已发布。

## Source Intake Note

本机制吸收 owner-supplied PAI-zong-NB 中 `amazon-listing-optimization`、`marketplace-seo-keywords` 与 `xhs-note-creator` 的非重复部分；这些近重复 Skill 不再独立安装。
