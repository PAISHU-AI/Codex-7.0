# 全球AI模型知识库 · 静态底盘

> 截至 2026年4月16日。编课时必须配合E04联网更新协议验证时效性。
> 本文件为静态底盘，标注 [静态库 · 建议验证] 的内容在编课时应联网确认。

---

## 一、旗舰语言/推理大模型

### 海外厂商

| 厂商 | 旗舰模型 | 发布 | 参数/架构 | 上下文 | 核心能力 | API定价($/Mt) | 开源 |
|------|---------|------|----------|--------|---------|-------------|------|
| OpenAI | GPT-5.4 (+Thinking/Mini/Nano/Codex) | 2026.03 | 闭源 | 1M | 综合BenchLM 92分第一、原生Computer Use、GDPVal 83% | 入$1.75/出$14 | 闭源 |
| OpenAI | GPT-5.3-Codex | 2026.02 | 代码+GPT-5合并训练栈 | — | 首个编程+推理+通用统一模型、~25%更快 | — | 闭源 |
| Google | Gemini 3.1 Pro/Ultra | 2026.02 | MoE·三层思维系统 | 1M | GPQA Diamond 94.3%、ARC-AGI-2 77.1%、16项基准13项第一 | Pro $2/$12 | 闭源 |
| Google | Gemini 3.1 Flash-Lite | 2026.03 | 速度优化 | 1M | <50ms延迟、$0.25/Mt最廉价大窗口 | $0.25 | 闭源 |
| Google | Gemma 4 (31B) | 2026.04 | 4变体·最大31B | — | Apache 2.0、Arena AI开源全球第三、AIME 89.2% | 开源自部署 | Apache 2.0 |
| Anthropic | Claude Opus 4.6 | 2026.02 | 闭源 | 1M | SWE-bench 80.8%编码公开第一、GDPval-AA Elo 1633 Agent第一 | $5/$25 | 闭源 |
| Anthropic | Claude Sonnet 4.6 | 2026.02 | 闭源 | 1M | 近Opus性能Sonnet价格、实用性价比之王 | $3/$15 | 闭源 |
| xAI | Grok 4.20 (Beta 2) | 2026.03 | ~500B·四Agent并行 | 2M | 反幻觉Omniscience 78%最高、250TPS(3倍+)、原生X实时数据 | 4.1: $0.20/$0.50 | 闭源 |
| Meta | Llama 4 Scout | 2026.04 | MoE开放权重 | 10M | 10M上下文史上最大 | 开源自部署 | 开源 |
| Meta | Llama 4 Maverick | 2026.04 | 400B MoE | 1M | 企业自部署旗舰 | 开源自部署 | 开源 |
| Meta | Muse Spark | 2026.04 | 闭源·思维压缩 | — | Meta首个闭源模型、Intelligence 52、10x低算力 | — | 闭源 |
| Mistral | Mistral Small 4 | 2026.03 | — | — | 推理+视觉+编码单端点、Apache 2.0 | 开源自部署 | Apache 2.0 |
| NVIDIA | Nemotron 3 Super | 2026 Q1 | 120B/12B·Mamba+Transformer MoE | — | SWE-bench 60.47%、吞吐2.2x | NIM免费 | 开源 |

### 中国厂商

| 厂商 | 旗舰模型 | 发布 | 参数/架构 | 上下文 | 核心能力 | API定价 | 开源 |
|------|---------|------|----------|--------|---------|--------|------|
| DeepSeek | V3.2 (V4即将发布) | V3.2:2025.12 | MoE·V4预计1T | V3.2:160K V4:1M | ~90% GPT-5.4性能·1/50价格；V4: Engram记忆+华为昇腾 | ≈$0.28入 | 开源 |
| 字节跳动 | 豆包Seed 2.0 (Pro/Lite/Mini/Code) | 2026.02 | 多模态Agent模型 | — | 对标GPT-5.2·IMO/CMO/ICPC金牌·成本1/10 | Pro入¥3.2/Mt | 闭源 |
| 阿里巴巴 | Qwen 3.6-Plus | 2026.04 | 原生多模态 | 1M | "中国编程最强"·匹敌Claude Opus·Agent自主链路 | 入¥2起 | 部分开源 |
| 智谱AI | GLM-5 / 5.1 / 5-Agent | 2026.02 | 744B/40B·MoE | 200K | SWE-bench 77.8%开源SOTA·5.1达Opus 94.6%编码($3/月) | ¥49/月起 | 开源 |
| 月之暗面 | Kimi K2.5 | 2026.01 | 1T/32B·384专家 | 256K | 唯一Day0多模态混训·Agent Swarm·VideoMMMU 86.6%超GPT-5.2 | $0.60/Mt | 开源 |
| MiniMax | M2.7 | 2026.02-03 | ~230B MoE | — | Tool Calling τ-Bench 77.2%最高·>100TPS·$0.3/小时 | ¥29/月起 | 部分开源 |
| 腾讯 | 混元HY 2.0 | 2025.12 | 406B/32B MoE | 256K | 微信/QQ生态整合·接入DeepSeek-R1 | — | 部分开源 |
| 阶跃星辰 | Step-2 Reasoning | 2026.02 | 196B/11B MoE | 256K | 推理+快速执行·任务分解→工具调用 | — | 闭源 |

