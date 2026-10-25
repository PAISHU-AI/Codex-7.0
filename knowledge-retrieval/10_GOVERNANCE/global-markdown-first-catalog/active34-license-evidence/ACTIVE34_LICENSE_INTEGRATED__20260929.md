# 34 份现行 internal 知识：作品级许可与上游可回读性集成证据

- 核验日期：2026-09-29（Asia/Shanghai）；知识库唯一负责人：PAISHU；执行 Owner：CCO；模式：`REVIEW`；`mutation_authority=false`。
- 本批仅审 [80 份现行知识权利审计](../active80-rights/ACTIVE80_RIGHTS_INTEGRATED__20260929.md) 中整篇为 `mixed_unknown` 的 29 项及 `third_party_permission_unknown` 的 5 项。上游报告真实 SHA-256 `0e7bd92afcf3463bf4c827666ac2e87259bbe757137f503cf086f1d30f53dc9b`。本报告不作法律意见、版权侵权判断、既有 SiliconFlow 处理追认或新外部分发授权。
- 冻结全库 r22 真实 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；正式 80 份发布清单真实 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。两者在本批写后仍未漂移。

## 全量覆盖与证据入口

| 分区 | 完整 ID / 资产 | ID 集合 SHA-256（升序逐行 LF、末尾 LF） | 逐 ID / 组件报告真实 SHA-256 |
| --- | ---: | --- | --- |
| [Part 0](ACTIVE34_LICENSE_PART0__20260929.md) | 16 / 6 | `a912bd27c444dc1aff2bda12081ad6135ffd8c3d312786d19585370358d76103` | `c4b5a25deb4556e6ee039b38b6a87b75233e9e2575324dd37e326aa6cbe318d0` |
| [Part 1](ACTIVE34_LICENSE_PART1__20260929.md) | 18 / 8 | `e14922dad3976a7e1e89bff50c406cb3abb1f6ab13b98ebd53b1963fa6aa7a08` | `0ad3da81162f0a0ba8cf171c754add1ed1d79254882a53a139a7628d81d21e0a` |
| 合并 | **34 / 14** | `10c9be74af32fd543b8ba8828c1dff1d111428308e242dfc3eb9840cc2838c0e` | 与冻结 29+5 目标精确相等，无重复、缺额或额外 ID。 |

主审独立从两份逐 ID 表重算集合，并逐 ID 从现存正式 MD 真字节复算 SHA：**34/34** 与 r22 和 manifest 的当前路径/哈希/`active/internal` 一致。14 个资产中实际被这 34 项引用的 **75/75** 个 `(资产路径, source_id)` 登记实物真 SHA 与各资产局部 SOURCE_INDEX 相等；按真实哈希去重为 **71 个不同字节流**。同一作品的 PDF、转写、图片、清单或跨资产复制不能各算一份独立许可。以上是身份/字节对账，**不是**对作品权属或用途许可的验收。两分区没有读取 confidential/review 正文或向外发送本地 MD、PDF、ZIP、图片、课件。

## 第一方新证据能支持什么

