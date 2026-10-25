# REVIEW658 metadata_only 四代表书目审计集成（非激活）

- 业务日：2026-09-27（Asia/Shanghai）；Owner：PAISHU；`mutation_authority=false`。只新增治理选择、A/B/C 互斥报告、本集成及四项派生 delta。Root 独占全库控制页，本批不写控制页。
- 前态真 SHA-256：控制页 `3208631ce8c16c75439de9e0f10efd078dba00ce2bdbc6d5107814e1a68d9155`；全库 r08 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；健康 r23 `91c64f73e5443bcb6409714083ee655bf834abc1faadf91a0ddb0df686f3c8ed`；家族181 r04 `464b5114834a73647cc257d7ce34240caeb555d22d9ea5eed9b93b8c8460a86c`；REVIEW658 `2c071004cb98cc0955f7caed00171d224c0ed80984a1e68dd572df45e5326a3c`；异常十项 `fba73ecc0347f157a341367293bc4609edc47a9b123a0c3f33b8be87613ffbdf`。

## 冻结与验收对象

| 输入 | 当前真 SHA-256 | 接受范围 |
|---|---|---|
| [`REVIEW658_METADATA27_NEXT4_SELECTION__20260927.md`](REVIEW658_METADATA27_NEXT4_SELECTION__20260927.md) | `c03c4a94c966d7c936781114f3f5aecb51d5ac10b8f02d42875cbfae88fc83e5` | 27 metadata_only 扣指定 4 = 23 完整 ID；逐行冻结现时 MD/SOURCE 指纹，再排旧专项、同底层和身份不足，四代表进入本轮。 |
| [`REVIEW658_METADATA27_A_MILK_BIBLIO__20260927.md`](REVIEW658_METADATA27_A_MILK_BIBLIO__20260927.md) | `51808ed082c54e925b2d71af6423d89718f4d83b15f4028e316c3b67c15ab6e0` | 1 项；历史原件/同族转写/第三方候选及版权。 |
| [`REVIEW658_METADATA27_B_SECURITIES_BIBLIO__20260927.md`](REVIEW658_METADATA27_B_SECURITIES_BIBLIO__20260927.md) | `9c101e1ec6aa4c2f406b39183cea703d10a9c0af143b0bade9b2b2d117263a8f` | 2 项；不同券商、时期、页序和原发行页缺口。 |
| [`REVIEW658_METADATA27_C_RETIREMENT_BIBLIO__20260927.md`](REVIEW658_METADATA27_C_RETIREMENT_BIBLIO__20260927.md) | `8f7c060ee6df7ffd32ee6c8bf7e5d00bfa373805236413c5b411fc4686cd0429` | 1 项；同源家族与第三方授权转载缩略版。 |
| [`REVIEW658_METADATA27_NEXT4_DELTA__20260927.json`](REVIEW658_METADATA27_NEXT4_DELTA__20260927.json) | `e44a183d64d0b90f46052f3e563205f6ce442d69254543aa30cc5928b1c80014` | 四条目标增量。r04 本体 181 条不改；投影验收时 177/177 非目标深度相等。 |

## 四项裁决

