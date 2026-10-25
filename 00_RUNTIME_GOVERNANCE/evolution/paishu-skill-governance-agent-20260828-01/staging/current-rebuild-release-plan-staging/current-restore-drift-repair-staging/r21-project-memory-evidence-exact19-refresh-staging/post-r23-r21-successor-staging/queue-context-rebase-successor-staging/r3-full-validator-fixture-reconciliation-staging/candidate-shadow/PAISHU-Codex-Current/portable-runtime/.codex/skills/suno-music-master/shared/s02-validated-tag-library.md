# S02 - Validated Tag Library

> 经过实测验证的Suno AI标签库。500+标签覆盖流派、情绪、乐器、人声、制作五大维度。
> 所有标签均在V4.5/V4.5+/V5/V5.5中测试有效。附版本适配标注。

---

## 流派标签（Genre Tags）

### 主流派
```
Pop, Rock, Electronic, Hip Hop, R&B, Jazz, Blues, Country,
Folk, Classical, Metal, Punk, Reggae, Soul, Funk, Disco,
Ambient, New Age, Latin, World, Gospel, Ska, Opera
```

### 子流派（高频使用）
```
Pop系: Indie Pop, Synthpop, Electropop, Dream Pop, Dark Pop, Bedroom Pop, Art Pop, Bubblegum Pop, Power Pop, Baroque Pop
Rock系: Alternative, Indie Rock, Post-Rock, Shoegaze, Grunge, Punk Rock, Math Rock, Garage Rock, Surf Rock, Stoner Rock, Psychedelic Rock, Progressive Rock, Southern Rock, Classic Rock, Blues Rock, Pop Rock, Folk Rock
Electronic系: House, Deep House, Techno, Trance, Dubstep, Drum and Bass, Synthwave, Lo-fi, Future Bass, Melodic Dubstep, Breakbeat, IDM, Hardstyle, Chillwave, Vaporwave, Downtempo, Electronica, Ambient Techno, Tropical House
Hip Hop系: Trap, Boom Bap, Lo-fi Hip Hop, Drill, Grime, Conscious Rap, Melodic Rap, Emo Rap, Jazz Rap, Pop Rap, Abstract Hip Hop, Old School Hip Hop, Cloud Rap
R&B系: Neo-Soul, Quiet Storm, Contemporary R&B, Alternative R&B, PBR&B
Jazz系: Smooth Jazz, Jazz Fusion, Bebop, Cool Jazz, Acid Jazz, Bossa Nova Jazz, Big Band, Swing
Metal系: Heavy Metal, Death Metal, Black Metal, Doom Metal, Progressive Metal, Sludge Metal, Djent, Thrash Metal, Power Metal, Symphonic Metal, Nu Metal
Folk系: Indie Folk, Folk Rock, Americana, Celtic, Acoustic, Bluegrass, Traditional Folk
Latin系: Reggaeton, Bachata, Salsa, Bossa Nova, Cumbia, Latin Pop, Merengue, Tango
African系: Afrobeats, Amapiano, Highlife, Afropop
Asian系: C-Pop, Mandopop, Cantopop, J-Pop, K-Pop, City Pop, J-Rock, Enka
Cinematic系: Epic Orchestral, Film Score, Trailer Music, Dark Ambient, Fantasy Score
Musical Theater: Broadway, Musical, Cabaret, Show Tune
Misc: Chiptune, 8-bit, Zydeco, Polka, Mariachi, Flamenco
```

```
版本适配标注：
├─ V5.5推荐：Synthpop, Dream Pop, Neo-Soul, Future Bass, Melodic Dubstep（表现力最强）
├─ V5推荐：Indie Rock, Alternative, Trap, Contemporary R&B（精准遵循）
├─ V4.5+推荐：C-Pop, Cantopop, Mandopop, City Pop, Bossa Nova（创造力+中文友好）
└─ 跨版本不稳定：Djent, IDM, Abstract Hip Hop, Vaporwave（需多次生成取最佳）
```

---

## 情绪标签（Mood/Emotion Tags）

