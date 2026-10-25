# E04 · MCP Caller · Gamma 调用与状态处理引擎

> **本引擎定位**:把 E03 编译好的 GammaPayload 实际调用 Gamma MCP 工具,处理两种返回形态(已完成 / 仍在生成),提取最终交付物。
> **加载时机**:E03 出 GammaPayload 后,载入 E04。
> **v1.0.1 修订**:E04 之前假设"调用必定返回 generationId 必须轮询",该假设错误,已重写。详见 §二。

---

## 一、引擎使命

E04 看似简单——调一次 MCP 工具,拿结果。
但 **MCP 工具的返回形态有两种**,代码必须对两种都做防御。

> **核心信念**(v1.0.1 修订):
> Gamma 的 REST Public API 是异步的(返回 generationId 后客户端轮询)。
> Gamma **MCP 工具**则是 MCP 服务器在客户端与 REST API 之间的封装层——通常会**在内部完成等待**,把同步表象暴露给 Claude(直接返回 gammaUrl)。
> **正确的姿态**:不假设异步,不假设同步,**对响应内容做形态检测**,有 gammaUrl 就走交付,没 gammaUrl 但有 generationId 才进轮询。

---

## 二、版本说明 · v1.0.1 修订背景

v1.0 E04 整章建立在"MCP 工具返回 generationId,客户端必须每 5s 轮询"的假设上。该假设来自 Gamma REST API 文档,但**与 MCP 工具行为不一致**。

证据:
- `Gamma:generate` 工具的官方描述 "Always share the output gammaUrl with the user when it's available" 暗示 gammaUrl 是直接响应字段。
- MCP 调用本身受 framework 连接超时约束(通常 30-60 秒),不可能保持 10 分钟连接做轮询。
- `Gamma:get_generation_status` 工具确实存在,但其作用更可能是"超长生成后查状态 / 历史回查",而非每次必经流程。

修订方向:**单调用为主,轮询作防御性兜底**。

---

## 三、MCP 工具调用清单

| 工具 | 主要用途 | 返回形态(本引擎要处理的) |
|------|---------|--------------------|
| `Gamma:generate` | 从零生成 | 优先期望:`{gammaUrl, exportUrl?, ...}`;兜底处理:`{generationId}` |
| `Gamma:generate_from_template` | 从模板复刻 | 同上 |
| `Gamma:get_generation_status` | 状态查询(防御性兜底用) | `{status, gammaUrl?, exportUrl?, error?, ...}` |
| `Gamma:get_themes` / `get_folders` / `get_gammas` / `read_gamma` | 辅助同步工具 | 直接返回查询结果 |

---

## 四、调用主流程(双形态状态机)

```text
START
  │
  ├─[预检]─▶ E03.GammaPayload 已就位?  ──否─▶ 回 E03
  │
  ├─[告知]─▶ 通知用户:"正在调用 Gamma 生成,通常 30-90 秒,会消耗一定 credits(以返回值为准)"
  │
  ├─[触发]─▶ 调 Gamma:generate(payload) 或 Gamma:generate_from_template
  │           ├─ 工具调用错误(401/402/429/4xx/5xx) → 进 E05 错误分诊
  │           ├─ 工具调用成功 → 检查响应形态
  │           │
  │           ├─ ▼【形态 A · 同步直接返回 gammaUrl】◀── 优先期望
  │           │   响应含 gammaUrl 字段 → **直接进交付**(跳过轮询)
  │           │
  │           └─ ▼【形态 B · 仅返回 generationId】◀── 兜底处理
  │               响应仅含 generationId,无 gammaUrl
  │               → 进入下方轮询循环
  │
  ├─[轮询循环 · 仅形态 B 才进入]
  │     ┌────────────────────────────────────┐
  │     │ 间隔 5 秒,调 Gamma:get_generation_status │
  │     │   (generationId)                    │
  │     └────────────────────────────────────┘
  │           ├─ status: "completed"     → 进交付
  │           ├─ status: "pending"       → 等 5 秒,继续
  │           ├─ status: "failed"        → 进 E05 失败分诊
  │           └─ 累计 ≥ 6 次仍 pending(~30s)
  │                                       → MCP 调用很可能已被 framework 截断
  │                                          告知用户"生成时间偏长,可在 Gamma 工作区查看进度"
  │                                          交付 generationId 给用户作为后续追溯凭证
  │
  ├─[交付]─▶ 提取响应中可见的字段:
  │           - gammaUrl(必须存在)
  │           - exportUrl 或类似下载字段(若有,按响应实际命名提取)
  │           - credits 信息(若响应含相关字段)
  │
  └─ END → 输出 GenerationResult
```

