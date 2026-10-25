# REVIEW658 unreadable 十二项原载体可得性与旧专项排重

- 业务日：2026-09-27（Asia/Shanghai）；Owner：PAISHU；`mutation_authority=false`。依据家族181 r04 中精确 `source_triage.identity_status=unreadable` 的 12 个完整 knowledge_id，只读核现存正式 MD、登记 SOURCE、SOURCE 所声明的原载体路径及既有专项。未读取、复制、上传或显示任何可能私密的 JPG 图像正文。
- 前态真 SHA-256：控制页 `2142a54ef4030ff74ece88b169ea18dc9ed49008eaa15792e721242251d6f199`；健康 r23 `91c64f73e5443bcb6409714083ee655bf834abc1faadf91a0ddb0df686f3c8ed`；家族181 r04 `464b5114834a73647cc257d7ce34240caeb555d22d9ea5eed9b93b8c8460a86c`；conflict3 delta `d2ca3c5ccb15ac2e9d3f41e70800f96237edb2cc0f033eaa52857080e91532be`。
- 逐 ID 机器读回见 [`REVIEW658_UNREADABLE12_AVAILABILITY__20260927.json`](REVIEW658_UNREADABLE12_AVAILABILITY__20260927.json)，现时真 SHA-256 `e5da31709afd39e97cc09125d8154468249ef9847b484a1ea99a5864a3e2ef28`。每行保存完整 ID、正式 MD 与登记 SOURCE 当前路径/真实 SHA、历史**声明**格式和 SHA、声明路径当前是否存在、是否有明确删除记录、旧专项路径及真 SHA；绝不把历史声明 SHA 当成本轮原件实算。

## 当前载体实测与不能实测的区别

| 分层 | 数量与真实信号 | 处置 |
|---|---|---|
| 登记历史 `.pdf` | 10 个完整 ID；SOURCE 中原路径今日均不存在，均有 `deleted_by_owner_after_verified_markdown_conversion` 与 `source_deleted_at` 的历史记录。今日能真实计算的是 10 份正式 MD 和 10 份登记转写 SOURCE 的 SHA，不是原 PDF。 | 原 PDF 今日真实 SHA、实际 MIME/PDF 版本、实际页数、封面/图表、版权均 `null`；历史指纹仅标 `declared`，不得用转写页标补算。 |
| 登记历史 `.jpg` | `KB-71-HEALTH-REPORT-146A899D6EF0` 与 `KB-71-HEALTH-REPORT-C8818CEF4F2A`：SOURCE 声明的两条原 JPG 路径今日均不存在，但没有 `source_availability` 或 `source_deleted_at` 删除记录。知识根内按两个精确 JPG 原文件名只找到转写/正式 MD，没有 JPG 原字节。 | 只能称“声明路径处原图缺失，去向未证”，不能写“已删除”、不能实算图像 SHA、尺寸、帧/图数、OCR 对应页或视觉内容；不把无敏感词等同于可外送。 |
| 旧逐项专项 | 12 项中 10 项已被来源、代表主张或视觉专项按完整 ID 处理，机器 JSON 将其旧报告路径/真 SHA逐行绑定；这些范围不等于整文权利/时效验收。 | 旧问题不重审、不将一个 ID 的版本结论继承给相似卡。 |
| 真正未见对应逐项来源专项 | `KB-71-HEALTH-REPORT-825C64D8AC45` 的文件名只是时间戳且无可辨发行者；`KB-71-HEALTH-REPORT-AFF988F22ECF` 标题可检但原件缺失。 | 两项只留来源恢复/权利人核对候选，不为数量做无身份的主张审计。 |

已审范围中，`146A899D6EF0` 的旧健康13-B与视觉专项均明确“单张 JPG 原图不可得、不能把同题长报告强配给图”；`C8818CEF4F2A` 的视觉专项明确通用图题与 OCR 不足以还原图表。`017020A762F3`、`0FFA94E26288`、`219E23A62A0C` 有旧独立来源审计；`30CDC71EFD8A`、`755C4B98228F`、`804CA5F0FD4D`、`B8F8A1F0FB19`、`FED023D0A9E9` 有旧有界代表主张专项。它们被计为“旧专项存在”，**不**被计为整文已经可用。

## 两个未逐项来源身份候选的安全边界

- `825C64D8AC45`：声明 PDF 原路径虽有历史删除记录，但今日无原 PDF；`file-20191030123454` 是文件名时间戳，不是发行者或正式发表日。没有可辨官方书目词与封面，无法安全锁定同版一方页面。当前 `publisher/date/actual_pages/rights=null`，需先由权利人或用户提供原载体或可核封面，不作开放网页的相似文献匹配。
- `AFF988F22ECF`：用非敏感完整题名做有限公开检索，[房天下第三方文库目录](https://fdc.fang.com/wenku/%E9%9C%80%E6%B1%82_1_17_0_0_0__download0_1.html)列同题 43 页并给出平台上架日期，另有第三方目录把近题列为演示文稿。这些是**不同第三方目录线索**，不是发行者原页，也未与登记的旧 PDF 字节、封面/页序或权利绑定；上架日期不能改写为原件出版日，目录 43 页不能记为本机实测。发行者、原版载体/页数、源日期与再用许可均 `null/hold`。

由此，12/12 原载体声明路径当前缺失，原件今日实算 SHA/实际类型/实测页或图数均为 0；但 12/12 正式 MD 和 12/12 登记 SOURCE 转写现时 SHA 可核。历史已删 PDF 与未标删除 JPG 必须分别记录。没有取得足以激活的同版第一方原件、图像版权、医疗/金融数据现时适用或 PAISHU 接受，十二项维持 `review/internal/hold`，本轮新增可激活数 0。若恢复原件，应新增来源批次并实算新文件 SHA，再核来源身份、版权/隐私、图表或页数、适用范围；不能覆盖或重命名已登记 SOURCE。

本阶段只新增上述机器台账和本说明。正式 KB、SOURCE、四索引、状态/访问级别、数据库、向量、Provider、Portable、Live、Current、删除/外发均零写。终验读回：12/12 目标正式 MD/SOURCE 现时指纹一致；健康 r23 的 559 MD/567 SOURCE 关联一致，家族 r04 的 181 记录保持原字节，非目标无派生改写。Markdown-first 实跑 exit 0，80 资产/782 正式 MD/853 SOURCE/320 索引、0 error；既有 `review_source_access_mismatches=1` 单列。知识 Skill 闭环实跑 exit 0、0 error；单次仅取消 G10 命令的终端 HTTP 代理，在线只读 G10 exit 0、0 Finding、0 mutation，80 发布投影 missing/enabled-extra/changed 均为 0，1323 条旧 disabled extras 不作当前启用知识。

<!-- PAISHU_META created_at=2026-09-27 updated_at=2026-09-27 last_verified_at=2026-09-27 authority_scope=project-governance-evidence source_hash=sha256:e5da31709afd39e97cc09125d8154468249ef9847b484a1ea99a5864a3e2ef28 freshness_status=current supersedes=none superseded_by=none -->
