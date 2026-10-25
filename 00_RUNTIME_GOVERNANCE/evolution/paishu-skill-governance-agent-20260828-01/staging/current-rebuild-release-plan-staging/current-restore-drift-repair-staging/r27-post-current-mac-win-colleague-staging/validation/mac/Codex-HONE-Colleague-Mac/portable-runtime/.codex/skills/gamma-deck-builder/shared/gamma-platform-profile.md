# Gamma Platform Profile · TWR 平台档案

> **本文件定位**:Gamma 这个外部平台的事实档案。所有 URL / 域名 / 工具名 / 计划档位 / 限制 / API 行为均经过验证,严禁凭空捏造。
> **AP-TWR-01 红线**:本档案外的 Gamma 信息,需联网验证或询问用户后方可使用。
> **验证日期**:2026-05-11(基于 developers.gamma.app 与用户提供的 https://gamma.app/create)

---

## 一、平台基本信息

| 项 | 值 | 来源 |
|---|---|------|
| 平台名 | Gamma | 用户提供 + 联网验证 |
| 主站 | https://gamma.app | 用户提供 |
| 创建入口 | https://gamma.app/create | 用户提供 |
| 开发者文档 | https://developers.gamma.app | 联网验证 2026-05-11 |
| MCP 文档 | https://developers.gamma.app/mcp | 联网验证 |
| 公共 API 端点 | https://public-api.gamma.app/v1.0 | 联网验证 |
| MCP 服务器 | https://mcp.gamma.app(OAuth + DCR) | 联网验证 |
| 认证 | API key 走 `X-API-KEY` header(非 Bearer);MCP 走 OAuth 2.0 + Dynamic Client Registration | 联网验证 |
| LLM 友好文档 | https://developers.gamma.app/llms.txt + llms-full.txt | 联网验证 |

---

## 二、计划与限制(v1.0.1 修订:区分两条访问路径)

Gamma 有**两条独立的程序化访问路径**,权限模型不同,本 Skill 必须区分:

### 2.1 路径 A · MCP 连接器(OAuth)——本 Skill 默认路径

通过 `mcp.gamma.app` OAuth 连接,用户在 Claude 设置内一键授权。

| 计划 | MCP 连接器可用 | 备注 |
|------|---------------|------|
| Free | ✅(账号默认 credits) | 可用,credits 较少 |
| Plus | ✅ | credits 比 Free 多 |
| Pro / Ultra / Teams / Business | ✅ | 完整 credits 与功能 |

**关键**:**所有 Gamma 计划档位的用户都可使用 MCP 连接器**,不受"Pro+ 才能用 API"的限制约束。
区别在 credits 总量、numCards 上限与高级功能可用性。

### 2.2 路径 B · REST API 直连(API Key)——非本 Skill 主路径

通过 `https://public-api.gamma.app/v1.0` + `X-API-KEY` header。Zapier / Make / n8n / 自建集成走这条。

| 计划 | API 访问 | numCards 上限 | 备注 |
|------|---------|---------------|------|
| Free | ❌ | - | API 不可用 |
| Plus | ❌ | - | API 不可用 |
| Pro | ✅ | 1-60 | 最低 API 准入档 |
| Ultra | ✅ | 1-75 | 高规模档 |
| Teams | ✅ | 1-60 | 团队协作 |
| Business | ✅ | 1-60 | 企业档 |

### 2.3 关键规则

- 部分官方连接器(ChatGPT / Claude 桌面 / Superhuman Go / Atlassian Rovo)在所有 Gamma 计划下可用,无需 API key——这与本 Skill 走的 MCP 连接器路径同类。
- **本 Skill 不假设用户处于 Pro+ 档位**——只要 MCP 工具已挂载且能成功响应,就视为可用。
- 401 / 403 错误才是真实的资格信号,优于事前档位判断。
- 生成消耗 credits;credits 可通过计划升级或单独购买补充。

---

## 三、调用前置条件检查(v1.0.1 修订)

本 Skill 调用 Gamma MCP 前必须确认:

| 检查项 | 怎么查 | 失败处置 |
|-------|--------|---------|
| 用户环境是否挂载 Gamma MCP | 检查 `available tools` 是否含 `Gamma:generate` | 引导用户在 Claude 设置中连接 Gamma |
| **触发协议**(v1.0.1 新增) | 用户是否显式选定 Gamma(显式 `/gamma-deck-builder`、明确指名 Gamma、或已通过 suggest_connectors 选定) | 若仅泛指"做个 PPT",先按 `[third_party_mcp_app]` 协议走 search_mcp_registry → suggest_connectors 流程,**不直接调用 Gamma** |
| 实际可调用性 | 调用 `Gamma:get_themes` 等轻量工具试触,或直接走 generate 后看错误码 | 401/403 → E05 §1 鉴权处理 |
| credits 余额 | 首次成功调用后从返回值中按 E04 §八优先级提取 | 不足 → E05 §2.2 额度处理 |

> **关键**(v1.0.1 修订):**不再做事前的"必须 Pro+ 计划"硬筛**——MCP 连接器对所有计划开放(参 §2)。401/403 错误才是真实的资格信号。

---

## 四、可用 MCP 工具完整清单

来源:https://developers.gamma.app/mcp/mcp-tools-reference 联网验证 + 用户环境暴露的工具列表。

| 工具名 | 调用语义(v1.0.1 修订) | 用途 | 关键字段 |
|--------|--------|------|---------|
| `Gamma:generate` | **优先同步**(MCP 封装等待)/ 兜底异步 | 从零生成 | `inputText`(必)、`textMode`、`format`、`themeId`、`numCards`、`cardOptions`、`imageOptions`、`textOptions`、`additionalInstructions`、`exportAs`、`folderIds`、`sharingOptions` |
| `Gamma:generate_from_template` | **优先同步** / 兜底异步 | 从模板复刻 | `gammaId`(必)、`prompt`(必)、`themeId`、`folderIds`、`exportAs`、`imageOptions`、`sharingOptions` |
| `Gamma:get_generation_status` | 同步 | 轮询生成状态(兜底防御性使用) | `generationId` |
| `Gamma:get_themes` | 同步 | 列主题 | 可选 `query` 名称搜索;返回 [{id, name, type, colorKeywords, toneKeywords}, ...] |
| `Gamma:get_folders` | 同步 | 列工作区文件夹 | 可选 `query`;返回 [{id, name}, ...] |
| `Gamma:get_gammas` | 同步 | 列已有 gamma + 模板 | 支持 `type="template"` 过滤,游标分页 |
| `Gamma:read_gamma` | 同步,只读 | 读已有 gamma 文本 | 接受 gammaId 或完整 URL;返回 `Title: <...>` + `=== Page N: <title> ===` 格式文本 |

---

## 五、数据格式与时间窗

### 5.1 响应形态(v1.0.1 修订:双形态)

**关键**:Gamma REST API 与 Gamma MCP 工具的响应**形态不同**。

**REST API**(异步语义):
```yaml
# POST /v1.0/generations 立即返回
{
  generationId: "gen_abc123..."
}

# 客户端轮询 GET /v1.0/generations/{id} 直到完成
```

**MCP 工具**(同步表象,服务器内部封装异步):
- **优先期望**:工具直接返回包含 `gammaUrl` 的完成响应。
- **兜底情况**:工具返回 `generationId`,客户端用 `Gamma:get_generation_status` 短轮询(MCP 框架窗口内,~30 秒)。

> **重要警示 · 字段名未充分验证**:
> 以下字段名(`gammaUrl`、`exportUrl`、`credits.deducted`、`credits.remaining`)是基于工具描述与 REST API 文档的**推断结构**,**未拿到真实响应样本验证具体字段命名**。
> E04 §八定义了**容错提取的优先级顺序**,代码实际运行时按多个候选字段名试探,找不到则**不向用户虚报数字**。

**完成响应的字段集**(以平台实际返回为准):
```yaml
gammaUrl: "https://gamma.app/docs/<slug>-<id>"   # 高置信度(工具描述明确提及)
exportUrl: "https://gamma.app/export/<...>"      # 推断字段,可能命名不同(详见 E04 §八)
credits:                                         # 推断结构,可能命名不同
  deducted: <int>
  remaining: <int>
error: "<message>"                               # 失败时

# 轮询响应额外含:
status: "pending" | "completed" | "failed"
```

### 5.2 exportUrl 时间窗

**关键**:exportUrl 是签名 URL,**约 7 天后失效**。
本 Skill 必须告知用户尽快下载,过期后需重新生成或去 Gamma app 内手动导出。

### 5.3 inputText 限制

- 字符上限:总 token 100,000 ≈ 400,000 字符
- prompt(template-clone)上限:400,000 字符,但实际受模板内容占用,建议 < 100,000 字符
- additionalInstructions:1-5,000 字符
- imageOptions.style:API 上限 1-500 字符,但 <UserName> 编译器禁止传入

---

## 六、format / dimensions 矩阵

| format | dimensions 可选 | 说明 |
|--------|---------------|------|
| presentation | fluid(默认)/ 16x9 / 4x3 | 商务 16x9;政府/学术 4x3 |
| document | fluid(默认)/ pageless / letter / a4 | 长文报告 |
| webpage | 不适用 | 单页网页 |
| social | 1x1 / 4x5(默认)/ 9x16 | Instagram / TikTok / 朋友圈 |

> 仅这些值被接受,不允许传自定义比例或像素尺寸。

---

## 七、<UserName> 允许的 imageOptions.source

```
placeholder                  # 占位图,草稿期或 credits 不足时用
noImages                     # 全文字
```

Gamma API 可能暴露更多来源,但它们不属于 <UserName> 的静态图执行路径。需要视觉资产时,
先由 `gpt-image-2-ppt-expert` 编译并交给 `gpt-image-2-visual-engine` 调用系统内置
GPT-Image-2,再受控插入版面。

---

## 八、imageOptions.model 策略

<UserName> 不向 Gamma 传 `imageOptions.model`、`style` 或 `stylePreset`,也不维护外部静态图模型清单。
检测到这些字段时按 AP-12 阻断并改回 `noImages` 或 `placeholder`。

---

## 九、textOptions.language 支持(部分)

```
en / en-gb / en-in / es / es-es / es-mx / es-419 / ca / fr /
zh-cn / zh-tw / ko / ja / ja-da / pt-br / pt-pt / de / it / ru / pl /
uk / ro / hu / cs / el / tr / ar / ar-sa / he / fa / nl / sv / da /
nb / fi / id / vi / hi / gu / mr / te / bn / ta / ur / kn / ml / th /
sr / hr / sq / bg / sl / bs / mk / sw / ha / yo / tl / ms / kk / uz /
af / lv / lt / et / is / cy
```

---

## 十、错误码速查(简表)

详见 [`error-codes-cheatsheet.md`](./error-codes-cheatsheet.md)。

| HTTP / Status | 含义 | 处置入口 |
|---------------|------|---------|
| 401 | Auth invalid | E05 §2.1 |
| 402 | No credits | E05 §2.2 |
| 403 | Plan / scope | E05 §2.1 |
| 429 | Rate limit | E05 §2.3 |
| 400 | Bad params | E05 §2.4 |
| 500 / 503 | Server error | E05 §2.5 |
| status: failed | Generation failed | E05 §2.6 |

---

## 十一、失效兜底协议

> **TWR 铁律 3**:平台或 API 可能下线。

若 Gamma 不可用:
1. **第一步**:查官方状态页 https://status.gamma.app(若存在)或 https://twitter.com/meetgamma 公告
2. **第二步**:本 Skill 自动转 pptx 公共技能本地降级(详见 E05 §4)
3. **第三步**:仍要求 Gamma → 等待平台恢复

---

## 十二、信息来源声明

本档案信息均来自:
- 用户提供:https://gamma.app/create(原始触发)
- 联网验证:developers.gamma.app 主页 / mcp-tools-reference / generate-api-parameters-explained / create-from-template-api-parameters-explained / generate-api-options 等(2026-05-11 通过 web_search 与 web_fetch)
- 用户环境暴露:Gamma:generate / generate_from_template / get_generation_status / get_themes / get_folders / get_gammas / read_gamma 工具及其参数 schema

如平台后续变更,需重新走 TWR 协议联网验证更新。

---
**版本**:v1.0.1 · 2026-05 修订 | **作者**:<UserName> | **版权**:Copyright © 2026 by <UserName>. All rights reserved.