| 完整 knowledge_id | 新的有界证据 | 尚不可补成的证据 | 当前处置 |
|---|---|---|---|
| `KB-71-HEALTH-REPORT-1FB3FB25974D` | 与未选 `3B0976BBD7D2` 的现存来源转写从第 1 页起正文逐字节相同；第三方托管同题候选 PDF 实际 25 页，本地转写记 26 页。 | 两历史 PDF 原路径缺失且登记指纹不同；第三方候选未与旧版逐页/字节绑定，发行者同版原页未实读；版权声明提示需书面许可。 | `review/internal/hold`，不记第二独立版次。 |
| `KB-71-HEALTH-REPORT-3A7768B6C1DE` | 本地转写指向国海证券 2018 年中报点评，6 页转写并有第三方插页信号；与其他西王三季报告/公司披露不是同一文献。 | 官网仅入口可达，历史研报官方正文/原 PDF/实际页数及许可未得到；2018 投资判断不适用于当下。 | `review/internal/hold`。 |
| `KB-71-HEALTH-REPORT-DD396731A7FD` | 本地转写显示东北证券 2019-01-16 候选报告，36 页全 OCR，文件名称 35 页；与未选 `95F6090F5A45` 同底层候选，不计第二版。 | 官网仅入口可达，原研报不可读；第三方插页、原版页数、版权与预测底表未核。 | `review/internal/hold`。 |
| `KB-71-HEALTH-REPORT-B20EBBC49B73` | 与旧审 `EE05AA1F4B50` 的现存转写属同一底层：B20 第 2–62 页对应 EE05 第 3–63 页，61 对中 59 对去噪文本同一；[36氪 2019-12-02 的授权转载缩略版](https://www.36kr.com/p/1724765896705)确实可读。 | 红杉汇原文入口本轮不可打开；36氪是其自述获特定转载授权的缩略版，不证明旧 PDF 同版、正式原版页数、PAISHU 的再发布权或现在适用。 | `review/internal/hold`，同源不继承 EE05 的窄主张审计。 |

两个历史 PDF 同底层家族（合生元、红杉）分别只证实**现存转写谱系**；不把不同登记旧 PDF 指纹误写成相同、也不把新版网页可得误写成历史原件找回。A 的第三方 PDF 可读、C 的第三方转载页可读，均不是发行者同版原 PDF 的验收。B 两券商官网入口无可读对应研报。四项 `first_party_same_report_version_read=null`、`rights_license_confirmed=null`、`representative_claim_source_checked=null`、`current_applicability_checked=null`、`owner_accepted=null`，可正式激活 0；金融/保健主张不能因书目线索授 `usable`。

## 最小后续门与停手

1. A/B/C 各要取得发行者**本题同版**可读原页或权利人提供原 PDF/页面、可验证日期、实际页数、版本/图表页序及真实文件指纹；历史已缺原 PDF 另列，不能用现得文件覆盖其旧来源编号。
2. 对证券研报、行业预测与养老消费调查，需定位原表/样本期/分母和现时适用范围；旧报告只能作历史语境。对转写中的版权限制，需要权利人明确 PAISHU 的内部检索、再版/外发边界，第三方网页的可访问性不等于此项许可。
3. 若未来正式改写/激活，另需绑定精确知识 ID、现时 MD/SOURCE/索引前态、来源和敏感门、PAISHU Owner 接受、必要备份及平台权限；本轮既未形成该计划，也未改任一正式字段。由于 4 项仍缺同版一方原页/权利，停止等价搜索重试，不为数量转选无身份或重复家族。

集成终验：冻结 23/23 正式 MD 与 23/23 登记 SOURCE 指纹吻合；四项报告各自覆盖 1/2/1 个完整 ID、MD/SOURCE 4/4 吻合；健康 r23 的 559 MD/567 SOURCE 链接、家族 r04 的 181 MD/186 SOURCE 链接及全部五个 delta 输入报告现时真 SHA 均匹配。将 delta 仅对四目标作内存附加治理证据投影，非目标 177/177 深度相等；未把该投影写回 r04 或正式资产。全库原 658 review 状态及 80 已发布投影不因本批变化。

Markdown-first 实跑 exit 0、80 资产/782 正式 MD/853 SOURCE/320 索引、0 error；既有 `review_source_access_mismatches=1` 保持单列。知识 Skill 闭环实跑 exit 0、0 error。单次仅对 G10 命令取消终端 HTTP 代理，在线只读审计实跑 exit 0、0 Finding、0 mutation；80 发布投影 missing/enabled-extra/changed 均 0，1323 条旧 disabled extras 不误算为启用知识。

<!-- PAISHU_META created_at=2026-09-27 updated_at=2026-09-27 last_verified_at=2026-09-27 authority_scope=project-governance-evidence source_hash=sha256:e44a183d64d0b90f46052f3e563205f6ce442d69254543aa30cc5928b1c80014 freshness_status=current supersedes=none superseded_by=none -->
