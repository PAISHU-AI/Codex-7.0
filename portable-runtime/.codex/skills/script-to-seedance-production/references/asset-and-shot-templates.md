# Asset And Shot Templates

## Contents

1. Asset demand list
2. Character assets
3. Location assets
4. Props and text assets
5. Multimodal reference map
6. Shot-specific keyframes
7. Shot-size selection
8. Generation-unit card
9. Final-film runtime summary

## Asset Demand List

Before generating any asset or storyboard image, create a deduplicated demand list:

```markdown
| 资产ID | 资产名 | 类型 | 对应场次／镜号 | 必须锁定 | 状态 | 现有文件／待生成 |
|---|---|---|---|---|---|---|
| C01 | 江砚 | 人物 | 1-1、1-2、1-3 | 面容、发型、基础服装 | 已有 | 人物资产/主角-版本-1.png |
| L01 | 夜间树林 | 场景／环境 | 1-1 | 树木密度、泥地、冷色夜雾 | 已有 | 环境资产/树林-版本-1.jpg |
| P01 | 掌门令 | 道具 | 1-1-17至1-2-1 | 外形、材质、尺寸 | 已有 | 道具资产/掌门令-版本-1.jpg |
```

Rules:

1. Propose the needed assets before asking the user to generate them.
2. When the user already supplied assets, map the real file path and do not recreate them by default.
3. Split only meaningful variants, such as costume, age, injury, weather, day/night, damage, open/closed, or lit/unlit states.
4. Add creatures, vehicles, weapons, magical devices, recurring extras, and accurate readable text as separate assets when their design matters.
5. Record the confirmed final aspect ratio before any asset or storyboard image generation. If unknown, ask and stop image generation.

## Character Assets

Use:

```markdown
### C01｜角色名

- 剧情身份：
- 年龄范围：
- 性别：
- 外形识别点：
- 发型与面部特征：
- 基础服装：
- 身形与姿态：
- 常见表情与表演习惯：
- 随身道具：
- 首次出现场次：
- 出现场次：
- 状态变化：
- 必须锁定的一致性：
- 建议单独生成的资产：
- 角色资产生成描述：
```

For meaningful variants, use `C01-A`, `C01-B`.

The generation description must be standalone and copy-ready:

- Describe identity, appearance, costume, posture, and asset composition.
- Do not describe plot action or add a complex location.
- Default to a simple neutral background and clear light.
- State full-body, half-body, profile, expression set, or special state.
- Exclude readable text.

Example:

```text
生成角色设定参考图：一名四十岁左右的中国男性夜班保安，身形偏瘦，短黑发略显凌乱，眼下有明显疲态，穿深蓝色旧保安制服和黑色工作鞋，站姿拘谨。全身正面构图，中性深灰背景，柔和均匀光线，真实电影角色定妆照质感，不生成文字。
```

## Location Assets

Use:

```markdown
### L01｜场景名

- 场景类型：内景 / 外景
- 时间状态：
- 空间用途：
- 核心空间结构：
- 固定视觉锚点：
- 主要光源：
- 色彩与材质：
- 必须出现的关键物件：
- 可产生运动的环境元素：
- 对应场次：
- 必须锁定的一致性：
- 建议单独生成的资产：
- 场景资产生成描述：
```

Make spatial relationships explicit. Default location reference images to empty spaces without characters.

Example:

```text
生成无人场景参考图：老旧写字楼的夜班值班室，狭长矩形空间，值班桌位于前景中央并正对后墙监控屏幕，金属大门位于右后方，开门按钮固定在桌面左侧，门边有一扇狭窄玻璃窗。冷白监控光为主要光源，低饱和写实电影质感，平视全景建立镜头，不生成任何人物与可读性文字。
```

## Props And Text Assets

Use:

```markdown
### P01｜道具名

- 剧情功能：
- 外观识别点：
- 首次出现场次：
- 出现场次：
- 状态变化：
- 与人物的关系：
- 是否需要可读文字：
- 建议生成资产：
- 道具资产生成描述：
```

Separate documents, chats, phone screens, signage, timecodes, and other complex readable content into flat assets for compositing.

## Multimodal Reference Map

Create this map before writing each Seedance generation-unit prompt:

```markdown
| 顺序 | 语义资产 | 素材类型 | 任务关系 | 唯一职责 | 必须保留 | 可变化 |
|---|---|---|---|---|---|---|
| 图片1 | @顾野-男主 | 图片 | 参考生成 | 身份、脸、发型、服装 | 五官与服装 | 表情、姿态 |
| 图片2 | @医院走廊 | 图片 | 参考生成 | 空间、光线、固定锚点 | 门窗位置与主光 | 环境动态 |
| 视频1 | @缓慢推镜 | 视频 | 运动参考 | 推镜速度与节奏 | 运动趋势 | 人物与场景 |
| 音频1 | @门外敲击 | 音频 | 声音参考 | 触发抬头的声音 | 敲击节奏 | 环境底噪 |
```

Rules:

