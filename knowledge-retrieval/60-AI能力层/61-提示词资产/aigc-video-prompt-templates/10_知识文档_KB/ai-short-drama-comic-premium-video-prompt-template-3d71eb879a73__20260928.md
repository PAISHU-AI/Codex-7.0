---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-AI-SHORT-DRAMA-COMIC-PREMIUM-VIDEO-PROMPT-TEMPLA-3D71EB879A73"
knowledge_id: "KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-AI-SHORT-DRAMA-COMIC-PREMIUM-VIDEO-PROMPT-TEMPLA-3D71EB879A73"
title: "AI短剧漫剧精品剧视频生成专业提示词模板"
version: "1.1"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01", "SRC-20260917-001-02", "SRC-20260917-001-03"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/ai-short-drama-comic-premium-video-prompt-template.docx"
source_date: null
effective_from: null
generated_at: "2026-09-28"
updated_at: "2026-09-28"
last_verified_at: null
last_reviewed: "2026-07-30"
review_due_at: "2026-09-17"
effective_until: null
tags: ["JD-61", "internal", "待复核"]
supersedes: "10_知识文档_KB/ai-short-drama-comic-premium-video-prompt-template-3d71eb879a73__20260917.md"
superseded_by: null
---

# AI短剧漫剧精品剧视频生成专业提示词模板

## Applicable scope

- Proposed mapping: `60-AI能力层/61-提示词资产/aigc-video-prompt-templates`
- Mechanical candidate conversion only; owner review and acceptance are pending.

## Core knowledge

---
id: "aigc-video-prompt-short-drama-comic-premium"
title: "AI短剧漫剧精品剧视频生成专业提示词模板"
category: "09_RAG_MATERIALS / aigc-video-prompt-templates"
owner: "PAISHU"
status: "review"
version: "v1.0"
created_at: "2026-07-30"
last_reviewed: "2026-07-30"
access_tier: "internal"
confidence: "高"
source_ref:
  - "source/ai-short-drama-comic-premium-video-prompt-template.docx"
source_sha256: "sha256:8fd0ad50f10ec0de6cf2cac5d4163f711abb821dc3cbbd9cd074ecf4800ebeda"
source_text_sha256: "sha256:4c6717a6d34f4c8a48b49be38a382d3209e0a61a2075d351c807d77577fc7a20"
tags:
  - "AI视频"
  - "短剧"
  - "漫剧"
  - "提示词工程"
  - "AIGC"
allowed_use:
  - "local retrieval"
  - "AI video prompt reuse"
  - "content production grounding"
not_allowed_without_confirmation:
  - "third-party publication as-is"
  - "claiming platform/API capability currency without separate verification"
---

# AI 短剧 · 漫剧 · 精品剧 · 视频生成提示词工程

### AI 短剧 / 漫剧 / 精品剧
视频生成专业提示词模板

基于火山引擎 Seedance 官方提示词公式与短剧漫剧生产实践，
覆盖剧本改编、角色锁定、分镜脚本、镜头语言、配音合成全流程，
提供可直接套用的结构化提示词模板与分品类示例。

适配模型：Seedance 1.0 Pro / 1.5 Pro / 2.0 / 2.5 · 即梦视频 3.0 Pro
更新日期：2026-07-27

## 一、模型能力与剧类适配

火山引擎旗下 Seedance 系列已成为 AI 短剧、漫剧、精品剧生产的核心工具。Seedance 2.0 支持文字、图片、音频、视频四种模态输入，具备导演思维——可自动规划分镜和运镜，保持主体一致性。

### 模型版本对比