## 二、视频/图像/音频生成模型

### 视频生成

| 模型 | 厂商 | 区域 | 分辨率 | 时长 | 原生音频 | 核心特色 | API$/秒 |
|------|------|------|-------|------|---------|---------|--------|
| Seedance 2.0 | 字节跳动 | CN | 720p | — | ✅ | Elo第一(1174)·导演级控制·音画同步 | — |
| Veo 3.1 | Google | US | 4K | 8s | ✅ | 电影级·SynthID水印·MovieGenBench第一 | ~$0.75 |
| Grok Imagine Video | xAI | US | 720p | 15s | ✅ | I2V Arena#1·$0.05/秒最便宜·Aurora引擎 | $0.05 |
| ~~Sora 2~~ | ~~OpenAI~~ | ~~US~~ | — | — | — | **⚠️ 已于2026.3.24关停** | — |
| Kling 3.0 | 快手 | CN | 4K | 5min | ✅ | 时长最长5分钟+4K·性价比极高 | — |
| WAN 2.6 | 阿里巴巴 | CN | 1080p | 15s | — | 角色扮演+多镜头叙事·Flash版 | — |
| Vidu Q3 | 生数科技 | CN | 1080p | 16s | ✅BGM | 16秒·Smart Cuts多镜头·内置BGM生成 | — |
| Runway Gen-4.5 | Runway | US | 1080p | — | — | 专业镜头控制·Adobe集成·影视标准 | — |

### 图像生成

| 模型 | 厂商 | 区域 | 核心特色 | 开源 |
|------|------|------|---------|------|
| Nano Banana 2/Pro | Google | US | Gemini内置生图·Search/Lens驱动 | 闭源 |
| GPT Image 1.5 | OpenAI | US | ChatGPT原生图像生成 | 闭源 |
| Imagen 4 | Google | US | Gemini API·Fast/Ultra多版本 | 闭源 |
| Grok Imagine | xAI | US | Aurora自回归·文字精准·Spicy模式 | 闭源 |
| Flux 2/Kontext | Black Forest | EU | 开源高质量·上下文感知编辑 | 开源 |
| Seedream 5.0 Lite | 字节跳动 | CN | 首创实时检索增强·世界知识理解 | 闭源 |
| CogView 4 | 智谱AI | CN | 自回归+扩散混合·文本渲染突出 | 开源 |
| 混元DiT 3.0 | 腾讯 | CN | 开源最大生图MoE(64专家/80B) | 开源 |

### 音频/音乐

| 模型 | 厂商 | 核心特色 |
|------|------|---------|
| Lyria 3 | Google | ProducerAI专业音乐·Dream Track YouTube |
| Suno v5.5 | Suno | 全球最大AI音乐平台·API开放 |
| MiniMax Music 2.5 | MiniMax | 海螺AI集成 |
| Qwen3 TTS | 阿里巴巴 | 多语种语音合成 |

## 三、关键维度全球排名速查

| 维度 | #1 | #2 | #3 |
|------|-----|-----|-----|
| 综合评分 | GPT-5.4 (92) | Gemini 3.1 Pro (87) | Claude Opus 4.6 (85) |
| 推理 | Gemini 3.1 Ultra (GPQA 94.3%) | Claude Mythos (94.6%不公开) | GPT-5.4 |
| 编码 | Claude Opus 4.6 (SWE 80.8%) | GLM-5 (77.8%开源#1) | GPT-5.4 |
| Agent | Claude Sonnet 4.6 (Elo 1633) | GPT-5.4 | Grok 4.20 |
| 上下文 | Llama 4 Scout (10M) | Grok 4.20 (2M) | GPT/Gemini/Claude (1M) |
| 反幻觉 | Grok 4.20 (78%) | — | — |
| 性价比 | DeepSeek V3.2 (~1/50 GPT) | Gemini 3.1 Pro ($2/$12) | 豆包2.0 (¥3.2/Mt) |
| 开源最强 | Llama 4 Maverick (400B) | GLM-5 (744B/40B) | Gemma 4 (31B) |
| 视频生成 | Seedance 2.0 (Elo 1174) | Veo 3.1 | Grok Imagine |
| 中国编程 | Qwen 3.6-Plus | GLM-5.1 | Kimi K2.5 |

## 四、2026年4月格局七大信号

```text
① Agent元年——MCP 9700万+安装、Agentic AI Foundation成立
② 性能差距极速收窄——前沿模型差距仅个位数百分点
③ 开源逼近闭源——GLM-5.1达Claude Opus 94.6%编码（$3 vs $100+）
④ 中国模型定价碾压——DeepSeek以1/50价格提供90%性能
⑤ 架构多样化——四Agent并行、Mamba混合、10M上下文
⑥ 视频格局剧变——Sora关停、Seedance登顶、Kling 5分钟+4K
⑦ DeepSeek V4——"几周内"发布，若落地将再次重塑格局
```

---
**数据来源**：各厂商官方文档 · Artificial Analysis · BenchLM · LLM Stats · 路透社 · 量子位
**信息时效**：[静态库 · 截至2026年4月16日 · 编课时请调用E04联网验证]
**版权**：Copyright © 2026 by <UserName>. All rights reserved.
