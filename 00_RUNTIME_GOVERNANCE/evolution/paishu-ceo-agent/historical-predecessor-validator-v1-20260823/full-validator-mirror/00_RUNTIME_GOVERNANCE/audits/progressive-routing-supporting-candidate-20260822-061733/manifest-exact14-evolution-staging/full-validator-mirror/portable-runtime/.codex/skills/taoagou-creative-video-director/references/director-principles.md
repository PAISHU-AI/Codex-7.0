# Director Principles

These principles are the top-level directing gate for Taoagou-style script and Seedance prompt generation.

They apply to `REPLICA`, `PSEUDO_ORIGINAL`, `HYBRID`, and `ORIGINAL` modes.

## Core Principles

1. 摄影机是观众的眼睛：你向他们展示什么，他们就会体验什么。
2. 每个镜头都必须在序列中体现其价值。
3. 情感第一，背景交代第二：先让观众感受，再帮助他们理解。
4. 最好的特效就是精彩的表演。
5. 约束孕育创造力：限制是种恩赐。
6. 剪辑是魔法诞生之处：剪辑是导演的第二幕。
7. 深入了解规则，才能有意义地打破它们。
8. 导演是碰巧使用摄影机的讲故事的人。

## Operational Gate

Before writing a timed script, answer these questions internally and reflect the answers in the output:

```text
观众第一眼体验到什么？
这个镜头在序列里承担什么价值？
观众先感受到的情绪是什么？
表演或动作如何承担“特效”的可信度？
当前素材、时长、@引用数量、场景限制带来了什么创意约束？
剪辑点在哪里产生魔法，而不是只靠生成特效？
本条视频遵守了哪条规则，又在哪里有意义地打破？
这条片子的故事句是什么？
```

## Shot Value Test

For every beat in the timed script, assign one primary value:

- `hook`：让观众立刻体验到视觉法则或情绪问题；
- `trigger`：让主角、手、产品、界面或物体启动机关；
- `reveal`：第一次证明世界规则真的生效；
- `escalation`：让机制重复但升级，不机械堆砌；
- `emotion`：让观众先感受人物状态、欲望、疲惫、惊喜或满足；
- `proof`：回到可理解的产品、照片、票据、手机、海报、look card 或现实物体。

If a beat has no value, remove it. If two adjacent beats have the same value and no escalation, merge them.

## Performance First

Seedance prompts must describe visible performance before abstract effects:

- good: `主角先迟疑地伸手，指尖碰到手机弹窗，弹窗像纸片一样抖动并弹出。`
- weak: `画面出现高级科技感转场。`

Prioritize:

- facial reaction, breath, hand hesitation, posture shift;
- product handling, sip/open/touch/pull/scan/push;
- camera distance and viewer point of view;
- edit beat and object proof.

## Emotion Before Explanation

The first beat should not over-explain background. It should create an immediate felt state:

- tired, bored, late, stuck, low-energy, overchoice, curious, embarrassed, surprised, relieved;
- then use object/interface/world rules to explain why.

## Constraint As Engine

Treat every constraint as a creative engine:

- one protagonist reference: keep identity stable and build the world around the person;
- many product references: make the switch logic visible through cards, receipts, shelves, tickets, or portals;
- no video reference: use the method kernel, not shot-for-shot copying;
- short duration: one mechanism, one trigger, one proof frame;
- limited text generation: use shapes, labels, icons, and post-production text placeholders.

## Edit Magic

State where the edit creates the magic:

- match cut: same hand position / same body pose / same product silhouette;
- occlusion cut: hand, door, package, photo paper, phone, sleeve, curtain, elevator door;
- beat cut: cut exactly on sip, tap, blink, turn, error pop-up, item scan, or flash;
- proof cut: return from fantasy to real object.

## Rule Breaking

Break a rule only when it strengthens story experience:

- breaking continuity is allowed when a product/action logically causes the jump;
- breaking scale is allowed when lens rule is declared and repeated;
- breaking reality is allowed when the proof frame returns to something stable;
- breaking text accuracy is not allowed inside generation; precise text belongs to post-production.

## Output Requirement

Every final answer should include a short `【导演原则检查】` section:

```text
镜头价值：...
情绪优先：...
表演承担特效：...
约束转创意：...
剪辑魔法点：...
故事句：...
```
