---
name: paihang-agent-reach
description: Create a bounded, evidence-backed multi-platform topic research brief from public sources. Use only when the user explicitly asks to explore a topic across named platforms or requests <UserName>-agent-reach; it never takes over ordinary search or browsing requests.
---

# <UserName> 多平台选题研究

Copyright © 2026 <UserName>. All rights reserved.

This is an explicit-only, public, read-only research Skill. It helps decide which topic angles deserve further work across a user-named set of platforms. It does not connect accounts, read cookies, log in, change browser settings, write to platforms, scrape at scale, run in the background, or install dependencies.

## Use Boundary

Use only when the user explicitly calls `<UserName>-agent-reach` or asks for cross-platform topic research with a stated topic, objective, and target platforms. A generic request to search, browse, research, open a URL, or find current information remains with the existing search and research capabilities.

Require:

- the decision question or topic area;
- the target reader or audience;
- the named public platforms or source types to compare; and
- the intended time horizon when recency matters.

Use only public pages that are reachable without authentication. When live web access is needed, it remains subject to the task's normal tool and platform permissions. Do not bypass access controls, request credentials, import browser profiles, or infer private performance data.

## Workflow

1. Convert the request into 3–5 falsifiable topic angles. Separate the topic itself from the desired outcome: awareness, discussion, qualified leads, learning, or another stated goal.
2. Define a comparable check for each named platform: recurring reader question, recent public discussion, format fit, proof requirement, and likely objection. Do not treat platform popularity as audience intent.
3. Gather a small set of public, directly relevant observations through permitted read-only research. For every observation, retain its URL, access date, source/platform, what it supports, and its limitation.
4. Compare angles by evidence strength, audience fit, differentiation, proof availability, and production feasibility. Mark assumptions and missing evidence rather than filling gaps with guesses.
5. Recommend no more than three next experiments. Each must name the target platform, format hypothesis, supporting evidence, disconfirming signal, and the smallest next verification step.

## Avoid

- Do not read Cookies, session storage, browser profiles, private analytics, credentials, or login state.
- Do not post, follow, like, message, subscribe, configure accounts, or modify any platform.
- Do not bulk crawl, automate a browser, call an external API, install a tool, or schedule monitoring.
- Do not make claims of virality, ranking, reach, revenue, or audience size without sufficient public evidence and a stated method.
- Do not become a default router for generic web search, fact checking, or URL opening.

## Output

Return a compact research brief:

```text
多平台选题研究简报
- 决策问题：
- 受众与时间范围：
- 平台范围：

候选角度
1. <angle> — 证据强度：高/中/低；不确定性：
2. ...

公开证据登记
- <platform> | <access date> | <URL> | supports: <claim> | limit: <limitation>

建议先验证
- <platform + format hypothesis + disconfirming signal>
```

<!-- <UserName>_META updated_at=2026-08-08T01:53:00+08:00 last_verified_at=2026-08-08T01:53:00+08:00 authority_scope=canonical-portable source_hash=sha256:28b3951c11b16539f64ece58403f70dc987df40f2487fe932535f919304a8fc4 freshness_status=current supersedes=none -->
