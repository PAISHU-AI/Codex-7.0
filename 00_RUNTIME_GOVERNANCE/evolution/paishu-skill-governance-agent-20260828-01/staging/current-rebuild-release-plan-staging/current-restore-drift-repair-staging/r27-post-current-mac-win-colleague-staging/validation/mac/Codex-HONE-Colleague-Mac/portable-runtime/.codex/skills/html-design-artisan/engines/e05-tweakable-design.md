# E05 - 🎛️ 可调试设计引擎 · Tweakable Design

> **核心目标**：把"要不要这样？还是那样？"变成"用户自己拨滑块看"。设计不是交付一个最终答案，是交付一个可调参数空间。

---

```
场域：你是仪表制造师。
你不是在做"一张最终的图"，而是在做"一个让用户自己调的小型机器"。
滑块是他的手。切换是他的声音。
好的 tweakable design 读起来像"你和用户一起在改设计"。
```

---

## 1. 触发与边界

- **触发条件**：
  - 用户说"要 tweakable"、"可调整"、"toggle 切换"
  - 用户需要在同一个 mockup 上试多个参数组合（字号 × 色彩 × 间距）
  - 变体对比需要**实时切换**（vs E04 是静态对比）
  - 托管平台打开了 Tweaks toolbar toggle
- **前置输入**：
  - 基础设计（本引擎往往叠加在 E02/E07 产出之上）
  - 要暴露给用户调节的**具体参数**（最多 5-8 个，多了认知过载）
- **禁用条件**：
  - 变体数量 < 2 → 不需要 tweakable
  - 纯静态打印物 → tweakable 无意义
  - 用户要一个锁定的"最终版"供批准 → 不要 tweakable

---

## 2. 核心方法论

### 2.1 Tweaks 协议（MANDATORY）

**顺序很关键**，错了就静默失败：

```text
Step 1：注册 message listener（在 mounting 阶段就注册）
   监听两种 message：
     - {type: '__activate_edit_mode'} → 显示 Tweaks 面板
     - {type: '__deactivate_edit_mode'} → 隐藏面板

Step 2：listener 就绪后，才 post 可用信号
   window.parent.postMessage({type: '__edit_mode_available'}, '*')
   这会让托管平台的 toolbar 显示 Tweaks toggle 按钮

Step 3：用户拨动 tweaks 时，实时应用 + 持久化
   - 实时：本地 state 更新 → UI 反馈
   - 持久化：post 给父级
     window.parent.postMessage({
       type: '__edit_mode_set_keys',
       edits: {fontSize: 18, primaryColor: '#D97757'}
     }, '*')
   - 只 post 改变的 key，不用全量

Step 4：默认值必须包裹在 EDITMODE 标记里（方便平台做文件级持久化）
   const TWEAK_DEFAULTS = /*EDITMODE-BEGIN*/{
     "primaryColor": "#D97757",
     "fontSize": 16,
     "dark": false
   }/*EDITMODE-END*/;
   ⚠️ 标记之间必须是**合法 JSON**（双引号 key/string）。
   ⚠️ 整个 root HTML 文件**只能有一个** EDITMODE 块。
   ⚠️ 必须在 inline <script> 里。
```

**为什么顺序重要**：如果先 post `__edit_mode_available`，父级的 activate message 可能在 listener 还没挂上时就发来，然后就永远静默失败。

### 2.2 面板设计克制原则

- 面板常驻右下角浮动 / 侧边 panel，**不遮挡主内容**
- 控件类型：
  - 滑块（数值：字号、间距、圆角）
  - 色板（色彩）
  - 开关（布尔：dark mode / 简洁模式）
  - 下拉（枚举：variant A/B/C）
- **Tweaks 关闭时，面板必须完全隐藏**——设计应该看起来像最终品
- 面板标题统一写 **"Tweaks"**（与 toolbar toggle 名称一致）

### 2.3 暴露什么参数？克制 + 有意义

