# S01 - Five-Layer Framework Reference

> Suno AI音乐创作的五层设计框架完整参考。
> 从人声到输出，每一层都有明确的设计维度和关键词选择。

---

## 五层框架总览

```
L1 人声与歌词层 → 决定"谁在唱什么"
L2 音乐基础层   → 决定"音乐的骨架"
L3 声音质感层   → 决定"听起来什么感觉"
L4 编排制作层   → 决定"歌曲怎么展开"
L5 应用输出层   → 决定"最终怎么交付"
```

---

## L1 人声与歌词层

| 维度 | 选项 | 说明 |
|------|------|------|
| 声音类型 | Male/Female/Duet/Choir/No vocals | 基础声音选择 |
| 音域 | Soprano/Alto/Tenor/Baritone/Bass | 音域范围 |
| 声线质感 | Raspy/Smooth/Breathy/Warm/Bright/Dark | 声音特色 |
| 演唱方式 | Belting/Falsetto/Whispered/Rap/Spoken | 演唱技巧 |
| 情感表达 | Passionate/Tender/Aggressive/Playful | 情感色彩 |
| 歌词语言 | English/Mandarin/Cantonese/Bilingual | 语言选择 |
| 歌词主题 | Love/Loss/Hope/Rebellion/Nature | 内容方向 |
| 叙事视角 | First/Second/Third person | 叙事角度 |

---

## L2 音乐基础层

| 维度 | 选项 | 说明 |
|------|------|------|
| 旋律特征 | Catchy/Complex/Minimalist/Pentatonic | 旋律风格 |
| 和声色彩 | Major/Minor/Modal/Jazz/Pentatonic | 和声基调 |
| 调式 | Major/Minor/Dorian/Mixolydian/Pentatonic | 调式选择 |
| 节奏型 | Straight/Swing/Shuffle/Syncopated | 节奏类型 |
| 速度 | 50-180 BPM / Slow-Fast描述词 | 速度设定 |
| 拍号 | 4/4 / 3/4 / 6/8 / 其他 | 节拍选择 |

---

## L3 声音质感层

| 维度 | 选项 | 说明 |
|------|------|------|
| 核心乐器 | Piano/Guitar/Synth/Strings/Brass | 主奏乐器 |
| 辅助乐器 | 根据风格搭配 | 伴奏乐器 |
| 音色特征 | Warm/Bright/Dark/Crisp/Fuzzy | 音色方向 |
| 风格流派 | Pop/Rock/Electronic/Jazz/Folk等 | 流派定位 |
| 情绪氛围 | Euphoric/Melancholic/Dreamy/Intense | 氛围设定 |
| 动态范围 | Wide/Narrow/Compressed/Natural | 动态控制 |

---

## L4 编排制作层

| 维度 | 选项 | 说明 |
|------|------|------|
| 歌曲结构 | Standard/Narrative/Electronic/Hip-hop | 结构模板 |
| 段落过渡 | Smooth/Dramatic/Sudden/Gradual | 过渡方式 |
| 层次变化 | Sparse→Dense/Dense→Sparse/Wave | 编配策略 |
| 混音风格 | Clean/Lo-fi/Vintage/Modern/Raw | 混音质感 |
| 空间感 | Intimate/Wide/Cavernous/Dry | 空间设定 |
| 特殊效果 | Reverb/Delay/Distortion/Filter | 效果选择 |

---

## L5 应用输出层

| 维度 | 选项 | 说明 |
|------|------|------|
| 目标平台 | Spotify/抖音/YouTube/Film/Game | 使用场景 |
| 目标时长 | 2min/3min/4min/8min(V4.5+) | 时长控制 |
| 输出格式 | style-prompt（纯英文）+ lyrics-prompt（跟随用户语言） | 格式规范 |
| 模型版本 | V4.5/V4.5+/V5/V5.5 | 版本选择 |
| 质量标准 | Demo/Standard/Professional | 品质目标 |
| 后期需求 | None/Stems/Replace/Finish | Studio后期 |

---

## 快速三层法（简化版）

```
只覆盖L1+L3+L4即可完成80%的创作需求：

L1快选：[性别] + [声线] + [唱法]
L3快选：[流派] + [情绪] + [2-3个乐器]
L4快选：[结构] + [速度] + [动态]

示例：
L1: Female vocals, breathy, intimate
L3: Dream pop, ethereal, reverb guitar, synth pad
L4: Standard structure, slow, building dynamics
→ Style: "Dream pop, ethereal, reverb guitar, synth pad, breathy female vocals, slow, building"
```
