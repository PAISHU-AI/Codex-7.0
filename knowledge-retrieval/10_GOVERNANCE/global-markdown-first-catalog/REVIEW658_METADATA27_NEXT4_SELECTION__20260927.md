# REVIEW658 metadata_only 27 项去重与四代表冻结选择

- 业务日：2026-09-27（Asia/Shanghai）；Owner：PAISHU；`mutation_authority=false`。本文件仅冻结只读书目核对，不批准来源下载入库、正式状态/访问修改或对外发送内部全文。
- 前态真 SHA-256：全库控制 `3208631ce8c16c75439de9e0f10efd078dba00ce2bdbc6d5107814e1a68d9155`；r08 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；健康 r23 `91c64f73e5443bcb6409714083ee655bf834abc1faadf91a0ddb0df686f3c8ed`；家族181 r04 `464b5114834a73647cc257d7ce34240caeb555d22d9ea5eed9b93b8c8460a86c`；REVIEW658 `2c071004cb98cc0955f7caed00171d224c0ed80984a1e68dd572df45e5326a3c`；异常十项 `fba73ecc0347f157a341367293bc4609edc47a9b123a0c3f33b8be87613ffbdf`。
- 27 个 `source_triage.identity_status=metadata_only` 精确 ID 中，按指令先排除 `08BCCBECF95A`（r23 已核）、`047A28960710`（AIA 旧专项）、`55300EC7432F` 和 `74E0B9706D57`（异常十项），得到下表 23。再按整个知识根旧专项/同底层排重，四个代表进入新的**书目来源查证**；这四个不是已证明独立、同版、获权或可用。