| 组件组 | 新增可复核证据 | 只可使用的窄结论 | 保持未知的用途 |
| --- | --- | --- | --- |
| Part0 W3：12 个 SEC EDGAR 案例链接 | [SEC Webmaster FAQ](https://www.sec.gov/about/webmaster-frequently-asked-questions) 的 `General Questions` 明示政府创建内容与 EDGAR public filing content 可访问、再用；[SEC Website Dissemination](https://www.sec.gov/about/privacy-information) 允复制/进一步分发 sec.gov 信息、建议归因，并排除 SEC seal、logo、artwork/注册商标等边界。Part0 逐个核为 SEC 官方归档路径；8 个申报 HTML 正文直接可读，另 4 个只定位到官方索引/目录，未冒称读过正文。 | **仅对确认为 SEC-hosted public filing 的申报文本组件**，形成有限复制/再用支持；实际摘录、附图和第三方素材还要与各文档段落对齐。 | 本地整篇 PAISHU 方法、公司品牌或第三方附件、个人数据、事实当前适用性及向 SiliconFlow 处理的专门合同范围均不由 SEC 页面自动放行。 |
| Part1 C3：Forte Labs / CODE / PARA | [Forte Labs Terms of Service](https://fortelabs.com/terms-of-service/) 的 `Intellectual Property` / `Authorized Use` 保留其内容权利、服务使用不转移额外权利，并限制未经授权的自动抓取；[出版方书页](https://www.simonandschuster.com/books/Building-a-Second-Brain/Tiago-Forte/9781982167387) 仅定位作者、出版方及书目。 | 可更精确区分方法概念事实与原书、博客、课程的受保护表达，避免以公开可读推定许可。 | 本地三项知识实际借用的段落、书/网页版次、Provider 处理、改编和外部分发均未获作品级许可。 |
| Part1 C6/C1：腾讯云社区 / FDE | [社区版权协议及知识产权说明](https://cloud.tencent.com/developer/article/1006435) 第 4–5 条仅给非商业、显著署名/原链且不改写的有条件站外转载；[FDE 社区介绍](https://cloud.tencent.com/developer/article/2721424) 把报告归于腾讯研究院并标文末转载，页面现显示修改于 2026-09-24，原发布日未独立核定；[腾讯云账号协议](https://cloud.tencent.com/document/product/301/91174) 仅对其覆盖的网页/技术资料规定知识产权边界。 | 可核本地 FDE PDF p1 的腾讯研究院署名是身份线索；本地 PDF `pdfinfo` 实见 **83 页**，WAIC 汇编实见 **230 页**。FDE 网页写“全文 12 章”，本地目录 10 章及附录，字节同版关系未证。 | 社区转载规则不授权本地 83 页 PDF 的复制、第三方 Provider 处理、改编或分发；更不覆盖多家电商平台网页或 WAIC 230 页第三方汇编。 |
| Part1 C4/C5/C8：译注与 88 ZIP | [Penguin 译本书页](https://www.penguinrandomhouse.com/books/803573/tractatus-logico-philosophicus-by-ludwig-wittgenstein-translated-by-alexander-booth-introduction-by-jan-zwicky/9780241484173/) 说明原作、译者、导言可属不同贡献；本地四个 ZK SOURCE 是派生登记/方法映射，两个资产共用相同四个字节流。 | 有助于确定必须逐译本、逐 ZIP 上游版本与原作者拆查，不能用一份 PAISHU 重署名 LICENSE 或同名网上项目许可统包。 | 本地中文引文的实际译者/版本、每包原作/许可证、Provider 处理、改编、商用与对外再分发均未证。 |

其他组件沿两分区的明确 `unknown`：舒老师第三方表达、AI 变现 PDF/ZIP/23 图、课程原 PPTX/图片/字体、六板斧第三方链接、大健康旧方案，以及平台规则或演讲汇编的实际复制部分。模块 C 与六板斧 LICENSE 对 PAISHU 自作部分有局部权利主张，不能扩大到课件其他素材或第三方 Provider 许可。**34 份整篇没有一份由本轮升级为“所有用途已清权”**；此前的 29 `mixed_unknown`、5 `third_party_permission_unknown` 仍是整篇保守分类。未知不等于侵权，也不自动使既有 `active/internal` 或向量状态失效；新增对外再用判断继续 `hold`。

## 独立 provenance Finding：上游与登记 SOURCE 分层

1. **W4 桌面 PPTX 上游指纹漂移。** 已登记、真 SHA 为 `2bdf88fff1fd400597dd6bf88839119fb4e347cf3d71142c50ac45dff9c041b0` 的 `current-source-manifest.yml` 第 10–12 行指向桌面 PPTX，声明 **177,743,321 bytes / SHA `a30038766febbc7a9b19e3a69f60c4e39268e266c59ebda1bc028bfb80ccdb2f`**；Root 与分区 Agent 分别读取现时该精确文件，均得 **177,743,259 bytes / SHA `785abff131861653fc937b7701173b28ea42f251878bb1b5f458f68d9f0ae9df`**。同目录 PDF 实测 **13,769,248 bytes / SHA `a906f6f20a80654392dd4517bdc63f6a3f358412265c677832ed28a37fe36356`**，与旧 manifest PDF 行一致。两个桌面文件是 SOURCE 区外的上游引用；登记 6 SOURCE 与现行 6 MD 均未漂移。PDF 稳定不证明 PPTX 同版，也不证明版权问题或现行知识失效。路径、引用定位与文件边界见 Part0 W4；不得覆盖已登记 SOURCE 或静默刷新 `last_verified_at`。
2. **W6 三个上游 HTML 当前不可得。** 大健康登记 `claim-ledger.jsonl` SHA `f28fb9658fb2295bdb3ecb142815b8e210921fc2b238bca3b10a0760ddf8bbc7` 的第 4–5 行 `DHB-INV-001/002` 指向三个 SOURCE 区外绝对路径；Root 与分区 Agent 对这些精确路径只读检查均为不存在。三路径及各自 ID 见 Part0 W6。登记 claim-ledger 字节仍与索引一致；“现时上游不可回读”不等于“历史原件从未存在”、版权违规或正式 MD 字节漂移。

## 最小后续处置，均未执行

- W3 只在逐条确认 SEC 官方申报文件及实际借用片段后保留组件级可复用证据；公司 logo/图片、非 SEC 附件及第三方模型处理单独核。不要把 12 个 URL 或 8 个已读正文加总成整篇许可证。
- W4 由课件/文档 Owner 在只读条件下比较旧 manifest 对应版本与现时 PPTX 的结构/内容及贡献边界；如后续要登记新版本，用新的来源 ID/批次与实算 SHA，保留旧 SOURCE 和历史清单，按精确计划决定知识是否需改版。
- W6 由原材料提供者找回三份旧 HTML 或提供可识别的新来源；先核作品身份和权利范围，再核事实和使用场景。没有原件不编造历史 SHA。
- 其余权利缺口按作品而非按 34 次重复问：W1 舒老师原表达；W2 PDF/ZIP/图；W5 第三方链接；C2 WAIC 汇编/讲者；C3 Forte 书/博客；C4 译者/长文；C5/C8 88 ZIP 上游；C6 FDE PDF；C1/C7 平台页面。逐作品记录权利主体、精确版本、实际片段、被许可人、期限/地域与“内部检索 / SiliconFlow 处理 / 改编 / 对外分发”四用途。找不到明示许可便保持 `unknown`，不为凑闭环重复搜索同一模糊题名。

本批不修改正式知识、登记 SOURCE、四索引、状态、访问级别、数据库、向量、集合、Provider、Portable、Live、Current，也不申请许可或对外发布。若将来拟重发、停用、删除或改权，另经精确目标、即时前态、来源/权利、备份、A1/A2 与平台权限门；本报告无执行权。

## 写后验收

- 两分区写后 Markdown-first：80 资产、853 SOURCE、1148 正式 Markdown 版本、320 索引，`errors=[]`；知识 Skill 闭环验证 `ok=true`。既有 58 项第三方插页 review 信号与 1 项 SOURCE 访问级别差异未消失。
- 主审独立 34 ID、14 资产、75 SOURCE 关联与 71 字节流对账 0 错。Root 对 W4/W6 做独立抽核；本批未触碰原件。集成写后在线只读 G10 重新运行：`ok=true`、Finding 0、Repair Plan 0、mutation 0、`publish_records=80`，证据摘要 `sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f`；知识架构 Skill 测试 20/20。这仅验收现时治理与投影一致，**不是**本轮作品权利批准。
- 本报告仅新增本目录三份治理证据；无外部 Provider 调用或既有向量写入。所有第一方 URL 只证明上表明确的窄事实；文件指纹与权利判断分别记录。

<!-- PAISHU_META created_at=2026-09-29T15:29:24+08:00 updated_at=2026-09-29T15:30:55+08:00 last_verified_at=2026-09-29T15:30:55+08:00 authority_scope=project-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->