| 模型版本 | 核心能力 | 剧类适配场景 | 字数上限 |
| --- | --- | --- | --- |
| Seedance 2.5 | 30秒直出、4K影视级、50个全模态素材 | 精品剧、院线级AI电影 | 中500/英1000 |
| Seedance 2.0 | 多模态参考、音视频同步、15秒多镜头 | AI漫剧、AI真人短剧 | 中500/英1000 |
| Seedance 1.5 Pro | 有声/无声视频、样片模式 | 快速验证、低成本试片 | 中500/英1000 |
| Seedance 1.0 Pro | 文生视频、图生视频 | 标准分镜视频生成 | 中500/英1000 |
| 即梦视频 3.0 Pro | 多镜头叙事、1080P、风格化 | 漫剧分镜图、短剧动态视频 | 建议512字符 |

### 剧类 × 功能适配对照

| 剧类 | 最适合的功能 | 核心提示词方向 |
| --- | --- | --- |
| AI短剧（真人风） | 图生视频+多模态参考 | 角色一致性+情绪表演+场景连贯+对白口型 |
| AI漫剧（二次元） | 文生图+图生视频 | 画风锁定+角色锚定图+分镜节奏+漫画质感 |
| 精品剧（电影级） | 多镜头叙事+多模态参考 | 电影级运镜+光影叙事+多角色交互+音画同步 |
| 竖屏短剧（抖音/快手） | 图生视频+快速切镜 | 9:16竖屏+3秒钩子+快节奏+情绪爆发 |
| 出海英文短剧 | 多模态参考+英文提示词 | 英文思维+角色锁定+原生英文配音 |

| Seedance 2.0 导演思维关键能力<br>1. 自动分镜规划：告诉模型故事即可自动规划分镜和运镜。<br>2. 多模态全能参考：支持9图+3视频+3音频，参考构图、动作、运镜等。<br>3. 角色一致性：精准还原脚本，保持主体一致，解决跨镜头"换脸"。<br>4. 音画同步：双声道立体声，支持BGM、音效、解说多轨并行。 |
| --- |

## 二、官方提示词核心公式

火山引擎官方给出了 Seedance 文生视频的提示词公式。Seedance 1.5 Pro 进一步细化为完整公式：

## 2.1 基础公式（Seedance 1.0 / 2.0）

| Prompt = （镜头语言 + 光影）+ 主体（主体描述）+ 主体运动 + 场景（场景描述）+（氛围）+（风格） |
| --- |

## 2.2 完整公式（Seedance 1.5 Pro+）

| Prompt = 主体 + 运动 + 环境（非必须）+ 运镜/切镜（非必须）+ 美学描述（非必须）+ 声音（非必须） |
| --- |

## 2.3 短剧/漫剧专用扩展公式

结合短剧漫剧的叙事需求，在官方公式基础上扩展出分镜级提示词公式：

| 分镜Prompt = 景别 + 绑定角色（参考图锚定）+ 人物动作表情 + 场景环境 + 光影 + 固定风格词 + 画面比例 + 运镜方式 |
| --- |

### 公式各要素解析

| 要素 | 说明 | 短剧/漫剧示例 |
| --- | --- | --- |
| 景别 | 远景/全景/中景/近景/特写/大特写 | 特写（情绪爆发）、中景（对话）、全景（环境） |
| 绑定角色 | 引用角色锚定图，保持跨镜头一致 | 参考@Image1外貌和服装，保持长相一致 |
| 人物动作表情 | 具体到微表情和肢体动作 | 嘴角微扬、眼底有光、缓缓抬头 |
| 场景环境 | 具体环境、天气、时间、道具 | 雪夜宫墙、现代办公室、民国客厅 |
| 光影 | 光线方向、色温、氛围光 | 暖黄声控灯、冷白月光、逆光剪影 |
| 固定风格词 | 全程统一的画风描述 | 国漫厚涂、日系动漫、写实电影质感 |
| 运镜方式 | 推/拉/摇/移/固定/环绕 | 缓慢推镜头、轻微手持晃动、环绕 |
| 声音 | 对白、旁白、音效（1.5 Pro+） | 旁白"你终究还是来了"、雨声、脚步声 |