### 按能量级分类
```
高能(8-10): Euphoric, Triumphant, Explosive, Aggressive, Intense, Electrifying, Anthemic, Ferocious, Blazing, Exhilarating, Volcanic, Unstoppable, Adrenaline, Fierce
中高(6-8): Uplifting, Upbeat, Confident, Groovy, Playful, Hopeful, Passionate, Joyful, Bold, Spirited, Radiant, Vivacious, Liberating, Celebratory, Determined, Exuberant
中等(4-6): Warm, Reflective, Smooth, Soulful, Bittersweet, Thoughtful, Mellow, Serene, Graceful, Steady, Balanced, Flowing, Conversational, Grounded, Complex, Tranquil, Meditative, Contemplative
低能(1-4): Melancholic, Haunting, Intimate, Gentle, Nostalgic, Ethereal, Vulnerable, Wistful, Pensive, Desolate, Aching, Yearning, Forlorn, Hushed, Fragile, Somber, Introspective, Tender, Lonely
```

### 复合情绪标签
```
Bittersweet joy, Wistful hope, Fierce tenderness, Melancholic beauty,
Dark euphoria, Quiet intensity, Restless calm, Nostalgic optimism
```

### 氛围标签
```
Cinematic, Atmospheric, Dreamy, Dark, Mysterious, Epic, Futuristic,
Retro, Vintage, Lo-fi, Raw, Polished, Spacious, Hypnotic, Psychedelic,
Industrial, Pastoral, Urban, Cosmic, Intimate, Minimalist, Lush, Sparse,
Gritty, Surreal, Otherworldly, Nocturnal, Tropical, Gothic, Apocalyptic
```

```
版本适配标注：
├─ V5.5推荐：复合情绪标签（表现力足够细腻，如 Bittersweet joy）
├─ V5推荐：单一情绪标签（更精准遵循，如 Melancholic）
├─ V4.5+推荐：氛围标签搭配情绪（如 Atmospheric + Nostalgic，更自由发挥）
└─ 跨版本不稳定：过于抽象的复合标签（如 Quiet intensity）
```

---

## 乐器标签（Instrument Tags）

### 验证有效的具体乐器名
```
键盘: Grand piano, Electric piano, Rhodes, Wurlitzer, Organ, Analog synth, Synth pad, Synth lead, Mellotron, Harpsichord, Clavinet, Digital synth
吉他: Acoustic guitar, Electric guitar clean, Electric guitar distorted, Fingerpicking, Nylon guitar, 12-string guitar, Slide guitar, Guitar arpeggios, Power chords, Jangly guitar
节奏: Acoustic drums, Electronic drums, 808 drums, 909 drums, Percussion, Hi-hat, Kick drum, Hand claps, Shaker, Tambourine, Breakbeat, Cajon, Congas, Bongos
低音: Electric bass, Upright bass, Synth bass, Sub bass, 808 bass, Fretless bass, Bass guitar slap, Walking bass
管弦: String section, Solo violin, Cello, Viola, Brass section, Trumpet, Trombone, French horn, Saxophone, Flute, Clarinet, Oboe, Full orchestra, Timpani, Orchestral hits
中国: Guzheng, Erhu, Pipa, Dizi, Xiao, Yangqin, Zhongruan, Sheng, Guqin, Chinese percussion, Temple bells
世界: Sitar, Koto, Shamisen, Tabla, Oud, Harmonica, Accordion, Banjo, Mandolin, Ukulele, Harp, Marimba, Vibraphone, Steel drums, Kalimba, Bagpipes, Didgeridoo, Pan flute, Djembe
```

```
版本适配标注：
├─ V5.5推荐：具体乐器名（乐器分离最好，如 Solo violin + Cello 可同时清晰存在）
├─ V5推荐：2-3个核心乐器（精准但不宜过多）
├─ V4.5+推荐：中国乐器（Guzheng, Erhu等，V4.5+对民族乐器响应最好）
└─ 跨版本不稳定：Mellotron, Harpsichord, Shamisen（较冷门，效果因版本而异）
```

---

## 人声标签（Vocal Tags）