| 完整 knowledge_id | 当前正式 MD SHA-256 | 登记 SOURCE ID / SHA-256 | 本轮裁决 |
|---|---|---|---|
| `KB-71-HEALTH-REPORT-0B7AE5DE49C3` | `f31b636781095ab9c8f29e69e091609ef18d090f26138367921a1ce4066eaff9` | `SRC-20260917-001-0177` `c6d3d08056e292fb8677ee5aee93397de9a438a43fa415d5c3c9bfdffff8ea13` | 旧 Batch41 逐项来源检索 |
| `KB-71-HEALTH-REPORT-0F639F7487B8` | `e8e568a9c9365d2020424dde7150f18065f436b45ba45ff884f58ac383c65216` | `SRC-20260917-001-0448` `770f07341ec6e563a28132eb4970e012a82050fbee4b148072ded5a8bb8c704f` | 旧 Wave36-C 一方专项 |
| `KB-71-HEALTH-REPORT-17176CC5AAD6` | `846418d95092c0b6788767c4d50ec7fa90f09a787c7d9dd9f0ce3ee0a54c331b` | `SRC-20260917-001-0174` `7b95f119da80ccb176fff9f21bff00acdff69e737655a738d69949371e2dbfb4` | 旧 Wave18-A 一方专项 |
| `KB-71-HEALTH-REPORT-1FB3FB25974D` | `136e7ed4142e3e42dca90dfe8926bd1ebc1ca68e1ea364779106119b532e87de` | `SRC-20260917-001-0326` `19152b5fe625d7ef1d7cbae4b3dc4f3c8c8154991e89e274ae3e698175e31c15` | 选 A 组，仅非敏感书目；证据不足 hold |
| `KB-71-HEALTH-REPORT-2B425E930463` | `a848757dbedf66c2a0e323cdba97e4d0cae393dec48180e03b9de8f1d3353a83` | `SRC-20260917-001-0430` `d34a087852f98a2b962365629d03858b311be287ff72c6c1468ae19cb0715c6d` | PPT 模板而非可识别研究报告；版权未知 |
| `KB-71-HEALTH-REPORT-3A7768B6C1DE` | `d4c2ca904fb67875eba02601950b3f319a347cca94785150d294649ccffcb95c` | `SRC-20260917-001-0456` `a29a8a2323c524adea10f573bddf37cc5838e16270c5c5f2b230064cb752a829` | 选 B 组，仅非敏感书目；证据不足 hold |
| `KB-71-HEALTH-REPORT-3B0976BBD7D2` | `1eddeaffbed6d66202842213d0be4f5837ecbd1d99ae019be037a8aa1265b74a` | `SRC-20260917-001-0320` `2bbf52d44fcc5671da94f854a95a15a9264daf2f6ed8cf2ee6cbf66c3c219fad` | 与 A 组 1FB 转写前段高度相同；同族不另计 |
| `KB-71-HEALTH-REPORT-410F13B7A1E0` | `8e4fa4b53039c69b010d9b4c50d0eea6cf73f956f730cafde1cc8b33057552fb` | `SRC-20260917-001-0114` `488946a13874f8dc3369b07357c43c811ddf3251f3c3f901a830d8023cf46828` | 旧 CITIC/字损专项，封面仍需另核 |
| `KB-71-HEALTH-REPORT-42479EF873C9` | `f256964b7d4e813e4872b10ef3e3b9d4650656dfc5d972aea26c4c711fb6573c` | `SRC-20260917-001-0290` `51f22dc75d3ef20b88b971e81434eb119164da460cfbfc5b61812369fadb57b6` | 通用题名，发行者/版次不足 |
| `KB-71-HEALTH-REPORT-476E33C299B4` | `330d3d16f1ba14745c98961f33d2262b1efa86b7c053eadfc9e90f78eee5c803` | `SRC-20260917-001-0335` `6b8fd6603f9403d66a0b43ae2813b382c42238e2847c8dc1f624e4a916f03fdc` | 旧 13-C 一方专项 |
| `KB-71-HEALTH-REPORT-53809FA2D9D3` | `e5ead9d15f75a771927a714bf4da6d788e89d5f553e15c07f3bbcf0079d134d2` | `SRC-20260917-001-0325` `df02f47c2345ed0e441970169a908554531401ac15fb5cd5b224d5b87d2a3349` | 与已做窄主张审的 28AE 同题家族；不重复计独立版次 |
| `KB-71-HEALTH-REPORT-5C4D5D332B14` | `dcf68b27e89f910122eb3058911aa5aa8ba9505fcaac844250f9ae663cad630d` | `SRC-20260917-001-0032` `59ad77aaf68949b58674bee4c92b7ef66c1e0d7f949d004f27fa066d900897d2` | 旧 Batch42 逐项来源专项 |
| `KB-71-HEALTH-REPORT-787225785864` | `88c1d9eb9fbddd5a93fb6598544e4600883880a3e9a881bddeba9749c3740d11` | `SRC-20260917-001-0100` `2d7895e4e7f2dbff4e4ef45bb30d0fe5c2d6bfb324f86a5323c3c402fabe0c93` | 通用题名，与 A9 近题，发行者不明 |
| `KB-71-HEALTH-REPORT-7E808BC017EA` | `b0444193dc0546c30b962cb6457b9337af98cc6a534a3a6562c38971f72cb862` | `SRC-20260917-001-0291` `0c667771ff1e15dbe8c7cfe65a7029b475004c378d62f20c8868f319ffd8b599` | 通用题名，发行者/版次不足 |
| `KB-71-HEALTH-REPORT-80AC6BA5BE7C` | `d2d250f604929362416f6308aaaee084c0be43a2902874c7515e3a4e6bd137f3` | `SRC-20260917-001-0393` `ac066301bb464bebd2e3e455c5839ff49f827268e380bd91d0ad6f6a9a22bfaa` | 泛标题，发行者/版次不足 |
| `KB-71-HEALTH-REPORT-95F6090F5A45` | `1776eace392cec1bb0baabf0fe85ca518490b154605bc478b50087304304b7df` | `SRC-20260917-001-0520` `0c68e2796a0edbf1a7b90051873f44f869c017ee37241e3a303c4816bf02ab0a` | 与 B 组 DD 同报告候选，仅留一代表 |
| `KB-71-HEALTH-REPORT-A9DE03765701` | `e864245b2471e8bf9044abe2bdc93dd421090da852e0b515841bb769b4723a08` | `SRC-20260917-001-0099` `0478d51485c5bc7ac16acd41c28f9cbcdce0d73eb4f99b95911d7089cfcb3b92` | 与 787 近题，发行者不明 |
| `KB-71-HEALTH-REPORT-B20EBBC49B73` | `69a0c695262116ace7ad048b326af39a4fbce467af32229bb31ad996c9783522` | `SRC-20260917-001-0427` `1110b6288898b8d6476ce3802f06f3a935f84d41ac46629498eed49b4393e0d8` | 选 C 组，仅非敏感书目；证据不足 hold |
| `KB-71-HEALTH-REPORT-C9B2498AFB14` | `8087cd668d0dce3ca339c1a603d889ec0a17bacaa7003d3f9569eb0887cc3b59` | `SRC-20260917-001-0051` `460aebc6a6a4e7bbcd5a8cadb68e8e15c81161b45e40d918097f251c92827859` | AIA2021 同底层家族且 047 旧专项已有一方版次；不继承 |
| `KB-71-HEALTH-REPORT-DD396731A7FD` | `b1142c0b865226cfdf613f80b79813d592d9e72c77a40823712542cc1eeb9898` | `SRC-20260917-001-0150` `583d8a8c1b510c87b6d5a41e2b0b851ab8f2394e83e5bc25e022dcccf44fc066` | 选 B 组，仅非敏感书目；证据不足 hold |
| `KB-71-HEALTH-REPORT-EA7B6E37CD32` | `b4c00a775333d818c3889451b468d492c8598a59c3a9a93d1bec141fdf504236` | `SRC-20260917-001-0024` `4c9b24f67e9bbd5aeb9bd9dd8217a40d3b2a4538f1c11a88c8c128de28e887af` | 与已做窄主张审的 A465 同题家族；不重复计 |
| `KB-71-HEALTH-REPORT-F055F1976B4B` | `694eaf2066d7d42b89da3f11caad70fc084929ca3130fc48a5929a1e9f600be7` | `SRC-20260917-001-0153` `854d265f272824479d100b9d53a88ba78605b916d9915758767a4da6f989cfa1` | 与已做窄主张审的 9846 同题家族；不重复计 |
| `KB-71-HEALTH-REPORT-FBEC8FFAEA32` | `ab19e5747393b1ef086d4af5ca77ef91f0c84328ec75f5861d65ef880d45ac1d` | `SRC-20260917-001-0288` `fd4b005c651ce305f65fc7f4f7812ce06e47151ad6ec708389fd1b6e68cedd07` | 通用题名，发行者/版次不足 |

