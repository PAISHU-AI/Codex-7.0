# Examples - End-to-End Case Library

> 6个端到端实战案例，涵盖最核心的使用场景。
> 每个案例展示从用户需求到最终输出的完整路径。
> **用途**：作为few-shot参考，帮助理解正确的输出格式和创作逻辑。

---

### 案例1：中国风流行情歌

**用户需求**：帮我写一首中国风的流行情歌，忧伤的氛围，像是在古镇回忆往事
**引擎路由**：E03（华语文化引擎）+ E06（词曲创作）+ E08（全流程）
**推荐模型**：V4.5+（中文歌词最佳）
**设计要点**：采用方文山式器物法，以"石桥"为核心意象；五声音阶融合现代R&B和声；情感弧线为渐进高潮型

```python
style_prompt = "C-Pop Chinese fusion, guzheng, piano, strings, erhu accents, warm male vocals, slow tempo, cinematic, pentatonic, nostalgic"
```

```python
lyrics = """
[Intro]
(Guzheng arpeggios, soft rain ambiance)

[Verse 1]
石桥下的水 倒映着谁
青苔爬满了 等不到的岁月
巷口那盏灯 还亮着微黄
像你走那天 没说完的话

[Pre-Chorus]
[Building intensity]
风翻过旧信 墨迹已模糊
只有折痕还记得 你的温度

[Chorus]
[Energy: High] [Full band, strings enter]
我在石桥这头 你在烟雨那头
隔着整个江南 隔不断回忆的愁
明月照旧城 照不亮归路
一转身 就是一个春秋

[Verse 2]
[Softer, intimate]
茶凉了又续 人走了不回
窗台上的兰 开了第几回
你说过的永远 短过一场雨
落在青石板上 碎成满地思念

[Chorus]
[Energy: High] [Key change up]
我在石桥这头 你在烟雨那头
隔着整个江南 隔不断回忆的愁
明月照旧城 照不亮归路
一转身 就是一个春秋

[Bridge]
[Strip back to piano and erhu]
[Mood: Reflective]
也许忘记是慈悲
记住才是辜负
那就让石桥老去
替我守着 来不及说的话

[Outro]
[Fade out]
(Guzheng solo, rain fading)
"""
```

---

### 案例2：粤语经典抒情

**用户需求**：帮我写一首粤语情歌，90年代风格，深情的男声
**引擎路由**：E04（粤语引擎）+ E09（HK唱法图鉴）+ E08（全流程）
**推荐模型**：V4.5+（粤语声调最佳）
**设计要点**：协音优先，高声调字配高音位置；参考陈百强式优雅声线；林夕式隐喻情境

```python
style_prompt = "Cantopop, 90s Hong Kong ballad, warm clear male vocals, emotional, piano, strings, intimate, nostalgic, 72 BPM"
```

```python
lyrics = """
[Intro]
(Piano intro, gentle and nostalgic)

[Verse 1]
[Vocal Style: Warm, Intimate]
沿途望住霓虹渐灭
夜风轻轻吹过面
成条街得番我一个
行到路尾先知 已经无你喺身边

[Pre-Chorus]
[Building intensity]
便利店嘅灯 照住我嘅影
原来最怕嘅 唔系一个人

[Chorus]
[Energy: High] [Full band, strings enter]
系怕习惯咗 有你嘅日子
突然之间 变返一个人嘅城市
每个路口 都系你嘅痕迹
但系转角之后 只剩低回忆

[Verse 2]
[Softer]
手机入面嘅相 唔舍得删
你笑嗰个样 定格喺夏天
以为时间会带走所有嘢
点知思念系一种 戒唔甩嘅习惯

[Chorus]
[Energy: High]
系怕习惯咗 有你嘅日子
突然之间 变返一个人嘅城市
每个路口 都系你嘅痕迹
但系转角之后 只剩低回忆

[Bridge]
[Strip back to piano only]
[Mood: Reflective]
如果嗰日 我讲多一句
你会唔会 留低

[Outro]
[Fade out]
(Piano solo, gradually fading)
"""
```

---

### 案例3：英文独立摇滚

**用户需求**：I want an indie rock song about leaving a small town, bittersweet vibe
**引擎路由**：E01（风格引擎）+ E02（歌词结构）+ E08（全流程）
**推荐模型**：V5.5（英文最佳品质）
**设计要点**：Jangly guitars + driving drums；过山车型情感弧线；Hook放在Chorus首行

```python
style_prompt = "Indie rock, jangly guitars, driving drums, warm male vocals, bittersweet, reverb-heavy, mid-tempo, raw"
```

```python
lyrics = """
[Intro]
(Jangly guitar riff, building drums)

[Verse 1]
Packed my bags at the edge of June
Left a note on the kitchen door
The wa-ter tower still catching sun
Like it did when we were seventeen

[Pre-Chorus]
[Building intensity]
Every road out of here leads somewhere new
But every mirror still shows this town

[Chorus]
[Energy: High] [Full band]
I'm leaving but I'm NOT leav-ing
Got your voice stuck in my chest
These streets don't want me
But they won't let me for-get

[Verse 2]
Gas station coffee, highway lines
Radio playing songs we used to know
The fur-ther I drive the more I find
You can't outrun where you started from

[Chorus]
[Energy: High]
I'm leaving but I'm NOT leav-ing
Got your voice stuck in my chest
These streets don't want me
But they won't let me for-get

[Bridge]
[Strip back, vocals only]
[Mood: Nostalgic]
Maybe home isn't a place
Maybe it's just a feeling
That follows you around

[Final Chorus]
[Energy: Maximum] [Key change up]
I'm leaving but I'm NOT leav-ing
Got your voice stuck in my chest
These streets don't own me
But I'll carry them for-ev-er

[Outro]
(Guitar riff returns, fading into distance)
"""
```

