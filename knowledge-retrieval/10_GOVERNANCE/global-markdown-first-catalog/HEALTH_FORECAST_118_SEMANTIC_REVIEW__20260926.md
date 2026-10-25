# 健康报告 118 项历史年份预测/目标语境：本地语义审阅

- 日期：2026-09-26（Asia/Shanghai）；唯一知识库负责人：PAISHU；`mutation_authority=false`。
- 输入一：[194 项机器队列](HEALTH_FORECAST_194_TEMPORAL_QUEUE__20260926.json)，实算 SHA-256 `a40db46ff911c7834c3cdd7a95214c0d53fc35de6a752fd5896a31f878cf66a5`。
- 输入二：[99 项“到/至”语义排误报](HEALTH_RANGE_99_SEMANTIC_DISPOSITION__20260926.md)，实算 SHA-256 `5eda015d55a1e2924af9b998a281a3dbb72d9612c072b18a6b46f8e41dcff7e3`。
- 精确目标：队列 `explicit_` 95 项，加上 99 项报告中 `possible_forecast_or_target` 23 项；两组交集 0，共 118 个唯一当前 ID。前 95 项沿队列顺序，后 23 项沿上游报告顺序。逐 ID 核当前正式 Markdown 的真实 SHA-256、代表行号及 r08 的 ID/路径/指纹。
- 判读只覆盖队列记录的**代表信号行及必要邻近语境**。`historical_forecast` 是报告当时的预测/判断；`policy_or_business_target` 是政策、项目或业务拟达目标/安排；`observed_historical_result_or_false_positive` 是代表词面为历史回顾、统计术语、目录/引文标题等，**并未核实数字真实性**；`ambiguous_extraction` 是转写、表格或跨栏损伤使该语境难以可靠解读。

## 逐 ID 语义矩阵

