# Newsletter排版模板

> HTML内联样式 | 600px宽 | 模块化卡片 | CTA按钮 | 邮件客户端兼容
> **加载时机**：E04判定目标平台为Newsletter/邮件通讯时加载。

---

## 完整Newsletter HTML骨架

```html
<!-- ========== Newsletter开始 ========== -->
<!-- 外层容器（灰色背景+白色内容区） -->
<table cellpadding="0" cellspacing="0" width="100%" style="background:#f5f5f5; padding:20px 0;">
<tr><td align="center">
<table cellpadding="0" cellspacing="0" width="600" style="background:#ffffff; border-radius:8px; overflow:hidden;">

<!-- Header -->
<tr><td style="padding:25px 30px; border-bottom:2px solid #1a6baf;">
<p style="margin:0; font-size:22px; font-weight:bold; color:#1a6baf;">品牌名/Newsletter名</p>
<p style="margin:5px 0 0; font-size:13px; color:#888;">第X期 · 2026年X月X日</p>
</td></tr>

<!-- 编辑寄语 -->
<tr><td style="padding:25px 30px 15px;">
<p style="font-size:16px; line-height:1.8; color:#333; margin:0;">
Hi，本期导读一句话概括本期主题和亮点。
</p>
</td></tr>

<!-- 分隔线 -->
<tr><td style="padding:0 30px;">
<hr style="border:none; border-top:1px solid #e0e0e0; margin:15px 0;"/>
</td></tr>

<!-- 主文章模块 -->
<tr><td style="padding:15px 30px 25px;">
<h2 style="color:#1a6baf; font-size:20px; font-weight:bold; margin:0 0 12px; line-height:1.4;">
主文章标题
</h2>
<p style="font-size:16px; line-height:1.8; color:#333; margin:0 0 15px;">
主文章摘要2-3句话，概括核心观点，吸引读者点击阅读全文。
</p>
<table cellpadding="0" cellspacing="0" style="margin:0;">
<tr><td style="background:#1a6baf; border-radius:6px; padding:10px 24px;">
<a href="URL" style="color:#ffffff; font-size:15px; font-weight:bold; text-decoration:none;">阅读全文 →</a>
</td></tr>
</table>
</td></tr>

<!-- 分隔线 -->
<tr><td style="padding:0 30px;">
<hr style="border:none; border-top:1px solid #e0e0e0; margin:5px 0;"/>
</td></tr>

<!-- 精选内容模块 -->
<tr><td style="padding:20px 30px;">
<h3 style="color:#2c3e50; font-size:17px; font-weight:bold; margin:0 0 15px;">📌 本期精选</h3>

<!-- 精选项1 -->
<table cellpadding="0" cellspacing="0" width="100%" style="margin-bottom:15px;">
<tr>
<td style="vertical-align:top; padding-right:15px;">
<p style="font-size:15px; font-weight:bold; color:#333; margin:0 0 5px;">精选标题一</p>
<p style="font-size:14px; color:#666; line-height:1.6; margin:0;">一句话摘要描述</p>
</td>
</tr>
</table>

<!-- 精选项2 -->
<table cellpadding="0" cellspacing="0" width="100%" style="margin-bottom:15px;">
<tr>
<td style="vertical-align:top; padding-right:15px;">
<p style="font-size:15px; font-weight:bold; color:#333; margin:0 0 5px;">精选标题二</p>
<p style="font-size:14px; color:#666; line-height:1.6; margin:0;">一句话摘要描述</p>
</td>
</tr>
</table>

<!-- 精选项3 -->
<table cellpadding="0" cellspacing="0" width="100%" style="margin-bottom:0;">
<tr>
<td style="vertical-align:top; padding-right:15px;">
<p style="font-size:15px; font-weight:bold; color:#333; margin:0 0 5px;">精选标题三</p>
<p style="font-size:14px; color:#666; line-height:1.6; margin:0;">一句话摘要描述</p>
</td>
</tr>
</table>
</td></tr>

<!-- 分隔线 -->
<tr><td style="padding:0 30px;">
<hr style="border:none; border-top:1px solid #e0e0e0; margin:10px 0;"/>
</td></tr>

<!-- 互动/金句模块 -->
<tr><td style="padding:20px 30px;">
<section style="background:#f0f7ff; border-left:4px solid #1a6baf; padding:15px 20px; line-height:1.8; font-size:15px; color:#333;">
本期金句或编辑观点，1-2句话。
</section>
</td></tr>

<!-- Footer -->
<tr><td style="padding:20px 30px; background:#f8f9fa; border-top:1px solid #e0e0e0;">
<p style="font-size:13px; color:#888; line-height:1.6; margin:0; text-align:center;">
你收到这封邮件是因为你订阅了 [品牌名]<br/>
<a href="UNSUBSCRIBE_URL" style="color:#888; text-decoration:underline;">取消订阅</a> · 
<a href="PREFERENCE_URL" style="color:#888; text-decoration:underline;">管理偏好</a>
</p>
<p style="font-size:12px; color:#aaa; margin:10px 0 0; text-align:center;">
© 2026 品牌名. All rights reserved.
</p>
</td></tr>

</table>
</td></tr>
</table>
<!-- ========== Newsletter结束 ========== -->
```

---

## 排版规范速查

```text
├── 格式：HTML内联样式（邮件客户端不支持外联CSS）
├── 总宽度：600px（邮件标准）
├── 正文字号：16px / 行距：1.8
├── 模块化结构：Header → 编辑寄语 → 主文章 → 精选 → 金句 → Footer
├── CTA按钮：主色底+白字，border-radius:6px
├── 图片不作为唯一信息载体（可能被屏蔽）
├── 取消订阅链接：Footer必须有
├── 背景：外层浅灰#f5f5f5，内容区白色#ffffff
├── 用table布局（部分邮件客户端不支持flex/grid）
├── 链接颜色：使用主色，带下划线
```

---

## Newsletter模块说明

```text
必选模块：
├── Header（品牌标识+期数+日期）
├── 主文章/主话题（至少1个深度内容模块）
├── Footer（取消订阅+版权）

推荐模块：
├── 编辑寄语（1-3句，设定本期主题）
├── 精选推荐（2-3条，卡片式摘要+链接）
├── 金句/互动（引用框或投票）

可选模块：
├── 数据/指标模块（本周数据速览）
├── 社区动态（用户投稿/评论精选）
├── 下期预告
```

---
**版本**：v3.0 | **作者**：<UserName>