| 图生视频公式（短剧漫剧常用）<br>当使用分镜图作为输入时，公式简化为：Prompt = 主体 + 运动，背景 + 运动<br>例如：参考@Image1的外貌和服装 + 动作描述 + 场景描述 + 运镜方式 |
| --- |

## 三、剧本创作提示词模板

剧本是短剧漫剧的根基——剧情不抓人，画面再精美也是废片。以下模板用于让大模型生成结构化剧本。

### 模板 A：核心设定生成

| 【角色设定层】你是一名专业的短剧编剧，擅长{职场轻喜剧/古风逆袭/民国虐恋/都市甜宠}，<br>熟悉抖音、快手短剧的快节奏叙事风格。<br>【任务描述层】请为我创作一部{3分钟/6集}的微短剧《{剧名}》。<br>【人设定义层】{角色名}——{年龄}，{发型/五官特征}，{日常穿搭}，<br>关键特征：{标志性特征，如戴银色细框眼镜}。<br>【输出要求】请输出：一句话概括（logline）、男女主角人设卡、<br>核心冲突和情感线、3个关键反转点、结局走向。 |
| --- |

### 模板 B：剧情大纲与钩子设计

| 基于以上设定，请生成{20}集剧情大纲，要求：<br>每集用1-2句话概括核心剧情；<br>每集结尾标注【悬念钩子】，让观众忍不住看下一集；<br>第1集必须前5秒抓住注意力（强冲突开场）；<br>第3集和第5集设置重大反转；<br>节奏：起（1-3集）→承（4-10集）→转（11-15集）→合（16-20集） |
| --- |

钩子设计四型：身份揭露型、危机悬停型、反转预告型、情感爆发型。

### 模板 C：小说改编短剧剧本

| 你现在是一位短剧改编编剧，请将以下小说章节改为一集约{1-2分钟}的AI短剧剧本，<br>包含一个开场钩子、一次核心冲突和一个结尾悬念，用分镜格式输出每行一个镜头。<br>【原作文本】{粘贴小说章节内容}<br>【改编要求】每集包含一个核心冲突 + 一个结尾钩子；<br>剥离台词单独列出；角色人设具体到发型、服饰、标志性特征。 |
| --- |

## 四、角色一致性锁定模板

角色跨镜头五官、发型、服装错乱是 90% 创作者翻车重灾区。以下模板用于生成定妆照并锁定一致性。

### 模板 D：角色定妆照生成

| 【角色名】{林晚}，{24岁女生}，<br>【外貌】{黑长直齐刘海，浅杏色通勤连衣裙，柔和杏眼，淡淡妆，清冷温柔气质}，<br>【风格】{国漫厚涂手绘 / 写实电影质感 / 日系动漫}，<br>【光影】{柔和室内冷白光}，<br>【画质】高清8K，【比例】{9:16竖屏}，完整全身人物，无畸变 |
| --- |

### 模板 E：跨镜头角色锁定（图生视频）

| // 输入：角色定妆照作为参考图（首帧）<br>参考@Image1的外貌和服装，保持长相完全一致，不得变形或失真，<br>【景别】{特写/中景/全景}，<br>【动作表情】{抬头抬眼，眼底微惊讶，嘴唇轻张}，<br>【场景】{老旧居民楼道，墙面米白，头顶暖黄声控灯}，<br>【运镜】{缓慢推镜头}，<br>【风格】{国漫厚涂手绘质感，细腻笔触，柔和分层光影} |
| --- |

### 角色一致性三步法

| 步骤 | 操作 | 关键要点 |
| --- | --- | --- |
| 1. 生成基准图 | 生成3-5张初稿，筛选最稳定的一张作为基准图 | 五官端正无变形、服饰完整、背景简洁 |
| 2. 跨镜头锁定 | 每次分镜上传基准图，开启角色一致性开关 | 首尾固定绑定角色描述，不改五官发型 |
| 3. 固定种子值 | 记录基准图Seed，后续所有镜头沿用 | 画风底色统一度提升60% |

