# 官方来源找回试点：4 个知识 ID、3 个报告主题

创建与核验时间：2026-09-24T13:22:55+08:00。负责人：PAISHU。权威范围：project；替代关系：无。性质：公开发布页和候选 PDF 的只读核验；本文件不是 SOURCE_INDEX 登记、原件恢复证明或知识激活决定。下表 SHA-256 均对本次实际取得的 PDF 字节计算；历史原件 SHA-256 来自既有来源记录，两者不可互相替代。

| 知识 ID | 旧转写记录的历史 PDF | 官方候选及本次实测 | 结论 |
|---|---|---|---|
| `KB-71-HEALTH-REPORT-0BE5052A9B5F` | 2017 年报告，145 页；历史 SHA-256 `0be5052a9b5f31813811fa34c19dbab4cca83d3156c23f74b47d8f01e9bf916e` | [FAO 发布页](https://www.fao.org/agrifood-economics/publications/detail/en/c/1036736/)列出[中文版 PDF](https://www.fao.org/3/i7695zh/i7695zh.pdf)；下载实测 132 页，SHA-256 `918795238efb85d6d6507632c241c3ae68e2fb3b47da695251c5adc074d7a882` | 官方同题版本已定位；页数和指纹均不符，**不是已找回的历史原件**；旧转写大量依赖 OCR，需逐页核对。 |
| `KB-71-HEALTH-REPORT-6327A39C90BA` | 2020 年中文版，45 页；历史 SHA-256 `6327a39c90ba425dfc41f6c4dc038072668dc91a89feee63a518edb14c7f7ec9` | [FAO《概要》发布页](https://www.fao.org/agrifood-economics/publications/detail/zh/c/1300581/)列出[中文概要 PDF](https://www.fao.org/3/ca9699zh/CA9699ZH.pdf)；实测 44 页，SHA-256 `3d40284be613a5f25b1a0584c2b4d40beadc72cecc99837af43981935256d2d9`。另有[完整版发布页](https://www.fao.org/agrifood-economics/publications/detail/en/c/1300233/)及 320 页中文版 PDF，实测 SHA-256 `9693c07e8aabb620b1acfe861184d6164886572b910ce5e28bbd6b1cd36c61da`。 | 旧转写第一页写“概要”，故 44 页官方概要比 320 页完整版更接近内容类型；但页数和指纹不符，仅是**候选上游发布版**。 |
| `KB-71-HEALTH-REPORT-A1EF7CAECE7A` | 另一份 2020 年中文版，45 页；历史 SHA-256 `a1ef7caece7aff8cdf773779b25bcfe175346f5c95068770d686770c6315417b` | 与上一行共享 FAO 2020 年官方《概要》候选。另取得 [UNICEF China 托管的同题中文 PDF](https://www.unicef.org/china/media/17216/file/%E4%B8%96%E7%95%8C%E7%B2%AE%E9%A3%9F%E5%AE%89%E5%85%A8%E5%92%8C%E8%90%A5%E5%85%BB%E7%8A%B6%E5%86%B5.pdf)，实测 44 页，SHA-256 `994d08e26d3bac8b22f0cd3081aab380dfa2b3d43e6a74e0b324a6d48eb283ca`。 | 两个官方机构托管的版本彼此也不同；均不匹配此知识的历史 SHA-256。不能因同题或共同责任机构而推定两份旧转写相同。 |
| `KB-71-HEALTH-REPORT-8CB313BB9B63` | 2024 年青年养老金调查，29 页；历史 SHA-256 `8cb313bb9b6374d583c7887a4404354c119151b36c355237fc4cf9fa4ed9de24` | [中国证券投资基金业协会研究报告列表](https://www.amac.org.cn/hyyj/hjtj/)列发布日 2025-02-10。同题 [PDF A](https://www.amac.org.cn/hyyj/hjtj/202502/P020250214625070733172.pdf) 实测 29 页，SHA-256 `384000b34b24cf1f92591751a9e25dabcdefda89eb8e656dc2b2cd3d58ab7100`；[PDF B](https://www.amac.org.cn/hyyj/hjtj/202502/P020250220556896948541.pdf) 实测 35 页，SHA-256 `1b671326fd840a24d5df3ad5b1f4c5295ce98809ae94d09e9e14393cd3cf20dd`。 | A 的页数相符但指纹不符；B 是另一版。报告前言说明调查在协会指导下由易方达投资者教育基地、腾讯集团金融消费者权益保护部和中央财经大学可持续准则研究中心合作发起；不得仅凭旧文件名把协会写成唯一作者。 |

## 处置与边界

1. 4 个知识 ID 均继续 `review / pending_review`，`last_verified_at` 不变；此次没有恢复任何一份历史原件，也没有证明逐页语义等价。
2. 2020 年两份旧转写与 44 页官方概要、2024 年养老金旧转写与 29 页官网版，可进入下一批页面/表格抽样及文字差异核对；2017 年 145/132 页差异须先查多出的页及 OCR 质量。
3. 若未来登记这些官网 PDF，应分配**新的来源编号/批次**，保留各 PDF 原名和真实 SHA-256，标明“公开发布候选版”；不得改写、覆盖或冒充已删除的历史 PDF，也不得在未经权利核验前扩大分发。
4. 四份均不因找到官网同题页而激活、改写核心正文或进入向量。FAO 历史统计也不能直接作为 2026 年当前事实或医学/营养建议。

本批未修改正式知识、SOURCE_INDEX、四大治理索引、源文件、数据库、向量、Portable、Live 或 Current。关联机器清单：`INVENTORY.json`，摘要 `a1ea2d16aa848cf31dc934e0ea06f3eee1e90c981e51df75b056de3ad4d1bb9a`。

<!-- PAISHU_META updated_at=2026-09-24T13:25:17+08:00 last_verified_at=2026-09-24T13:25:17+08:00 authority_scope=project source_hash=a1ea2d16aa848cf31dc934e0ea06f3eee1e90c981e51df75b056de3ad4d1bb9a freshness_status=current supersedes=none superseded_by=none -->
