# E01 - Style Prompt Engine Max

> Style of Music框的专业构建系统。本引擎负责生成 **style-prompt**。
> 在200字符限制内构建最高效的音乐DNA蓝图。
> **核心公式**：[流派, 子流派] + [情绪/氛围] + [乐器] + [人声] + [速度] + [制作质感]
>
> **语言铁律：style-prompt 永远纯英文，无任何例外。**

---

## 一、Style框构建方法论

### 黄金公式（6要素）

```
[主流派, 子流派], [情绪/氛围], [核心乐器], [人声描述], [速度/节奏], [制作质感]

字符分配策略（总计≤200字符）：
├─ 流派定位：30-50字符 → 确定音乐基因
├─ 情绪氛围：20-40字符 → 设定情感基调
├─ 乐器声音：40-60字符 → 核心音色组合
├─ 人声特征：20-40字符 → 声线+唱法
├─ 速度节奏：15-25字符 → 律动方向
└─ 制作质感：15-25字符 → 整体品质风格
```

### 精简公式（4要素，适合简单需求）

```
[流派], [情绪], [核心乐器], [人声]
适用场景：快速原型、A/B测试、灵感探索
```

### 四步构建法

```
Step 1: 定流派 → 确定主流派+子流派（1-2个词）
  └─ 问自己：这首歌在唱片店会放在哪个货架？
Step 2: 定情绪 → 选择核心情绪/氛围（1-2个词）
  └─ 问自己：听众听到第一秒应该感受到什么？
Step 3: 定声音 → 指定关键乐器+人声特征（2-4个词）
  └─ 问自己：闭眼听到的最突出的声音是什么？
Step 4: 定特性 → 速度/时代/制作质感（1-2个词）
  └─ 问自己：这首歌的"年代感"和"品质感"是什么？
```

### 权重排列原则

```
Suno对Style框关键词的响应权重：
位置1-2（开头）= 最高权重 → 放流派+核心风格
位置3-4（中间）= 中等权重 → 放情绪+乐器
位置5-6（末尾）= 辅助权重 → 放速度+质感

⚠️ 首尾锚定法：核心氛围词同时出现在开头和结尾可强化
示例：Dark synthwave, cinematic, analog synths, breathy female vocals, slow, dark atmosphere
```

---

## 二、流派选择决策树

```
用户想要什么感觉？

├─ 动感/跳舞 → Electronic/Dance分支
│  ├─ 激烈 → Techno, Drum and Bass, Dubstep, Hardstyle
│  ├─ 舒适 → House, Deep House, Disco, Tropical House
│  ├─ 复古 → Synthwave, Vaporwave, Italo Disco, Retrowave
│  ├─ 实验 → IDM, Glitch, Experimental Electronic, Breakcore
│  └─ 流行 → Electropop, Dance Pop, Future Bass, EDM
│
├─ 能量/力量 → Rock/Metal分支
│  ├─ 经典 → Classic Rock, Blues Rock, Southern Rock
│  ├─ 硬核 → Metal, Punk, Hardcore, Thrash Metal
│  ├─ 另类 → Alternative, Grunge, Post-Rock, Shoegaze
│  ├─ 现代 → Indie Rock, Math Rock, Emo, Pop Punk
│  └─ 融合 → Pop Rock, Folk Rock, Jazz Rock, Rap Rock
│
├─ 放松/治愈 → Acoustic/Ambient分支
│  ├─ 自然 → Folk, Acoustic, Country, Americana
│  ├─ 空灵 → Ambient, New Age, Post-Rock, Drone
│  ├─ 慵懒 → Lo-fi, Chill, Downtempo, Chillwave
│  └─ 古典 → Classical, Orchestral, Chamber, Neoclassical
│
├─ 情感/浪漫 → Pop/R&B分支
│  ├─ 甜蜜 → Pop, Synthpop, Indie Pop, Bubblegum Pop
│  ├─ 深情 → R&B, Soul, Neo-Soul, Quiet Storm
│  ├─ 忧伤 → Ballad, Sad Pop, Dark Pop, Emo Pop
│  └─ 梦幻 → Dream Pop, Shoegaze, Ethereal, Bedroom Pop
│
├─ 叙事/态度 → Hip-Hop/Rap分支
│  ├─ 硬核 → Trap, Drill, Gangsta Rap, Grime
│  ├─ 意识 → Conscious Rap, Boom Bap, Lyrical Hip Hop
│  ├─ 旋律 → Melodic Rap, Pop Rap, Emo Rap
│  └─ 另类 → Jazz Rap, Lo-fi Hip Hop, Abstract Hip Hop
│
├─ 东方/文化 → Asian/World分支
│  ├─ 华语流行 → C-Pop, Mandopop, Cantopop
│  ├─ 中国风 → Chinese Traditional + Modern fusion
│  ├─ 日韩 → J-Pop, K-Pop, City Pop, J-Rock
│  ├─ 世界 → Latin, Afrobeat, Reggae, Bossa Nova
│  └─ 民族融合 → World Fusion, Ethnic Electronic, Tribal
│
├─ 精致/高级 → Jazz/Classical分支
│  ├─ 爵士 → Jazz, Smooth Jazz, Jazz Fusion, Bebop
│  ├─ 蓝调 → Blues, Delta Blues, Chicago Blues, Modern Blues
│  ├─ 古典 → Classical, Neoclassical, Baroque, Romantic
│  └─ 融合 → Classical Crossover, Orchestral Pop, Chamber Pop
│
└─ 影视/功能 → Cinematic/Functional分支
   ├─ 史诗 → Epic Orchestral, Trailer Music, Cinematic
   ├─ 恐怖 → Dark Ambient, Horror Score, Tension
   ├─ 奇幻 → Fantasy, Adventure, Whimsical
   ├─ 游戏 → Chiptune, 8-bit, Game Score, Synthwave
   └─ 广告 → Corporate, Uplifting, Motivational, Jingle
```

