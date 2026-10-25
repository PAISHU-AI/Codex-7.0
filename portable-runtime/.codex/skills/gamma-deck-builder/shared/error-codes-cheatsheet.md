# Error Codes Cheatsheet · Gamma 错误码速查表

> **本文件定位**:E04 抛错时 → E05 查表 → 决定降级路径。每个错误必须有人话翻译 + 可执行下一步。

---

## 一、错误码总表

| HTTP / Status | Gamma 错误标识 | 含义 | 重试? | 降级路径 |
|---------------|---------------|------|------|---------|
| 200 + generationId | - | 触发成功,等轮询 | - | - |
| 401 | `Unauthorized` | API key 无效或过期 | ❌ | 用户重新生成 key |
| 402 | `No credits` / `Insufficient credits` | 额度不足 | ❌ | 选 §2.2 三个选项之一 |
| 403 | `Forbidden` / `Plan not supported` | 当前计划不支持 API | ❌ | 升级计划或转 pptx |
| 404 | `Generation not found` | generationId 不存在(轮询时) | ❌ | 重新触发生成 |
| 404 | `Template not found` | gammaId 模板不存在 | ❌ | 让用户提供有效 templateId |
| 429 | `Rate limit exceeded` | 短时间调用过频 | ✅ 退避 | 指数退避 ≤3 次后转 §5 |
| 400 | `Invalid parameter: <field>` | 参数错位 | ✅ 修正后 | 回 E03 修参数 |
| 400 | `inputText too long` | 超 100K token | ❌ | 回 E01 改 condense 或拆批 |
| 400 | `numCards out of range` | 超计划上限 | ✅ 截断后 | 截到上限 |
| 400 | `Invalid theme ID` | themeId 不存在 | ✅ 改后 | 回 E02 重新映射 |
| 400 | `Invalid language` | language code 不在支持列表 | ✅ 改后 | 改回 en 或问用户 |
| 500 | `Internal server error` | Gamma 后端异常 | ✅ 1 次 | 仍败转 pptx |
| 503 | `Service unavailable` | Gamma 维护中 | ✅ 1 次 + 等 30s | 仍败查 status 页 |
| status: failed + `image generation failed` | 配图生成失败 | ✅ 改 | imageOptions.source = placeholder 重试 |
| status: failed + `content moderation` | 内容触发 Gamma 政策 | ❌ | 让用户改述 |
| status: failed + `language not supported` | 语言不支持 | ✅ 改 | 改 textOptions.language |
| 超时 (>10min pending) | - | 队列堵塞 | ❌ | 转 §7 超时降级 |

---

## 二、关键错误的人话翻译

### 401 Unauthorized

```
人话:"Gamma 不认识这个 API key,或它已经过期。"
下一步:
  1. 去 https://gamma.app/account-settings/api-keys 看看 key 是否还在
  2. 必要时重新生成新 key
  3. 如果用的是 Claude 连接器(非 API key),回到 Claude 设置 → 连接器 → Gamma → 重新授权
告知模板:
  "❌ Gamma 鉴权失败(401)。
   你可以:
   ① 检查或重置 API key:https://gamma.app/account-settings/api-keys
   ② 如果用连接器:Claude 设置 → 连接器 → Gamma → 重新授权
   ③ 仍要落盘 PPT?我可以转用本地 pptx 公共技能(零额度)"
```

### 402 No Credits

```
人话:"Gamma 账户余额不够这次生成。"
下一步:
  方案 A. 升级计划或单独购买 credits
  方案 B. 降低规模(numCards 减半 / placeholder 图 / 减配置)→ 估算降至 ~30%
  方案 C. 转 pptx 公共技能本地生成,零成本
告知模板:
  "💳 Gamma 额度不足。本次预估需要 ~<N> credits,余 <M>。
   你可以:
   A. 升级 Gamma 计划:https://gamma.app/account-settings/plans
   B. 让我降级生成方案(numCards 减到 <N/2>,改 placeholder 图,credits 估算 ~<N*0.3>)
   C. 转用本地 pptx 公共技能,完全离线生成"
```

### 403 Forbidden

