# 194 份健康报告历史年份表述：逐 ID 复核队列

- 日期：2026-09-26（Asia/Shanghai）；负责人：PAISHU；`mutation_authority=false`。
- 冻结输入：r08 台账实算 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；559/559 当前正式 MD 真 SHA 与 r08 一致。
- 严格扫描 `## 完整转换文本` 到 `## Evidence and source mapping` 之间的正文；558 份有该区，194 份命中。旧 QA 只留下文字描述和 194 的总数，未保留原表达式；此处采用可复现的 11 字符跨行窗口重建**同数候选**，不冒称旧实现逐 ID 完全相同。
- 每份只选一个代表信号位置；完整机器记录见同名 JSON。`预计/预期/预测/有望/将于` 是显式预测线索，`到/至` 可能只是普通年份范围；跨行连接也可能误配。任何命中都不证明原句是预测，更不证明预测已经实现。
- 处置：全部保持 `review/pending_review`。2010—2026 年的历史目标、预测或范围文字只能按原报告时点阅读；不得改写为现时结果、回填 `source_date` 或刷新 `last_verified_at`。

## 分型与剩余工作

| 代表信号类别 | 文档数 | 下一核查 |
| --- | ---: | --- |
| `explicit_same_line` | 81 | 逐句确认预测主体、报告时点、目标年份及结果来源。 |
| `explicit_cross_line` | 14 | 先排除跨行拼接，再核原句与目标年份。 |
| `range_connector_same_line` | 93 | 先区分日期范围/历史回顾与预测。 |
| `range_connector_cross_line` | 6 | 优先排除跨行误配与普通时间范围。 |

## 逐 ID 定位（代表信号，不是事实判断）