---

### 案例4：纯器乐电影配乐

**用户需求**：帮我写一段电影配乐，奇幻冒险风格，有史诗感
**引擎路由**：E01（风格引擎）+ E07（高阶技巧）+ E08（全流程）
**推荐模型**：V5.5（最佳乐器品质和分离度）
**设计要点**：无人声，纯器乐指令控制；渐进高潮型能量弧线；管弦+合唱构建史诗感

```python
style_prompt = "Epic orchestral, cinematic, fantasy adventure, sweeping strings, brass fanfare, choir, triumphant, dynamic, 100 BPM"
```

```python
lyrics = """
[Intro]
[Atmospheric, mysterious]
[Solo flute melody over soft string pad]
[Energy: Low, Building slowly]

[Theme A]
[Strings carry main melody, gentle and hopeful]
[French horn countermelody enters]
[Energy: Medium]

[Development]
[Building intensity]
[Full string section, brass section building]
[Timpani rolls, percussion intensifying]
[Energy: Building from Medium to High]

[Climax]
[Energy: Maximum]
[Full orchestra fortissimo]
[Brass fanfare, sweeping strings, choir enters]
[Triumphant, heroic, majestic]
[Cymbal crashes, timpani hits]

[Resolution]
[Energy: Fading from High to Medium]
[Strip back to strings and solo horn]
[Gentle, reflective, hopeful]

[Outro]
[Solo flute returns with main theme]
[Soft harp arpeggios]
[Fade to silence]
"""
```

---

### 案例5：实验电子融合

**用户需求**：Make something experimental, mixing glitch electronica with ambient textures
**引擎路由**：E07（高阶技巧）+ E01（风格引擎）+ E08（全流程）
**推荐模型**：V4.5（实验性创造力最强）
**设计要点**：Build-Drop结构替代传统Verse-Chorus；发音控制技巧用于人声实验；Weirdness参数建议0.7-0.9

```python
style_prompt = "Experimental electronic, glitch, ambient textures, ethereal female vocals, dark, atmospheric, synth drones, 90 BPM"
```

```python
lyrics = """
[Intro]
[Deep synth drone, slowly building]
[Glitchy textures appearing]
*static noise fading in*

[Build-up]
[Electronic percussion entering]
[Filtered synth pad, pulsing]
[Energy: Building]

[Verse 1]
[Whispered, filtered vocals]
Frag-ments of a sig-nal
Lost between the fre-quen-cies
(ooh... aah...)
Ev-ery-thing dis-solves

[Drop]
[Energy: High]
[Heavy glitch bass, stuttering beats]
[Distorted synth lead]

[Breakdown]
[Strip back]
[Ambient pad only, breathing space]
[Ethereal vocals, no words, just tones]
(mmm... ooh...)
*heartbeat*

[Build-up]
[Energy: Building]
[Layers returning one by one]
[Vocal chops, reversed samples]

[Final Drop]
[Energy: Maximum]
[All elements combined]
[Glitch bass, choir pad, percussion]

[Outro]
[Gradual deconstruction]
[Elements removing one by one]
[Fade to drone]
[Silence]
"""
```

---

### 案例6：中英混唱Hip Hop

**用户需求**：写一首中英混唱的Trap/R&B，关于都市夜生活，有节奏感
**引擎路由**：E01（风格引擎）+ E02（歌词结构）+ E07（高阶技巧）+ E08（全流程）
**推荐模型**：V4.5+（中英混唱最佳）
**设计要点**：Verse用中文说唱，Chorus用英文旋律演唱；808 bass + synth pad营造氛围；发音控制增强节奏感

```python
style_prompt = "Trap, R&B fusion, 808 bass, dark synth pad, male rap vocals, melodic chorus, atmospheric, 135 BPM"
```

```python
lyrics = """
[Intro]
(808 bass hit, ambient synth)
*city noise fading*

[Verse 1]
[Rap, rhythmic delivery]
霓虹灯闪烁 穿过这条街
耳机里的节拍 跟心跳同频率
便利店的光 映在我脸上
凌晨三点的城市 只有我还醒着
口袋里的梦想 比零钱还重
每一步都踩在 还没写完的歌

[Pre-Chorus]
[Melodic, building]
(yeah, yeah)
夜色是画布 我是唯一的颜色

[Chorus]
[Singing, melodic, R&B style]
[Energy: High]
We're burn-ing through the night
Chas-ing neon lights
Every-thing feels RIGHT
In this ci-ty of mine
(ooh, ooh)

[Verse 2]
[Rap, faster flow]
地铁末班车 载着打工的灵魂
我选择走路 因为夜风更真
录音棚太远 手机也能录
garage里的beat 比studio还酷
别问我明天 我只活在当下
每个verse都是 给未来的回答

[Chorus]
[Singing, melodic]
[Energy: High]
We're burn-ing through the night
Chas-ing neon lights
Every-thing feels RIGHT
In this ci-ty of mine

[Bridge]
[Strip back, intimate]
[Whispered]
有一天回头看
This was where it all began
(yeah...)

[Final Chorus]
[Energy: Maximum]
We're burn-ing through the NIGHT
Chas-ing ne-on LIGHTS
Every-thing feels RIGHT
In this ci-ty of mine

[Outro]
(808 fading, city ambiance returns)
*footsteps fading*
"""
```

---

**版本**：v2.1 | **作者**：<UserName> × Claude
