# E08 - Complete Workflow Engine Max

> 从用户需求到可直接使用的Python代码输出的端到端创作系统。
> **核心输出**：两个Python代码块—— **style-prompt**（纯英文）+ **lyrics-prompt**（跟随用户需求语言），复制即用。
>
> **语言铁律**：
> - style-prompt 永远纯英文
> - lyrics-prompt 歌词语言跟随用户需求（国语→中文，粤语→粤语，英文→英文，日文→日文）
> - 结构标签 [Verse][Chorus] 和段落指令 [Guitar Solo] 始终英文
> - 代码块注释始终英文

---

## 一、全流程工作法

### 9步创作法

```
Step 1: 需求诊断 → 确定风格/情绪/语言/用途/目标模型
Step 2: 概念发想 → 选择发想模式，确定核心意象/比喻
Step 3: 五层设计 → 按L1→L5逐层思考（复杂歌曲）
Step 4: Style构建 → 组装Style框关键词（≤200字符）
Step 5: 结构规划 → 选择歌曲结构模板+设计情感弧线
Step 6: 歌词创作 → 写歌词+嵌入元标签+音效标记
Step 7: 词曲校验 → 检查可唱性+韵脚+意象统一性
Step 8: 模型适配 → 根据目标版本微调提示词策略
Step 9: Python输出 → 格式化为两个可复制代码块
```

### 需求诊断问题清单

```
如果用户需求不明确，问1-2个关键问题：

必选（至少确认1个）：
├─ 什么风格/情绪？（流行？摇滚？忧伤？欢快？）
└─ 什么语言？（中文？英文？粤语？混合？）

可选（有助提升质量）：
├─ 什么场景？（抖音？Spotify？电影配乐？个人？）
├─ 有没有参考歌曲/风格？
├─ 要人声还是纯器乐？
├─ 歌曲主题/故事是什么？
├─ 用哪个Suno版本？
└─ 大概多长？（2分钟？4分钟？）

快速默认值（用户不指定时）：
├─ 模型：V5.5（英文）/ V4.5+（中文/粤语）
├─ 时长：3-4分钟
├─ 结构：标准流行结构
└─ 情感弧线：渐进高潮型
```

---

## 二、简化五层速查（实战精简版）

```
快速创作只需覆盖3层（L1+L3+L4）：

L1 人声快选：
├─ 男/女声？→ Male/Female vocals
├─ 什么质感？→ 1个声线词（raspy/smooth/breathy/powerful）
├─ 什么唱法？→ 1个唱法词（belting/falsetto/whispered/rap）

L3 声音快选：
├─ 什么流派？→ 1-2个流派词
├─ 什么情绪？→ 1-2个情绪词
├─ 什么乐器？→ 2-3个核心乐器

L4 编排快选：
├─ 什么结构？→ 标准/叙事/电子/嘻哈
├─ 什么速度？→ slow/moderate/upbeat/fast
├─ 什么动态？→ 渐进/对比/持续

完整五层用于复杂/专业创作：
L1 人声与歌词 → 声音类型+唱法+情感+歌词主题+叙事
L2 音乐基础 → 旋律+和声+调式+节奏+速度
L3 声音质感 → 乐器+音色+风格+情绪+动态
L4 编排制作 → 结构+过渡+层次+混音+效果
L5 应用输出 → 平台+时长+格式+质检+Python
```

---

## 三、完整案例模板库

### 案例1：现代流行情歌（中文）

```
需求：中文流行抒情歌，女声，失恋主题，钢琴为主
模型推荐：V4.5+（中文歌词更自然）
```

```python
# style-prompt (paste into Suno "Style of Music" box)
style_prompt = "C-Pop ballad, emotional, piano-driven, warm female vocals, strings, intimate, slow tempo, 75 BPM, nostalgic"
```