| `knowledge_id` | 当前 MD SHA-256 | 信号类别 | 行 | 标记/年份 | 命中数 |
| --- | --- | --- | ---: | --- | ---: |
| `KB-71-HEALTH-REPORT-00D0D3324467` | `152e0b447400a416400ea885c29b5621577ff8006d8e2159d2b6d426ea745668` | `explicit_cross_line` | 2834 | `预测`/2021 | 23 |
| `KB-71-HEALTH-REPORT-017020A762F3` | `0bbdf33fee557dd1e660409407f3edc4b9fb9aebfa9c8298e32f8f6830ecc547` | `range_connector_same_line` | 778 | `到`/2014 | 1 |
| `KB-71-HEALTH-REPORT-02E036C96BFF` | `a3656667370cd4659ac231b741acd8f3d71a4cf9f3d8d95d929f4cdae0ccac25` | `range_connector_same_line` | 346 | `至`/2011 | 1 |
| `KB-71-HEALTH-REPORT-04C3E0FAC3FD` | `80b02cd4a093460aa467ac1bb27fd8dd886a7fc557d536cfb49679a262105df9` | `range_connector_same_line` | 1471 | `至`/2013 | 1 |
| `KB-71-HEALTH-REPORT-04E31FC3D018` | `bdcd1b5833660369f59373f739678cf27d7dc17a036fc9c6913b5e90c7d108a1` | `explicit_same_line` | 172 | `预测`/2022 | 9 |
| `KB-71-HEALTH-REPORT-0513012C9EBF` | `b49619fc47c02060f26c386e02e884b237525ac5aae0a6c0f76b65dd0b7d1a88` | `range_connector_same_line` | 314 | `至`/2018 | 1 |
| `KB-71-HEALTH-REPORT-0685AEF1DC2F` | `3fe60f1f442fa2d74db1b9e7f588214acb588c36dc91527f6a329236bfd9963d` | `range_connector_same_line` | 319 | `至`/2015 | 7 |
| `KB-71-HEALTH-REPORT-06E658DF3FCD` | `4041791827e1a82ef526cb6c687b84ca26fa7c608f88c3ee3b67c6bc7f566919` | `explicit_same_line` | 95 | `预期`/2019 | 1 |
| `KB-71-HEALTH-REPORT-073BC7E2B200` | `226f7d6eab48672d66ad94145b7d0bc5e896abcd9fcc8fccb05019bc20222ff3` | `explicit_same_line` | 337 | `预期`/2010 | 12 |
| `KB-71-HEALTH-REPORT-074FD6402746` | `c3240e701df4975057362f511c361492898ba882d622620b3bd223938bac2b2a` | `explicit_same_line` | 654 | `将于`/2021 | 10 |
| `KB-71-HEALTH-REPORT-08BCCBECF95A` | `3374e3855d15c3d71361c1533abaaba8408612300f40101850068d1f322914bd` | `explicit_same_line` | 657 | `预计`/2022 | 3 |
| `KB-71-HEALTH-REPORT-0BC1709E8F3A` | `a949da8940f4a78f409574568bd3d06d00749a6e5505b7450385f62180a6020f` | `explicit_same_line` | 2184 | `预计`/2015 | 2 |
| `KB-71-HEALTH-REPORT-0BC5298DBBEA` | `5e0b45ab15813d6b02913b1b559e710f97471047570494c2c947257cc1c9b518` | `explicit_same_line` | 328 | `预计`/2022 | 1 |
| `KB-71-HEALTH-REPORT-0BE5052A9B5F` | `3c560e0aa271f41233ed1f672eb8d99f96460c193e036a24cff0a1004956c4db` | `explicit_same_line` | 4287 | `预测`/2016 | 78 |
| `KB-71-HEALTH-REPORT-0C4725DEA3F4` | `78fd47627384a905a109b064faa4dfe202452a801141dc99dcfff3487a2bad60` | `explicit_same_line` | 1663 | `将于`/2021 | 20 |
| `KB-71-HEALTH-REPORT-12615B4E43A0` | `f03a16560d63ca5f380feb7a31353fdbe02c91f1d0e7e16cbed4dc39e6382944` | `range_connector_same_line` | 767 | `至`/2019 | 1 |
| `KB-71-HEALTH-REPORT-12D974ECB08B` | `833875434c855440eef46a9fe9eb9f01fc3d341fd1cb4ce6b1136c8c71b17082` | `explicit_same_line` | 1137 | `预计`/2019 | 1 |
| `KB-71-HEALTH-REPORT-152729EB46AE` | `cbf1f621a1601f657aac51000f845fa90e1ba5ceaf290cf1a6d1c218f33d0b47` | `range_connector_same_line` | 353 | `至`/2017 | 2 |
| `KB-71-HEALTH-REPORT-15BFCCDEB38F` | `e8cd89977879e98c900135fa7d394775662fafaa1241825fdee32c1361d0fd7f` | `range_connector_cross_line` | 136 | `到`/2010 | 1 |
| `KB-71-HEALTH-REPORT-17176CC5AAD6` | `846418d95092c0b6788767c4d50ec7fa90f09a787c7d9dd9f0ce3ee0a54c331b` | `explicit_cross_line` | 774 | `预测`/2010 | 2 |
| `KB-71-HEALTH-REPORT-18A7221A0DFF` | `bc24a65256b81c98445478fabac89210e8c5d584338e28194a570ae0331e71e0` | `explicit_cross_line` | 761 | `预测`/2010 | 1 |
| `KB-71-HEALTH-REPORT-190CF04603B9` | `43348bb29aa20aaee0c0c19d6a2c918bcfcc35f076246219185f45d8cad6d692` | `range_connector_same_line` | 1413 | `至`/2020 | 2 |
| `KB-71-HEALTH-REPORT-202593FDB7B8` | `58a9ec63b89b1ea92406bd2f014083cecb1848383190ed90ac0504524820eaeb` | `range_connector_same_line` | 362 | `至`/2021 | 3 |
| `KB-71-HEALTH-REPORT-21A89477CB99` | `c1c8c939c7d57dae22a0a13bd2caddfc62f9224293c7ea97e4958a144af575b0` | `explicit_cross_line` | 131 | `有望`/2019 | 8 |
| `KB-71-HEALTH-REPORT-24E59CF38171` | `38548bcedbbfe29bc2db31a3dede3dd9c5976034aff8b10ca8cabda8ec71ad4d` | `explicit_same_line` | 356 | `预测`/2020 | 5 |
| `KB-71-HEALTH-REPORT-2571A407DF4B` | `3287ae3744d082d49b152a24ae49d8a1e64ce8350b8982be3003def3d18c9eb9` | `explicit_same_line` | 459 | `预测`/2015 | 2 |
| `KB-71-HEALTH-REPORT-2A0DDCAAF699` | `ebf42d4570c1fa9734f8b778ceda927635c7718892ce86b084bf06405d5e9b3b` | `explicit_same_line` | 156 | `预计`/2010 | 1 |
| `KB-71-HEALTH-REPORT-2A74EC676207` | `0acc6c4436d359e4c0dac20d7fd5d50de0414d139bc28b91153415302e57e2f9` | `range_connector_same_line` | 877 | `至`/2016 | 1 |
| `KB-71-HEALTH-REPORT-2EA0B634F501` | `529eeb8883dd936bcfba7da876bbb64d5e8328fe093a3a2825bd600efbf53b9e` | `range_connector_same_line` | 184 | `到`/2018 | 2 |
| `KB-71-HEALTH-REPORT-3152723209C7` | `085cc332f1005d494707467c494de290990db983c903a617485951fa08696244` | `range_connector_same_line` | 153 | `至`/2015 | 1 |
| `KB-71-HEALTH-REPORT-31D96E6583DC` | `851a270b5d4c27398db726e6e5723e78029db53060d857d8af75daf4e19d2b9f` | `range_connector_same_line` | 164 | `至`/2021 | 12 |
| `KB-71-HEALTH-REPORT-33EDA56CA7CA` | `dec9d81244d505a7aed5113b47e210dd6c17f96d09b483796af9648a0e0d8079` | `explicit_same_line` | 363 | `预计`/2023 | 2 |
| `KB-71-HEALTH-REPORT-3707FD4ADF67` | `fc8b3886ae145b220a3d0fb33af09932a79376153eb7f54e80f669678c7c741e` | `range_connector_same_line` | 204 | `至`/2018 | 3 |
| `KB-71-HEALTH-REPORT-3BF47F493397` | `10c38cc720210713f1ee5bff23ba465c554353f499ff6356b012ce7101cdd923` | `explicit_same_line` | 747 | `预计`/2019 | 10 |
| `KB-71-HEALTH-REPORT-3C2A588834BC` | `a25e828d50658af37ddb5f128d39a80747f4549520fad326821efc1f77601640` | `range_connector_same_line` | 248 | `至`/2020 | 9 |
| `KB-71-HEALTH-REPORT-3FD961ED377D` | `927b3b8aa77a4943ddae051b6dc6e3882b76bd5d94f9729f83204426cf1dc6dd` | `explicit_same_line` | 444 | `预计`/2023 | 3 |
| `KB-71-HEALTH-REPORT-41D22186B53A` | `0a30a145af0f63d41680df3771660e9f53e236afcd4a703af0797d759ce74fa6` | `explicit_same_line` | 747 | `预计`/2019 | 10 |
| `KB-71-HEALTH-REPORT-42479EF873C9` | `f256964b7d4e813e4872b10ef3e3b9d4650656dfc5d972aea26c4c711fb6573c` | `explicit_same_line` | 205 | `预计`/2010 | 1 |
| `KB-71-HEALTH-REPORT-43C4C2B01D13` | `2abca8753dec1245bf765ac7c267ebfd92461e752872ddf367fe9c819352b023` | `explicit_cross_line` | 503 | `将于`/2018 | 1 |
| `KB-71-HEALTH-REPORT-4798E4272FF3` | `1a4bf5a595b9355e21a1584dd46a9783c039dd18807632bc895a563e7c8ce23f` | `explicit_same_line` | 285 | `预期`/2020 | 24 |
| `KB-71-HEALTH-REPORT-47D2F26B2E52` | `46da2094c0554f7304f12184268f6ab092bbb1e353f83d5e5dad9733a1efbaee` | `explicit_same_line` | 1217 | `预计`/2021 | 31 |
| `KB-71-HEALTH-REPORT-49C53DFFB264` | `f8055d68de05fe1350867c0694d363dbccdd8c0f7502313018697cf82b9b4b16` | `range_connector_same_line` | 142 | `到`/2020 | 1 |
| `KB-71-HEALTH-REPORT-4DBBCDC224A1` | `3315693a26a52045f0d622d1425976634083097627974d6c59ed026aeef1d992` | `explicit_cross_line` | 619 | `预测`/2014 | 4 |
| `KB-71-HEALTH-REPORT-4EFF708F5C30` | `a370e6fd951e0158527b987ae2f626fdf637b513ae73d02e21ed1039fd718f4e` | `explicit_same_line` | 1496 | `有望`/2012 | 23 |
| `KB-71-HEALTH-REPORT-509338DCC9C3` | `59d4bcc942b0dec9d19913f77e17632ecd220ec90b181a98ca41fb553d6f844a` | `range_connector_same_line` | 443 | `至`/2023 | 1 |
| `KB-71-HEALTH-REPORT-51805B87200B` | `6e4fa56034f93194e4d55db64718f68e26e0ccf6a6bc4744ff770673d0ade0d5` | `range_connector_same_line` | 195 | `至`/2016 | 5 |
| `KB-71-HEALTH-REPORT-520A68BD3E94` | `ae13deb57b57f43d1b7fc90a9a5aa8a8e7c7569e9737a5712b04df46d4d00f98` | `range_connector_same_line` | 127 | `至`/2018 | 3 |
| `KB-71-HEALTH-REPORT-5247ADCB112B` | `bf282a1683c4edcf7bfb60ffd526eb13330021561f4c1bc2e4031c2a8bde5044` | `explicit_same_line` | 100 | `有望`/2025 | 2 |
| `KB-71-HEALTH-REPORT-58CB231C7174` | `bffd8363459b5647de88012ac85158f1827d1e441b544123bd3801cfbc0b7249` | `range_connector_same_line` | 522 | `至`/2018 | 3 |
| `KB-71-HEALTH-REPORT-5AEA96EA691E` | `6066e0b0b7c8a7707b9aee88d08724667fea7c78690dd172aa389a59893b95de` | `explicit_same_line` | 182 | `预计`/2020 | 1 |
| `KB-71-HEALTH-REPORT-5BEC464980E2` | `a5c18363667a2241d70b624a46efbfc05a4a2c93e27adc8c01aca994c8587f53` | `explicit_same_line` | 190 | `预计`/2021 | 7 |
| `KB-71-HEALTH-REPORT-5C4D5D332B14` | `dcf68b27e89f910122eb3058911aa5aa8ba9505fcaac844250f9ae663cad630d` | `explicit_same_line` | 658 | `预计`/2022 | 3 |
| `KB-71-HEALTH-REPORT-5D569B218BCB` | `ad6b11d30cb6e136ba78edf87f72630aea85f45e41a55839e18000eef4d15116` | `explicit_same_line` | 206 | `预计`/2010 | 2 |
| `KB-71-HEALTH-REPORT-5DF57703E174` | `9256d832e289cf4baaca3ad010b1bc1f955e385722f9441549e82501f36db02f` | `explicit_same_line` | 272 | `预计`/2018 | 3 |
| `KB-71-HEALTH-REPORT-5EF4F7EBA94C` | `4ee076db7d93f6399aa18e45d032f2c1de89f6ce14c37ca61fbc1881fff46cd2` | `range_connector_same_line` | 547 | `到`/2015 | 1 |
| `KB-71-HEALTH-REPORT-6200B8DDE4A4` | `bf3ff99cf6f0b54d613a2b837a89564524ba86c4f42bd559d0064d9883e70882` | `explicit_same_line` | 454 | `有望`/2018 | 6 |
| `KB-71-HEALTH-REPORT-6327A39C90BA` | `d6bfdbbdebcf53c5e062b9cf83d08de0a50f3e8f1c7c5f8e2fffbeda02abf775` | `explicit_same_line` | 493 | `将于`/2021 | 21 |
| `KB-71-HEALTH-REPORT-636CF4D68D40` | `a3958163f53da1574f2b4a7f6000beb50aaad46d93df8f0d83e45872bad0874e` | `range_connector_same_line` | 393 | `到`/2014 | 1 |
| `KB-71-HEALTH-REPORT-63F4DA2C87CE` | `cdca9bafb80be535c56dd2667425fd7c2bc44d56abd4249fc1271f10cdb2d948` | `explicit_same_line` | 560 | `预期`/2019 | 31 |
| `KB-71-HEALTH-REPORT-65BC52E9022A` | `938eb3de6194dc609cb5d616b8f18c268e24774daa8b8cbb089bde3f5f6c27a1` | `explicit_same_line` | 189 | `预测`/2025 | 9 |
| `KB-71-HEALTH-REPORT-670FB0DE6FC5` | `4fef124cad00fc1ec01ef15d257e2de11b294a16057cee8062f653304eb2d8b1` | `explicit_same_line` | 308 | `预计`/2011 | 1 |
| `KB-71-HEALTH-REPORT-6BB8A839CDC5` | `16fa2cf6899b9f55d4a2231739576ee0dee5b144738c1e0cb9fd40819ea301eb` | `range_connector_same_line` | 206 | `到`/2016 | 4 |
| `KB-71-HEALTH-REPORT-6E695963FF6A` | `3990358871ef434cb2adfdcaafcbf59d2e73484c6cc366f67923c78ff341fc0b` | `range_connector_same_line` | 1210 | `至`/2018 | 1 |
| `KB-71-HEALTH-REPORT-6ECF40F23E67` | `03ba74b36a5e1a5bb64dfba550519282ee18e7d46ba37543e8ba5e8d0c7305ec` | `explicit_same_line` | 224 | `预测`/2018 | 4 |
| `KB-71-HEALTH-REPORT-6F062F911303` | `e13466d8f8a9d163cbcd001f797a06ab24a7ed81ecb16fa9c69615a08fa702b2` | `explicit_same_line` | 349 | `预计`/2014 | 3 |
| `KB-71-HEALTH-REPORT-6F5DD5F8A1AE` | `93a3074c6db8d0d7a0e627f7188194a17ef1718acaf1561750af115c9f267f7a` | `range_connector_same_line` | 315 | `至`/2015 | 11 |
| `KB-71-HEALTH-REPORT-70EA714B9AA2` | `ec690f7ce1bae4f469c7328569a20beefd8a3cad47d6330b4a5f0f75ab659fed` | `range_connector_same_line` | 493 | `至`/2023 | 3 |
| `KB-71-HEALTH-REPORT-73AE5534D5F4` | `09c7ab9105d018e7ea69b290949e1167629200e20ecbefb111c3c41b203afa28` | `range_connector_same_line` | 339 | `到`/2021 | 3 |
| `KB-71-HEALTH-REPORT-769544E7ABC9` | `95c59881810bb83649dc6e3483840307576d465cc34f1fb5ffb9ff1a0b03d7c8` | `range_connector_same_line` | 346 | `至`/2011 | 1 |
| `KB-71-HEALTH-REPORT-76AFA8FB05F0` | `20f89955457c86572170f977d3d9ccd7196924cc08f4d4074d05ce71aa1f28a6` | `explicit_same_line` | 1149 | `预测`/2011 | 1 |
| `KB-71-HEALTH-REPORT-76E4FAAC7A72` | `4a81471c6717f74bddafe910f913edc95c22b74e26e5bd264fe3dd85ec639bc5` | `range_connector_same_line` | 892 | `至`/2015 | 1 |
| `KB-71-HEALTH-REPORT-775C81CD57D6` | `b91320b3588521bffec76c5af5638796989c9490bce252722d7461f9489caeb3` | `explicit_same_line` | 134 | `将于`/2013 | 1 |
| `KB-71-HEALTH-REPORT-7768570A3B66` | `a69e2c86257343eb951267a69247aeb67c42fc61aa6fabd0eb10e9433b9c800c` | `range_connector_same_line` | 861 | `至`/2016 | 4 |
| `KB-71-HEALTH-REPORT-785E2BC61F42` | `5f4cf31d8ceea3b66b91578022d46baf78b79685a0a06c96c096bd165085c40e` | `explicit_same_line` | 730 | `预计`/2026 | 5 |
| `KB-71-HEALTH-REPORT-799CF7912004` | `3e95aaae34568efbcee0bf956fa810734e7e628cd2a559fc95de6980a8781899` | `explicit_same_line` | 393 | `预测`/2020 | 5 |
| `KB-71-HEALTH-REPORT-7A2DB0A12023` | `23a59d4471d76b75d9b6eb0d22dcf1951a437a9c42d6b87bf2d441c83c82fe05` | `explicit_same_line` | 905 | `预计`/2016 | 2 |
| `KB-71-HEALTH-REPORT-7B30D13F7923` | `274f1f822b2ec862ffa2f0222a1de07a3f9e54b97d237eff95dd66e2f5b83280` | `explicit_same_line` | 224 | `预测`/2018 | 4 |
| `KB-71-HEALTH-REPORT-7E808BC017EA` | `b0444193dc0546c30b962cb6457b9337af98cc6a534a3a6562c38971f72cb862` | `explicit_same_line` | 205 | `预计`/2010 | 1 |
| `KB-71-HEALTH-REPORT-80AC6BA5BE7C` | `d2d250f604929362416f6308aaaee084c0be43a2902874c7515e3a4e6bd137f3` | `range_connector_same_line` | 319 | `至`/2015 | 7 |
| `KB-71-HEALTH-REPORT-825C64D8AC45` | `aca22fc4f1529c994fb61dad3bbdceb44adc62daf0fb151af4df2d0e52540213` | `explicit_cross_line` | 436 | `预测`/2012 | 1 |
| `KB-71-HEALTH-REPORT-83AEA1970625` | `d70bd2142212f478d9ab93404406025b12105360dd999da414875c2dddfc9c83` | `explicit_cross_line` | 536 | `预计`/2017 | 3 |
| `KB-71-HEALTH-REPORT-83D024A7FA19` | `1d0291cb04535349012e1e841ff1494b0a0e39f35dddb01f304eeff7413c84cb` | `range_connector_same_line` | 642 | `至`/2023 | 9 |
| `KB-71-HEALTH-REPORT-862F99365E98` | `b1097b93143ad3a138614cfb1a3327b76b1404319fa5350283358b4ca05b2541` | `range_connector_same_line` | 688 | `到`/2015 | 1 |
| `KB-71-HEALTH-REPORT-876D553F86DE` | `484083fca0ef1bc644b99c987d5d6c17b677620365a5410d7f0fadff5e4bbcea` | `range_connector_same_line` | 185 | `到`/2022 | 2 |
| `KB-71-HEALTH-REPORT-887C849A14C2` | `7b5fa83f03e5c55986d8d9a4510258a0f78fe6bb8a1d2b3f701368690b1dd142` | `range_connector_same_line` | 6788 | `到`/2010 | 4 |
| `KB-71-HEALTH-REPORT-8A9C4A0B7540` | `bd76993bbf8b38d39c353a6bb329cfb6776bb9173995c84ba833f6492427c256` | `explicit_same_line` | 337 | `有望`/2011 | 3 |
| `KB-71-HEALTH-REPORT-8CB313BB9B63` | `283306736465be5206065ebfd24d369fae349e8e1b17b5dd855ce570016b5ef0` | `range_connector_same_line` | 167 | `至`/2024 | 2 |
| `KB-71-HEALTH-REPORT-8DBC00FE847D` | `bd4cee34ff8b8cc8bf9a3d6a312e88e6160cc9610641a24028f939fef53c4452` | `range_connector_same_line` | 322 | `至`/2023 | 2 |
| `KB-71-HEALTH-REPORT-8E22E0B5B0C1` | `4648aca4bb4de63d278db773bef9f69c7032efa265171d374922768848706cd0` | `range_connector_same_line` | 826 | `到`/2014 | 1 |
| `KB-71-HEALTH-REPORT-8E2DEA2B68FC` | `3efea2729d93dc9ac41ab2ac108afe71e5a5e21817d4b281d850215052bd0a3b` | `range_connector_same_line` | 313 | `到`/2010 | 2 |
| `KB-71-HEALTH-REPORT-8E68544DD724` | `bcd470690e8f891986f8c67a408c628c24c85450914a7ddc5566aab10bfbf403` | `explicit_same_line` | 3037 | `预计`/2017 | 1 |
| `KB-71-HEALTH-REPORT-90E6D05048D8` | `21e6fbd869e0829cbe16c524b9fa1c6389763384ec97f766777f2ef2643ef9b8` | `range_connector_cross_line` | 298 | `到`/2020 | 2 |
| `KB-71-HEALTH-REPORT-9567B4E1CF59` | `c8a3098c8afe47f82fcdd959c1c97045b2bab0fea548d5ee368c1fcb22555778` | `range_connector_same_line` | 141 | `至`/2023 | 2 |
| `KB-71-HEALTH-REPORT-95D639EEE62F` | `d1a84b129b80c9d54ddda606d9b96d2e28f1f4b97985b3f71e0056cd801b3cd6` | `explicit_same_line` | 819 | `预计`/2017 | 8 |
| `KB-71-HEALTH-REPORT-970B816F96E5` | `7f66a0d078b1275ee7e76c4cb401792a67cc8ce6ad38e57c8a23797ca83c0b89` | `explicit_cross_line` | 760 | `预测`/2010 | 1 |
| `KB-71-HEALTH-REPORT-9846A7B33EDB` | `2622f473ea327f40221ac103e5da3c5e4533db4292fdc7913670104e99bc4b41` | `explicit_same_line` | 1525 | `预期`/2015 | 1 |
| `KB-71-HEALTH-REPORT-99B52B013697` | `90231bef2c6fc65b83ebcfa4b3b58c2e3f9d97dc35097f9190f85cecb4cc23aa` | `explicit_cross_line` | 323 | `预计`/2015 | 2 |
| `KB-71-HEALTH-REPORT-9D0165B6C4C3` | `0818e25f9e0267cdc7818b47c5c07f992e5086f763f9af115628c443303aad92` | `range_connector_same_line` | 152 | `至`/2020 | 12 |
| `KB-71-HEALTH-REPORT-9D3B6694B6EF` | `08b19154483b376bf305f102708659ec204d0bc47db17770603ca80eacfd635d` | `range_connector_same_line` | 1103 | `至`/2018 | 1 |
| `KB-71-HEALTH-REPORT-9D4B99965459` | `3921608a683a6d496e5bcd0eb1e6092d6ab2e203ab8484236b051dd0fefbe557` | `explicit_same_line` | 164 | `预计`/2022 | 4 |
| `KB-71-HEALTH-REPORT-9E98947FE6BF` | `9f937ed7eac142532c4eb3f593ae19ffdc7d5b274c9f37f009c0ba4048df076c` | `range_connector_same_line` | 6788 | `到`/2010 | 4 |
| `KB-71-HEALTH-REPORT-9ECB794E5281` | `68ab6f553dfac69a740e9bdf702f0a04b69f0f83ce865af132c36785cae25258` | `range_connector_same_line` | 357 | `到`/2021 | 24 |
| `KB-71-HEALTH-REPORT-9FA323BBF710` | `2f1c6c86bf67ea3ad39df4cd375a48cd2db03339000a05bdc66856ecd8265162` | `explicit_same_line` | 279 | `预计`/2023 | 1 |
| `KB-71-HEALTH-REPORT-A1EF7CAECE7A` | `af85a50e88914573aeac94488a5087c10ab9a1e6f22f68d627b978bf39fd380c` | `explicit_same_line` | 493 | `将于`/2021 | 21 |
| `KB-71-HEALTH-REPORT-A4898BF39511` | `b8cdc3910ccb14a40f5e282096ba889bcb5a5ba84c9e6e49d420d953d039ed8b` | `range_connector_same_line` | 351 | `至`/2021 | 3 |
| `KB-71-HEALTH-REPORT-A4CA57CE8EF0` | `86e83ea7d7991000fbb8adfe911b2c0f82b85d7f8d9c9880f1e7ed1f1befc2c6` | `explicit_same_line` | 1502 | `预计`/2018 | 15 |
| `KB-71-HEALTH-REPORT-A4CE91C23584` | `0e4d59acde5d2db2fd0e33a787b6c90174ceacfc4202e5261ac31b57dbd0ef3a` | `explicit_same_line` | 3037 | `预计`/2020 | 5 |
| `KB-71-HEALTH-REPORT-A5F526D85C1B` | `86c5173ace71f72f6d27ea15e1bea54baa73beefbd83550a63ed27ae90a972a0` | `range_connector_same_line` | 577 | `至`/2019 | 1 |
| `KB-71-HEALTH-REPORT-A6154BDDC0B6` | `3ced4e66d1cdeed6743fd7e7ea85dfc09dd7a4d3df335b3a14ee5ffbe6da5ab2` | `range_connector_same_line` | 3496 | `至`/2020 | 1 |
| `KB-71-HEALTH-REPORT-A646552F26C2` | `b154fad5d9b2d99cefd96195350746106eddbceaf43274768e10a34651fd7459` | `explicit_same_line` | 186 | `预计`/2022 | 7 |
| `KB-71-HEALTH-REPORT-A65F0618404B` | `61e12c6dbe84bfbb3c3e2d8d6ba823730776df04a46021e9b225ffe8afb9bab9` | `range_connector_same_line` | 127 | `至`/2018 | 3 |
| `KB-71-HEALTH-REPORT-A9FAC9056689` | `79bf5d053cca5c1842f5483cea571c5c85726626b5ad3f2d51d6b630fecbd7bc` | `range_connector_same_line` | 198 | `至`/2020 | 2 |
| `KB-71-HEALTH-REPORT-AC1743F11B55` | `2efb049c8dfe45e0fcbff4ec18c7b745665aea7c26b08e814557057e115b9ef8` | `explicit_same_line` | 294 | `预计`/2023 | 1 |
| `KB-71-HEALTH-REPORT-AC66B1F3E63A` | `1004b153cd22a4b74adb5a068ba0026af07c081285e6281f9e723d0d490cba8e` | `explicit_cross_line` | 631 | `将于`/2018 | 1 |
| `KB-71-HEALTH-REPORT-ACB5DD7936E1` | `484e6c5572a3cadcaf39d0b36817b3f53299c094e40d3be98e205c3c411fb4ee` | `explicit_same_line` | 597 | `预计`/2020 | 4 |
| `KB-71-HEALTH-REPORT-ADBBCB99A91B` | `34f7ae36dfab8c3e289076143bd95ecf57b281aa1c194b1feaec42750d97adb6` | `explicit_same_line` | 736 | `预计`/2026 | 5 |
| `KB-71-HEALTH-REPORT-AE1B072791BA` | `a2d172750b7a89fc1fc3fcdad9eca100dc1d354455c8d85277ac568b1f841b76` | `range_connector_same_line` | 315 | `至`/2015 | 11 |
| `KB-71-HEALTH-REPORT-AEB0755C51D8` | `7c138347950e834d0563163b4eaea214996c9742e7c2299dca219e95ff74cf4c` | `range_connector_same_line` | 479 | `至`/2021 | 1 |
| `KB-71-HEALTH-REPORT-AF8B905F4891` | `dcb07527244c026746a0c126c5e0581a028364e13fbc09ec0dc448805b48089a` | `explicit_same_line` | 345 | `预计`/2023 | 4 |
| `KB-71-HEALTH-REPORT-AFBEAE1117F4` | `1d25b903fcdde7c045286b7e4f321d518b8658bfe3cbca896e561ffb8dee83ca` | `explicit_same_line` | 187 | `预期`/2015 | 8 |
| `KB-71-HEALTH-REPORT-B0095196DBE3` | `fe0c8fbf50654eae81e174a563550141d78d4243c7edbea7420feea2b5f4b2a3` | `explicit_cross_line` | 680 | `预测`/2016 | 3 |
| `KB-71-HEALTH-REPORT-B04D26485805` | `a0e4f1b1e438293c15658d17aef15b67ff86c3951023f3212c8a83e1f2299698` | `explicit_same_line` | 204 | `预计`/2020 | 2 |
| `KB-71-HEALTH-REPORT-B12F37979EB9` | `558b0fe6178d9752c22d8f441a6a47f99af38cf89517af5ddcdcb0ed0bcad0a9` | `range_connector_same_line` | 452 | `到`/2014 | 1 |
| `KB-71-HEALTH-REPORT-B20EBBC49B73` | `69a0c695262116ace7ad048b326af39a4fbce467af32229bb31ad996c9783522` | `range_connector_same_line` | 259 | `至`/2018 | 1 |
| `KB-71-HEALTH-REPORT-B463CA4875A9` | `5cc44c86993330d9c1ae3982181955be18d99ed682a820cad7eb8e144afa3d0e` | `explicit_same_line` | 696 | `预计`/2023 | 13 |
| `KB-71-HEALTH-REPORT-B6723BCFD944` | `e396f5a71c792035a8d0112eeb4dcf914d9403a1099b6a469751202fb0615ddf` | `range_connector_same_line` | 343 | `至`/2020 | 5 |
| `KB-71-HEALTH-REPORT-B903DBC8496C` | `45ebb658534dc85ea3e9defffa85e80a63c8fe76bc48e0d5d8c1a6cb34009057` | `range_connector_same_line` | 151 | `至`/2021 | 12 |
| `KB-71-HEALTH-REPORT-BBF49AB39853` | `ef75bca80a51ced716f792477feac1436cdcf046b7f0612907cc6bd51872a6ad` | `range_connector_same_line` | 393 | `至`/2024 | 1 |
| `KB-71-HEALTH-REPORT-BC94CAC0D642` | `7935fed146f5ebcea552a2f5ac79d357672d5a20e8f3056e106a12ee5c36c950` | `range_connector_cross_line` | 174 | `到`/2010 | 1 |
| `KB-71-HEALTH-REPORT-BD3C5608CBCA` | `9f7f4c56200a1d86206585cbeff53b22da6d39379740d6a23bd30d7ae8cecac2` | `explicit_same_line` | 3080 | `预计`/2017 | 1 |
| `KB-71-HEALTH-REPORT-BE1DA37DCB0D` | `e02d8531a56a3b57255d2aa9e746033d8132326dadffec573796383f7d2e2534` | `range_connector_same_line` | 261 | `至`/2020 | 9 |
| `KB-71-HEALTH-REPORT-BF94D9D460A4` | `83b4b757fef68ca41b155b6b2ef626b817a6367047028a1f311f581e265b64d8` | `range_connector_same_line` | 315 | `至`/2015 | 11 |
| `KB-71-HEALTH-REPORT-C382882D26FF` | `b0fcee8136cbb1f1a481dc55cb10e7ec806decadccfe24ec100329af30a90259` | `range_connector_same_line` | 1030 | `到`/2018 | 1 |
| `KB-71-HEALTH-REPORT-C3EEA3BE7805` | `d9d633f64aa0c6aa02f46878fe166d392e2b418d0d0a7546c69d426a933a959a` | `range_connector_same_line` | 169 | `至`/2010 | 2 |
| `KB-71-HEALTH-REPORT-C4FF31AB6D25` | `5d8f7e20f0c1914e77c6aa536b5b1a73a06c4dfe26a936e98174f6ff2bef03b2` | `explicit_same_line` | 189 | `预测`/2017 | 7 |
| `KB-71-HEALTH-REPORT-C598CD5536C1` | `47957f7fa52784260275a1ce2eecdc144778d336794e9e553a518fc466d5bed1` | `range_connector_same_line` | 178 | `至`/2011 | 2 |
| `KB-71-HEALTH-REPORT-C5E4690847F9` | `1c0cdb7eeebc95ef529a377037f6d8510980f0de33cebea56ac757fa6e63c1ed` | `range_connector_same_line` | 106 | `到`/2019 | 2 |
| `KB-71-HEALTH-REPORT-C5EE805CB25F` | `0c347def320da4972bc75efefeea9c43471181b7851df78eb71978556fadd131` | `explicit_same_line` | 373 | `预计`/2014 | 2 |
| `KB-71-HEALTH-REPORT-C6C1DEF14FEB` | `167370dea06eae4891becd4c5bc95e5eab3c4ccc8d261f69c876364db4fca724` | `explicit_same_line` | 562 | `预测`/2015 | 47 |
| `KB-71-HEALTH-REPORT-C78D94DBB70C` | `f5abbfd13d930b1e7898608c3ba07144366225aeac417d0afc08f5d2b06bce97` | `range_connector_same_line` | 1037 | `至`/2021 | 4 |
| `KB-71-HEALTH-REPORT-C9411D450C7D` | `bd10b39060d373e09fef7f5f55fb956f053e4755230ad32a95e3bc6a4908217e` | `explicit_same_line` | 689 | `将于`/2019 | 1 |
| `KB-71-HEALTH-REPORT-CA061C585F1C` | `dcb3ddf3922a947de9a568f4316e757342f40aa3166f633055744ed824cbc068` | `explicit_same_line` | 565 | `预测`/2019 | 7 |
| `KB-71-HEALTH-REPORT-CAA1161F3556` | `7b48b1ccae25be55912f64a0e664cc29e94daa34a7b34b361ba3ff5a1c44bcc1` | `explicit_same_line` | 600 | `预计`/2020 | 4 |
| `KB-71-HEALTH-REPORT-CD771189545A` | `01fb3fafe9cead8c3366e9c7e45dbf55f9b0f93e222155c3d2f86a39fbdad474` | `range_connector_same_line` | 171 | `到`/2020 | 1 |
| `KB-71-HEALTH-REPORT-CE2463E3F8CD` | `8acdbeaeefea27a663afa0e121fcdee96a95e9681e97241d5fbbe7c93768e6f7` | `explicit_cross_line` | 491 | `预测`/2018 | 22 |
| `KB-71-HEALTH-REPORT-CF2ECDEE3C9A` | `4ccec7d18f3e3d22a8fec563e95614e41a4fd4b07c652d9378caa50bc435b37d` | `explicit_same_line` | 384 | `预计`/2022 | 6 |
| `KB-71-HEALTH-REPORT-CF3F047890E8` | `30eb16883ccad8e6ef40a60d64d528307c86c7c4bbdb9460e0bcf738bc2cc870` | `explicit_same_line` | 182 | `预计`/2020 | 1 |
| `KB-71-HEALTH-REPORT-D055824F279F` | `1bf8cc3cd561fd1fe9ae14f4af56e3ec29d09982a3c79a702964ab0f1dfe5a9e` | `range_connector_same_line` | 862 | `至`/2016 | 4 |
| `KB-71-HEALTH-REPORT-D2FCDB5630B4` | `ef439b85eb60e213c2aa878a7670cac3d47b2a25b789ca735dd9992b1ae42072` | `explicit_same_line` | 285 | `预期`/2020 | 24 |
| `KB-71-HEALTH-REPORT-D359ED56F71E` | `c8954d4fa19f9f49a6e64fae98c77a47a470e680cdfd5302af8f52ed5835e503` | `range_connector_same_line` | 862 | `至`/2016 | 4 |
| `KB-71-HEALTH-REPORT-D55EE03FDE74` | `bd9aa14e3fed3df8545afbc1ce0b6d97d122b2b8cd99def207e376f3d92935a8` | `range_connector_same_line` | 245 | `至`/2011 | 1 |
| `KB-71-HEALTH-REPORT-D579DF700953` | `e8bbb12deee7cc04e9f5e0ae1a4f8c3e349d5956903ae249f3a22c529cc1ffcb` | `range_connector_same_line` | 1210 | `至`/2018 | 1 |
| `KB-71-HEALTH-REPORT-D7DF43B37CA6` | `7a5e2c6ce7fe22686773562da597d77c1cfcb6afe713a39b667c38aac743d8b9` | `range_connector_cross_line` | 1669 | `到`/2017 | 1 |
| `KB-71-HEALTH-REPORT-D93371204F6D` | `9972aa50cb2cd3c636689090c38312d3b5cabc262c61f36d478c6a183ff167d1` | `range_connector_cross_line` | 142 | `到`/2018 | 1 |
| `KB-71-HEALTH-REPORT-D94C8BB92FA8` | `11a17aa27c90768bb82c4cafee6cf105dea679afa87936a0dc10f3f91b4d8add` | `range_connector_same_line` | 652 | `到`/2012 | 2 |
| `KB-71-HEALTH-REPORT-DA8D43BFE79A` | `925f707f029125c90850b91759923961972cf8d42a7d5378a9291dcae5261eea` | `range_connector_same_line` | 314 | `至`/2018 | 1 |
| `KB-71-HEALTH-REPORT-DAD86059790A` | `52960e3b4b11635615e0b6225fd4b22f81576bb962a7f9e8b2f5670ae4ec4dc4` | `range_connector_same_line` | 261 | `至`/2020 | 9 |
| `KB-71-HEALTH-REPORT-DB02F029BF11` | `d38fe343762344a8b9382bde6a280dab35f32c5c0861958657c60b83db0915c7` | `range_connector_same_line` | 412 | `至`/2017 | 5 |
| `KB-71-HEALTH-REPORT-DB901956E3FC` | `a87addc04531a6056a23b52f0aaaa8e88b182699d0166c89ca87d4f9db9ac89b` | `explicit_same_line` | 229 | `预计`/2022 | 5 |
| `KB-71-HEALTH-REPORT-DC5544374768` | `eff7fdb0e5cc34a92b292244fdb12e9f4f779172f8a66d3d410ab950a63bf75e` | `range_connector_same_line` | 477 | `到`/2010 | 1 |
| `KB-71-HEALTH-REPORT-DCB9B5017419` | `7a381352e7cdfa297e3c08056e77c1adbb4ee996d61b918c103dfd4df9c50e29` | `explicit_same_line` | 906 | `预计`/2015 | 4 |
| `KB-71-HEALTH-REPORT-DE81DA0D036A` | `9774f8c4ca1ded80706dbc724a7406be374d758e769a4b78c487a5eab152e7f4` | `explicit_same_line` | 350 | `预期`/2010 | 12 |
| `KB-71-HEALTH-REPORT-DEA062B80F05` | `95434e78a6c1a61c5c44e50d89a5e81c450e090468278aad83d3d8cb1a58e24c` | `range_connector_same_line` | 233 | `到`/2021 | 1 |
| `KB-71-HEALTH-REPORT-DEB5806BA8AD` | `d2d8f89820d5bfa2aaba492f14ed05e97a874c99be2671e61979f7855aa9bcff` | `range_connector_cross_line` | 847 | `至`/2011 | 1 |
| `KB-71-HEALTH-REPORT-E0C33A431197` | `9714b2c2065234b012370258f38d17ba8f34e3066b9ef905d071d87b81f3e2b3` | `range_connector_same_line` | 875 | `至`/2016 | 1 |
| `KB-71-HEALTH-REPORT-E143EE97E1AB` | `2cb0e505e6138f8c6cff2c6c7c00c2b0bcb2042f7507dc64f536f8887817e837` | `range_connector_same_line` | 297 | `到`/2019 | 1 |
| `KB-71-HEALTH-REPORT-E20D804D4556` | `d0a26c7702cbaa06dcc18e3b8bdf10474aa35157987f718e7fee1732d3d70e81` | `range_connector_same_line` | 214 | `至`/2020 | 2 |
| `KB-71-HEALTH-REPORT-E2ECB59C5EC4` | `5675a9e705f04722e5384b834eefb2c5da98073e651aaafa2b7d2117afa574c4` | `range_connector_same_line` | 139 | `到`/2020 | 2 |
| `KB-71-HEALTH-REPORT-E6B49190D571` | `159b62e8a9225230c650435c8441f20766e612d946d3daebde2b920da07aaf69` | `range_connector_same_line` | 933 | `到`/2020 | 1 |
| `KB-71-HEALTH-REPORT-E6BAAA9C4630` | `9a2f4d16646980c9938f3447797fc9f1edfdd4c3dbdf05f8b84b62a86fa93c46` | `explicit_same_line` | 95 | `预计`/2022 | 3 |
| `KB-71-HEALTH-REPORT-E6FF4F7B77EF` | `55cc65cdeceb98940a6fabe0f15b391c14677fbb9e80b62fd7680859fa31020f` | `explicit_same_line` | 272 | `预期`/2020 | 24 |
| `KB-71-HEALTH-REPORT-E84FF33F9F80` | `c8c8c87f7bf6fe751def460c818ed888dcd1b5a0db17ec594c6a4b97091928e2` | `range_connector_same_line` | 261 | `至`/2020 | 9 |
| `KB-71-HEALTH-REPORT-E8D7355F4C50` | `80fbf97828ea20895d15658b202ca8aba2df01861282dad59e2f6d6820a0d25e` | `range_connector_same_line` | 469 | `至`/2020 | 10 |
| `KB-71-HEALTH-REPORT-EE05AA1F4B50` | `9488a8d3aa69737ad787fffc3870e3b9af1b916bb6c2fb45b44dd4e49fb6ef6c` | `range_connector_same_line` | 276 | `至`/2018 | 1 |
| `KB-71-HEALTH-REPORT-EF34AD2FBB82` | `e2961c78174346a0a153c427ef5f10ecf880980332fa2fa66764bfab4d02b95d` | `range_connector_same_line` | 156 | `至`/2023 | 2 |
| `KB-71-HEALTH-REPORT-F055F1976B4B` | `694eaf2066d7d42b89da3f11caad70fc084929ca3130fc48a5929a1e9f600be7` | `explicit_same_line` | 1525 | `预期`/2015 | 1 |
| `KB-71-HEALTH-REPORT-F0852435024B` | `fb0adb39fecb538cbfa76ca570506758b953e0f8e6473f4a71039269b7c7b508` | `explicit_same_line` | 135 | `预计`/2019 | 10 |
| `KB-71-HEALTH-REPORT-F0EB337DA815` | `b1637452db319ddf0f9e58155b20065cf11c1a5494463b68745ecf092cd9b44a` | `range_connector_same_line` | 213 | `到`/2013 | 2 |
| `KB-71-HEALTH-REPORT-F13A36E2E6D6` | `ec8385550aaf66c3b62177c27781b3ff0d6cd9fbe9a9851039fa8814f674db4b` | `range_connector_same_line` | 158 | `至`/2023 | 2 |
| `KB-71-HEALTH-REPORT-F30AAE4B1B90` | `fb1bbc4fece29bc0c7cac95350f3593c308fc6230d562fa48de1cab9cf06beeb` | `explicit_same_line` | 508 | `预测`/2020 | 6 |
| `KB-71-HEALTH-REPORT-F396C4ADFBDA` | `c6315536f2f08064cd43cfe3173bf4441da4ca24310a72a2aa5a44dbf736324f` | `explicit_same_line` | 374 | `预计`/2015 | 4 |
| `KB-71-HEALTH-REPORT-F493DE88FB31` | `071a126e43bcb0dab7d4c4345e49b89f8c131054a5bed8abf9c999b1b5ba67c2` | `range_connector_same_line` | 605 | `到`/2017 | 2 |
| `KB-71-HEALTH-REPORT-F4FE944C7E28` | `cd456e4667d69c9840a5e371b6349f0c975f1ef12bee6cb00e576ad10c89894f` | `explicit_same_line` | 135 | `预计`/2026 | 1 |
| `KB-71-HEALTH-REPORT-F5B70452FC8B` | `478e367a0752240c8c6748d4349d6e174f7c0455c7070b174587eecc3579e798` | `range_connector_same_line` | 160 | `到`/2017 | 6 |
| `KB-71-HEALTH-REPORT-F65839271FF9` | `4e36ca66607f01db269724b60d2b69ff94ccd7cc2b9a442c921bcfa503313dc2` | `range_connector_same_line` | 213 | `到`/2013 | 2 |
| `KB-71-HEALTH-REPORT-F7121108C686` | `8dfe4255012cb2b9d3d6195f9891bed9ac4e031d1b8d4f9e871964c708cfb862` | `explicit_same_line` | 349 | `预计`/2014 | 3 |
| `KB-71-HEALTH-REPORT-F78CB698858A` | `ad5c3378f424902805a7b7f8915ab6f0e9d9208a8ea0fbb9c4fb0661848e8f1c` | `range_connector_same_line` | 1210 | `到`/2011 | 1 |
| `KB-71-HEALTH-REPORT-F815B8208B0D` | `bd48170e7ede7316c9983378b8f1fa5326c32f2631cb2374e78b93389c8bf964` | `range_connector_same_line` | 484 | `至`/2020 | 10 |
| `KB-71-HEALTH-REPORT-FA29DD970A41` | `82c466134fa342b844df9c873d8791b9a7492dbda1d89c8a773688a81adda9bd` | `explicit_cross_line` | 485 | `将于`/2018 | 1 |
| `KB-71-HEALTH-REPORT-FB564BB8307A` | `440a7a1faef8c5a06e57d95b5e25e936179fd1829cf6f5d0dc8aa5f4d565fff2` | `range_connector_same_line` | 173 | `到`/2024 | 3 |
| `KB-71-HEALTH-REPORT-FBD789507EB0` | `88b86a87516f781938d8a4cde164c9f5eae3aa6f5da745688f6c475c1e44b717` | `explicit_same_line` | 707 | `预计`/2023 | 13 |
| `KB-71-HEALTH-REPORT-FBEC8FFAEA32` | `ab19e5747393b1ef086d4af5ca77ef91f0c84328ec75f5861d65ef880d45ac1d` | `explicit_same_line` | 156 | `预计`/2010 | 1 |
| `KB-71-HEALTH-REPORT-FE70D537B394` | `eeadfcebea126434be1eec64da353ac61b4636934b2417f64acd43ad13f050be` | `range_connector_same_line` | 325 | `至`/2018 | 1 |
| `KB-71-HEALTH-REPORT-FED023D0A9E9` | `c92404865c88eeec62790a27da0c708b0f61153879bd8cfd0bd13dce6c0e1130` | `range_connector_same_line` | 313 | `到`/2010 | 2 |

## 使用边界与验收

逐 ID 的行号可直接定位当前 MD；字节指纹锁定当前版。候选可进一步按显式/范围、同行/跨行分配给人工复审。真实来源日期、图表、结果及权利不由该扫描推定；不能凭相似的新报告覆盖旧来源或直接激活。正式知识、SOURCE、四索引、根 marker、台账、数据库、向量与访问级别均不由此生成器修改。

<!-- PAISHU_META created_at=2026-09-26 updated_at=2026-09-26 last_verified_at=2026-09-26 authority_scope=project-governance-queue source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->
