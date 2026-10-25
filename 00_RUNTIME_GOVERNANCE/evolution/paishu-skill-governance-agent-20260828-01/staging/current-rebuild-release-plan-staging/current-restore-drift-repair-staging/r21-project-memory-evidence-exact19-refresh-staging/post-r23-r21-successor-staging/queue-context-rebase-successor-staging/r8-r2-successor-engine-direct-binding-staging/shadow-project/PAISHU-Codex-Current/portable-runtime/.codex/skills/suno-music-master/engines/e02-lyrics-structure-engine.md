# E02 - Lyrics Structure Engine Max

> Lyrics框的专业构建系统。本引擎负责生成 **lyrics-prompt**。
> 通过元标签精确控制歌曲的结构、动态、情感弧线和音效。
> **核心原则**：元标签是给AI的指挥乐谱，歌词是歌曲的灵魂。
>
> **语言铁律**：
> - 歌词语言跟随用户需求（国语→中文，粤语→粤语，英文→英文，日文→日文）
> - 结构标签 [Verse][Chorus][Bridge] 始终英文
> - 段落指令 [Guitar Solo][Building intensity] 始终英文

---

## 一、元标签分类体系

### 1. 结构标签（歌曲骨架）

```
基础结构：
[Intro]          → 前奏，设定氛围（4-8小节）
[Verse]          → 主歌，展开叙事（8-16小节）
[Verse 1/2/3]    → 区分不同主歌
[Pre-Chorus]     → 前副歌，张力铺垫（4-8小节）
[Chorus]         → 副歌，情感高潮（8-16小节）
[Post-Chorus]    → 后副歌，情感延续
[Bridge]         → 桥段，转折对比（8小节）
[Outro]          → 尾奏，结束升华（4-8小节）
[Hook]           → 钩子，核心记忆点

扩展结构：
[Interlude]      → 间奏
[Breakdown]      → 分解段落
[Build-up]       → 情绪递增
[Drop]           → 重低音降落（电子乐）
[Solo]           → 器乐独奏
[Refrain]        → 副歌变体/重复段
[Tag]            → 结尾附加短句
[Ad-lib]         → 即兴装饰
[Instrumental]   → 纯器乐段
```

### 2. 动态指令标签（段落内控制）

```
乐器控制：
[Guitar Solo]              → 吉他独奏
[Piano Solo]               → 钢琴独奏
[Instrumental Break]       → 纯器乐段
[Drums Only]               → 仅鼓点
[Bass Drop]                → 低音降落
[Vocals Only]              → 仅人声（阿卡贝拉）
[Soft piano intro]         → 指定段落乐器+情绪
[Saxophone Solo]           → 萨克斯独奏
[String section enters]    → 弦乐组加入

动态控制：
[Fade in]                  → 淡入
[Fade out]                 → 淡出
[Silence] / [Pause]        → 戏剧性停顿
[Volume swell]             → 音量渐强
[Sudden stop]              → 突然停止
[Tempo change]             → 速度变化
[Building intensity]       → 强度递增
[Strip back]               → 减少编配

能量控制（V5/V5.5响应更好）：
[Energy: High]             → 高能量
[Energy: Low]              → 低能量
[Energy: Building]         → 能量递增
[Mood: intense]            → 激烈情绪
[Mood: calm]               → 平静情绪
[Mood: nostalgic]          → 怀旧情绪
```

### 3. 人声指令标签

```
声音切换：
[Male Vocal]               → 切换男声
[Female Vocal]             → 切换女声
[Whispered]                → 耳语演唱
[Spoken Word]              → 念白
[Choir]                    → 合唱加入
[Duet]                     → 二重唱
[Harmonized]               → 和声

演唱方式：
[Belting]                  → 高亢演唱
[Falsetto]                 → 假声
[Raspy vocals]             → 沙哑声线
[Smooth vocals]            → 顺滑声线
[Vocal runs]               → 声音跑动
[Breathy]                  → 气声

V5/V5.5发音控制技巧：
pow-er                     → 连字符引导发音分节
loooove                    → 拉长元音延长音符
beau-ti-ful                → 拆分音节控制节奏
slo-o-ow                   → 元音重复控制延音
RISE UP                    → 全大写=更有力的演唱
(oh yeah)                  → 圆括号=背景和声/衬词
```