```python
# lyrics-prompt (paste into Suno "Lyrics" box)
lyrics = """
[Intro]
[Gentle piano, atmospheric]
*soft rain sounds*

[Verse 1]
[Intimate vocals, minimal arrangement]
窗外的雨还在下
像是你离开那天的样子
手机里翻到旧照片
笑容停在某个夏天

[Pre-Chorus]
[Building emotion, adding strings]
以为时间能冲淡一切
可是想念越来越深

[Chorus]
[Soaring vocals, full arrangement]
原来爱过的痕迹
怎么擦都擦不去
你的名字 你的声音
住在我心里最深的角落

[Verse 2]
[Slightly richer texture]
路过我们常去的那条街
咖啡店还放着那首歌
座位上坐着陌生的人
点了你最爱的拿铁

[Pre-Chorus]
[Intensified build, more strings]
想要假装无所谓
可是眼泪不听话

[Chorus]
[Full power, emotional peak]
原来爱过的痕迹
怎么擦都擦不去
你的名字 你的声音
住在我心里最深的角落

[Bridge]
[Strip back to piano and voice]
如果时光能倒退
我会用力拥抱你
不让遗憾 变成永远

[Final Chorus]
[Maximum emotion, add choir]
原来爱过的痕迹
怎么擦都擦不去
你的名字 你的声音
永远住在我心里

[Outro]
[Piano solo, fading]
*rain slowly stops*
"""
```

### 案例2：中国风（方文山式意象）

```
需求：中国风流行，男声，古典意境，周杰伦式编曲
模型推荐：V4.5+（中文）
```

```python
# style-prompt (paste into Suno "Style of Music" box)
style_prompt = "C-Pop Chinese fusion, piano, strings, erhu accents, guzheng, male vocals, R&B influenced, cinematic, pentatonic, moderate tempo"
```

```python
# lyrics-prompt (paste into Suno "Lyrics" box)
lyrics = """
[Intro]
[Guzheng arpeggio, atmospheric]
[Tempo: 90 BPM]

[Verse 1]
[Male vocals, smooth, minimal arrangement]
墨色渲染了远山
宣纸上你的眉弯
窗外飞过一只白鹤
落在谁家的屋檐

[Pre-Chorus]
[Erhu enters, building]
三千里烟雨 都不及
你回眸那一瞬间

[Chorus]
[Full arrangement, piano + strings + erhu]
青石板上的脚步声
踏过了几个春天
等一场梨花雨
落满我思念的庭院

[Verse 2]
[Add light drums, richer texture]
茶香绕过青花瓷
你的名字写在扇面
红豆研成的胭脂
染红了谁的信笺

[Bridge]
[Guzheng solo, 4 bars]
[Strip to guzheng + soft pad]
隔着千年的距离
我听见你在唱一首歌

[Final Chorus]
[All instruments, cinematic]
青石板上的脚步声
穿越了千年时间
等一场梨花雨
落满这永恒的诗篇

[Outro]
[Guzheng fading, erhu sustain]
*wind through bamboo*
"""
```

### 案例3：暗黑电子（英文）

```
需求：Cyberpunk风格电子乐，英文，女声，科幻氛围
模型推荐：V5.5（最佳音质+精确控制）
```

```python
# style-prompt (paste into Suno "Style of Music" box)
style_prompt = "Dark synthwave, cyberpunk, cinematic, atmospheric, heavy bass, analog synths, breathy female vocals, 85 BPM, dystopian"
```

```python
# lyrics-prompt (paste into Suno "Lyrics" box)
lyrics = """
[Intro]
[Atmospheric synth pad with reverb, no vocals]
[Tempo: 85 BPM]
*distant city noise*

[Verse 1]
[Energy: Low] [Vocal Style: Breathy, Close-Mic]
[Bass enters, steady pulse]
Neon lights paint the midnight sky
Digital souls just passing by
In this city made of chrome and lies
Where hu-man-i-ty slow-ly dies

[Pre-Chorus]
[Energy: Medium] [Synth arpeggios build]
Lost in the glow (in the glow)
Where do we go? (do we go?)

[Chorus]
[Energy: High] [Full instrumentation, powerful]
We're living in neon dreams
Nothing's ever what it seems
E-lec-tric hearts and laser beams
We're drowning in neon dreams

[Verse 2]
[Energy: Low-Medium] [Pull back to bass and pads]
Holograms replace the stars above
Al-go-rithms calculate our love
In this world of circuits and screens
We forgot what human means

[Bridge]
[Energy: Low] [Minimal, just synth pad]
[Whispered vocals]
(Wake up, wake up)
(Before it's too late)
(Wake up, wake up)
(Escape this digital fate)

[Final Chorus]
[Energy: Maximum] [All instruments, aggressive]
[Add distorted synth lead]
WE'RE LIVING IN NEON DREAMS
NOTHING'S EVER WHAT IT SEEMS
ELECTRIC HEARTS AND LASER BEAMS
WE'RE DROWNING IN NEON DREAMS

[Outro]
[Synth pad slowly fades]
*rain sounds and distant city noise*
Neon dreams... fading away...
[Silence]
"""
```