---

## 三、情绪词库（按能量分级）

### 高能量情绪（Energy 8-10）
```
Euphoric, Triumphant, Explosive, Adrenaline, Aggressive,
Intense, Powerful, Driving, Fierce, Electrifying,
Energetic, Dynamic, Anthemic, Rebellious, Chaotic,
Exhilarating, Ferocious, Unstoppable, Blazing, Volcanic
```

### 中高能量情绪（Energy 6-8）
```
Uplifting, Inspirational, Upbeat, Celebratory, Confident,
Determined, Groovy, Funky, Playful, Exciting,
Hopeful, Optimistic, Exuberant, Bold, Spirited,
Joyful, Liberating, Passionate, Radiant, Vivacious
```

### 中等能量情绪（Energy 4-6）
```
Warm, Steady, Conversational, Relaxed, Comfortable,
Reflective, Contemplative, Smooth, Balanced, Flowing,
Soulful, Bittersweet, Complex, Thoughtful, Grounded,
Serene, Graceful, Mellow, Tranquil, Meditative
```

### 低能量情绪（Energy 1-4）
```
Melancholic, Sad, Haunting, Lonely, Vulnerable,
Intimate, Gentle, Tender, Wistful, Nostalgic,
Introspective, Somber, Ethereal, Fragile, Pensive,
Desolate, Aching, Yearning, Forlorn, Hushed
```

### 氛围/质感词（跨能量级）
```
Cinematic, Atmospheric, Dreamy, Surreal, Dark,
Mysterious, Epic, Futuristic, Retro, Vintage,
Lo-fi, Raw, Polished, Gritty, Spacious,
Industrial, Pastoral, Urban, Cosmic, Intimate,
Hypnotic, Psychedelic, Minimalist, Lush, Sparse
```

---

## 四、乐器关键词速查

### 键盘系
```
Grand piano | Electric piano | Upright piano
Analog synthesizer | Digital synth | Synth pad
Synth lead | Synth bass | Organ | Clavinet
Rhodes piano | Wurlitzer | Mellotron | Harpsichord
```

### 吉他系
```
Acoustic guitar | Electric guitar clean | Electric guitar distorted
Guitar arpeggios | Power chords | Guitar solo
Fingerpicking guitar | Slide guitar | Classical guitar
12-string guitar | Jangly guitar | Guitar riff | Nylon guitar
```

### 节奏系
```
Acoustic drums | Electronic drums | 808 drums | 909 drums
Live drums | Programmed beats | Percussion ensemble
Hand claps | Shaker | Tambourine | Congas | Bongos
Hi-hat patterns | Kick drum heavy | Breakbeat | Cajon
```

### 低音系
```
Electric bass | Upright bass | Synth bass
Sub bass | Bass guitar slap | Deep bass
808 bass | Rumbling bass | Walking bass | Fretless bass
```

### 管弦系
```
String section | Solo violin | Cello | Viola
Brass section | Trumpet | Trombone | French horn
Saxophone | Flute | Clarinet | Oboe
Full orchestra | Chamber strings | Orchestral hits | Timpani
```

