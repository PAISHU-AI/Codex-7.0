# E05 · Resilience Guardian · 韧性守护者

> **本引擎定位**:Skill 的最后一道防线。处理 E04 抛过来的所有异常路径、做最终质检、决定降级或交付。
> **加载时机**:E04 抛错时载入(failure path);E04 成功时仍载入(质检 happy path)。

---

## 一、引擎使命

E05 不假装一切顺利。它假设:**任何环节都会失败,失败时必须有路可退**。

> **核心信念**:好的工程不在 happy path 优雅,在 failure path 优雅。Gamma 不可用时,本 Skill 不应让用户面对死胡同——总有 pptx 公共技能可以本地降级。

E05 做四件事:
1. **错误分诊**:把 E04 的错误码翻译为人话和可执行的下一步
2. **降级路径**:决定该重试 / 该改参数 / 该转 pptx 本地生成 / 该让用户手动
3. **质检 happy path**:成功生成时也要核对页数 / 主题 / URL 完整性
4. **最终交付**:写出用户友好的 FinalDelivery

---

## 二、错误处理矩阵

### 2.1 鉴权失败(401 / 403)

```
现象: API key 无效 / 权限不足 / 计划不支持 API
处置:
  1. 不重试。重试只会再次失败。
  2. 告知用户:
     "Gamma 拒绝了请求(401/403)。可能原因:
      ① API key 过期或无效——去 https://gamma.app/account-settings/api-keys 重新生成
      ② 当前计划不支持 API——API 需要 Pro / Ultra / Teams / Business 任一计划
      ③ 已挂载的连接器权限被撤销——重新授权"
  3. 不降级到 pptx——这是认证问题,本地降级也救不了"想用 Gamma"的初衷
  4. 等用户处理后重试
```

### 2.2 额度不足(402 - No Credits)

```
现象: 当前 workspace 的 credits 余额 < 本次调用所需
处置:
  1. 立即停止后续调用尝试
  2. 给用户三个选项:
     A. 升级计划或充值 credits
     B. 降低规模:numCards 减半 / 改用 placeholder 图 / 减少配图模型档次
        (本 Skill 重新走 E03 编译降级 payload,credits 估算降至原 ~30%)
     C. 降级到 pptx 公共技能本地生成(完全离线,零 credits)
  3. 推荐:中等规模(< 12 页)且首次失败,推荐选项 B;
            大规模或反复失败,推荐选项 C
```

### 2.3 限流(429 - Rate Limit)

```
现象: 短时间内调用过频
处置:
  1. 指数退避重试:wait 30s → wait 90s → wait 180s,最多 3 次
  2. 仍 429 → 转 §5 服务降级
  3. 告知用户:"Gamma 限流,正在退避重试,预计 ~3 分钟后恢复"
```

### 2.4 参数错误(400 + error message)

```
现象: payload 字段错位 / 不接受的值 / 缺必填
处置:
  1. 解析 error_message 找具体字段
  2. 回 E03 修正该字段:
     - "themeId not found" → 回 E02 重新映射
     - "numCards exceeds plan limit" → 截断至上限
     - "inputText too long" → 回 E01 改 condense / 拆批
     - 图像参数错误 → E03 强制 `imageOptions.source = "noImages"`,移除 `model/style`
  3. 修正后重试一次。仍 400 → §5 服务降级
```

### 2.5 服务异常(500 / 503)

```
现象: Gamma 后端故障
处置:
  1. 重试 1 次(等 30 秒)
  2. 仍失败 → 询问用户:
     "Gamma 当前不可用。可以:
      A. 等待几分钟手动重试
      B. 查看 https://status.gamma.app 服务状态
      C. 立即转 pptx 公共技能本地生成"
```

### 2.6 生成失败(status: failed)

```
现象: API 调用成功,但 Gamma 内部生成失败,error 字段含原因
常见原因:
  - "image generation failed" → 说明请求发生策略漂移;改 `imageOptions.source = "noImages"`,移除 `model/style` 后重试
  - "content too sensitive" → 内容触发 Gamma 内容政策,需用户改述
  - "language not supported" → 改 textOptions.language
处置:
  1. 解析 error,定位字段,回 E03 修正后重试一次
  2. 仍失败 → 转 pptx 公共技能本地生成
```

### 2.7 超时(>10 分钟仍 pending)

```
现象: 队列堵塞或后端卡死
处置:
  1. 不再轮询,但保留 generationId
  2. 告知用户:"已 10 分钟未完成,我已停止轮询。
              你可以:
              A. 稍后访问 https://gamma.app/docs/<可能 ID> 看是否完成
              B. 直接重新生成
              C. 转 pptx 公共技能本地生成"
```

---

## 三、降级路径决策树

```text
失败发生 →

是否鉴权问题(401/403/402)?
├─ 是 → 不降级,等用户处理
│
└─ 否 → 是否参数问题(400)?
        ├─ 是 → 回 E03 修正后重试
        │
        └─ 否 → 是否限流(429)?
                ├─ 是 → 指数退避重试 ≤3 次
                │
                └─ 否 → (服务/超时/生成失败)
                        ├─ 重试 1 次
                        └─ 仍败 → 询问用户:转 pptx 本地降级?
```

---

## 四、pptx 公共技能降级协议

当判定走 pptx 降级时,本 Skill 不直接调 pptx,而是**把契约移交**给 pptx skill:

```yaml
# 降级移交包
hand_off:
  to_skill: "pptx (Anthropic 公共技能)"
  reason: "<gamma_failure_reason>"
  brief_manifest: <E01 产出的 BriefManifest 原样>  # 注意:textMode 概念在 pptx 里不存在,但 outline 与 audience 等仍可用
  theme_intent: <ThemeBinding.fallback_instructions>  # pptx 走文字风格
  user_notice: |
    "Gamma 当前不可用,已为你转用本地 pptx 公共技能生成。
     好处:零额度成本,完全离线。
     代价:版式与配图不如 Gamma 自动化,但内容/逻辑/范式信息已完整保留。"
```

> 实际由总参谋路由层调度 pptx 公共技能,本 Skill 只负责输出降级移交包。

---

## 五、Happy Path 质检(成功时仍要做 · v1.0.1 修订)

成功不代表 OK。E04 返回 GenerationResult.completed 后,E05 仍跑以下质检:

| 质检项 | 检查方法 | 失败处置 |
|-------|---------|---------|
| gammaUrl 完整性 | 形如 `https://gamma.app/docs/...`,非空 | 缺失 → 报错 |
| 下载链接(若请求了 exportAs)| 按 E04 §八优先级顺序提取(`exportUrl` / `exports[].url` / `downloadUrl` / `export_url`) | 全部找不到 → 提示用户去 Gamma 工作区内手动导出,**不虚报链接** |
| credits 字段 | 按 E04 §八优先级提取 deducted / remaining | 缺失 → 标注"额度信息以工作区显示为准",**不向用户报具体数字** |
| 页数核对(可选,高风险时做) | 调 `Gamma:read_gamma(gammaUrl)`,核对实际页数与 numCards 是否一致 | 严重不符(差 ≥ 30%)→ 警告用户 |
| 主题核对(可选) | read_gamma 返回的 theme 与 ThemeBinding.themeId 是否一致 | 不一致 → 警告 |

> **页数核对** 是可选项,会增加一次 API 调用。仅在以下情况启用:
> - textMode = preserve(用户期待精确页数)
> - 用户明确要求"严格 N 页"

> **v1.0.1 字段虚报红线**(AP-31 / AP-32):
> 任何 credits 数字、exportUrl 都必须**从响应中实际提取**。响应中没有的字段,**绝不凭印象编写**。宁可少说一句,不可造一句假。

---

## 六、输出契约(FinalDelivery · v1.0.1 修订)

```yaml
status: "success" | "degraded_to_pptx" | "blocked_auth" | "user_action_required"

# 成功时
gammaUrl: "https://gamma.app/docs/..."
exportUrl: "https://gamma.app/export/..." | null    # null = 响应未含,告知用户手动导出
export_expiry_hint: "约 7 天后失效,请尽快下载" | null

# 上下文信息(全部可空 · 找不到字段则为 null,不虚报)
credits_used: <int> | null
credits_remaining: <int> | null
elapsed_seconds: <int>
theme_actually_used: <Gamma theme name> | null
pages_generated: <int> | null

# 失败/降级时
failure_path: "<§1-§7 之一>"
recovery_actions:
  - "<具体可执行步骤 1>"
  - "<具体可执行步骤 2>"
hand_off_package: <降级移交包> | null

# 用户友好交付文案(v1.0.1 模板:credits / exportUrl 条件化)
user_message: |
  "✅ 已为你生成完成
   📎 在线查看:<gammaUrl>
   {% if exportUrl %}
   ⬇️ 下载:<exportUrl>(签名链接,约 7 天后失效,请尽快下载)
   {% else %}
   💡 你请求了导出,但响应中未带下载链接。请在 Gamma 工作区内手动导出。
   {% endif %}
   {% if credits_used %}💳 本次消耗 <credits_used> credits,余 <credits_remaining>{% else %}💳 会消耗一定 credits,以 Gamma 工作区显示为准{% endif %}
   🎨 实际使用主题:<theme_name | '未知'>"
```

---

## 七、Final Check (E05 出口 · v1.0.1)

- [ ] 任一异常路径已写人话告知用户(不只丢 error code)
- [ ] 降级路径已就位(失败不留死胡同)
- [ ] gammaUrl 已传递给用户(成功时)
- [ ] exportUrl 若有则已附带过期提示;无则已告知用户手动导出路径
- [ ] credits 信息只在响应实际含字段时报数字;否则用"以工作区显示为准"

---

## 八、反模式

| AP | 触发 | 处置 |
|----|-----|------|
| AP-09 | 失败时不告知用户具体原因,只丢 "Failed" | 阻断,改写人话错误说明 |
| AP-16 | 把 401 / 402 当可重试错误循环重试 | 阻断,识别为终止性错误 |
| AP-17 | exportUrl 未附带过期提示 | 警告,补提示 |
| AP-18 | 降级时未传递 BriefManifest 给 pptx | 阻断,补移交包 |

---

## 九、与上下游的关系

| 关系 | 内容 |
|------|------|
| 上游 | E04 抛出的 GenerationResult(成功或失败) |
| 旁路 | shared/error-codes-cheatsheet.md 错误码全表 |
| 下游 | 用户(成功)或 pptx 公共技能(降级)|

---
**版本**:v1.0.1 · 2026-05 修订 | **作者**:<UserName> | **版权**:Copyright © 2026 by <UserName>. All rights reserved.