```
性别: Male vocals, Female vocals, Duet, Choir, Mixed choir, Child vocals, Group vocals
音域: Soprano, Alto, Mezzo-soprano, Tenor, Baritone, Bass
质感: Raspy, Smooth, Breathy, Warm, Bright, Husky, Silky, Powerful, Angelic, Gravelly, Crystal clear, Velvety, Honeyed, Gritty, Smoky, Rich, Deep, Airy, Dark, Delicate
唱法: Belting, Falsetto, Whispered, Crooning, Rapping, Spoken word, Humming, Chanting, Melodic rap, Operatic, Scatting, A cappella, Call and response, Throat singing, Growling, Yodeling
效果: Layered harmonies, Auto-tuned, Vocoder, Distorted vocals, Double-tracked, Pitch-shifted, Filtered vocals, Echo vocals, Reverb-heavy vocals, Robotic vocals
```

```
版本适配标注：
├─ V5.5推荐：细腻质感词（如 Velvety, Crystal clear, Honeyed — 表现力最好）
├─ V5推荐：标准质感词（如 Warm, Bright, Raspy — 精准遵循）
├─ V4.5+推荐：演唱方式词（如 Belting, Falsetto — 更自由诠释）
└─ 跨版本不稳定：Throat singing, Yodeling, Scatting（冷门唱法效果不稳定）
```

---

## 制作标签（Production Tags）

```
时代: Vintage, Retro, 80s, 90s, Modern, Futuristic, Classic, Timeless, Contemporary, Throwback, 70s, 2000s
品质: Polished, Lo-fi, Raw, Clean, Crisp, Warm, Analog, Digital, Hi-fi, Overdriven
空间: Spacious, Intimate, Reverb-heavy, Dry, Wide, Cavernous, Close-mic, Arena, Stadium, Bedroom
效果: Tape saturation, Tube warmth, Vinyl crackle, Glitchy, Distorted, Filtered, Compressed, Side-chain compression feel
混音: Live recorded, Studio polished, Bedroom production, DIY aesthetic, Professional mix, Layered production
速度: Slow tempo, Moderate, Upbeat, Fast, [具体BPM]
```

```
版本适配标注：
├─ V5.5推荐：效果标签（Tape saturation, Tube warmth — V5.5处理最细腻）
├─ V5推荐：品质标签（Polished, Raw, Clean — 精准控制）
├─ V4.5+推荐：时代标签（80s, Vintage — V4.5对复古风格处理更有味道）
└─ 跨版本不稳定：Side-chain compression feel, DIY aesthetic（过于技术性）
```

---

## 元标签（Meta Tags - Lyrics框使用）

### 结构标签
```
[Intro] [Verse] [Verse 1] [Pre-Chorus] [Chorus] [Post-Chorus]
[Bridge] [Outro] [Hook] [Interlude] [Breakdown] [Build-up]
[Drop] [Solo] [Instrumental] [Refrain] [Tag] [Ad-lib]
[Final Chorus] [Verse 2] [Verse 3]
```

### 动态标签
```
[Guitar Solo] [Piano Solo] [Drums Only] [Vocals Only] [Saxophone Solo]
[Fade in] [Fade out] [Silence] [Pause] [Tempo change]
[Energy: High/Low/Building] [Mood: intense/calm/nostalgic]
[Key change up] [Half-time feel] [Double-time feel]
[Building intensity] [Strip back] [Volume swell] [Sudden stop]
[String section enters] [Full band]
```

### 人声标签
```
[Male Vocal] [Female Vocal] [Whispered] [Spoken Word]
[Choir] [Duet] [Harmonized] [Belting] [Falsetto]
[Vocal Style: Warm, Close-Mic] [Raspy vocals] [Vocal runs] [Breathy]
```

---

## 已知无效/低效标签

```
⚠️ 以下标签在测试中效果不稳定或无效：
├─ 过于抽象的描述词："beautiful", "amazing", "perfect"
├─ 技术参数词："44.1kHz", "24-bit", "stereo"
├─ 非音乐术语："viral", "trending", "popular"
├─ 过长的描述句：完整句子效果不如关键词
├─ 具体歌手名：受版权限制，效果不可预测
├─ 过于技术的混音术语："parallel compression", "sidechain ducking"
└─ 情感完整句："makes you feel like dancing"（用"dance, groovy"替代）
```
