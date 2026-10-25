# 官方来源找回试点第二批：3 个知识 ID、2 个报告主题

创建与核验时间：2026-09-24T13:36:56+08:00。负责人：PAISHU。权威范围：project；替代关系：无。本文件是来源版本核对证据，不是原件恢复证明、SOURCE_INDEX 登记或正式知识激活决定。PDF SHA-256 均按本批实际取得字节计算；历史原件指纹来自既有登记转写，不能被同题官网版覆盖。

| 知识 ID / 登记来源 | 历史 PDF 记录 | 官方候选与本批实测 | 有界结论 |
|---|---|---|---|
| `KB-71-HEALTH-REPORT-31D96E6583DC` / `SRC-20260917-001-0046` | 2021 年富达×蚂蚁财富报告，54 页；历史 SHA-256 `31d96e6583dc8b9d79312654efdfc47f6b548c0b7decb466f09cea9c27197409` | [富达官网发布页](https://www.fidelity.com.cn/retirement-zone/retirement-survey/2021-ant-fortune-china-retirement-readiness/)明示 2021-10-27 发布；[官网完整 PDF](https://www.fidelity.com.cn/media/filer_public/dc/a9/dca9961d-e57c-450a-ba53-9e7737cdb493/china-retirement-readiness-survey-2021-full-report.pdf)实测 54 页，SHA-256 `b31a13128ca78bbfb4db35c62fe4f5199bc0c11ac89a28344a35ce02f4715f86`。 | 指纹不同。旧转写第 2 页是第三方“扫码加入资料社群／添加客服”广告，而官网 PDF 第 2 页是“关于富达国际／关于蚂蚁财富平台”；旧转写第 3 页才出现官网第 2 页内容。**旧版含非报告插页，不能当作官方原版或直接用于逐页引证。** |
| `KB-71-HEALTH-REPORT-B903DBC8496C` / `SRC-20260917-001-0047` | 同题另一份旧转写，54 页；历史 SHA-256 `b903dbc8496c6253aa88e89a6fff30fd0e0e5bd03bfdadb6c62e2b9d6f780a89` | 与上一行共享同一个富达官网 PDF 候选。旧转写第 1 页标题、日期及第 2 页“关于富达国际／关于蚂蚁财富平台”与官网 PDF 首页、次页可见内容对应；本批只抽样核对前两页。 | 页数、抽样首页身份相符，但 PDF 指纹不同，且尚未逐页核对图表、尾页与完整文本；只能列为更接近官网版的**优先复核候选**，不得自动与上一知识 ID 合并或激活。 |
| `KB-71-HEALTH-REPORT-AEB0755C51D8` / `SRC-20260917-001-0108` | 《中国农村养老金融调查研究报告2022》，62 页；历史 SHA-256 `aeb0755c51d87def87b20835d4417963a3e664e693e725e097031cf03de550c6` | [中国证券投资基金业协会研究报告列表](https://www.amac.org.cn/hyyj/hjtj/)列该报告发布日 2023-04-14；[协会托管 PDF](https://www.amac.org.cn/hyyj/hjtj/202304/P020231126399735957274.pdf)实测 62 页，SHA-256 `e4dc2e77675bd2eafb732fa30aa3b6f4f17ba015eb5f2a451bfbd772ada3185e`。官网 PDF 封面写“调查报告2022”，落款“中国养老金融50人论坛、腾讯金融研究院，2022年12月”；旧转写首页 OCR 与这些身份要素相符。 | 官方托管版页数和封面身份相符，但指纹不符。报告封面日期（2022-12）与网站发布日（2023-04-14）应分字段记录；不可把网站上线日改写成报告原件日期，也不能假定历史 PDF 已找回。 |

## 后续处置门槛

1. 三份正式知识继续 `review / pending_review`，不刷新 `last_verified_at`；本次没有修改正文、来源登记、四大索引、向量或数据库。
2. 对富达两份旧转写先做逐页差异与非报告插页定位，再审定哪个知识 ID 对应可复用的纯报告知识、哪个仅保留历史证据。第 2 页广告可确定为非报告内容，但本批未证明其他 53 页完全等价，也未批准弃用任何 ID。
3. 农村养老报告需抽样核对正文、表格和样本说明，并核对官网版权/内部使用边界；其 2022 年调查与 2023 年网站发布应维持不同时间坐标。
4. 若正式登记官网 PDF，必须新建来源编号/批次、保留原文件名和实测 SHA-256，并按新版来源重建可追溯 Markdown；不得回填或覆盖已删除的历史原件指纹。历史调查值仅可作当时研究结论，不得直接用作 2026 年现状或个人投资建议。

机器清单：`INVENTORY.json`，摘要 `a1ea2d16aa848cf31dc934e0ea06f3eee1e90c981e51df75b056de3ad4d1bb9a`。本批只对官网版首页、次页及对应旧转写做抽样检查；未完成全页语义等价验收。

<!-- PAISHU_META updated_at=2026-09-24T13:36:56+08:00 last_verified_at=2026-09-24T13:36:56+08:00 authority_scope=project source_hash=a1ea2d16aa848cf31dc934e0ea06f3eee1e90c981e51df75b056de3ad4d1bb9a freshness_status=current supersedes=none superseded_by=none -->