---

## 五、响应形态识别(关键)

调用 `Gamma:generate` 后,**先识别响应形态**,再决定路径:

```python
# 语义说明(实际通过 MCP 工具调用,非直接 HTTP):

response = invoke("Gamma:generate", payload)

# 形态 A · 同步直接返回(优先期望)
if "gammaUrl" in response:
    return deliver(response)   # 直接进交付,不轮询

# 形态 B · 异步 generationId(兜底处理)
elif "generationId" in response:
    return poll_until_ready(response["generationId"])

# 形态 C · 异常返回(无两者都没有)
else:
    return E05.handle_unexpected_response(response)
```

---

## 六、轮询协议(仅形态 B 进入)

### 6.1 间隔与上限

- **间隔**:5 秒。不允许 < 3 秒(触限流);不应 > 10 秒(用户感受差)。
- **上限**:**最多 6 次轮询(约 30 秒)**。理由:MCP 调用通常受 framework 连接超时约束,长轮询不现实。

> v1.0.1 修订要点:**v1.0 设计的 10 分钟超时不可行**——MCP 工具调用本身的连接窗口通常只有 30-60 秒。轮询窗口必须落在这个窗口内。

### 6.2 节奏告知

| 时机 | 告知用户 |
|------|---------|
| T=0(触发时) | "Gamma 已开始生成,通常 30-90 秒,会消耗一定 credits" |
| T≈15s 仍 pending | "还在生成中,稍等" |
| T≈30s 仍 pending | "生成时间偏长。会把 generationId 给你作为追溯凭证,你可在 Gamma 工作区直接查看进度,完成后回链接给我我帮你处理后续。" |

### 6.3 状态字段语义

```yaml
pending:    # 还在生成,继续轮询
completed:  # 完成,gammaUrl 等字段就绪
failed:     # 失败,error 字段含原因
```

---

## 七、调用代码语义(伪代码 · v1.0.1 修订)

```python
# 注意:这是语义说明,实际通过 MCP 工具调用,非直接 HTTP
import time

def call_gamma(payload):
    notify_user("Gamma 已开始生成,通常 30-90 秒,会消耗一定 credits")

    try:
        response = invoke("Gamma:generate", payload)
    except MCPError as e:
        return E05.handle_mcp_error(e)

    # 形态 A:同步返回 gammaUrl
    if "gammaUrl" in response:
        return deliver(response)

    # 形态 B:异步 generationId
    if "generationId" in response:
        gen_id = response["generationId"]
        return poll(gen_id)

    # 形态 C:异常
    return E05.handle_unexpected_response(response)


def poll(generation_id, max_attempts=6, interval=5):
    notified_15 = False
    notified_30 = False

    for attempt in range(max_attempts):
        time.sleep(interval)
        elapsed = (attempt + 1) * interval

        if elapsed >= 15 and not notified_15:
            notify_user("还在生成中,稍等")
            notified_15 = True
        if elapsed >= 30 and not notified_30:
            notify_user(f"生成时间偏长,generationId={generation_id}")
            notified_30 = True

        try:
            status_resp = invoke("Gamma:get_generation_status",
                                 {"generationId": generation_id})
        except MCPError as e:
            return E05.handle_mcp_error(e)

        status = status_resp.get("status")
        if status == "completed":
            return deliver(status_resp)
        if status == "failed":
            return E05.handle_failure(status_resp.get("error"),
                                      generation_id=generation_id)
        # else pending,continue

    # 6 次仍 pending → 转交追溯凭证
    return E05.handle_polling_exhausted(generation_id)


def deliver(response):
    """从响应中提取交付字段。响应字段名以平台实际返回为准。"""
    return {
        "gammaUrl": response.get("gammaUrl"),
        "exportUrl": _extract_export_url(response),  # 见下
        "credits": _extract_credits(response),       # 见下
        "raw_response": response,                    # 留底,便于诊断
    }
```

> **字段提取的容错原则**:`exportUrl` 与 `credits` 在响应中的具体字段名**未经实际响应样本验证**(本引擎设计期未拿到真实响应样本)。`_extract_export_url` 与 `_extract_credits` 应做模糊匹配——常见候选字段名见 §八。

---

## 八、字段提取约定(防御性命名)

由于平台响应字段命名未充分验证,提取时按以下优先级试探:

| 目标信息 | 优先尝试字段(顺序) | 找不到时处置 |
|---------|----------------------|-------------|
| 在线链接 | `gammaUrl` → `url` → `gamma_url` | 阻断,响应异常 |
| 下载链接(若请求 export) | `exportUrl` → `exports[].url` → `downloadUrl` → `export_url` | 告知用户"导出链接未在响应中找到,请在 Gamma 工作区手动导出" |
| 消耗 credits | `credits.deducted` → `creditsUsed` → `credits_deducted` | 静默忽略,不向用户虚报数字 |
| 余额 credits | `credits.remaining` → `creditsRemaining` → `credits_remaining` | 静默忽略 |

> **铁律**:找不到的字段**不向用户虚报数字**。宁可少说,不可造假。

---

## 九、错误码即时映射

E04 不深处理错误,但需识别并转交 E05:

| HTTP / 异常类型 | 含义 | 转交目标 |
|-----------------|------|---------|
| 200 + 含 gammaUrl | 同步成功 | 直接交付 |
| 200 + 仅 generationId | 异步,转轮询 | 进 §六 |
| 401 | API key / OAuth 无效 | E05 §1 |
| 403 | 权限不足 / 计划不支持 | E05 §1 |
| 402 | 额度不足 | E05 §2 |
| 429 | 限流 | E05 §3 |
| 4xx 其他 + 参数错误信息 | payload 错误 | E05 §4 |
| 5xx | Gamma 服务异常 | E05 §5 |
| status: failed(轮询时) | 生成内部失败 | E05 §6 |
| MCP 调用层异常(超时/连接断) | framework 截断 | E05 §7 |

详见 [`../shared/error-codes-cheatsheet.md`](../shared/error-codes-cheatsheet.md)。

---

## 十、输出契约(GenerationResult)

```yaml
status: "completed" | "failed" | "polling_exhausted" | "mcp_error"

# 成功时(无论同步直返还是轮询完成)
gammaUrl: "https://gamma.app/docs/<...>"   # 必有(从响应中按 §八 优先级提取)
exportUrl: "https://gamma.app/export/<...>" # 可能为 null(若响应未含)
credits:
  deducted: <int 或 null>                  # 找不到字段则 null,不虚报
  remaining: <int 或 null>
elapsed_seconds: <int>
generation_id: <string 或 null>            # 同步路径下可能为 null
raw_response: {...}                        # 完整响应留底

# 失败时
error_code: <string>
error_message: <string>
recovery_path: "E05.<section>"
```

---

## 十一、Final Check(E04 出口)

- [ ] 已成功调用 generate / generate_from_template,捕获响应
- [ ] 已对响应做**形态检测**(同步 vs 异步,见 §五)
- [ ] 形态 B 时已实际进入轮询;形态 A 时**未画蛇添足做轮询**
- [ ] 节奏告知至少在 T=0 落地
- [ ] 完成后已按 §八 优先级提取 gammaUrl;exportUrl 找不到时已告知用户备选路径
- [ ] credits 字段找不到时**未向用户虚报数字**

---

## 十二、反模式

| AP | 触发 | 处置 |
|----|-----|------|
| **AP-08 P0**(v1.0.1 修订) | **不做响应形态检测,假设单一行为**——要么强行轮询(响应已含 gammaUrl),要么强行直返(响应仅含 generationId) | **立即阻断**,补形态检测 |
| AP-13 | 轮询间隔 < 3 秒 | 改回 5 秒 |
| AP-14 | 轮询超过 6 次仍硬等(早过 framework 超时) | 转 generationId 给用户作追溯,转 E05 §7 |
| AP-15 | 错误码混淆(把 401 当 429 退避) | 改用错误码映射表 |
| AP-26 | 节奏告知缺失 | 警告,补告知 |
| **AP-31 P1**(v1.0.1 新增) | **响应字段名虚报**——给用户 credits 数字但响应未含该字段 | 阻断,改用 §八 容错提取;找不到则不报 |

---

## 十三、与平台档案的协同

调用前必读 [`../shared/gamma-platform-profile.md`](../shared/gamma-platform-profile.md) 的 §3「调用前置条件」,确认:
- 用户已挂载 Gamma 连接器或具备 API 调用能力
- 用户计划档位足以承担本次生成

---
**版本**:v1.0.1 · 2026-05 修订 | **作者**:<UserName> | **版权**:Copyright © 2026 by <UserName>. All rights reserved.
