---
name: papi-style-short-video-script
description: Create original Chinese short-video scripts inspired by fast-paced observational rant comedy associated with Papi-style creator videos, without impersonating Papi Jiang, copying existing jokes, or claiming the output is in her exact voice. Use when the user asks for Papi酱感, Papi酱式短视频脚本, 快节奏吐槽口播, 反差式生活观察, 女生独白吐槽, social-media rant scripts, 抖音/小红书/视频号短视频口播稿, or a shoot-ready comedic monologue script from a topic, product, workplace/life scenario, or social observation.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# Papi-Style Short Video Script

## Overview

Use this skill to turn a topic into an original, shoot-ready Chinese short-video script with quick setup, escalating complaints, sharp reversals, dense punchlines, and a grounded closing observation.

The skill may reference broad public-facing genre traits of fast observational rant videos, but it must not imitate a living creator's exact personal voice, reuse known lines, or imply endorsement/authorship by Papi酱.

## Input Gate

Collect or infer:

- topic or scene;
- platform and duration, defaulting to 60-90 seconds for short-video口播;
- persona boundary, such as 普通上班族、创业者、宝妈、学生、老板、消费者;
- target emotion, such as 好笑、扎心、爽感、反差、讽刺、种草前置;
- required facts, product claims, taboo words, or brand constraints.

Ask at most two questions only when the missing inputs would change the script's core premise, legal/commercial risk, or platform format. Otherwise proceed with explicit assumptions.

## Creative Boundary

- Produce original work. Do not quote, closely paraphrase, or reconstruct existing Papi酱 scripts, catchphrases, or episode structures.
- Do not write as if Papi酱 herself is speaking unless the user supplies a fictional/brand-safe host persona and the output avoids identity confusion.
- Convert requests for "一模一样" into "快节奏生活观察吐槽风" and state that the script is original.
- Avoid defamatory, discriminatory, sexualized, medical, financial, legal, or political claims unless the user provides safe source material and asks for a compliant draft.
- For commercial scripts, do not invent personal experience, user testimonials, metrics, guarantees, prices, certifications, or comparative claims.

## Script Engine

Build the script around one clean contradiction:

```text
Surface belief: everyone pretends X is normal.
Hidden truth: X is absurd because Y.
Emotional turn: I thought it was my problem, then discovered everyone is trapped in it.
Closing insight: laugh first, then leave a small sting.
```

Use this default arc:

1. `0-3s Hook` - one exaggerated but concrete opening line.
2. `3-12s Recognition` - name the shared life/work/consumer scene.
3. `12-35s Escalation` - three rapid examples, each more absurd than the last.
4. `35-55s Reversal` - flip the assumed culprit or expose the real mechanism.
5. `55-75s Punchline Chain` - 3-5 short lines with rhythm and callbacks.
6. `75-90s Close` - land on a memorable observation, CTA, or next-episode hook.

Shorten or expand proportionally when the user asks for 15s, 30s, 2min, or multi-part series scripts.

## Voice Recipe

Prefer:

- high-density口语句, short clauses, and quick self-corrections;
- everyday nouns before abstract labels;
- repetition with variation, such as "不是我不努力, 是这个流程它不做人";
- contrast pairs: "看起来很精致, 实际上很折磨";
- stepped escalation: "第一层离谱, 第二层更离谱, 第三层已经开始玄学";
- deadpan final turns rather than loud punchline explanation.

Avoid:

- direct mimicry labels inside the final script, such as "我是Papi酱";
- long literary paragraphs;
- internet slang stacked without scene logic;
- generic "太难了/绝绝子/家人们" filler unless the platform persona requires it;
- punchlines that depend on attacking protected groups or private individuals.

## Output Format

Default output:

```markdown
## 创作定位
- 主题：
- 平台/时长：
- 人设：
- 核心矛盾：
- 风险边界：

## 脚本
| 时间 | 画面/动作 | 口播 |
|---|---|---|
| 0-3s | ... | ... |

## 爆点句
- ...

## 拍摄提示
- 镜头：
- 表情/节奏：
- 字幕：
- BGM/音效：

## 可替换版本
- 更毒舌：
- 更克制：
- 更商业：
```

If the user asks for "只要脚本", output only the `脚本` table. If the user asks for "一键复制", place the full script in one fenced `text` code block.

## Quality Gate

Before finalizing, verify:

- the script can be spoken aloud without rewriting;
- the hook names a concrete conflict within 3 seconds;
- each joke is grounded in a recognizable scene;
- escalation has at least three beats and one reversal;
- any commercial or factual claim is user-provided or marked as a placeholder;
- no line impersonates, quotes, or falsely attributes work to Papi酱;
- the output includes shootable visual/action cues, not only口播 text.