| 多人镜头处理<br>两人对话场景需分别上传两个角色的定妆照作为参考图，提示词中明确位置关系：画面左侧为{角色A}，画面右侧为{角色B}，两人隔着会议桌站立。 |
| --- |

## 五、分镜脚本提示词模板

分镜是连接脚本与视频生成的桥梁。以下模板用于输出可直接对接 AI 工具的结构化分镜表。

### 模板 F：标准化分镜脚本生成

| 请帮我生成一集{90秒}AI{漫剧/短剧}分镜表格，{9:16竖屏}，<br>{国漫厚涂手绘/写实电影}风格。<br>表格包含以下列：<br>【镜头序号】【时长（3-8秒）】【景别（特写/近景/中景/全景）】<br>【运镜（推/拉/摇/移/固定）】【详细画面描述】【人物动作表情】<br>【角色台词】【旁白】【情绪描述】<br>故事主题：{深夜加班女主偶遇暗恋同事送伞}<br>主角1：{林晚，24岁上班族，黑长直齐刘海}<br>主角2：{江辰，26岁白衬衫温柔男生}<br>画面描述必须细化动作、表情、光影、环境，文字可直接复制给AI绘图生成画面。<br>输出格式为Markdown表格。 |
| --- |

### 模板 G：分镜四条铁律（约束指令）

| // 在分镜生成后追加以下约束<br>分镜脚本必须遵循四条铁律：<br>1. 每镜头3-8秒：AI视频生成的最佳时长区间<br>2. 每镜头只一个主要动作：避免"一边走路一边打电话一边看手表"这类复杂指令<br>3. 角色描述每次完整复用：建立固定描述模板，确保人物一致性<br>4. 避免画面内文字：AI生成视频中文字容易出错，对话通过后期配音实现 |
| --- |

### 分镜景别节奏建议

| 叙事功能 | 推荐景别 | 时长建议 |
| --- | --- | --- |
| 环境交代 | 大远景 / 全景 | 3秒 |
| 人物对话 | 中景 / 近景 | 5-8秒 |
| 情绪爆发 | 特写 / 大特写 | 3-5秒 |
| 氛围空镜 | 全景 / 中景 | 3秒 |
| 动作冲突 | 近景 + 快速切镜 | 2-3秒/镜 |

## 六、视频生成提示词模板

以下模板用于将静态分镜图转化为动态视频，适用于即梦AI图生视频、Seedance 2.0等场景。

### 模板 H：图生视频（单镜头动态化）

| // 输入：1张分镜图（首帧）<br>【主体+运动】参考@Image1的外貌和服装，{缓慢转身/微微低头/抬头望向远方}，<br>【背景+运动】{背景保持静止/雨滴缓缓落下/灯光微微闪烁}，<br>【运镜】{缓慢推镜头/轻微手持晃动}，<br>【风格】{国漫厚涂手绘/写实电影质感}，保持人物长相完全一致，不得变形 |
| --- |

### 模板 I：多镜头叙事（Seedance 2.0+）

| [0s-3s] {远景}，{角色A}，{动作描述}，{场景}；<br>[3s-6s] {特写镜头}，{角色B}，{动作描述}，{场景}；<br>[6s-10s] {中景}，{角色A+B}，{交互动作}，{场景}，{氛围}，{风格}<br>// 角色特征指定全程一致，避免同一主体在不同镜头中外观跳变 |
| --- |

### 模板 J：多模态参考生视频（精品剧专用）

| // 输入：角色定妆图1 + 角色定妆图2 + 参考视频1（运镜风格）+ 音频1（BGM）<br>全程使用视频1的运镜风格，全程使用音频1作为背景音乐。<br>{剧名}第{X}集片段；<br>首帧为图片1（{角色A}），{0-3秒动作描述}，背景音「{台词}」；<br>3-6秒：切镜至图片2（{角色B}），{动作描述}，背景音「{台词}」；<br>6-10秒：双人中景，{交互动作}，{氛围}。<br>角色外观全程保持与参考图完全一致。 |
| --- |