| knowledge_id | 当前 MD SHA-256 | 代表行 | 上游信号 | 互斥判读类别 | 简短理由 | 下一核查 |
| --- | --- | ---: | --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-00D0D3324467` | `152e0b447400a416400ea885c29b5621577ff8006d8e2159d2b6d426ea745668` | 2834 | `explicit_` | `historical_forecast` | 2021—2050劳动年龄人口预测图 | 核图表口径 |
| `KB-71-HEALTH-REPORT-04E31FC3D018` | `bdcd1b5833660369f59373f739678cf27d7dc17a036fc9c6913b5e90c7d108a1` | 172 | `explicit_` | `historical_forecast` | 预计2022功能食品规模 | 核后验实绩 |
| `KB-71-HEALTH-REPORT-06E658DF3FCD` | `4041791827e1a82ef526cb6c687b84ca26fa7c608f88c3ee3b67c6bc7f566919` | 95 | `explicit_` | `policy_or_business_target` | 健康中国2030预期寿命政策目标 | 核正式政策及完成度 |
| `KB-71-HEALTH-REPORT-073BC7E2B200` | `226f7d6eab48672d66ad94145b7d0bc5e896abcd9fcc8fccb05019bc20222ff3` | 337 | `explicit_` | `observed_historical_result_or_false_positive` | “预期寿命”是术语，2010后为公布值 | 核当时统计口径 |
| `KB-71-HEALTH-REPORT-074FD6402746` | `c3240e701df4975057362f511c361492898ba882d622620b3bd223938bac2b2a` | 654 | `explicit_` | `policy_or_business_target` | 法规预告2021生效 | 核法令最终版本 |
| `KB-71-HEALTH-REPORT-08BCCBECF95A` | `3374e3855d15c3d71361c1533abaaba8408612300f40101850068d1f322914bd` | 657 | `explicit_` | `historical_forecast` | 预计2022康复费用及市场规模 | 核后验实绩 |
| `KB-71-HEALTH-REPORT-0BC1709E8F3A` | `a949da8940f4a78f409574568bd3d06d00749a6e5505b7450385f62180a6020f` | 2184 | `explicit_` | `policy_or_business_target` | 养老社区预计2015投入使用 | 核项目实际投用 |
| `KB-71-HEALTH-REPORT-0BC5298DBBEA` | `5e0b45ab15813d6b02913b1b559e710f97471047570494c2c947257cc1c9b518` | 328 | `explicit_` | `historical_forecast` | 预计2022动物疫苗市场规模 | 核后验实绩 |
| `KB-71-HEALTH-REPORT-0BE5052A9B5F` | `3c560e0aa271f41233ed1f672eb8d99f96460c193e036a24cff0a1004956c4db` | 4287 | `explicit_` | `ambiguous_extraction` | 模型估计值与双列转写混排 | 核可靠表格，不当实测 |
| `KB-71-HEALTH-REPORT-0C4725DEA3F4` | `78fd47627384a905a109b064faa4dfe202452a801141dc99dcfff3487a2bad60` | 1663 | `explicit_` | `policy_or_business_target` | 创新药预计2020—2021上市 | 核审批上市事实 |
| `KB-71-HEALTH-REPORT-12D974ECB08B` | `833875434c855440eef46a9fe9eb9f01fc3d341fd1cb4ce6b1136c8c71b17082` | 1137 | `explicit_` | `policy_or_business_target` | 产品预计2019上市及停产 | 核企业公告 |
| `KB-71-HEALTH-REPORT-17176CC5AAD6` | `846418d95092c0b6788767c4d50ec7fa90f09a787c7d9dd9f0ce3ee0a54c331b` | 774 | `explicit_` | `historical_forecast` | 2006报告的2010—2050预测图 | 核图表预测值 |
| `KB-71-HEALTH-REPORT-18A7221A0DFF` | `bc24a65256b81c98445478fabac89210e8c5d584338e28194a570ae0331e71e0` | 761 | `explicit_` | `historical_forecast` | 2006报告的2010—2050预测图 | 核图表预测值 |
| `KB-71-HEALTH-REPORT-21A89477CB99` | `c1c8c939c7d57dae22a0a13bd2caddfc62f9224293c7ea97e4958a144af575b0` | 131 | `explicit_` | `historical_forecast` | 2019标题有望转型是当时观点 | 仅按历史观点引用 |
| `KB-71-HEALTH-REPORT-24E59CF38171` | `38548bcedbbfe29bc2db31a3dede3dd9c5976034aff8b10ca8cabda8ec71ad4d` | 356 | `explicit_` | `historical_forecast` | 预测2020消费力占比 | 核后验实绩 |
| `KB-71-HEALTH-REPORT-2571A407DF4B` | `3287ae3744d082d49b152a24ae49d8a1e64ce8350b8982be3003def3d18c9eb9` | 459 | `explicit_` | `historical_forecast` | 世界银行预测2015寿命假设 | 核当期模型与数据 |
| `KB-71-HEALTH-REPORT-2A0DDCAAF699` | `ebf42d4570c1fa9734f8b778ceda927635c7718892ce86b084bf06405d5e9b3b` | 156 | `explicit_` | `historical_forecast` | 预计2010及2020医药市场位次 | 核后验排名 |
| `KB-71-HEALTH-REPORT-33EDA56CA7CA` | `dec9d81244d505a7aed5113b47e210dd6c17f96d09b483796af9648a0e0d8079` | 363 | `explicit_` | `historical_forecast` | 预计2023保健品市场规模 | 核后验实绩 |
| `KB-71-HEALTH-REPORT-3BF47F493397` | `10c38cc720210713f1ee5bff23ba465c554353f499ff6356b012ce7101cdd923` | 747 | `explicit_` | `policy_or_business_target` | 药品预计2019上市 | 核监管上市事实 |
| `KB-71-HEALTH-REPORT-3FD961ED377D` | `927b3b8aa77a4943ddae051b6dc6e3882b76bd5d94f9729f83204426cf1dc6dd` | 444 | `explicit_` | `historical_forecast` | 预计2023老龄人口占比门槛 | 核后验统计 |
| `KB-71-HEALTH-REPORT-41D22186B53A` | `0a30a145af0f63d41680df3771660e9f53e236afcd4a703af0797d759ce74fa6` | 747 | `explicit_` | `policy_or_business_target` | 药品预计2019上市 | 核监管上市事实 |
| `KB-71-HEALTH-REPORT-42479EF873C9` | `f256964b7d4e813e4872b10ef3e3b9d4650656dfc5d972aea26c4c711fb6573c` | 205 | `explicit_` | `historical_forecast` | 预计2010及2020医药市场位次 | 核后验排名 |
| `KB-71-HEALTH-REPORT-43C4C2B01D13` | `2abca8753dec1245bf765ac7c267ebfd92461e752872ddf367fe9c819352b023` | 503 | `explicit_` | `policy_or_business_target` | 企业宣布2018调价安排，文字有噪声 | 核公告与执行价 |
| `KB-71-HEALTH-REPORT-4798E4272FF3` | `1a4bf5a595b9355e21a1584dd46a9783c039dd18807632bc895a563e7c8ce23f` | 285 | `explicit_` | `observed_historical_result_or_false_positive` | “预期寿命”属术语，2020为历史值 | 核统计口径；另核2035预测 |
| `KB-71-HEALTH-REPORT-47D2F26B2E52` | `46da2094c0554f7304f12184268f6ab092bbb1e353f83d5e5dad9733a1efbaee` | 1217 | `explicit_` | `historical_forecast` | 预计2021基金自管比例超过50% | 核基金年报实绩 |
| `KB-71-HEALTH-REPORT-4DBBCDC224A1` | `3315693a26a52045f0d622d1425976634083097627974d6c59ed026aeef1d992` | 619 | `explicit_` | `historical_forecast` | 养老住宅未来需求预测章节 | 核模型假设与后验 |
| `KB-71-HEALTH-REPORT-4EFF708F5C30` | `a370e6fd951e0158527b987ae2f626fdf637b513ae73d02e21ed1039fd718f4e` | 1496 | `explicit_` | `historical_forecast` | 电商优势有望继续加强 | 仅按历史判断引用 |
| `KB-71-HEALTH-REPORT-5247ADCB112B` | `bf282a1683c4edcf7bfb60ffd526eb13330021561f4c1bc2e4031c2a8bde5044` | 100 | `explicit_` | `historical_forecast` | 预计2023/2025退休改革进度 | 核正式政策现状 |
| `KB-71-HEALTH-REPORT-5AEA96EA691E` | `6066e0b0b7c8a7707b9aee88d08724667fea7c78690dd172aa389a59893b95de` | 182 | `explicit_` | `historical_forecast` | 预计2018—2020营收与利润 | 核年报实绩 |
| `KB-71-HEALTH-REPORT-5BEC464980E2` | `a5c18363667a2241d70b624a46efbfc05a4a2c93e27adc8c01aca994c8587f53` | 190 | `explicit_` | `historical_forecast` | 预计2021保健品市场规模 | 核后验实绩 |
| `KB-71-HEALTH-REPORT-5C4D5D332B14` | `dcf68b27e89f910122eb3058911aa5aa8ba9505fcaac844250f9ae663cad630d` | 658 | `explicit_` | `historical_forecast` | 预计2022康复费用及市场规模 | 核后验实绩 |
| `KB-71-HEALTH-REPORT-5D569B218BCB` | `ad6b11d30cb6e136ba78edf87f72630aea85f45e41a55839e18000eef4d15116` | 206 | `explicit_` | `historical_forecast` | 预计2010及2020医药市场位次 | 核后验排名 |
| `KB-71-HEALTH-REPORT-5DF57703E174` | `9256d832e289cf4baaca3ad010b1bc1f955e385722f9441549e82501f36db02f` | 272 | `explicit_` | `historical_forecast` | 预计2018按摩器具市场规模 | 核后验实绩 |
| `KB-71-HEALTH-REPORT-6200B8DDE4A4` | `bf3ff99cf6f0b54d613a2b837a89564524ba86c4f42bd559d0064d9883e70882` | 454 | `explicit_` | `historical_forecast` | 有望2018下半年结束行业混乱 | 核后验，不当事实 |
| `KB-71-HEALTH-REPORT-6327A39C90BA` | `d6bfdbbdebcf53c5e062b9cf83d08de0a50f3e8f1c7c5f8e2fffbeda02abf775` | 493 | `explicit_` | `policy_or_business_target` | 峰会预定2021召开及2030政策目标 | 核举办记录与政策进度 |
| `KB-71-HEALTH-REPORT-63F4DA2C87CE` | `cdca9bafb80be535c56dd2667425fd7c2bc44d56abd4249fc1271f10cdb2d948` | 560 | `explicit_` | `historical_forecast` | 预期2019社保权益拉升 | 核年报实绩 |
| `KB-71-HEALTH-REPORT-65BC52E9022A` | `938eb3de6194dc609cb5d616b8f18c268e24774daa8b8cbb089bde3f5f6c27a1` | 189 | `explicit_` | `historical_forecast` | 预测2025进入老龄社会 | 核后验统计 |
| `KB-71-HEALTH-REPORT-670FB0DE6FC5` | `4fef124cad00fc1ec01ef15d257e2de11b294a16057cee8062f653304eb2d8b1` | 308 | `explicit_` | `policy_or_business_target` | 二期预计2011开工 | 核项目实际开工 |
| `KB-71-HEALTH-REPORT-6ECF40F23E67` | `03ba74b36a5e1a5bb64dfba550519282ee18e7d46ba37543e8ba5e8d0c7305ec` | 224 | `explicit_` | `historical_forecast` | 2018E/2019E投资预测表 | 核年报实绩 |
| `KB-71-HEALTH-REPORT-6F062F911303` | `e13466d8f8a9d163cbcd001f797a06ab24a7ed81ecb16fa9c69615a08fa702b2` | 349 | `explicit_` | `policy_or_business_target` | 项目预计2014投入使用 | 核项目交付记录 |
| `KB-71-HEALTH-REPORT-76AFA8FB05F0` | `20f89955457c86572170f977d3d9ccd7196924cc08f4d4074d05ce71aa1f28a6` | 1149 | `explicit_` | `ambiguous_extraction` | 2011预测估值表转写错乱 | 核可靠表格转写 |
| `KB-71-HEALTH-REPORT-775C81CD57D6` | `b91320b3588521bffec76c5af5638796989c9490bce252722d7461f9489caeb3` | 134 | `explicit_` | `policy_or_business_target` | 基药目录拟于2013实施 | 核正式施行日期 |
| `KB-71-HEALTH-REPORT-785E2BC61F42` | `5f4cf31d8ceea3b66b91578022d46baf78b79685a0a06c96c096bd165085c40e` | 730 | `explicit_` | `historical_forecast` | 2022报告估2026养老市场 | 核2026实绩与口径 |
| `KB-71-HEALTH-REPORT-799CF7912004` | `3e95aaae34568efbcee0bf956fa810734e7e628cd2a559fc95de6980a8781899` | 393 | `explicit_` | `observed_historical_result_or_false_positive` | 目录仅列2020预测图标题 | 定位图表正文再判 |
| `KB-71-HEALTH-REPORT-7A2DB0A12023` | `23a59d4471d76b75d9b6eb0d22dcf1951a437a9c42d6b87bf2d441c83c82fe05` | 905 | `explicit_` | `policy_or_business_target` | 券商估2016疫苗上市里程碑 | 核批准与上市事实 |
| `KB-71-HEALTH-REPORT-7B30D13F7923` | `274f1f822b2ec862ffa2f0222a1de07a3f9e54b97d237eff95dd66e2f5b83280` | 224 | `explicit_` | `historical_forecast` | 2018/19E券商估值表 | 核列名及估计值 |
| `KB-71-HEALTH-REPORT-7E808BC017EA` | `b0444193dc0546c30b962cb6457b9337af98cc6a534a3a6562c38971f72cb862` | 205 | `explicit_` | `historical_forecast` | 旧文预估2010药市排名 | 核当年实绩 |
| `KB-71-HEALTH-REPORT-825C64D8AC45` | `aca22fc4f1529c994fb61dad3bbdceb44adc62daf0fb151af4df2d0e52540213` | 436 | `explicit_` | `historical_forecast` | 2010—12保健品规模预测图 | 核实际统计与口径 |
| `KB-71-HEALTH-REPORT-83AEA1970625` | `d70bd2142212f478d9ab93404406025b12105360dd999da414875c2dddfc9c83` | 536 | `explicit_` | `policy_or_business_target` | 备案细则预计2017实施 | 核正式法规生效日 |
| `KB-71-HEALTH-REPORT-8A9C4A0B7540` | `bd76993bbf8b38d39c353a6bb329cfb6776bb9173995c84ba833f6492427c256` | 337 | `explicit_` | `policy_or_business_target` | 人参基因成果预计2011公布 | 核实际发布日期 |
| `KB-71-HEALTH-REPORT-8E68544DD724` | `bcd470690e8f891986f8c67a408c628c24c85450914a7ddc5566aab10bfbf403` | 3037 | `explicit_` | `historical_forecast` | 2017药品销售额测算表 | 核表格数值与假设 |
| `KB-71-HEALTH-REPORT-95D639EEE62F` | `d1a84b129b80c9d54ddda606d9b96d2e28f1f4b97985b3f71e0056cd801b3cd6` | 819 | `explicit_` | `ambiguous_extraction` | 预计2017药品条目表错字严重 | 核可靠表格转写 |
| `KB-71-HEALTH-REPORT-970B816F96E5` | `7f66a0d078b1275ee7e76c4cb401792a67cc8ce6ad38e57c8a23797ca83c0b89` | 760 | `explicit_` | `observed_historical_result_or_false_positive` | 仅预测研究报告引文标题 | 定位实际预测图再判 |
| `KB-71-HEALTH-REPORT-9846A7B33EDB` | `2622f473ea327f40221ac103e5da3c5e4533db4292fdc7913670104e99bc4b41` | 1525 | `explicit_` | `observed_historical_result_or_false_positive` | 超预期指2015已发生销量 | 核历史销售出处 |
| `KB-71-HEALTH-REPORT-99B52B013697` | `90231bef2c6fc65b83ebcfa4b3b58c2e3f9d97dc35097f9190f85cecb4cc23aa` | 323 | `explicit_` | `historical_forecast` | 2012失能人口外推2015 | 核2015实绩及转写数值 |
| `KB-71-HEALTH-REPORT-9D4B99965459` | `3921608a683a6d496e5bcd0eb1e6092d6ab2e203ab8484236b051dd0fefbe557` | 164 | `explicit_` | `historical_forecast` | 估2022养老市场规模 | 核统计定义与实绩 |
| `KB-71-HEALTH-REPORT-9FA323BBF710` | `2f1c6c86bf67ea3ad39df4cd375a48cd2db03339000a05bdc66856ecd8265162` | 279 | `explicit_` | `historical_forecast` | 估2023功能食品规模 | 核2023实绩及口径 |
| `KB-71-HEALTH-REPORT-A1EF7CAECE7A` | `af85a50e88914573aeac94488a5087c10ab9a1e6f22f68d627b978bf39fd380c` | 493 | `explicit_` | `policy_or_business_target` | 2020文称峰会将于2021召开 | 核会议举行事实 |
| `KB-71-HEALTH-REPORT-A4CA57CE8EF0` | `86e83ea7d7991000fbb8adfe911b2c0f82b85d7f8d9c9880f1e7ed1f1befc2c6` | 1502 | `explicit_` | `historical_forecast` | 股权划转分红情景估算 | 核假设与实际分红 |
| `KB-71-HEALTH-REPORT-A4CE91C23584` | `0e4d59acde5d2db2fd0e33a787b6c90174ceacfc4202e5261ac31b57dbd0ef3a` | 3037 | `explicit_` | `historical_forecast` | 估2020老年人口，数值疑损 | 核可靠数值与实绩 |
| `KB-71-HEALTH-REPORT-A646552F26C2` | `b154fad5d9b2d99cefd96195350746106eddbceaf43274768e10a34651fd7459` | 186 | `explicit_` | `historical_forecast` | 2018视角估2022养老规模 | 核2022实际口径 |
| `KB-71-HEALTH-REPORT-AC1743F11B55` | `2efb049c8dfe45e0fcbff4ec18c7b745665aea7c26b08e814557057e115b9ef8` | 294 | `explicit_` | `historical_forecast` | 估2023功能食品规模 | 核2023实绩及口径 |
| `KB-71-HEALTH-REPORT-AC66B1F3E63A` | `1004b153cd22a4b74adb5a068ba0026af07c081285e6281f9e723d0d490cba8e` | 631 | `explicit_` | `policy_or_business_target` | 公司宣布2018调价计划 | 核实际公告与执行价 |
| `KB-71-HEALTH-REPORT-ACB5DD7936E1` | `484e6c5572a3cadcaf39d0b36817b3f53299c094e40d3be98e205c3c411fb4ee` | 597 | `explicit_` | `historical_forecast` | 估2020互联网养老高速增长 | 核后续市场观测 |
| `KB-71-HEALTH-REPORT-ADBBCB99A91B` | `34f7ae36dfab8c3e289076143bd95ecf57b281aa1c194b1feaec42750d97adb6` | 736 | `explicit_` | `historical_forecast` | 2022报告估2026养老市场 | 核2026实绩与口径 |
| `KB-71-HEALTH-REPORT-AF8B905F4891` | `dcb07527244c026746a0c126c5e0581a028364e13fbc09ec0dc448805b48089a` | 345 | `explicit_` | `historical_forecast` | 估2023年底保健品规模 | 核2023实绩及口径 |
| `KB-71-HEALTH-REPORT-AFBEAE1117F4` | `1d25b903fcdde7c045286b7e4f321d518b8658bfe3cbca896e561ffb8dee83ca` | 187 | `explicit_` | `historical_forecast` | 旧报告估2050老龄人口峰值 | 核人口情景模型 |
| `KB-71-HEALTH-REPORT-B0095196DBE3` | `fe0c8fbf50654eae81e174a563550141d78d4243c7edbea7420feea2b5f4b2a3` | 680 | `explicit_` | `ambiguous_extraction` | 英敏特预测句跨栏断裂 | 核可靠转写与指代 |
| `KB-71-HEALTH-REPORT-B04D26485805` | `a0e4f1b1e438293c15658d17aef15b67ff86c3951023f3212c8a83e1f2299698` | 204 | `explicit_` | `historical_forecast` | 估2020保健品市场，跨栏有噪声 | 核数值转写及实绩 |
| `KB-71-HEALTH-REPORT-B463CA4875A9` | `5cc44c86993330d9c1ae3982181955be18d99ed682a820cad7eb8e144afa3d0e` | 696 | `explicit_` | `policy_or_business_target` | 预估2023银行动员注资阶段 | 核执行与账户数据 |
| `KB-71-HEALTH-REPORT-BD3C5608CBCA` | `9f7f4c56200a1d86206585cbeff53b22da6d39379740d6a23bd30d7ae8cecac2` | 3080 | `explicit_` | `ambiguous_extraction` | 2017药品销售表药名与数值破损 | 核可靠表格转写 |
| `KB-71-HEALTH-REPORT-C4FF31AB6D25` | `5d8f7e20f0c1914e77c6aa536b5b1a73a06c4dfe26a936e98174f6ff2bef03b2` | 189 | `explicit_` | `historical_forecast` | 2017视角估2030老龄人口 | 核人口模型与后续数据 |
| `KB-71-HEALTH-REPORT-C5EE805CB25F` | `0c347def320da4972bc75efefeea9c43471181b7851df78eb71978556fadd131` | 373 | `explicit_` | `policy_or_business_target` | 养老社区预计2013—14建成 | 核项目竣工记录 |
| `KB-71-HEALTH-REPORT-C6C1DEF14FEB` | `167370dea06eae4891becd4c5bc95e5eab3c4ccc8d261f69c876364db4fca724` | 562 | `explicit_` | `historical_forecast` | 旧规划预测2015休闲市场地位 | 核指标定义与实绩 |
| `KB-71-HEALTH-REPORT-C9411D450C7D` | `bd10b39060d373e09fef7f5f55fb956f053e4755230ad32a95e3bc6a4908217e` | 689 | `explicit_` | `policy_or_business_target` | 政策提出2019目录发布期限 | 核正式目录发布日期 |
| `KB-71-HEALTH-REPORT-CA061C585F1C` | `dcb3ddf3922a947de9a568f4316e757342f40aa3166f633055744ed824cbc068` | 565 | `explicit_` | `historical_forecast` | 2019零售业走势预测 | 核当年实绩 |
| `KB-71-HEALTH-REPORT-CAA1161F3556` | `7b48b1ccae25be55912f64a0e664cc29e94daa34a7b34b361ba3ff5a1c44bcc1` | 600 | `explicit_` | `historical_forecast` | 估2020互联网养老高速增长 | 核后续市场观测 |
| `KB-71-HEALTH-REPORT-CE2463E3F8CD` | `8acdbeaeefea27a663afa0e121fcdee96a95e9681e97241d5fbbe7c93768e6f7` | 491 | `explicit_` | `historical_forecast` | 图注F预测、2011—18收入预测图 | 区分E/F并核图表数值 |
| `KB-71-HEALTH-REPORT-CF2ECDEE3C9A` | `4ccec7d18f3e3d22a8fec563e95614e41a4fd4b07c652d9378caa50bc435b37d` | 384 | `explicit_` | `ambiguous_extraction` | 2022—2026增速句双栏合流且文字错乱 | 核可靠转写后再判预测值 |
| `KB-71-HEALTH-REPORT-CF3F047890E8` | `30eb16883ccad8e6ef40a60d64d528307c86c7c4bbdb9460e0bcf738bc2cc870` | 182 | `explicit_` | `historical_forecast` | 证券报告预计2018—2020营收与利润 | 核报告时点及各年实绩 |
| `KB-71-HEALTH-REPORT-D2FCDB5630B4` | `ef439b85eb60e213c2aa878a7670cac3d47b2a25b789ca735dd9992b1ae42072` | 285 | `explicit_` | `observed_historical_result_or_false_positive` | “预期寿命”是术语，2020句为历史数据 | 核人口数据库当期版 |
| `KB-71-HEALTH-REPORT-DB901956E3FC` | `a87addc04531a6056a23b52f0aaaa8e88b182699d0166c89ca87d4f9db9ac89b` | 229 | `explicit_` | `historical_forecast` | 预计2022保健品市场规模 | 核预测出处与后验 |
| `KB-71-HEALTH-REPORT-DCB9B5017419` | `7a381352e7cdfa297e3c08056e77c1adbb4ee996d61b918c103dfd4df9c50e29` | 906 | `explicit_` | `policy_or_business_target` | 十二五规划语境中的2015养老服务格局 | 核正式规划与后验 |
| `KB-71-HEALTH-REPORT-DE81DA0D036A` | `9774f8c4ca1ded80706dbc724a7406be374d758e769a4b78c487a5eab152e7f4` | 350 | `explicit_` | `observed_historical_result_or_false_positive` | “预期寿命回测”不是对2010的预测 | 核回测与统计口径 |
| `KB-71-HEALTH-REPORT-E6BAAA9C4630` | `9a2f4d16646980c9938f3447797fc9f1edfdd4c3dbdf05f8b84b62a86fa93c46` | 95 | `explicit_` | `historical_forecast` | 预计2022养老市场规模 | 核当期预测与后验 |
| `KB-71-HEALTH-REPORT-E6FF4F7B77EF` | `55cc65cdeceb98940a6fabe0f15b391c14677fbb9e80b62fd7680859fa31020f` | 272 | `explicit_` | `observed_historical_result_or_false_positive` | “预期寿命”对应2020历史数据 | 核人口数据库当期版 |
| `KB-71-HEALTH-REPORT-F055F1976B4B` | `694eaf2066d7d42b89da3f11caad70fc084929ca3130fc48a5929a1e9f600be7` | 1525 | `explicit_` | `observed_historical_result_or_false_positive` | “超预期”评价既有销量，2015为历史回顾 | 核企业当期销量 |
| `KB-71-HEALTH-REPORT-F0852435024B` | `fb0adb39fecb538cbfa76ca570506758b953e0f8e6473f4a71039269b7c7b508` | 135 | `explicit_` | `historical_forecast` | 预计2019酵母产能与市占率 | 核企业规划与后验 |
| `KB-71-HEALTH-REPORT-F30AAE4B1B90` | `fb1bbc4fece29bc0c7cac95350f3593c308fc6230d562fa48de1cab9cf06beeb` | 508 | `explicit_` | `historical_forecast` | 预测2020及2050老龄人口 | 核预测基期与后验 |
| `KB-71-HEALTH-REPORT-F396C4ADFBDA` | `c6315536f2f08064cd43cfe3173bf4441da4ca24310a72a2aa5a44dbf736324f` | 374 | `explicit_` | `policy_or_business_target` | 十二五规划表中2015市场规模目标 | 核规划原文与后验 |
| `KB-71-HEALTH-REPORT-F4FE944C7E28` | `cd456e4667d69c9840a5e371b6349f0c975f1ef12bee6cb00e576ad10c89894f` | 135 | `explicit_` | `historical_forecast` | 预计2026孕妇保健品市场规模 | 核模型与后验 |
| `KB-71-HEALTH-REPORT-F7121108C686` | `8dfe4255012cb2b9d3d6195f9891bed9ac4e031d1b8d4f9e871964c708cfb862` | 349 | `explicit_` | `policy_or_business_target` | 预计2014项目投入使用时间 | 核项目计划与投用记录 |
| `KB-71-HEALTH-REPORT-FA29DD970A41` | `82c466134fa342b844df9c873d8791b9a7492dbda1d89c8a773688a81adda9bd` | 485 | `explicit_` | `policy_or_business_target` | 公司宣布2018供货价上调安排 | 核公告与实际执行 |
| `KB-71-HEALTH-REPORT-FBD789507EB0` | `88b86a87516f781938d8a4cde164c9f5eae3aa6f5da745688f6c475c1e44b717` | 707 | `explicit_` | `historical_forecast` | 预计2023养老金账户推广第二阶段 | 核计划时点与后验 |
| `KB-71-HEALTH-REPORT-FBEC8FFAEA32` | `ab19e5747393b1ef086d4af5ca77ef91f0c84328ec75f5861d65ef880d45ac1d` | 156 | `explicit_` | `historical_forecast` | 预计2010及2020药品市场排名 | 核当期预测与后验 |
| `KB-71-HEALTH-REPORT-202593FDB7B8` | `58a9ec63b89b1ea92406bd2f014083cecb1848383190ed90ac0504524820eaeb` | 362 | `range_possible` | `historical_forecast` | 2021基数后预计2025及2030养老金规模 | 核基数、预测与后验 |
| `KB-71-HEALTH-REPORT-49C53DFFB264` | `f8055d68de05fe1350867c0694d363dbccdd8c0f7502313018697cf82b9b4b16` | 142 | `range_possible` | `policy_or_business_target` | 国务院意见中的2020养老体系建设目标 | 核正式政策与后验 |
| `KB-71-HEALTH-REPORT-51805B87200B` | `6e4fa56034f93194e4d55db64718f68e26e0ccf6a6bc4744ff770673d0ade0d5` | 195 | `range_possible` | `historical_forecast` | 2012—2016历史增长后预计2018规模 | 核预测与后验 |
| `KB-71-HEALTH-REPORT-58CB231C7174` | `bffd8363459b5647de88012ac85158f1827d1e441b544123bd3801cfbc0b7249` | 522 | `range_possible` | `historical_forecast` | 2018消费结构后邻段预判养老需求转向 | 核现时需求结构 |
| `KB-71-HEALTH-REPORT-73AE5534D5F4` | `09c7ab9105d018e7ea69b290949e1167629200e20ecbefb111c3c41b203afa28` | 339 | `range_possible` | `policy_or_business_target` | 江西措施中的2021照护与培训目标 | 核正式通知与后验 |
| `KB-71-HEALTH-REPORT-862F99365E98` | `b1097b93143ad3a138614cfb1a3327b76b1404319fa5350283358b4ca05b2541` | 688 | `range_possible` | `historical_forecast` | 2010视角预测2015及2050老龄人口 | 核预测基期与后验 |
| `KB-71-HEALTH-REPORT-887C849A14C2` | `7b5fa83f03e5c55986d8d9a4510258a0f78fe6bb8a1d2b3f701368690b1dd142` | 6788 | `range_possible` | `historical_forecast` | 1995—2000趋势外推至2010育龄人口 | 核旧预测与后验 |
| `KB-71-HEALTH-REPORT-90E6D05048D8` | `21e6fbd869e0829cbe16c524b9fa1c6389763384ec97f766777f2ef2643ef9b8` | 298 | `range_possible` | `policy_or_business_target` | 2020年底长期护理保险实施目标 | 核政策部署与后验 |
| `KB-71-HEALTH-REPORT-9E98947FE6BF` | `9f937ed7eac142532c4eb3f593ae19ffdc7d5b274c9f37f009c0ba4048df076c` | 6788 | `range_possible` | `historical_forecast` | 1995—2000趋势外推至2010育龄人口 | 核旧预测与后验 |
| `KB-71-HEALTH-REPORT-A4898BF39511` | `b8cdc3910ccb14a40f5e282096ba889bcb5a5ba84c9e6e49d420d953d039ed8b` | 351 | `range_possible` | `historical_forecast` | 2021养老金基数后预计2025及2030规模 | 核基数、预测与后验 |
| `KB-71-HEALTH-REPORT-A9FAC9056689` | `79bf5d053cca5c1842f5483cea571c5c85726626b5ad3f2d51d6b630fecbd7bc` | 198 | `range_possible` | `historical_forecast` | 预计2020及2050抚养系数 | 核预测模型与后验 |
| `KB-71-HEALTH-REPORT-B6723BCFD944` | `e396f5a71c792035a8d0112eeb4dcf914d9403a1099b6a469751202fb0615ddf` | 343 | `range_possible` | `ambiguous_extraction` | 2020 VR市场预测金额含明显转写错字 | 核可靠数字转写，暂不引数 |
| `KB-71-HEALTH-REPORT-D055824F279F` | `1bf8cc3cd561fd1fe9ae14f4af56e3ec29d09982a3c79a702964ab0f1dfe5a9e` | 862 | `range_possible` | `observed_historical_result_or_false_positive` | 2021年报回顾2017—2021布局对照 | 核企业披露与报告日期 |
| `KB-71-HEALTH-REPORT-D359ED56F71E` | `c8954d4fa19f9f49a6e64fae98c77a47a470e680cdfd5302af8f52ed5835e503` | 862 | `range_possible` | `observed_historical_result_or_false_positive` | 2021年报回顾2017—2021布局对照 | 核企业披露与报告日期 |
| `KB-71-HEALTH-REPORT-DEA062B80F05` | `95434e78a6c1a61c5c44e50d89a5e81c450e090468278aad83d3d8cb1a58e24c` | 233 | `range_possible` | `historical_forecast` | 2024产业规模预测与2021基数并列 | 核统计出处与后验 |
| `KB-71-HEALTH-REPORT-E143EE97E1AB` | `2cb0e505e6138f8c6cff2c6c7c00c2b0bcb2042f7507dc64f536f8887817e837` | 297 | `range_possible` | `policy_or_business_target` | 商业计划书预计2019市占率与用户数 | 核计划与后验 |
| `KB-71-HEALTH-REPORT-E20D804D4556` | `d0a26c7702cbaa06dcc18e3b8bdf10474aa35157987f718e7fee1732d3d70e81` | 214 | `range_possible` | `historical_forecast` | 预计2020及2050抚养系数 | 核预测模型与后验 |
| `KB-71-HEALTH-REPORT-E2ECB59C5EC4` | `5675a9e705f04722e5384b834eefb2c5da98073e651aaafa2b7d2117afa574c4` | 139 | `range_possible` | `ambiguous_extraction` | 人口预测句双栏合流且远期比例有错字 | 核可靠转写，不猜远期数值 |
| `KB-71-HEALTH-REPORT-E6B49190D571` | `159b62e8a9225230c650435c8441f20766e612d946d3daebde2b920da07aaf69` | 933 | `range_possible` | `historical_forecast` | 预计2020养老产业市场规模 | 核当期预测与后验 |
| `KB-71-HEALTH-REPORT-E8D7355F4C50` | `80fbf97828ea20895d15658b202ca8aba2df01861282dad59e2f6d6820a0d25e` | 469 | `range_possible` | `historical_forecast` | 2020历史统计后预计2030老龄人口 | 分离统计与预测并核后验 |
| `KB-71-HEALTH-REPORT-F493DE88FB31` | `071a126e43bcb0dab7d4c4345e49b89f8c131054a5bed8abf9c999b1b5ba67c2` | 605 | `range_possible` | `policy_or_business_target` | 医改提出2017药占比阈值目标 | 核正式政策与后验 |
| `KB-71-HEALTH-REPORT-F5B70452FC8B` | `478e367a0752240c8c6748d4349d6e174f7c0455c7070b174587eecc3579e798` | 160 | `range_possible` | `historical_forecast` | 2017比较同句另预计2025进口额 | 分离已发生与预测并核后验 |
| `KB-71-HEALTH-REPORT-F815B8208B0D` | `bd48170e7ede7316c9983378b8f1fa5326c32f2631cb2374e78b93389c8bf964` | 484 | `range_possible` | `historical_forecast` | 2020历史统计后预计2030老龄人口 | 分离统计与预测并核后验 |

## 汇总与使用边界

| 语义类别 | 项数 | 处置 |
| --- | ---: | --- |
| `historical_forecast` | 70 | 保留原报告时点和预测身份；需另找后验来源才可陈述现时结果。 |
| `policy_or_business_target` | 29 | 核正式政策、公告或项目资料及执行结果；不能把目标改写为实绩。 |
| `observed_historical_result_or_false_positive` | 11 | 只从该代表词面预测队列排误报，历史统计仍需核来源与口径。 |
| `ambiguous_extraction` | 8 | 先核可靠转写/列序/图意，不从残缺字串猜数值。 |

全部 118 项继续 `review/pending_review`；本报告未审上游原版、历史数字实绩、版权与权利、2026 年适用性，也未刷新 `last_verified_at`、推断 `source_date`、激活或弃用正式知识。没有联网、寻找旧 PDF、外送正文；未修改 SOURCE、正式知识、四索引、访问级别、数据库、向量、集合、Provider、Portable、Live 或 Current。

<!-- PAISHU_META created_at=2026-09-26 updated_at=2026-09-26 last_verified_at=2026-09-26 authority_scope=project-governance-evidence source_hash=sha256:a40db46ff911c7834c3cdd7a95214c0d53fc35de6a752fd5896a31f878cf66a5 freshness_status=current supersedes=none superseded_by=none -->