## 四个代表的精确文件写面

- A 组 `KB-71-HEALTH-REPORT-1FB3FB25974D`：MD `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/合生元-奶粉保健品行业趋势向好-静待绩加速释放-1fb3fb25974d-270283dcc9f0__20260917.md`；SOURCE `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/合生元-奶粉保健品行业趋势向好-静待绩加速释放-1fb3fb25974d.md`。只读实算上表 SHA；历史 PDF 缺失状态与当前新来源可得分列。报告只能新增各组独占文件，CIO 独占后续集成；不得改上述正式文件。
- B 组 `KB-71-HEALTH-REPORT-3A7768B6C1DE`：MD `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/西王食品-000639-收入增速环比回升-保健品受益成本下降-中报点评-3a7768b6c1de-153f8a949a18__20260917.md`；SOURCE `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/西王食品-000639-收入增速环比回升-保健品受益成本下降-中报点评-3a7768b6c1de.md`。只读实算上表 SHA；历史 PDF 缺失状态与当前新来源可得分列。报告只能新增各组独占文件，CIO 独占后续集成；不得改上述正式文件。
- C 组 `KB-71-HEALTH-REPORT-B20EBBC49B73`：MD `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/红杉中国-2019年中国城市养老消费洞察报告-附下载-b20ebbc49b73-165fbf315fbe__20260917.md`；SOURCE `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/红杉中国-2019年中国城市养老消费洞察报告-附下载-b20ebbc49b73.md`。只读实算上表 SHA；历史 PDF 缺失状态与当前新来源可得分列。报告只能新增各组独占文件，CIO 独占后续集成；不得改上述正式文件。
- B 组 `KB-71-HEALTH-REPORT-DD396731A7FD`：MD `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/保健品行业深度-千亿市场-潜力无限-食品饮料行业-20190116-东北证券-35页-dd396731a7fd-31cad903d7b6__20260917.md`；SOURCE `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/保健品行业深度-千亿市场-潜力无限-食品饮料行业-20190116-东北证券-35页-dd396731a7fd.md`。只读实算上表 SHA；历史 PDF 缺失状态与当前新来源可得分列。报告只能新增各组独占文件，CIO 独占后续集成；不得改上述正式文件。

## 停手与验收

- 网站查询只用非敏感公开书目词；检索摘要不算原页，须读到发行者第一方实际页面/版本/页数/权利才记相应字段。证券投资/医疗保健类即使书目身份匹配，也不授 `usable`。无第一方可读页面或权利边界保持 `null/hold`。
- 旧 PDF 缺失不能被搜索到的新版自动替代；当前 SOURCE 指纹只证明转写字节，不能证明旧 PDF 原字节、引用主张或商业使用许可。
- 所有正式 KB/SOURCE/四索引/status/access/数据库/向量/Provider/Portable/Live/Current 均零写；首验失败由 CIO Primary 修复，旧报告不覆盖。

<!-- PAISHU_META created_at=2026-09-27 updated_at=2026-09-27 last_verified_at=2026-09-27 authority_scope=project-governance-evidence source_hash=sha256:464b5114834a73647cc257d7ce34240caeb555d22d9ea5eed9b93b8c8460a86c freshness_status=current supersedes=none superseded_by=none -->