### 模板 K：漫剧万能画质提示词

| // 统一加在所有漫剧画面提示词末尾<br>8K高清，电影级氛围感光影，细腻发丝质感，无畸变，统一五官特征，<br>{国漫厚涂手绘/日系动漫}风格，{9:16竖屏} |
| --- |

## 七、分品类完整示例

以下为 5 个高频剧类的完整提示词示例，可直接复制使用。

场景 1：AI漫剧·古风逆袭（文生图+图生视频 · 9:16）

| // 第1步：角色定妆照生成<br>民国富家千金，黑色盘发，珍珠耳饰，旗袍，清冷破碎感，<br>国漫高清，细腻五官，柔和光影，无畸形，统一五官特征，9:16竖屏<br>// 第2步：分镜图生成（锁定角色）<br>参考@Image1的外貌和服装，特写镜头，女主跪在雪地，仰视男主背影，<br>雪花飘落，眼底含泪但倔强，雪夜宫墙背景，冷白月光，<br>国漫厚涂手绘质感，8K高清，9:16竖屏<br>// 第3步：图生视频<br>参考@Image1，女主缓缓抬头，雪花飘落，眼角一滴泪滑落，<br>镜头缓慢推近，背景雪夜宫墙保持静止，国漫厚涂风格，保持人物长相完全一致 |
| --- |

### 场景 2：AI短剧·职场反转（图生视频 · 9:16）

| // 输入：角色定妆照（首帧）<br>参考@Image1的外貌和服装，中景，林悦站在会议桌前，双手撑桌，<br>眼神从紧张转为坚定，嘴唇微张说出"这个方案，我不同意"，<br>镜头缓慢推进，现代办公室背景，日光灯冷白光，<br>写实电影质感，1080P高清，5秒 |
| --- |

场景 3：精品剧·多镜头叙事（Seedance 2.0 · 10秒）

| [0s-3s] 大远景，雨夜城市天台，男主独自站立，背影被霓虹灯映照，<br>雨滴缓缓落下，冷色调氛围；<br>[3s-6s] 特写镜头，镜头拉近，男主侧脸，眼角有泪，嘴唇微颤，<br>背景虚化，霓虹灯光斑；<br>[6s-10s] 中景，女主从后方走来，将伞举过男主头顶，两人对视，<br>暖光从右侧打入，电影级写实，1080P高清，背景音雨声+低沉钢琴BGM |
| --- |

场景 4：AI漫剧·甜宠日常（文生图+图生视频 · 3秒/镜）

| // 分镜图生成<br>参考@Image1（女主）和@Image2（男主），中景，<br>女主在咖啡店靠窗座位低头看书，男主从后方走来，将一杯热可可放在她面前，<br>女主抬头微惊讶，嘴角微扬，午后暖阳透过窗户，<br>日系动漫风格，柔和分层光影，8K高清，9:16竖屏<br>// 图生视频<br>参考上图，男主缓缓将可可放下，女主抬头，嘴角微微上扬，<br>镜头轻微手持晃动，背景咖啡店保持静止，日系动漫风格，3秒 |
| --- |

场景 5：出海英文短剧（多模态参考 · Seedance 2.0）

| // Input: Character ref image 1 + ref video 1 + audio 1 (BGM)<br>Use video 1's camera style throughout, use audio 1 as background music.<br>Episode 1 of "The Last Promise";<br>First frame is image 1 (Emma), 0-3s: Emma walks slowly through the rain,<br>looking down, background sound "I never thought I'd see you again";<br>3-6s: Close-up, Emma looks up, eyes wide with surprise, raindrops on her face,<br>background sound "Is it really you?";<br>6-10s: Medium shot, Emma and Jack face each other, Jack reaches out his hand,<br>warm light from the right, cinematic realism, 1080P, 16:9.<br>Character appearance must remain completely consistent with reference image throughout. |
| --- |