### 案例4：粤语抒情（经典港乐）

```
需求：粤语经典港乐风格，男声，90年代质感
模型推荐：V4.5+（粤语最佳支持）
```

```python
# style-prompt (paste into Suno "Style of Music" box)
style_prompt = "Cantopop, 90s Hong Kong style, emotional, piano, strings, warm male vocals, nostalgic, ballad, intimate, 70 BPM"
```

```python
# lyrics-prompt (paste into Suno "Lyrics" box)
lyrics = """
[Intro]
[Gentle piano, intimate]

[Verse 1]
[Warm male vocals, minimal arrangement]
夜深了 街灯还亮住
你嘅影子 留喺我心深处
行过嘅路 讲过嘅说话
如今都变咗回忆嘅温度

[Pre-Chorus]
[Strings enter, building emotion]
想讲嘅嘢 已经讲唔出
想见嘅人 已经见唔到

[Chorus]
[Full arrangement, emotional]
原来思念系一种痛
痛到连呼吸都好沉重
如果可以 翻转头
我会紧紧揽住你唔放手

[Verse 2]
[Add light drums]
雨落喺维多利亚港
你钟意嘅渡轮 仲系咁行
只系身边已经冇咗你
所有风景 都变得好安静

[Bridge]
[Piano + voice only]
就算时间会将一切冲淡
我都会记住 你嘅笑面

[Final Chorus]
[Full power, all instruments]
原来思念系一种痛
痛到连呼吸都好沉重
就算要痛 我都情愿
因为爱过你 先识得思念

[Outro]
[Piano fading, strings sustain]
"""
```

### 案例5：纯器乐电影配乐

```
需求：史诗电影配乐，无人声，管弦乐
模型推荐：V5.5（最佳器乐品质）
```

```python
# style-prompt (paste into Suno "Style of Music" box)
style_prompt = "Epic orchestral, cinematic, sweeping strings, dramatic brass, pounding timpani, choir, triumphant, powerful, instrumental"
```

```python
# lyrics-prompt (paste into Suno "Lyrics" box)
lyrics = """
[Intro]
[Solo cello, melancholic, slow]
[Tempo: 65 BPM]

[Theme A]
[Strings section enters, building gradually]
[Add French horn, distant]

[Build-up]
[Full strings, brass begins to build]
[Timpani rolls, increasing tension]
[Tempo gradually increasing to 80 BPM]

[Climax]
[Full orchestra, maximum power]
[Brass fanfare, choir enters]
[Cymbal crashes, epic percussion]

[Interlude]
[Strip to solo violin and harp]
[Gentle, reflective]

[Theme B]
[Woodwinds lead, flute and oboe]
[Strings support, flowing]

[Final Climax]
[Everything combined, triumphant]
[Choir fortissimo, brass blazing]
[Timpani and percussion driving]

[Outro]
[Gradual decrescendo]
[Return to solo cello]
[Single sustained note fading]
[Silence]
"""
```

### 案例6：嘻哈/说唱（中英混合）

```
需求：中文说唱+英文Hook，Trap风格，男声
模型推荐：V4.5+（中英混唱最佳）
```

```python
# style-prompt (paste into Suno "Style of Music" box)
style_prompt = "Trap, 808 bass heavy, dark, male rap vocals, hi-hat rolls, atmospheric, bilingual, 140 BPM, aggressive"
```