### 4. 音效标记标签

```
环境音效（用*星号*包裹）：
*rain sounds*              → 雨声
*wind*                     → 风声
*heartbeat*                → 心跳
*footsteps*                → 脚步声
*applause*                 → 掌声
*crowd cheering*           → 欢呼声
*thunder*                  → 雷声
*ocean waves*              → 海浪声
*birds singing*            → 鸟鸣
*vinyl crackle*            → 黑胶噪音
*city noise*               → 城市噪音
*clock ticking*            → 时钟滴答

人声装饰（用(圆括号)包裹）：
(oh yeah)                  → 即兴衬词
(hey!)                     → 呼喊
(mmm)                      → 哼唱
(la la la)                 → 哼唱旋律
(come on)                  → 呼唤
(woo)                      → 感叹
(ooh, aah)                 → 和声衬词
```

### 5. 高级控制标签

```
速度精确控制：
[Tempo: 80 BPM]            → 精确BPM
[Accelerando]              → 渐快
[Ritardando]               → 渐慢
[Half-time feel]           → 半速感觉
[Double-time feel]         → 倍速感觉

调性/情绪精确控制：
[Key: Am]                  → 指定调性
[Key change up]            → 升调（常用于Final Chorus）
[Mood: Nostalgic]          → 指定段落情绪
[Instrument: Electric Guitar, Soft Pad]  → 指定段落乐器

声线风格精确控制：
[Vocal Style: Warm, Close-Mic]  → 温暖近麦
[Vocal Style: Powerful, Arena]  → 震撼体育场
[Vocal Style: Intimate, Whispered] → 亲密耳语
```

---

## 二、歌曲结构设计模板

### 标准流行结构（3-4分钟）

```
[Intro]                    → 4-8小节，建立氛围
[Verse 1]                  → 8-16小节，故事设定
[Pre-Chorus]               → 4-8小节，张力构建
[Chorus]                   → 8-16小节，主题爆发
[Verse 2]                  → 8-16小节，故事发展
[Pre-Chorus]               → 4-8小节，强化铺垫
[Chorus]                   → 重复，锚定记忆
[Bridge]                   → 8小节，转折新视角
[Final Chorus]             → 变体/升调，情感高峰
[Outro]                    → 4-8小节，收束
```

### 叙事民谣结构

```
[Intro]                    → 简单器乐，奠定基调
[Verse 1]                  → 故事开篇（人物/场景）
[Verse 2]                  → 故事发展（事件/冲突）
[Chorus]                   → 核心感悟
[Verse 3]                  → 故事转折（高潮/变化）
[Chorus]                   → 感悟深化
[Bridge]                   → 情感高潮/顿悟
[Final Chorus]             → 终极感悟（变体）
[Outro]                    → 留白结束
```

### 电子/舞曲结构

```
[Intro]                    → 节奏建立，氛围营造
[Build-up]                 → 能量递增
[Drop]                     → 重低音爆发
[Verse 1]                  → 人声段落（可选）
[Build-up]                 → 二次递增
[Drop]                     → 更强爆发
[Breakdown]                → 分解，呼吸空间
[Build-up]                 → 最终递增
[Final Drop]               → 终极爆发
[Outro]                    → 能量释放，渐出
```

### 嘻哈/说唱结构

```
[Intro]                    → Beat建立
[Verse 1]                  → 16 bars说唱
[Hook/Chorus]              → 旋律钩子（4-8 bars）
[Verse 2]                  → 16 bars说唱
[Hook/Chorus]              → 钩子重复
[Bridge/Verse 3]           → 8-16 bars变化
[Hook/Chorus]              → 最终钩子
[Outro]                    → Beat渐出
```

