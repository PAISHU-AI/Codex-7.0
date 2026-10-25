# Output Contract

## Mandatory Sections

Every completed answer must include these sections, in Chinese unless the user asks otherwise:

```text
【生成路线与模式】
【素材识别与@映射】
【视觉机制指纹】
【BGM/声音指纹】
【导演原则检查】
【分镜脚本】
【Seedance 2.5 一键复制提示词】
【后期剪辑建议】
【QA检查】
```

## Route and Mode

State:

- `COPY_VIDEO_GENERATION` or `CREATIVE_VIDEO_GENERATION`;
- `REPLICA`, `PSEUDO_ORIGINAL`, `HYBRID`, `ORIGINAL`, or blocked route;
- why this route was selected.

Must include these exact route labels when applicable:

- `COPY_VIDEO_GENERATION`
- `CREATIVE_VIDEO_GENERATION`
- `PSEUDO_ORIGINAL`
- `REPLICA`
- `ORIGINAL`
- `HYBRID`
- `PERSONAL_STYLE_ONLY`

## Asset Mapping Contract

Use this form:

```text
本次上传素材数=N
原始上传 -> 语义@
@图片1 -> @主角：...
@图片2 -> @产品：...
@视频1 -> @素材：...
```

QA requirements:

- `本次上传素材数=N` must equal the number of user-uploaded assets.
- The final prompt must contain exactly N unique semantic aliases.
- No extra synthetic `@` asset may appear.
- No uploaded asset may be unmapped.
- The final prompt must use semantic aliases, not raw upload aliases.

Allowed semantic aliases:

- `@主角`, `@主角1`, `@主角2`;
- `@产品`, `@产品1`, `@产品2`;
- `@素材`, `@素材1`, `@素材2`.

## Visual Mechanism Fingerprint

Include:

- source label: `CREATIVE_WORK`, `PERSONAL_STYLE_ONLY`, `ASSET_REFERENCE`, or `AUDIO_REFERENCE`;
- primary mechanism family: M1–M8;
- governing visual law;
- copied layer;
- replaced layer;
- original layer;
- ending proof frame.

For image-only original output, copied layer must be `none`.

## BGM/Sound Fingerprint

Include:

- `BGM_ON`, `BGM=0`, or `USER_AUDIO_REFERENCE`;
- rough tempo or `unknown`;
- energy curve;
- edit sync map;
- mix hierarchy.

The final answer must not name unverified songs or artists.

## Script Contract

Timed script must be actionable:

- 10–15s: 4 beats.
- 20–30s: 5 beats.
- Over 30s: scene sections.

Each beat must include:

- visible action;
- camera behavior;
- transition/effect;
- sound cue.
- shot value: `hook`, `trigger`, `reveal`, `escalation`, `emotion`, or `proof`.

Avoid abstract-only lines such as “高级感增强” without visible action.

## Director Principle Check

Include:

- 镜头价值：what each shot makes the viewer experience;
- 情绪优先：the felt state before background explanation;
- 表演承担特效：the physical action or performance that makes the effect believable;
- 约束转创意：how duration, uploaded assets, product limits, and exact `@` cardinality shaped the idea;
- 剪辑魔法点：the match cut, occlusion cut, beat cut, or proof cut;
- 故事句：one sentence that proves the video is a story, not a loose effects stack.

## Seedance Prompt Contract

The one-click prompt must:

- state Seedance 2.5;
- state route and mode;
- list semantic asset roles;
- include the core visual law;
- include one main motion axis;
- include time beats;
- include sound design;
- include text rule;
- include negative constraints.

The final prompt may be in one code block if the user asks for copy-ready output.

## Failure Flags

Report and fix before final if any applies:

- missing BGM/sound pass;
- video upload routed as image-only creative;
- image-only input routed as copy video;
- audio reference selects or overrides the route;
- `本次上传素材数=N` does not match aliases;
- final prompt contains both raw upload aliases and semantic aliases for the same asset;
- extra virtual `@` asset appears;
- private-life source enters creative mechanism;
- copied layer and original layer are not separated;
- missing director principle check;
- any shot exists only because it looks cool and carries no sequence value;
- time does not close on a proof frame;
- precise Chinese text is delegated to generation instead of post-production.