## 八、撰写规范与避坑指南

## 8.1 核心原则

精炼：建议控制在 512 字符内，Seedance 2.0 中文不超过 500 字、英文不超过 1000 词。

具象：直白表达画面内容，避免抽象描述。用"嘴角微扬，眼底有光"替代"她笑了"。

单镜头单动作：每镜头只做一个微动作，复杂动作 AI 极易画面扭曲。

角色描述完整复用：建立固定描述模板，每次生成完整复用。

特征指定全程一致：指定方式全程一致，避免跨镜头外观跳变。

避免画面内文字：AI生成文字易出错，对话通过后期配音实现。

## 8.2 短剧节奏规范

| 节奏要素 | 规范 | 原因 |
| --- | --- | --- |
| 开场 | 前3-5秒有强冲突/悬念/视觉冲击 | 观众平均停留仅3秒 |
| 钩子 | 每集结尾留悬念钩子 | 付费决策发生在集尾 |
| 情绪 | 每集至少一个情绪爆发点 | 爽感、虐感、反转缺一不可 |
| 单镜头时长 | 3-8秒（漫剧2-4秒） | AI生成最稳定时长区间 |
| 景别交替 | 避免全程近景 | 对话近景、情绪特写、环境全景 |

## 8.3 常见错误与修正

| 错误示例 | 修正示例 | 问题 |
| --- | --- | --- |
| 帮我写一个漫剧剧本 | 生成90秒AI漫剧分镜表格，9:16竖屏，国漫厚涂风格，含序号/景别/描述/台词/时长 | 指令不够结构化 |
| 她笑了 | 嘴角微扬，眼底有光，微微低头 | 抽象词AI无法执行 |
| 一边走路一边打电话一边看手表 | 拆分为3个镜头：走路→接电话→看手表 | 复杂多动作导致扭曲 |
| 模特 | 24岁亚洲女性，黑长直齐刘海，银色细框眼镜 | 泛指词生成非预期人物 |
| 优雅转身 | 慢速转身30度→发梢随动 | 量化词比形容词更可靠 |
| 手指张开 | 手部自然放在键盘上 | AI画手是难点，避免强调手指 |

| 短剧漫剧特别提示<br>1. 先静态后动态：动态描述必须接在静态造型之后，否则动作崩坏。<br>2. 画风全程统一：同一剧集全程一套风格体系，禁止中途切换。<br>3. 光线描述固定：每个分镜固定光线描述词，避免光线不统一。<br>4. 先出一集再批量：先出一集完整分镜，确认风格节奏后再批量生产。<br>5. 运镜幅度不要大：短剧需稳定叙事节奏，大幅运镜导致画面不稳定。 |
| --- |

## 九、API 调用参数建议

通过火山方舟 API 调用 Seedance 时，以下参数对短剧视频生成效果有直接影响。

| 参数 | 推荐值 | 说明 |
| --- | --- | --- |
| model | doubao-seedance-1-0-pro-250528 | 1.0 Pro ID；1.5 Pro为251215；2.0需开通查询 |
| content.type | text / image_url | 文生视频仅文本；图生视频需附加分镜图URL |
| resolution | 1080p / 2K | 短剧1080P；精品剧2K电影级 |
| ratio | 9:16 / 16:9 | 竖屏短剧/漫剧 9:16；横屏精品剧 16:9 |
| duration | 5 / 10 / 15 | 单位秒；单镜头5秒，多镜头10-15秒；2.5支持30秒 |
| generate_audio | true | 仅2.0/2.5/1.5 Pro；建议开启同步对白和音效 |
| camera_fixed | false | 短剧建议false允许运镜 |
| return_last_frame | true | 返回尾帧用于连续视频拼接 |
| draft | true | 仅1.5 Pro样片模式，低成本验证分镜 |