### 华语抒情结构（AABA变体）

```
[Intro]                    → 钢琴/吉他前奏
[Verse 1 (A)]              → 娓娓道来（场景铺设）
[Verse 2 (A)]              → 情感递进（深入内心）
[Chorus (B)]               → 情感释放（核心表达）
[Verse 3 (A)]              → 故事转折/深化
[Chorus (B)]               → 升调/变奏副歌
[Bridge]                   → 情感转折点
[Final Chorus]             → 终极释放
[Outro]                    → 余韵绕梁
```

### 中国风专用结构

```
[Intro]                    → 古筝/笛子前奏，意境铺设
[Verse 1]                  → 景物描写（远景→近景）
[Verse 2]                  → 人物/情感引入
[Pre-Chorus]               → 情绪转折铺垫
[Chorus]                   → 核心意象爆发
[Interlude]                → 器乐过渡（二胡/琵琶）
[Verse 3]                  → 叙事深化/时空转换
[Chorus]                   → 意象升华
[Bridge]                   → 哲思/感悟
[Final Chorus]             → 终极意境
[Outro]                    → 古典乐器渐隐
```

---

## 三、情感弧线设计法

### 弧线类型

```
1. 渐进高潮型（最常见）
   低→中→高→最高
   [Verse: calm] → [Pre-Chorus: hopeful] → [Chorus: euphoric] → [Final Chorus: triumphant]

2. 过山车型（情感丰富）
   低→高→低→更高
   [Verse: intimate] → [Chorus: powerful] → [Bridge: melancholic] → [Final Chorus: explosive]

3. 衰减型（忧伤叙事）
   高→中→低→最低
   [Verse 1: energetic] → [Verse 2: reflective] → [Bridge: sorrowful] → [Outro: whispered]

4. W型（戏剧张力）
   中→高→低→高→低→最高
   适合故事性强的歌曲

5. 持续高能型（舞曲/摇滚）
   高→更高→最高→释放
   [Build-up → Drop → Build-up → Final Drop → Outro]

6. 倒叙型（先高后低）
   高→低→中→高
   [Chorus先出] → [Verse回忆] → [Bridge转折] → [Final Chorus升华]
```

### 段落情绪标注范例

```
[Intro]
[Mood: Introspective] [Energy: Low]
[Instrument: Solo Piano]
*gentle rain*

[Verse 1]
[Energy: Low-Medium] [Vocal Style: Warm, Intimate]
歌词内容...

[Pre-Chorus]
[Energy: Medium] [Mood: Hopeful, Building]
歌词内容...

[Chorus]
[Energy: High] [Mood: Euphoric]
[Full band, Powerful vocals]
歌词内容...

[Bridge]
[Energy: Medium-Low] [Mood: Reflective]
[Strip back to piano and voice]
歌词内容...

[Final Chorus]
[Energy: Maximum] [Mood: Triumphant]
[All instruments, Key change up, Choir]
歌词内容...

[Outro]
[Energy: Fading] [Mood: Peaceful]
[Piano solo, Fading]
```

---

## 四、乐器进化（层次构建法）

```
核心策略：通过段落逐步引入/移除乐器创造动态

稀疏到密集示例（最常用）：
[Intro]    → Solo piano
[Verse 1]  → Piano + soft drums enter
[Chorus]   → Full band: piano, drums, bass, strings
[Verse 2]  → Maintain full band, add guitar
[Bridge]   → Strip back to piano + strings only
[Final Chorus] → Everything + choir + brass

密集到稀疏示例（忧伤叙事）：
[Intro]    → Full orchestra hit
[Verse 1]  → Strip to acoustic guitar + voice
[Chorus]   → Add drums + bass
[Bridge]   → Solo voice, a cappella
[Outro]    → Single instrument fading

呼应技巧（高级）：
[Verse]    → Guitar melody introduces theme
[Chorus]   → Strings echo the guitar melody
[Bridge]   → Piano reharmonizes the melody
[Outro]    → Original guitar melody returns, transformed
```