```
人话:"你的 Gamma 计划不允许调 API。"
下一步:
  Gamma API 需 Pro / Ultra / Teams / Business 计划。Free / Plus 不行。
告知模板:
  "🚫 Gamma API 拒绝访问(403)。
   API 需要 Pro / Ultra / Teams / Business 任一计划。
   你可以:
   A. 升级计划:https://gamma.app/account-settings/plans
   B. 转用 pptx 公共技能本地生成"
```

### 429 Rate Limit

```
人话:"调用太快了,Gamma 让你慢点。"
下一步:
  自动指数退避重试(30s → 90s → 180s,最多 3 次)。
告知模板:
  "⏸️ Gamma 限流。正在退避重试,预计 ~3 分钟后恢复"
```

### 400 Bad Parameter

```
人话:"参数错了,Gamma 不接受这个值。"
下一步:
  解析 error_message 找具体字段,回 E03 修正,重试一次。
告知模板:
  "🔧 参数错误:<field>。已自动修正为 <new_value>,正在重试"
```

### 500 / 503 Server Error

```
人话:"Gamma 自己出问题了,不是你的错。"
下一步:
  自动重试 1 次。仍失败 → 让用户决定是等还是转本地。
告知模板:
  "⚠️ Gamma 服务异常。已自动重试 1 次仍未恢复。
   你可以:
   A. 等几分钟手动重试
   B. 查看 https://status.gamma.app 状态
   C. 立即转 pptx 公共技能本地生成"
```

### Status: failed + image generation failed

```
人话:"Gamma 请求意外启用了外部配图,与 PAISHU 静态图策略不一致。"
下一步:
  自动改 `imageOptions.source = "noImages"`,移除 `model/style` 后重试。需要静态图时先走
  `gpt-image-ppt-expert` → `gpt-image-visual-engine`,再受控插入。
告知模板:
  "Gamma 的外部配图已关闭,正在按无图版重新生成。静态视觉将单独走由 `softwareAgent.name = ChatGPT`、`softwareAgent.version = gpt-image` 标识的系统内置图像能力。"
```

### Status: failed + content moderation

```
人话:"Gamma 觉得内容触碰了它的政策红线。"
下一步:
  不重试,让用户改述(可能是某段措辞、某个敏感话题)。
告知模板:
  "⚠️ Gamma 内容审核未通过。可能某段措辞或主题触发了政策。
   建议你检查内容里是否有:
   - 暴力 / 仇恨 / 性暗示等敏感描述
   - 涉真实人物的虚假陈述
   - 极端政治表达
   修改后重新提交"
```

### 超时(>10min pending)

```
人话:"Gamma 队列堵了,等了 10 分钟还没开工。"
下一步:
  停止轮询。给用户三个选项。
告知模板:
  "⏱️ 已等候 10 分钟仍未完成。可能 Gamma 队列拥塞。
   你可以:
   A. 稍后访问 https://gamma.app 看看是否完成(generationId: <gen_xxx>)
   B. 重新触发生成
   C. 转 pptx 公共技能本地生成"
```

---

## 三、降级触发优先级

```text
失败原因属于以下 → 不降级,等用户处理:
  - 401 (auth)
  - 402 (credits)
  - 403 (plan)
  - 内容审核失败
  - 模板不存在
  - inputText 超长

失败原因属于以下 → 自动重试一次:
  - 500 / 503
  - 429(指数退避)
  - 状态 failed + image generation failed
  - 状态 failed + language not supported

失败原因属于以下 → 自动修参数后重试:
  - 400 + 字段错位
  - numCards 超限
  - themeId 不存在

失败原因属于以下 → 直接询问用户是否转 pptx:
  - 重试后仍失败
  - 超时
```

---

## 四、Final Check (E05 用本表时)

- [ ] 错误码已识别并匹配本表(不允许"未知错误"丢给用户)
- [ ] 给用户的告知是人话,不是 error code 直翻
- [ ] 每个失败都给了 ≥ 1 个可执行下一步
- [ ] 转 pptx 路径已就位(若适用)

---
**版本**:v1.0.1 · 2026-05 修订 | **作者**:PAISHU | **版权**:Copyright © 2026 by PAISHU. All rights reserved.
