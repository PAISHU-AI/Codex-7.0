# E03 · 路径图渲染引擎(制图师)

> **角色**:本 Skill 的自动化核心。把 E02 设计的路线,**真实画上用户的原图**,产出【交付物① 路径设计图】。
> **被谁调用**:流水线第三站,SKILL.md Step 3。

---

## 为什么 E03 是这个 Skill 的命门

上游"提词器"只能告诉用户"该往哪画线",画线还得人手动涂鸦。本 Skill 的承诺是**自动化到底**——E03 负责把红线真画出来。这一步做到了,用户拿到的就是一张可以直接上传视频模型的成品图,而不是一段画线说明。

---

## 单一路径协议

E03 不选择模型,也不直接调用图像表面:

1. 把用户原图、E02 路线、Start、顺序节点、End、箭头、红色样式和原图保护要求交给
   `gpt-image-knowledge-visualizer`。
2. 该垂直 Skill 以 `fpv-camera-path-overlay` 需求类编译 `paishu-image-job/v1`。
3. 只由 `gpt-image-visual-engine` 调用由 `softwareAgent.name = ChatGPT`、`softwareAgent.version = gpt-image` 标识的系统内置图像能力,并返回
   `paishu-image-result/v1`。
4. E03 检查状态和成图。引擎不可用时返回 `unavailable` 或 `manual_check`,不得改用外部模型、
   代码绘图或纯提示词替代成品图。

---

## 红线渲染规格

把 E02 的几何意图翻译成精确的绘制指令:

```text
在这张图上叠加一条镜头运动路径,严格遵循:
- 线条:红色(#FF0000 或高饱和红),线宽中等,在背景上清晰可辨
- 走向:从【Start 位置】出发,依次经过【节点1→2→3 各自方位】,到达【End 位置】
- 形态:[穿越→贴建筑结构、过桥洞 / 环绕→绕主体画弧或圈 / 局部驱动→画在目标部件上 / 跟随→沿主体走位]
- 曲折:在【指定段】做转向/上升/穿洞,线要有曲折感,不画成直线
- 标注:起点标 "Start"、拐点标数字 "1/2/3"、终点标 "End",红色文字,清晰不遮挡主体
- 箭头:路径走向加方向箭头,终点处箭头明确指向 End
- 底图:保持原图内容、构图、光影不变,只叠加路径标注,不改场景
```

---

## 输出格式

```text
【交付物① 路径设计图】
{paishu-image-result/v1.status=completed} → [由 `softwareAgent.name = ChatGPT`、`softwareAgent.version = gpt-image` 标识的系统内置图像能力 编辑结果]
{status=unavailable|manual_check} → 明确状态与缺失条件,不得声称已完成
```

---

## 反模式(E03 专用)

- ✗ 停在文字描述或外部模型提示词,却声称已经交付路径图 → 违反双输出死线。
- ✗ 红线渲染时改动了原图场景/光影 → 只能叠加标注,不能重绘底图。
- ✗ 标注遮住关键主体或开口 → 文字/线避开主体,沿边缘走。
- ✗ 颜色用了非红色 → AI 在后续生视频时识别不稳。

---

## 📍 下一步
→ [`e04-video-prompt-forge.md`](./e04-video-prompt-forge.md)(为这张路径图配视频提示词)

---
**PAISHU** | Copyright © 2026 by PAISHU. All rights reserved.