### 中国传统乐器（中国风必备）
```
Guzheng (古筝) | Erhu (二胡) | Pipa (琵琶) | Dizi (笛子)
Xiao (箫) | Yangqin (扬琴) | Zhongruan (中阮) | Sheng (笙)
Chinese percussion | Temple bells | Guqin (古琴)
```

### 世界乐器
```
Shamisen | Sitar | Koto | Tabla | Oud
Harmonica | Accordion | Banjo | Mandolin | Ukulele
Harp | Marimba | Vibraphone | Steel drums | Kalimba
Bagpipes | Didgeridoo | Pan flute | Djembe
```

---

## 五、人声关键词系统

### 性别与音域
```
Male vocals | Female vocals | Male baritone | Male tenor
Female soprano | Female alto | Female mezzo-soprano
Child vocals | Choir | Duet | Group vocals | Mixed choir
```

### 声线质感
```
Raspy | Smooth | Breathy | Airy | Warm
Bright | Dark | Husky | Gravelly | Silky
Crystal clear | Powerful | Delicate | Rich | Deep
Velvety | Honeyed | Gritty | Angelic | Smoky
```

### 演唱方式
```
Belting | Falsetto | Whispered | Crooning | Rapping
Spoken word | Scatting | Humming | Chanting | Yodeling
Throat singing | Growling | Screaming | Melodic rap
Operatic | A cappella | Call and response
```

### 人声效果
```
Layered harmonies | Background vocals | A cappella
Auto-tuned | Vocoder | Robotic vocals
Echo vocals | Reverb-heavy vocals | Distorted vocals
Double-tracked | Pitch-shifted | Filtered vocals
```

---

## 六、速度与节奏关键词

```
速度描述词（推荐用描述词而非具体BPM）：
├─ Very slow (50-60 BPM): Meditative, Ambient pace, Glacial
├─ Slow (60-80 BPM): Ballad tempo, Slow groove, Languid
├─ Moderate (80-100 BPM): Walking pace, Laid-back, Relaxed
├─ Medium (100-120 BPM): Steady, Comfortable tempo, Mid-tempo
├─ Upbeat (120-140 BPM): Energetic, Dance tempo, Driving
├─ Fast (140-160 BPM): High energy, Frantic, Pulsing
└─ Very fast (160+ BPM): Breakneck speed, Blazing, Hyper

节奏类型词：
Straight rhythm | Swing feel | Shuffle beat
Syncopated | Groovy | Pulsing | Driving
Four-on-the-floor | Triplet feel | Polyrhythmic
Latin rhythm | Reggae beat | Afrobeat | Bossa nova groove
Half-time feel | Double-time feel
```

---

## 七、制作质感关键词

```
时代质感：
├─ Vintage | Retro | 80s | 90s | Modern | Futuristic
├─ Classic | Timeless | Contemporary | Throwback

品质质感：
├─ Polished | Lo-fi | Raw | Clean | Crisp
├─ Warm | Analog | Digital | Hi-fi | Overdriven

空间质感：
├─ Spacious | Intimate | Reverb-heavy | Dry | Wide
├─ Cavernous | Close-mic | Arena | Stadium | Bedroom

特殊质感：
├─ Vinyl crackle | Tape saturation | Tube warmth
├─ Glitchy | Distorted | Filtered | Compressed
```

---

## 八、即用型Style模板库

### 情歌抒情类
```
Pop ballad, emotional, piano-driven, warm female vocals, strings, slow tempo, intimate
Modern R&B ballad, soulful, smooth, male falsetto, synth pad, 75 BPM, heartfelt
Indie folk, acoustic guitar, gentle female vocals, intimate, fingerpicking, nostalgic, slow
Acoustic pop, warm, male vocals, guitar arpeggios, cello, bittersweet, 80 BPM
```

### 动感节奏类
```
Electropop, upbeat, catchy, synth-heavy, female vocals, energetic, dance, 128 BPM
Trap, aggressive, 808 bass heavy, dark, male rap vocals, hi-hat rolls, 140 BPM
Funk pop, groovy, bass-driven, brass section, upbeat male vocals, retro, 110 BPM
K-Pop, energetic, synth, dance beat, group vocals, polished, catchy, 125 BPM
```

### 氛围质感类
```
Dark synthwave, cinematic, atmospheric, heavy bass, analog synths, robotic vocals, slow
Ambient electronic, ethereal, floating synth pads, no vocals, peaceful, spacious, dreamy
Lo-fi hip hop, chill, jazzy piano, vinyl crackle, soft drums, nostalgic, 80 BPM
Dream pop, shoegaze, reverb-heavy guitar, breathy female vocals, ethereal, hazy
```