```python
# lyrics-prompt (paste into Suno "Lyrics" box)
lyrics = """
[Intro]
[808 bass, hi-hat pattern, atmospheric]
*vinyl scratch*

[Verse 1]
[Rap, rhythmic delivery, confident]
城市的霓虹灯闪烁不停
每个人都在追赶自己的影子
我把故事写进节拍里面
用韵脚搭建属于我的城池

[Hook]
[Melodic, catchy, layered vocals]
We rise, we fall, we rise again
(rise again, rise again)
We break the walls, we break the chains
(break the chains)

[Verse 2]
[Rap, faster flow, more aggressive]
别跟我说什么不可能
我从地下室走到聚光灯
每一个bar都是一颗子弹
瞄准怀疑 然后扣下扳机

[Hook]
[Full energy, all instruments]
We rise, we fall, we rise again
(rise again, rise again)
We break the walls, we break the chains
(break the chains)

[Bridge]
[Strip back, emotional]
[Spoken Word]
有时候最黑的夜
才能看见最亮的星

[Final Hook]
[Maximum energy, crowd chanting feel]
WE RISE, WE FALL, WE RISE AGAIN
(RISE AGAIN, RISE AGAIN)
WE BREAK THE WALLS, WE BREAK THE CHAINS

[Outro]
[808 bass fading, hi-hat continues]
*city sounds fade*
"""
```

---

## 四、输出格式规范

### 语言规则（强制执行）

```
规则1：style-prompt 永远纯英文，用双引号包裹，单行
规则2：lyrics-prompt 歌词语言跟随用户需求，用三引号包裹，保留所有换行和标签
规则3：结构标签 [Verse][Chorus] 和段落指令 [Guitar Solo] 始终英文，不论歌词语言
规则4：代码块注释始终英文
规则5：两个代码块分开，用户分别复制到不同输入框
规则6：附带模型版本推荐和简要说明
```

### 语言判定决策树

```
用户需求 → 判定 lyrics-prompt 语言
├─ 明确指定语言 → 直接使用
├─ "中文歌/国语歌/华语" → 中文歌词
├─ "粤语歌/广东歌" → 粤语歌词
├─ "英文歌" → 英文歌词
├─ "日文歌/J-Pop" → 日文歌词
├─ "韩文歌/K-Pop" → 韩文歌词
├─ "中英混唱" → 混合歌词（标注每段语言）
└─ 未指定 → 主动询问用户
```

### 输出模板

```
---
## 🎵 [歌曲标题/项目名]

**推荐模型**：V[版本] | **风格**：[风格描述] | **时长**：约[X]分钟

### style-prompt（paste into Suno "Style of Music" box）

⟨python代码块，纯英文⟩

### lyrics-prompt（paste into Suno "Lyrics" box）

⟨python代码块，歌词语言跟随用户需求⟩

### 创作说明
- 五层设计要点概述
- 情感弧线说明
- 调优建议
---
```

---

## 五、批量创作策略

```
场景：同一主题需要多版本（A/B测试）

方法1：风格变体
├─ 同歌词 + 3个不同Style → 找最佳音乐方向
├─ 如：Pop版 / Rock版 / Acoustic版

方法2：情绪变体
├─ 同歌词 + 不同情绪标签 → 找最佳情感表达
├─ 如：Melancholic版 / Hopeful版 / Angry版

方法3：版本变体
├─ 同提示词 → V4.5 + V5 + V5.5分别生成
├─ 比较哪个版本最匹配

方法4：结构变体
├─ 同歌词 + 不同结构设计
├─ 如：标准Verse-Chorus / 叙事递进 / 电子Build-Drop

方法5：语言变体
├─ 同主题 → 中文版 + 英文版 + 粤语版
├─ 各版本独立优化，不是直接翻译
```

---

## 本引擎专属NEVER（全局NEVER见SKILL.md）

```
❌ NEVER 输出缺少 style-prompt 或 lyrics-prompt 任一部分的不完整结果
❌ NEVER 忘记附带模型推荐和创作说明
❌ NEVER 为用户创作有版权问题的歌词（不抄袭、不模仿具体歌曲）
❌ NEVER 在歌词中使用具体歌手名字（Suno版权限制）
❌ NEVER 跳过需求诊断直接开始创作
```