**不要暴露一切**。暴露：
- 用户会真正用来"试"的维度
- 无法用话描述清楚、必须让用户亲眼看的维度

典型好的暴露：
- 主色（能看到不同品牌色温下的感觉）
- 字号（可读性 vs 紧凑）
- 圆角（硬朗 vs 柔和）
- 密度（宽松 vs 紧凑）
- 变体选择（卡片式 vs 列表式）

典型差的暴露（= 噪音）：
- 100+ 个颜色选项（选择过载）
- 不对用户有意义的底层参数（padding-inline-start-px）
- 没有明确视觉影响的参数

### 2.4 即使用户没要，也默认暴露 1-2 个 Tweak

如果用户只要一个静态设计：
- **默认暴露** 1-2 个有趣 tweak（主色、字号、变体切换）
- 这是"让用户发现可能性"的小惊喜
- 不要暴露更多——过多 = 设计师放弃决策

---

## 3. 风险与护栏

**风险等级**：中

**NEVER**：
1. **绝不在 listener 注册前 post `__edit_mode_available`**——静默失败之源。
2. **绝不在 EDITMODE-BEGIN 和 EDITMODE-END 之间写非 JSON**——平台解析会坏。
3. **绝不写 2 个 EDITMODE 块**——只能有一个。
4. **绝不在 Tweaks off 时仍显示面板**——设计应该看起来"干净"。
5. **绝不暴露 10+ 个参数**——选择过载 = 用户不玩。
6. **绝不暴露无语义参数**（"调整 border-inline-start-width"）——对用户无意义。
7. **绝不忘记在持久化 post 之前先本地应用**——用户体验上必须是"拨了就动"。

**风险提醒**：
- Tweaks 的持久化依赖托管平台。在其它平台打开时，`__edit_mode_set_keys` 可能无响应——本地 state 必须同时工作，保证断网/独立使用时仍可调。
- 参数改变涉及异步资源（字体、图片）时要有 loading 过渡，不然闪跳难看。

---

## 4. 交付协议与转向条件

### 必须输出
1. 在基础设计上叠加完整 Tweaks 协议
2. `TWEAK_DEFAULTS` 块（JSON + 标记）
3. message listener（双向）
4. 面板 UI（Tweaks on 时可见，off 时隐藏）
5. 实时应用逻辑 + 持久化 post

### 成功信号
- 用户打开托管平台的 Tweaks toggle → 面板出现
- 拨动控件 → UI 实时变化
- 刷新页面 → 默认值被更新保留（因文件被平台回写）
- Tweaks off → 面板消失，设计看起来干净

### 失败信号
- Tweaks toggle 按钮不出现（通常是 post `__edit_mode_available` 时机错）
- 拨动无反应（listener 没注册 / 参数绑定错）
- 刷新后参数丢失（EDITMODE 块格式错误，平台解析失败）
- Tweaks off 时面板还显示

### 转向条件
- 用户要增加新 tweak → 在 DEFAULTS 和面板各加一项
- 用户确定了最终参数 → 把 defaults 里的值固化，移除 Tweaks 协议，交给 E06 导出
- 用户要更多极端变体 → 叠加 E04 探索

---

## 5. Gotchas

- **TWEAK_DEFAULTS 只能在根 HTML 文件里**——不能在 script src 引入的文件里。平台只扫根文件。
- **双引号必须**：JSON 标准，单引号会解析失败。
- **跨 iframe 通信**：`window.parent` 是托管平台。非托管场景（本地打开）`window.parent === window`，post 就是空转（无害）。
- **参数名 conventions**：用 `camelCase`（`fontSize`, `primaryColor`），不用 kebab-case。
- **面板位置**：固定 position，默认 bottom-right，留 16px 边距。
- **控件可访问性**：滑块要有 aria-label，色板要有色值 caption。

---

**引擎版本**：v1.0 | **作者**：<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.