1. Keep semantic names stable during planning; assign provider ordering only when composing the actual request.
2. Give every reference one primary job. Resolve conflicts before generation.
3. Preserve order from the map through the final request.
4. Mark the task relationship accurately as `参考生成`、`编辑目标` or `延长目标`.
5. Do not place Asset IDs inside natural-language prompts.
6. Do not include unsupported material types merely because the official model supports them; confirm the current adapter and interface.
7. Use `音频N` only when the same request also contains at least one image or video. Pure-audio and text-plus-audio input are unsupported.

## Shot-Specific Keyframes

Create or repair a shot-specific keyframe when the motion depends on exact composition, camera side, location geometry, or prop state.

Record:

```markdown
### KF-SC01-SH01｜关键帧名

- 对应生成单元：
- 画面用途：首帧 / 动作关键帧 / 转场衔接帧 / 末帧
- 摄影机侧与构图：
- 必须可见的空间结构：
- 人物位置与朝向：
- 道具起始状态：
- 光线状态：
- 不得继承的问题：
- 关键帧生成或修复描述：
```

Do not keep adding motion-prompt instructions to compensate for a structurally wrong keyframe.

## Shot-Size Selection

- `大远景`: macro environment, isolation, scale.
- `远景 / 全景`: establish location, blocking, action route.
- `中全景`: full-body action plus spatial relationship.
- `中景`: interaction and action.
- `中近景`: dialogue plus upper-body performance.
- `近景`: emotional change and reaction.
- `特写`: face, hand, prop, decisive information.
- `大特写`: eyes, button, lock, critical detail.
- `过肩镜头`: dialogue relationship, observation, confrontation.
- `主观镜头`: what a character directly sees.
- `插入镜头`: key prop, information, action detail.

Choose by narrative task:

- Establish space: full or medium-wide shot.
- Show action: medium or medium-wide shot.
- Show relationship: two-shot, over-shoulder, or shot/reverse-shot.
- Show emotional change: medium close-up or close-up.
- Show decision: close-up or extreme close-up.
- Show information/prop: insert or close-up.
- Show environmental pressure: wide shot or high angle.
- Show regained agency: low angle or controlled push-in.

## Generation-Unit Card

Number each generation unit as `SC01-U01`. One card maps to one Seedance request of no more than 30 seconds. The request duration is the sum of its included shot durations; do not fill unused time mechanically.

```markdown
### SC01-U01

- 对应场次：
- 叙事任务：
- 生成单元类型：连续单镜头 / 编号多镜头
- 生成时长：组内逐镜时长合计，≤30 秒
- 预计成片使用：
- 景别与机位：
- 主要镜头运动：
- 出镜人物：
- 核心动作：
- 内部事件与时间需求：记录必要动作、对白、转折、同步点与连续性
- 表演与视线：
- 空间主轴与相对位置：
- 环境动态：
- 台词：
- 必要声音：
- 引用人物资产：
- 引用场景资产：
- 引用道具资产：
- 引用视频 / 音频资产：
- 每项素材的唯一职责：
- 连续性要求：
- 首帧 / 关键帧 / 末帧要求：
- 建议剪入点：
- 建议剪出点：
- 与前后单元衔接：
- 最终可见落点：
- 首要失败风险与修复顺序：
```

`必要声音` is planning metadata. When composing the Seedance prompt, place each sound effect, voice, dialogue, narration, or music cue inside the continuous action or corresponding `镜头N`; do not turn this field into a detached sound paragraph, a sound-only shot, or a sound-only generation unit.

Rules:

1. Give each unit one primary narrative task and one clear causal chain.
2. Do not create one unit per screenplay sentence mechanically.
3. Keep the planning card focused on story coverage, selected assets, continuity, and the desired effect. Compose the final prompt with this Skill's `seedance-2.5-production-rules.md`.
4. Preserve exact dialogue and meaningful timing needs when they affect acting, interruption, action order, or synchronization.
5. Split a unit when its required story cannot remain readable within 30 seconds or when location, time, asset combination, or continuity changes materially.
6. Use two-shots, over-shoulders, shot/reverse-shot, and reactions to organize dialogue at the planning level when useful.
7. Prioritize meaningful reactions over explanatory dialogue.
8. State the final visible state for every unit.
9. Write the primary character and position first in multi-person units.
10. Prefer stable, editable units over unnecessary complex long takes.
11. Treat a clean cut handle as part of the design.
12. Do not create a generation unit merely because audio changes. If there is no corresponding visible event, keep the sound change in editing/audio post-production.
13. When an audio reference is necessary, map it to `音频N` and combine it with at least one image or video in the same request.

## Final-Film Runtime Summary

After all generation units are planned, use:

```markdown
## 成片自然时长汇总

- 剧本内容覆盖：完整 / 待补
- 生成单元总数：
- 各单元请求时长合计：
- 各单元预计成片使用合计：
- 自然成片时长：
- 未覆盖台词 / 动作 / 反转 / 结尾：无 / 列出
- 是否存在人为整分钟限制：否；如用户明确指定则写明目标与压缩取舍
```

The natural final runtime is the sum of the selected parts from all generated units. Do not rewrite that result as a one-, two-, or three-minute target. If coverage is incomplete, add generation units instead of stretching or truncating existing clips.