| 提示词语言支持<br>所有模型均支持中英文；Seedance 2.0 额外支持日语、印尼语、西班牙语、葡萄牙语，适合出海短剧。 |
| --- |

### 短剧漫剧生产全流程

## 1. 剧本创作：用豆包/DeepSeek生成分镜脚本（模板A-C）。

## 2. 角色定妆：用即梦AI生成定妆照，保存为基准参考图（模板D）。

## 3. 分镜图生成：上传基准图，批量生成分镜画面（模板E+F）。

## 4. 视频生成：用Seedance图生视频，将分镜动态化（模板H-J）。

## 5. 配音合成：用豆包TTS/剪映生成配音和旁白。

## 6. 后期剪辑：用剪映合成、加字幕、转场、BGM，导出成片。

### 参考来源

## 1. 火山引擎，智能视频功能简介 - Seedance 1.0 提示词公式。
https://www.volcengine.com/docs/86081/1805694

## 2. 火山引擎，创建视频生成任务 API - Seedance 2.0 多模态参考与音画同步。
https://www.volcengine.com/docs/82379/1520757

## 3. 火山引擎，Seedance 1.5 Pro 提示词指南 - 完整公式与切镜描述。
https://docs.volcengine.com/docs/82379/2168087

## 4. 搜狐，AI短剧脚本怎么写？30分钟出大纲的5步全攻略。
https://www.sohu.com/a/1047926541_121123989

## 5. CSDN，AI短剧制作全流程：DeepSeek+豆包+即梦+剪映。
https://blog.csdn.net/llooyyuu/article/details/162750388

## 6. 18183，AI短剧从零制作全流程与剧本分镜技巧。
https://m.18183.com/gonglue/202607/s2v2f6k0.html

## 7. 51CTO，从零创建AI漫剧：角色定型三步法与万能提示词公式。
https://blog.51cto.com/u_12970/14691025

## 8. 新浪，AI漫剧制作全流程实操：从剧本到成片。
https://k.sina.cn/article_7879923012_1d5ae154401903fggi.html

## 9. 中国新闻网，天工短剧工作台：AI短剧导演思维。
http://m.chinanews.com/wap/detail/cht/zw/10660511.shtml

## 10. CSDN，一个人一台电脑一周拍完一部短剧。
https://blog.csdn.net/2603_95096563/article/details/162878253

## 11. 火山引擎，Seedance 2.0微短剧分镜制作指南。
https://www.volcengine.com/article/41143

## 12. 字节跳动 Seed 官方博客，Seedance 2.0 正式发布。
https://seed.bytedance.com/zh/blog/official-launch-of-seedance-2-0

## Evidence and source mapping

- Legacy KB: `kb/ai-short-drama-comic-premium-video-prompt-template.md`
- Candidate source: `SRC-20260917-001-01, SRC-20260917-001-02, SRC-20260917-001-03` at `00_知识源文件_SOURCE/SRC-20260917-001/ai-short-drama-comic-premium-video-prompt-template.docx`

## Conflicts, uncertainty, and missing information

- This is the current registered document version for this knowledge_id, but its knowledge status remains review/pending_review/internal; source applicability, rights, and owner acceptance are pending.

## Usage boundary

- Use only as an internal review reference. An embedded legacy active label is historical metadata, not the current formal status; do not treat this version as verified or eligible for active retrieval, external publication, or provider/vector/runtime delivery.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；未核定全文来源、权利和现时适用性。

<!-- PAISHU_META updated_at=2026-09-28 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:8fd0ad50f10ec0de6cf2cac5d4163f711abb821dc3cbbd9cd074ecf4800ebeda freshness_status=pending_review supersedes=10_知识文档_KB/ai-short-drama-comic-premium-video-prompt-template-3d71eb879a73__20260917.md superseded_by=none -->