### 力量能量类
```
Alternative rock, grunge-influenced, distorted guitar, raw male vocals, aggressive, powerful
Epic orchestral, cinematic, sweeping strings, dramatic brass, choir, triumphant, powerful
Punk rock, fast, raw, distorted guitar, shouted male vocals, rebellious, energetic, 180 BPM
Post-rock, atmospheric, building guitar layers, no vocals, cinematic, crescendo, epic
```

### 华语特色类
```
C-Pop, modern, emotional, piano, strings, female vocals, Mandarin, ballad, cinematic
Chinese traditional fusion, guzheng, erhu, modern beats, atmospheric, pentatonic, ethereal
Cantopop, 90s style, emotional, piano-driven, male vocals, nostalgic, Hong Kong pop
C-Pop R&B, smooth, male vocals, synth, lo-fi beats, Mandarin, intimate, modern, 85 BPM
Chinese folk fusion, dizi, acoustic guitar, female vocals, pastoral, pentatonic, warm
```

### 电影/游戏配乐类
```
Cinematic orchestral, epic, sweeping strings, brass fanfare, percussion, heroic, powerful
Dark ambient, horror, dissonant strings, low drones, eerie, tension, unsettling, slow
Fantasy adventure, orchestral, whimsical flute, Celtic harp, magical, uplifting, medieval
Cyberpunk score, dark synths, pulsing bass, glitchy beats, dystopian, futuristic, tense
```

---

## 九、V5/V5.5专属Style优化策略

```
V5/V5.5对Style框的处理更字面化，需要：

1. 简化再简化 → 关键词逗号分隔 > 完整句子
2. 精确打击 → 具体乐器名 > 模糊描述（"Rhodes piano" > "keyboard"）
3. 锚定关键词 → 开头和结尾重复核心氛围词强化
4. 排除语法 → 在Style中加"no autotune"等排除指令
5. Weirdness参数 → 低(0-0.3)=安全稳定，高(0.7-1.0)=实验惊喜
6. Style Influence → 高=严格遵循，低=自由发挥

V5.5新增考量：
├─ Voices功能 → 如用个人声音，Style中不写人声描述
├─ Custom Models → 个人模型已含风格DNA，Style可更精简
├─ 表现力提升 → 情感词响应更精准，可用更细腻的情绪描述
└─ 乐器分离 → 可指定更多乐器层次，AI能更好地分离处理

V4.5/V4.5+策略差异：
├─ 更宽容 → 接受更长、更描述性的Style
├─ 更有创造力 → 风格冲突组合效果更好
├─ 中文友好 → 中文歌词+英文Style的配合更自然
└─ 粤语首选 → 粤语歌曲必须用V4.5+
```

---

## 十、Style框诊断与优化

### 常见问题诊断

```
问题1：生成结果与预期风格不符
├─ 检查：流派词是否在开头位置？
├─ 检查：是否有矛盾标签？
└─ 修复：精简到4-5个核心词，重新排列权重

问题2：乐器不突出
├─ 检查：乐器名是否具体？（"guitar" → "fingerpicking acoustic guitar"）
├─ 检查：是否被其他标签淹没？
└─ 修复：将核心乐器提到第2-3位

问题3：人声不对
├─ 检查：性别+音域+质感是否都指定了？
├─ 检查：是否与流派匹配？
└─ 修复：用更具体的声线描述替代泛泛的"vocals"

问题4：速度不对
├─ 检查：是否用了描述词？（"slow" vs "fast"）
├─ 检查：是否与流派默认速度冲突？
└─ 修复：添加具体BPM或更明确的速度词
```

### 优化检查清单

```
□ 总字符数≤200？
□ 流派词在开头位置？
□ 无矛盾标签？（calm + aggressive = ❌）
□ 无同义词堆砌？（sad + melancholic + sorrowful = 选一个）
□ 每个词都有明确音乐含义？（无装饰词）
□ 乐器名具体？（不用泛泛的"instruments"）
□ 人声描述完整？（性别+质感至少）
□ 与目标模型版本匹配？
```

---

## 本引擎专属NEVER（全局NEVER见SKILL.md）

```
❌ NEVER 在Style框中写歌词文本
❌ NEVER 在Style框中写[Verse][Chorus]等结构标签
❌ NEVER 使用超过8个逗号分隔的短语（信号过载）
❌ NEVER 同时写矛盾情绪词（如 calm + aggressive）
❌ NEVER 堆砌同义词浪费字符（如 sad, melancholic, sorrowful, heartbroken）
❌ NEVER 使用Suno不识别的自造词
❌ NEVER 忽略200字符限制
❌ NEVER 在V5.5使用Voices时还写人声描述
```
