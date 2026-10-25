# Script To Seedance

## Input-to-Generation Routing

Route first:

- any uploaded video reference -> `COPY_VIDEO_GENERATION`;
- image-only or text-only -> `CREATIVE_VIDEO_GENERATION`;
- audio-only -> `CREATIVE_VIDEO_GENERATION`; audio never chooses the route;
- private-life-only source -> `NO_GENERATION_ROUTE`.

## Multi-Reference Registry

Before the prompt, create this table:

```text
本次上传素材数=N
原始上传 -> 语义@
@图片1 -> @主角：...
@图片2 -> @产品1：...
@图片3 -> @产品2：...
@视频1 -> @素材1：...
@音频1 -> @素材2：...
```

### Uploaded-Asset Cardinality Lock And Semantic Alias Rule

- Final prompt must use exactly N unique semantic aliases.
- Do not create a missing protagonist/product placeholder.
- Do not keep raw aliases such as `@图片1` in the final prompt body.
- Use `@主角` for one person reference, `@主角1...` for multiple.
- Use `@产品` for one product/commercial item reference, `@产品1...` for multiple.
- Use `@素材` for one other reference, `@素材1...` for multiple.
- Uploaded reference videos and audio are also semantic `@素材` aliases unless they are actually product/person assets.

## Seedance 2.5 Prompt Skeleton

Use Chinese by default.

```text
【模型】Seedance 2.5
【模式】图生视频 / R2V参考 / 多参考生成，竖屏9:16，20–30秒，真实商业短片质感
【路线】COPY_VIDEO_GENERATION / CREATIVE_VIDEO_GENERATION
【模式细分】REPLICA / PSEUDO_ORIGINAL / ORIGINAL / HYBRID
【素材角色】...
【核心视觉法则】只要 X，Y 就会变成 Z
【导演原则】镜头价值 / 情绪优先 / 表演承担特效 / 约束转创意 / 剪辑魔法点
【主运动轴】空间推进 / 状态变形 / 情绪漂移（三选一）
【时间节点】...
【镜头语言】...
【声音设计】...
【画面文字规则】...
【约束】...
```

## COPY_VIDEO_GENERATION Prompt Rules

When using a reference video:

- say exactly which layers are copied;
- say exactly which layers are replaced;
- prevent identity/product/scene leakage from the source.

Template:

```text
@素材1 只作为参考视频：复制它的[镜头路径/转场触发/剪辑节奏/构图距离]，
不复制原人物身份、原场景、原产品、原字幕和原故事。
```

For `PSEUDO_ORIGINAL`, avoid “完全复刻”. Use:

```text
@素材1 只取隐藏机制：用[新容器]替代原容器，用[新动作]替代原动作，
最终生成一个新主题、新产品、新结尾的机制迁移版本。
```

## CREATIVE_VIDEO_GENERATION Prompt Rules

When using images only:

- lock protagonist/product references;
- invent a new mechanism family;
- describe visible action and transformation, not creator name.

Template:

```text
@主角 作为人物身份、脸型、发型、体态和整体气质锁定。
@产品1 / @产品2 作为产品外观、颜色、材质、包装结构和关键图形锁定。
原创视觉法则：...
```

## Taoagou-Compatible Timing

### 10–15s

```text
0–2s：hook/emotion，钩子物体/界面/场景出现，先让观众感受
2–5s：trigger，主角用表演或物理动作触发视觉机关
5–10s：reveal/escalation，核心变化或连续揭示，剪辑点制造魔法
10–15s：proof，证明帧/产品帧/定格收束
```

### 20–30s

```text
0–5s：emotion/hook，日常问题或普通状态，画面干净，先让观众体验情绪
5–10s：trigger，主角和关键物体入场并触发视觉法则
10–18s：reveal/escalation，机制重复 2–4 次，每次更强或换一个产品/造型/世界
18–25s：escalation，最强奇观或反转，形成记忆点，剪辑承担第二次导演
25–30s：proof，回到证明物，产品/照片/票据/手机/海报稳定收束
```

## Common Prompt Blocks

### Product Wonderland

```text
产品颜色和包装图形扩张成整个空间，配料或卖点化作漂浮道具；
主角通过拿起、打开、喝下、扫描或触摸产品触发场景变化；
最后回到真实产品组合，形成干净 packshot。
```

### Interface World

```text
手机/软件界面从平面屏幕弹出为 3D 空间，按钮、弹窗、滑块、错误提示像实体道具一样移动；
主角通过点击、滑动或拖拽改变现实人物/产品/场景状态。
```

### Lookbook Manual

```text
画面像服装技术档案，包含正面、侧面、背面、颜色卡、编号 Look；
主角在每次切换中保持身份稳定，服装和配饰按产品参考变化。
```

### Fish-Eye Scale Lab

```text
鱼眼/顶视镜头让前景手掌或产品巨大化，主角在远处变成玩具比例；
手指或物体靠近镜头时触发拉伸、旋转、吸入或放大。
```

## Text Rule

Default:

```text
画面中文默认不生成；如必须出现，只允许 2–4 字短标签，每组不超过 4 字。标题、字幕、价格、卖点、联系方式和二维码全部留给后期剪辑添加。
```

If the reference contains lots of graphic text, describe it as “graphic blocks / labels / icons / poster layout”, not exact Chinese text.

## Negative Constraints

Always include:

```text
不要随机字幕、歌词、Logo、水印；不要改变已锁定的 @主角 身份和 @产品 外观；不要混合不同人物身份；不要复制参考视频中的原人物、原私生活场景、原字幕、原产品或原品牌；精确文字全部留给后期。
```