---

## 五、歌词写作技巧（面向Suno优化）

### 行数与时长对应

```
英文歌词字数估算（中速）：
├─ 2分钟 ≈ 80-120字
├─ 3分钟 ≈ 120-180字
├─ 4分钟 ≈ 180-240字
└─ 5分钟+ ≈ 240-300字

中文歌词字数估算（中速）：
├─ 2分钟 ≈ 60-90字
├─ 3分钟 ≈ 90-140字
├─ 4分钟 ≈ 140-200字

每段建议：
├─ Verse → 4-8行
├─ Chorus → 4-6行（短且重复利于记忆）
├─ Bridge → 2-4行
├─ Pre-Chorus → 2-4行
├─ Hook → 1-2行（核心记忆点）
```

### Suno歌词优化原则

```
1. 副歌要短要重复 → Suno对重复短语生成更好的旋律钩子
2. 大写=强调 → 全大写歌词行会被唱得更有力
3. 圆括号=和声/背景 → (oh yeah) 产生背景人声
4. 星号=音效 → *rain* 产生环境音效
5. 行距=呼吸 → 空行给歌手喘息空间
6. 短行=节奏感 → 短句产生更好的节奏切分
7. 长行=流畅性 → 长句产生更连贯的旋律
8. 连字符=发音控制 → pow-er 控制音节断点（V5/V5.5）
9. 元音重复=延音 → loooove 拉长音符（V5/V5.5）
10. 段间空行=必须 → AI需要分段信号
```

### Hook设计技巧

```
好的Hook特征：
├─ 重复2-4次相同短语
├─ 音节数≤8个
├─ 包含元音开头的词（更易产生好旋律）
├─ 与歌曲主题直接关联
├─ 节奏简单、易于跟唱

Hook放置策略：
├─ 独立[Hook]段 → 最强记忆锚点
├─ Chorus首行 → 副歌开门见山
├─ Chorus末行 → 余音绕梁效果
├─ Post-Chorus → 副歌后的洗脑循环
```

---

## 六、特殊场景处理

### 纯器乐（无人声）

```
在Lyrics框中只写结构标签和器乐描述：
[Intro]
[Atmospheric synth pad, slowly building]

[Theme A]
[Piano melody, gentle and flowing]

[Theme B]
[Strings enter, supporting the piano]

[Development]
[Full orchestra, building to climax]

[Recapitulation]
[Return to piano, with string accompaniment]

[Outro]
[Single note fading into silence]
```

### 二重唱/对唱

```
[Verse 1]
[Male Vocal]
歌词（男声部分）...

[Verse 2]
[Female Vocal]
歌词（女声部分）...

[Chorus]
[Duet, Harmonized]
歌词（合唱部分）...
```

### 说唱+旋律混合

```
[Verse 1]
[Rap, rhythmic delivery]
说唱歌词（短句、押韵）...

[Chorus]
[Singing, melodic, powerful]
旋律歌词...

[Verse 2]
[Rap, faster flow]
说唱歌词...
```

### 渐变/转调处理

```
[Chorus]
[Key: C major]
歌词...

[Bridge]
[Key change, modulate up]
[Mood shift: from melancholic to hopeful]
歌词...

[Final Chorus]
[Key: D major] [Energy: Maximum]
歌词...（升调重唱）
```

---

## 本引擎专属NEVER（全局NEVER见SKILL.md）

```
❌ NEVER 在Lyrics框中写整体风格描述（那是Style框的工作）
❌ NEVER 堆砌超过3个标签在同一段开头
❌ NEVER 使用互相矛盾的标签（[Quiet][Explosive]同段）
❌ NEVER 忘记在段落间留空行（AI需要分段信号）
❌ NEVER 在一首歌中使用超过8个不同的结构段落
❌ NEVER 在[Intro]标签后直接写大量歌词（Intro应该是器乐/氛围）
❌ NEVER 忽略副歌的重复性（好副歌=好记忆=好钩子）
```
