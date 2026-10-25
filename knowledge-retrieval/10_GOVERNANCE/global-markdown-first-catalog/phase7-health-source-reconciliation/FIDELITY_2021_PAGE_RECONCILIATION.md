# 富达×蚂蚁财富 2021 年报告：逐页文本对位与污染裁定

创建及核验时间：2026-09-24T14:04:11+08:00。负责人：PAISHU。权威范围：project；替代关系：无。本记录比较公开官网 PDF 与两份已经登记的 Markdown 转写，不改写原件或正式知识，也不证明不同 PDF 的字节/图表等价。

## 输入与指纹

- [富达官网发布页](https://www.fidelity.com.cn/retirement-zone/retirement-survey/2021-ant-fortune-china-retirement-readiness/)明示 2021-10-27 发布；[官网完整 PDF](https://www.fidelity.com.cn/media/filer_public/dc/a9/dca9961d-e57c-450a-ba53-9e7737cdb493/china-retirement-readiness-survey-2021-full-report.pdf)本次重新取得 54 页、实际 SHA-256 `b31a13128ca78bbfb4db35c62fe4f5199bc0c11ac89a28344a35ce02f4715f86`，与上一批实测一致。
- `KB-71-HEALTH-REPORT-31D96E6583DC` 的登记来源 `SRC-20260917-001-0046`：当前转写 Markdown 实际 SHA-256 `cf74a831419bf6cac777856a33b3cd35b28bda3fdf6823bdf8d608834246dd3a`；其记载的已删除历史 PDF SHA-256 `31d96e6583dc8b9d79312654efdfc47f6b548c0b7decb466f09cea9c27197409`。正式知识当前 SHA-256 `851a270b5d4c27398db726e6e5723e78029db53060d857d8af75daf4e19d2b9f`。
- `KB-71-HEALTH-REPORT-B903DBC8496C` 的登记来源 `SRC-20260917-001-0047`：当前转写 Markdown 实际 SHA-256 `7bf2a11ba8cd3ab5d04c1bba9fb1276891a897b45742709a59867a8f65be65f3`；历史 PDF SHA-256 `b903dbc8496c6253aa88e89a6fff30fd0e0e5bd03bfdadb6c62e2b9d6f780a89`。正式知识当前 SHA-256 `45ebb658534dc85ea3e9defffa85e80a63c8fe76bc48e0d5d8c1a6cb34009057`。

## 对位方法与结果

用 `pypdf` 逐页抽取官网 PDF 文本；从两份转写的“完整转换文本”按页取“原生文本”，无原生文本时退至 OCR；做 NFKC、去非字母数字字符和 5 字符片段 Jaccard 比对。`0.45` 仅是本批用于定位可用文本页的工作阈值，不是正式等价验收线；还检查了 PDF 第 4、8、54 页画面。算法只核对文本，不能证明图表、版式、隐藏内容或原 PDF 字节相同。

| 旧转写 | ≥0.45 的对应页 | 低分/无法抽字页 | 关键版本关系 |
|---|---:|---|---|
| `SRC-20260917-001-0046`（带广告） | 51/54 | 旧页 2、8、54 | 旧页 2 是第三方扫码广告；旧页 3 → 官网页 2，旧页 4 → 官网页 3，旧页 5 → 官网页 5。官网页 4“养老储备助力幸福人生／李少杰”在该转写中没有对应页，相关标题与署名也未出现。 |
| `SRC-20260917-001-0047`（较干净） | 52/54 | 旧页 8、54 | 旧页 1–7、9–53 的可用正文与官网同页高度一致，包括官网第 4 页前言。第 8 页是以照片为主、仅有“摘要”短标题的视觉页；第 54 页是以双品牌标识为主的尾页。低文本分数不代表这两页缺失。 |

因此，带广告版本的 54 页总数掩盖了“一页非报告插入 + 一页正式前言缺失”；不能只按页数相等或标题相同做去重。较干净版本的文本对位结果支持其进入官方 PDF 图表/页码复核优先队列，但历史 PDF 指纹仍不同，不能宣称已找回原件或逐页视觉等价。

## 正式知识影响与下一步

- 带广告版本的正式 Markdown 确实保留了“扫码加入资料社群／添加客服”文本，属于非报告内容污染；该知识保持 `review / pending_review`，禁止激活和向量发布，直到新来源、净化版本与替代关系经过完整治理。
- 较干净版本的正式 Markdown 保留了官网第 4 页前言；仍保持 `review`，不得因文本相似而刷新 `last_verified_at`。2021 年调查结果仅是历史样本，不是 2026 年养老金现状或个人投资建议。
- 后续若采用官网 PDF，应作为**新的来源编号/批次**登记，保留原文件名及真实 SHA-256，并据其生成新版本的标准知识 Markdown；先审查内部使用/分发边界，再处理两个知识 ID 的保留、版本替代或弃用关系。不得覆盖任何旧来源或把官网指纹回填成旧原件指纹。
- 本轮未完成逐页视觉、图表数值和版权核验；没有修改原始来源、正式知识、四大索引、数据库、向量、Portable、Live 或 Current。

<!-- PAISHU_META updated_at=2026-09-24T14:04:11+08:00 last_verified_at=2026-09-24T14:04:11+08:00 authority_scope=project source_hash=sha256:b31a13128ca78bbfb4db35c62fe4f5199bc0c11ac89a28344a35ce02f4715f86 freshness_status=current supersedes=none superseded_by=none -->
