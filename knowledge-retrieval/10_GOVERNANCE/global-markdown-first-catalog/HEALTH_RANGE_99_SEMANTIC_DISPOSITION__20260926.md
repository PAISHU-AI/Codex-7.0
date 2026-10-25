# 健康报告 99 项“到/至”邻年信号：本地语义排误报

- 日期：2026-09-26（Asia/Shanghai）；知识库负责人：PAISHU；`mutation_authority=false`。
- 冻结输入：[194 项机器队列](HEALTH_FORECAST_194_TEMPORAL_QUEUE__20260926.json)，真 SHA-256 `a40db46ff911c7834c3cdd7a95214c0d53fc35de6a752fd5896a31f878cf66a5`；[r08 全库台账](FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json)，真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。
- 精确选择：队列 `signal_class=range_connector_same_line` 93 项和 `range_connector_cross_line` 6 项，合计 99 个唯一当前 ID。逐项复算正式 MD SHA-256，与队列和 r08 的 ID、路径、指纹三方相符。判读限定于**记录的代表信号行及必要邻近语境**，不是整文、原始报告、数字、权利或 2026 年现时结果的核验。
- 分类义项：`ordinary_historical_range` 表示该机器代表信号是历史时段、统计截点或事件连接的误报，不保证原数字属实；`possible_forecast_or_target` 表示语境有当时的预测、规划或目标，不能转写为实绩；`ambiguous_or_extraction_damage` 表示跨行/图表/转写损伤阻碍可靠判读，不能猜补。

## 逐 ID 处置矩阵

| knowledge_id | 当前 MD SHA-256 | 队列行 | 判读类别 | 简短理由（代表语境） | 下一核查 |
| --- | --- | ---: | --- | --- | --- |
| `KB-71-HEALTH-REPORT-017020A762F3` | `0bbdf33fee557dd1e660409407f3edc4b9fb9aebfa9c8298e32f8f6830ecc547` | 778 | `ordinary_historical_range` | 2010—2014入院人数历史区间 | 核当期统计出处 |
| `KB-71-HEALTH-REPORT-02E036C96BFF` | `a3656667370cd4659ac231b741acd8f3d71a4cf9f3d8d95d929f4cdae0ccac25` | 346 | `ordinary_historical_range` | 图表覆盖1999—2011历史期 | 核图表统计口径 |
| `KB-71-HEALTH-REPORT-04C3E0FAC3FD` | `80b02cd4a093460aa467ac1bb27fd8dd886a7fc557d536cfb49679a262105df9` | 1471 | `ordinary_historical_range` | 2013调查起止日，末字转写有疑点 | 核调查日期转写 |
| `KB-71-HEALTH-REPORT-0513012C9EBF` | `b49619fc47c02060f26c386e02e884b237525ac5aae0a6c0f76b65dd0b7d1a88` | 314 | `ordinary_historical_range` | 2017公告延长至2018的历史政策事件 | 核当时正式政策 |
| `KB-71-HEALTH-REPORT-0685AEF1DC2F` | `3fe60f1f442fa2d74db1b9e7f588214acb588c36dc91527f6a329236bfd9963d` | 319 | `ordinary_historical_range` | 截至2015直销企业历史截点 | 核当时统计口径 |
| `KB-71-HEALTH-REPORT-12615B4E43A0` | `f03a16560d63ca5f380feb7a31353fdbe02c91f1d0e7e16cbed4dc39e6382944` | 767 | `ordinary_historical_range` | 2019增资事件，“至”连接金额 | 核历史披露 |
| `KB-71-HEALTH-REPORT-152729EB46AE` | `cbf1f621a1601f657aac51000f845fa90e1ba5ceaf290cf1a6d1c218f33d0b47` | 353 | `ordinary_historical_range` | 2005—2017疫情历史区间 | 核疫情统计出处 |
| `KB-71-HEALTH-REPORT-15BFCCDEB38F` | `e8cd89977879e98c900135fa7d394775662fafaa1241825fdee32c1361d0fd7f` | 136 | `ordinary_historical_range` | 2009—2010交易所历程跨行误命中 | 核历史沿革 |
| `KB-71-HEALTH-REPORT-190CF04603B9` | `43348bb29aa20aaee0c0c19d6a2c918bcfcc35f076246219185f45d8cad6d692` | 1413 | `ordinary_historical_range` | 2020呼吸机供应历史时间窗 | 核当时统计口径 |
| `KB-71-HEALTH-REPORT-202593FDB7B8` | `58a9ec63b89b1ea92406bd2f014083cecb1848383190ed90ac0504524820eaeb` | 362 | `possible_forecast_or_target` | 同段预计2025及2030规模 | 核当期预测与后验 |
| `KB-71-HEALTH-REPORT-2A74EC676207` | `0acc6c4436d359e4c0dac20d7fd5d50de0414d139bc28b91153415302e57e2f9` | 877 | `ambiguous_or_extraction_damage` | 多人履历列混排，年份归属不清 | 核可靠列序转写 |
| `KB-71-HEALTH-REPORT-2EA0B634F501` | `529eeb8883dd936bcfba7da876bbb64d5e8328fe093a3a2825bd600efbf53b9e` | 184 | `ordinary_historical_range` | 2018年5月估值截点 | 核当时估值依据 |
| `KB-71-HEALTH-REPORT-3152723209C7` | `085cc332f1005d494707467c494de290990db983c903a617485951fa08696244` | 153 | `ambiguous_or_extraction_damage` | 目录行错乱，连接语义不可判 | 核可靠目录转写 |
| `KB-71-HEALTH-REPORT-31D96E6583DC` | `851a270b5d4c27398db726e6e5723e78029db53060d857d8af75daf4e19d2b9f` | 164 | `ordinary_historical_range` | 截至2021资产及调查截点 | 核当时披露 |
| `KB-71-HEALTH-REPORT-3707FD4ADF67` | `fc8b3886ae145b220a3d0fb33af09932a79376153eb7f54e80f669678c7c741e` | 204 | `ordinary_historical_range` | 2016—2018销售份额历史变化 | 核历史统计口径 |
| `KB-71-HEALTH-REPORT-3C2A588834BC` | `a25e828d50658af37ddb5f128d39a80747f4549520fad326821efc1f77601640` | 248 | `ambiguous_or_extraction_damage` | 图表数字混排且含2050远期标题 | 先核图意，不推断数值 |
| `KB-71-HEALTH-REPORT-49C53DFFB264` | `f8055d68de05fe1350867c0694d363dbccdd8c0f7502313018697cf82b9b4b16` | 142 | `possible_forecast_or_target` | 2020养老体系建设目标 | 核正式政策及后验 |
| `KB-71-HEALTH-REPORT-509338DCC9C3` | `59d4bcc942b0dec9d19913f77e17632ecd220ec90b181a98ca41fb553d6f844a` | 443 | `ordinary_historical_range` | 2022—2023限制期限回顾 | 核当时限制文件 |
| `KB-71-HEALTH-REPORT-51805B87200B` | `6e4fa56034f93194e4d55db64718f68e26e0ccf6a6bc4744ff770673d0ade0d5` | 195 | `possible_forecast_or_target` | 相邻行预计2018市场规模 | 核当期预测与后验 |
| `KB-71-HEALTH-REPORT-520A68BD3E94` | `ae13deb57b57f43d1b7fc90a9a5aa8a8e7c7569e9737a5712b04df46d4d00f98` | 127 | `ordinary_historical_range` | 数据截至2018年4月 | 核数据库快照 |
| `KB-71-HEALTH-REPORT-58CB231C7174` | `bffd8363459b5647de88012ac85158f1827d1e441b544123bd3801cfbc0b7249` | 522 | `possible_forecast_or_target` | 截至2018数据后紧邻需求转向预判 | 核现时需求结构 |
| `KB-71-HEALTH-REPORT-5EF4F7EBA94C` | `4ee076db7d93f6399aa18e45d032f2c1de89f6ce14c37ca61fbc1881fff46cd2` | 547 | `ordinary_historical_range` | 到2014临床样本历史截点 | 核当时研究样本 |
| `KB-71-HEALTH-REPORT-636CF4D68D40` | `a3958163f53da1574f2b4a7f6000beb50aaad46d93df8f0d83e45872bad0874e` | 393 | `ordinary_historical_range` | 2010—2016老龄人口历史增长 | 核人口统计出处 |
| `KB-71-HEALTH-REPORT-6BB8A839CDC5` | `16fa2cf6899b9f55d4a2231739576ee0dee5b144738c1e0cb9fd40819ea301eb` | 206 | `ordinary_historical_range` | 跨境电商过渡期延至2018事件 | 核当时政策版本 |
| `KB-71-HEALTH-REPORT-6E695963FF6A` | `3990358871ef434cb2adfdcaafcbf59d2e73484c6cc366f67923c78ff341fc0b` | 1210 | `ordinary_historical_range` | 2002—2015行业阶段回顾 | 核历史统计定义 |
| `KB-71-HEALTH-REPORT-6F5DD5F8A1AE` | `93a3074c6db8d0d7a0e627f7188194a17ef1718acaf1561750af115c9f267f7a` | 315 | `ordinary_historical_range` | 截至2023基金持仓截点 | 核当期披露 |
| `KB-71-HEALTH-REPORT-70EA714B9AA2` | `ec690f7ce1bae4f469c7328569a20beefd8a3cad47d6330b4a5f0f75ab659fed` | 493 | `ordinary_historical_range` | 截至2023基金持仓截点 | 核当期披露 |
| `KB-71-HEALTH-REPORT-73AE5534D5F4` | `09c7ab9105d018e7ea69b290949e1167629200e20ecbefb111c3c41b203afa28` | 339 | `possible_forecast_or_target` | 2021养老服务建设目标 | 核政策目标及后验 |
| `KB-71-HEALTH-REPORT-769544E7ABC9` | `95c59881810bb83649dc6e3483840307576d465cc34f1fb5ffb9ff1a0b03d7c8` | 346 | `ordinary_historical_range` | 图表覆盖1999—2011历史期 | 核图表统计口径 |
| `KB-71-HEALTH-REPORT-76E4FAAC7A72` | `4a81471c6717f74bddafe910f913edc95c22b74e26e5bd264fe3dd85ec639bc5` | 892 | `ordinary_historical_range` | 2012—2015国际渠道销售历史增长 | 核历史销售口径 |
| `KB-71-HEALTH-REPORT-7768570A3B66` | `a69e2c86257343eb951267a69247aeb67c42fc61aa6fabd0eb10e9433b9c800c` | 861 | `ordinary_historical_range` | 2009—2021项目布局历史对照 | 核当期企业披露 |
| `KB-71-HEALTH-REPORT-80AC6BA5BE7C` | `d2d250f604929362416f6308aaaee084c0be43a2902874c7515e3a4e6bd137f3` | 319 | `ordinary_historical_range` | 截至2015直销企业历史截点 | 核当时统计口径 |
| `KB-71-HEALTH-REPORT-83D024A7FA19` | `1d0291cb04535349012e1e841ff1494b0a0e39f35dddb01f304eeff7413c84cb` | 642 | `ordinary_historical_range` | 2022—2023线上渠道销售回顾 | 核当时平台数据 |
| `KB-71-HEALTH-REPORT-862F99365E98` | `b1097b93143ad3a138614cfb1a3327b76b1404319fa5350283358b4ca05b2541` | 688 | `possible_forecast_or_target` | 2010视角预测2015及2050老龄人口 | 核旧预测与后验 |
| `KB-71-HEALTH-REPORT-876D553F86DE` | `484083fca0ef1bc644b99c987d5d6c17b677620365a5410d7f0fadff5e4bbcea` | 185 | `ordinary_historical_range` | 2022季度同比历史观察 | 核数据窗口 |
| `KB-71-HEALTH-REPORT-887C849A14C2` | `7b5fa83f03e5c55986d8d9a4510258a0f78fe6bb8a1d2b3f701368690b1dd142` | 6788 | `possible_forecast_or_target` | 由1995—2000数据外推2010人口 | 核旧预测与后验 |
| `KB-71-HEALTH-REPORT-8CB313BB9B63` | `283306736465be5206065ebfd24d369fae349e8e1b17b5dd855ce570016b5ef0` | 167 | `ordinary_historical_range` | 截至2024年12月统计口径 | 核统计出处 |
| `KB-71-HEALTH-REPORT-8DBC00FE847D` | `bd4cee34ff8b8cc8bf9a3d6a312e88e6160cc9610641a24028f939fef53c4452` | 322 | `ordinary_historical_range` | 截至2023年4月调研观察 | 核调查样本与时点 |
| `KB-71-HEALTH-REPORT-8E22E0B5B0C1` | `4648aca4bb4de63d278db773bef9f69c7032efa265171d374922768848706cd0` | 826 | `ordinary_historical_range` | 2010到2014入院增长历史区间 | 核历史统计来源 |
| `KB-71-HEALTH-REPORT-8E2DEA2B68FC` | `3efea2729d93dc9ac41ab2ac108afe71e5a5e21817d4b281d850215052bd0a3b` | 313 | `ordinary_historical_range` | 2009到2010指数表现区间 | 核指数口径 |
| `KB-71-HEALTH-REPORT-90E6D05048D8` | `21e6fbd869e0829cbe16c524b9fa1c6389763384ec97f766777f2ef2643ef9b8` | 298 | `possible_forecast_or_target` | 2022年底前配建率是政策目标 | 核政策及后验 |
| `KB-71-HEALTH-REPORT-9567B4E1CF59` | `c8a3098c8afe47f82fcdd959c1c97045b2bab0fea548d5ee368c1fcb22555778` | 141 | `ordinary_historical_range` | 2022—2023分析窗口 | 核样本与当时平台规则 |
| `KB-71-HEALTH-REPORT-9D0165B6C4C3` | `0818e25f9e0267cdc7818b47c5c07f992e5086f763f9af115628c443303aad92` | 152 | `ordinary_historical_range` | 截至2020年6月机构规模 | 核历史披露 |
| `KB-71-HEALTH-REPORT-9D3B6694B6EF` | `08b19154483b376bf305f102708659ec204d0bc47db17770603ca80eacfd635d` | 1103 | `ordinary_historical_range` | 2018实施日旧政策时间线 | 核正式政策版本 |
| `KB-71-HEALTH-REPORT-9E98947FE6BF` | `9f937ed7eac142532c4eb3f593ae19ffdc7d5b274c9f37f009c0ba4048df076c` | 6788 | `possible_forecast_or_target` | 由1995—2000数据外推2010人口 | 核旧预测与后验 |
| `KB-71-HEALTH-REPORT-9ECB794E5281` | `68ab6f553dfac69a740e9bdf702f0a04b69f0f83ce865af132c36785cae25258` | 357 | `ordinary_historical_range` | 2000至2021老龄化历史回顾 | 核人口统计出处 |
| `KB-71-HEALTH-REPORT-A4898BF39511` | `b8cdc3910ccb14a40f5e282096ba889bcb5a5ba84c9e6e49d420d953d039ed8b` | 351 | `possible_forecast_or_target` | 相邻句预计2025与2030养老金规模 | 拆分基数与预测核查 |
| `KB-71-HEALTH-REPORT-A5F526D85C1B` | `86c5173ace71f72f6d27ea15e1bea54baa73beefbd83550a63ed27ae90a972a0` | 577 | `ordinary_historical_range` | 截至2019年底收益率表头 | 核基金及统计期 |
| `KB-71-HEALTH-REPORT-A6154BDDC0B6` | `3ced4e66d1cdeed6743fd7e7ea85dfc09dd7a4d3df335b3a14ee5ffbe6da5ab2` | 3496 | `ordinary_historical_range` | 2017至2020担保期限 | 核年报合同条目 |
| `KB-71-HEALTH-REPORT-A65F0618404B` | `61e12c6dbe84bfbb3c3e2d8d6ba823730776df04a46021e9b225ffe8afb9bab9` | 127 | `ordinary_historical_range` | 数据截至2018年4月 | 核数据库快照 |
| `KB-71-HEALTH-REPORT-A9FAC9056689` | `79bf5d053cca5c1842f5483cea571c5c85726626b5ad3f2d51d6b630fecbd7bc` | 198 | `possible_forecast_or_target` | 预计2020和2050抚养系数 | 核旧预测与后验 |
| `KB-71-HEALTH-REPORT-AE1B072791BA` | `a2d172750b7a89fc1fc3fcdad9eca100dc1d354455c8d85277ac568b1f841b76` | 315 | `ordinary_historical_range` | 2002—2015行业阶段回顾 | 核历史统计定义 |
| `KB-71-HEALTH-REPORT-AEB0755C51D8` | `7c138347950e834d0563163b4eaea214996c9742e7c2299dca219e95ff74cf4c` | 479 | `ordinary_historical_range` | 截至2021年底参保人数 | 核官方统计出处 |
| `KB-71-HEALTH-REPORT-B12F37979EB9` | `558b0fe6178d9752c22d8f441a6a47f99af38cf89517af5ddcdcb0ed0bcad0a9` | 452 | `ordinary_historical_range` | 2005到2014老龄人口回顾 | 核人口统计出处 |
| `KB-71-HEALTH-REPORT-B20EBBC49B73` | `69a0c695262116ace7ad048b326af39a4fbce467af32229bb31ad996c9783522` | 259 | `ordinary_historical_range` | 至2018年末人口统计 | 核官方统计出处 |
| `KB-71-HEALTH-REPORT-B6723BCFD944` | `e396f5a71c792035a8d0112eeb4dcf914d9403a1099b6a469751202fb0615ddf` | 343 | `possible_forecast_or_target` | 2020 VR规模预期，金额转写有损 | 核可靠转写及后验 |
| `KB-71-HEALTH-REPORT-B903DBC8496C` | `45ebb658534dc85ea3e9defffa85e80a63c8fe76bc48e0d5d8c1a6cb34009057` | 151 | `ordinary_historical_range` | 截至2021年6月机构规模 | 核历史披露 |
| `KB-71-HEALTH-REPORT-BBF49AB39853` | `ef75bca80a51ced716f792477feac1436cdcf046b7f0612907cc6bd51872a6ad` | 393 | `ordinary_historical_range` | 2022—2024电商销售回顾 | 核第三方样本口径 |
| `KB-71-HEALTH-REPORT-BC94CAC0D642` | `7935fed146f5ebcea552a2f5ac79d357672d5a20e8f3056e106a12ee5c36c950` | 174 | `ordinary_historical_range` | 2009与2010分项事件表 | 逐项核事件日期 |
| `KB-71-HEALTH-REPORT-BE1DA37DCB0D` | `e02d8531a56a3b57255d2aa9e746033d8132326dadffec573796383f7d2e2534` | 261 | `ambiguous_or_extraction_damage` | 2010—2020图表转写明显破损 | 核可靠图表转写 |
| `KB-71-HEALTH-REPORT-BF94D9D460A4` | `83b4b757fef68ca41b155b6b2ef626b817a6367047028a1f311f581e265b64d8` | 315 | `ordinary_historical_range` | 2002—2015行业阶段回顾 | 核历史统计定义 |
| `KB-71-HEALTH-REPORT-C382882D26FF` | `b0fcee8136cbb1f1a481dc55cb10e7ec806decadccfe24ec100329af30a90259` | 1030 | `ambiguous_or_extraction_damage` | 2018政策回顾句大段错字 | 核正式政策及可靠转写 |
| `KB-71-HEALTH-REPORT-C3EEA3BE7805` | `d9d633f64aa0c6aa02f46878fe166d392e2b418d0d0a7546c69d426a933a959a` | 169 | `ambiguous_or_extraction_damage` | 双栏合流，2010数据时点句断裂 | 核列序与调查期 |
| `KB-71-HEALTH-REPORT-C598CD5536C1` | `47957f7fa52784260275a1ce2eecdc144778d336794e9e553a518fc466d5bed1` | 178 | `ambiguous_or_extraction_damage` | 2011人口数字有 OCR 误字及转写损伤 | 核可靠统计数值 |
| `KB-71-HEALTH-REPORT-C5E4690847F9` | `1c0cdb7eeebc95ef529a377037f6d8510980f0de33cebea56ac757fa6e63c1ed` | 106 | `ordinary_historical_range` | 2018Q4到2019Q1消费比较 | 核平台样本口径 |
| `KB-71-HEALTH-REPORT-C78D94DBB70C` | `f5abbfd13d930b1e7898608c3ba07144366225aeac417d0afc08f5d2b06bce97` | 1037 | `ordinary_historical_range` | 截至2021年末公司业务规模 | 核公司披露 |
| `KB-71-HEALTH-REPORT-CD771189545A` | `01fb3fafe9cead8c3366e9c7e45dbf55f9b0f93e222155c3d2f86a39fbdad474` | 171 | `ordinary_historical_range` | 截至2020人口统计截点 | 核官方统计出处 |
| `KB-71-HEALTH-REPORT-D055824F279F` | `1bf8cc3cd561fd1fe9ae14f4af56e3ec29d09982a3c79a702964ab0f1dfe5a9e` | 862 | `possible_forecast_or_target` | 2009—2016布局后接2017—2021扩张安排 | 核企业当期规划与后验 |
| `KB-71-HEALTH-REPORT-D359ED56F71E` | `c8954d4fa19f9f49a6e64fae98c77a47a470e680cdfd5302af8f52ed5835e503` | 862 | `possible_forecast_or_target` | 2009—2016布局后接2017—2021扩张安排 | 核企业当期规划与后验 |
| `KB-71-HEALTH-REPORT-D55EE03FDE74` | `bd9aa14e3fed3df8545afbc1ce0b6d97d122b2b8cd99def207e376f3d92935a8` | 245 | `ordinary_historical_range` | 截至2011年5月证券价格截点 | 核当时行情披露 |
| `KB-71-HEALTH-REPORT-D579DF700953` | `e8bbb12deee7cc04e9f5e0ae1a4f8c3e349d5956903ae249f3a22c529cc1ffcb` | 1210 | `ordinary_historical_range` | 跨境电商过渡期延至2018事件 | 核当时正式政策 |
| `KB-71-HEALTH-REPORT-D7DF43B37CA6` | `7a5e2c6ce7fe22686773562da597d77c1cfcb6afe713a39b667c38aac743d8b9` | 1669 | `ambiguous_or_extraction_damage` | 跨行政策表列合流，年份归属不清 | 核可靠表格转写 |
| `KB-71-HEALTH-REPORT-D93371204F6D` | `9972aa50cb2cd3c636689090c38312d3b5cabc262c61f36d478c6a183ff167d1` | 142 | `ordinary_historical_range` | “了解到”跨行拼接2018报告标题 | 核报告年份即可 |
| `KB-71-HEALTH-REPORT-D94C8BB92FA8` | `11a17aa27c90768bb82c4cafee6cf105dea679afa87936a0dc10f3f91b4d8add` | 652 | `ordinary_historical_range` | “提到”连接2012公告日期 | 核当时正式公告 |
| `KB-71-HEALTH-REPORT-DA8D43BFE79A` | `925f707f029125c90850b91759923961972cf8d42a7d5378a9291dcae5261eea` | 314 | `ordinary_historical_range` | 跨境电商过渡期延至2018事件 | 核当时正式政策 |
| `KB-71-HEALTH-REPORT-DAD86059790A` | `52960e3b4b11635615e0b6225fd4b22f81576bb962a7f9e8b2f5670ae4ec4dc4` | 261 | `ambiguous_or_extraction_damage` | 2010—2020人口图表文字混排 | 核可靠图表转写 |
| `KB-71-HEALTH-REPORT-DB02F029BF11` | `d38fe343762344a8b9382bde6a280dab35f32c5c0861958657c60b83db0915c7` | 412 | `ordinary_historical_range` | 2007—2017养老金资产增长回顾 | 核OECD历史统计 |
| `KB-71-HEALTH-REPORT-DC5544374768` | `eff7fdb0e5cc34a92b292244fdb12e9f4f779172f8a66d3d410ab950a63bf75e` | 477 | `ordinary_historical_range` | “直到”连接2010年批准事件 | 核当时监管记录 |
| `KB-71-HEALTH-REPORT-DEA062B80F05` | `95434e78a6c1a61c5c44e50d89a5e81c450e090468278aad83d3d8cb1a58e24c` | 233 | `possible_forecast_or_target` | 2024规模预期与2021基数并列 | 核当期预测与后验 |
| `KB-71-HEALTH-REPORT-DEB5806BA8AD` | `d2d8f89820d5bfa2aaba492f14ed05e97a874c99be2671e61979f7855aa9bcff` | 847 | `ambiguous_or_extraction_damage` | 跨行政策句拼接2011年份 | 核政策原句及可靠转写 |
| `KB-71-HEALTH-REPORT-E0C33A431197` | `9714b2c2065234b012370258f38d17ba8f34e3066b9ef905d071d87b81f3e2b3` | 875 | `ambiguous_or_extraction_damage` | 履历双栏文字混排，年份归属不清 | 核可靠列序转写 |
| `KB-71-HEALTH-REPORT-E143EE97E1AB` | `2cb0e505e6138f8c6cff2c6c7c00c2b0bcb2042f7507dc64f536f8887817e837` | 297 | `possible_forecast_or_target` | 到2019年底市场份额属计划目标 | 核企业当期目标及后验 |
| `KB-71-HEALTH-REPORT-E20D804D4556` | `d0a26c7702cbaa06dcc18e3b8bdf10474aa35157987f718e7fee1732d3d70e81` | 214 | `possible_forecast_or_target` | 2020和2050抚养系数明确预计 | 核旧预测与后验 |
| `KB-71-HEALTH-REPORT-E2ECB59C5EC4` | `5675a9e705f04722e5384b834eefb2c5da98073e651aaafa2b7d2117afa574c4` | 139 | `possible_forecast_or_target` | 2020及2050老龄比例属旧预测 | 核旧预测与后验 |
| `KB-71-HEALTH-REPORT-E6B49190D571` | `159b62e8a9225230c650435c8441f20766e612d946d3daebde2b920da07aaf69` | 933 | `possible_forecast_or_target` | 到2020养老产业规模明确预计 | 核旧预测与后验 |
| `KB-71-HEALTH-REPORT-E84FF33F9F80` | `c8c8c87f7bf6fe751def460c818ed888dcd1b5a0db17ec594c6a4b97091928e2` | 261 | `ambiguous_or_extraction_damage` | 2010—2020人口图表文字混排 | 核可靠图表转写 |
| `KB-71-HEALTH-REPORT-E8D7355F4C50` | `80fbf97828ea20895d15658b202ca8aba2df01861282dad59e2f6d6820a0d25e` | 469 | `possible_forecast_or_target` | 截至2020统计后紧邻2030人口预测 | 拆分历史统计与预判 |
| `KB-71-HEALTH-REPORT-EE05AA1F4B50` | `9488a8d3aa69737ad787fffc3870e3b9af1b916bb6c2fb45b44dd4e49fb6ef6c` | 276 | `ordinary_historical_range` | 至2018年末老龄人口回顾 | 核官方统计出处 |
| `KB-71-HEALTH-REPORT-EF34AD2FBB82` | `e2961c78174346a0a153c427ef5f10ecf880980332fa2fa66764bfab4d02b95d` | 156 | `ordinary_historical_range` | 2022—2023分析窗口 | 核样本与当时平台规则 |
| `KB-71-HEALTH-REPORT-F0EB337DA815` | `b1637452db319ddf0f9e58155b20065cf11c1a5494463b68745ecf092cd9b44a` | 213 | `ordinary_historical_range` | 1990到2013独居人口历史比较 | 核人口统计出处 |
| `KB-71-HEALTH-REPORT-F13A36E2E6D6` | `ec8385550aaf66c3b62177c27781b3ff0d6cd9fbe9a9851039fa8814f674db4b` | 158 | `ordinary_historical_range` | 截至2023年底人口统计 | 核官方统计出处 |
| `KB-71-HEALTH-REPORT-F493DE88FB31` | `071a126e43bcb0dab7d4c4345e49b89f8c131054a5bed8abf9c999b1b5ba67c2` | 605 | `possible_forecast_or_target` | 到2017药占比降至阈值是政策目标 | 核正式政策及后验 |
| `KB-71-HEALTH-REPORT-F5B70452FC8B` | `478e367a0752240c8c6748d4349d6e174f7c0455c7070b174587eecc3579e798` | 160 | `possible_forecast_or_target` | 2017比较与同段2025预测并列 | 拆分历史数据与预测 |
| `KB-71-HEALTH-REPORT-F65839271FF9` | `4e36ca66607f01db269724b60d2b69ff94ccd7cc2b9a442c921bcfa503313dc2` | 213 | `ordinary_historical_range` | 1990到2013独居人口历史比较 | 核人口统计出处 |
| `KB-71-HEALTH-REPORT-F78CB698858A` | `ad5c3378f424902805a7b7f8915ab6f0e9d9208a8ea0fbb9c4fb0661848e8f1c` | 1210 | `ordinary_historical_range` | 截止2011年5月销售快照 | 核企业当期披露 |
| `KB-71-HEALTH-REPORT-F815B8208B0D` | `bd48170e7ede7316c9983378b8f1fa5326c32f2631cb2374e78b93389c8bf964` | 484 | `possible_forecast_or_target` | 截至2020统计后紧邻2030人口预测 | 拆分历史统计与预判 |
| `KB-71-HEALTH-REPORT-FB564BB8307A` | `440a7a1faef8c5a06e57d95b5e25e936179fd1829cf6f5d0dc8aa5f4d565fff2` | 173 | `ordinary_historical_range` | 2023与2024产品占比比较 | 核平台样本口径 |
| `KB-71-HEALTH-REPORT-FE70D537B394` | `eeadfcebea126434be1eec64da353ac61b4636934b2417f64acd43ad13f050be` | 325 | `ordinary_historical_range` | 2017到2018药店增长比较 | 核历史监测口径 |
| `KB-71-HEALTH-REPORT-FED023D0A9E9` | `c92404865c88eeec62790a27da0c708b0f61153879bd8cfd0bd13dce6c0e1130` | 313 | `ordinary_historical_range` | 2009到2010医药指数区间 | 核历史指数口径 |

## 汇总与使用边界

| 类别 | 项数 | 治理处置 |
| --- | ---: | --- |
| `ordinary_historical_range` | 64 | 从该代表信号的“预测候选”中排除；历史数字仍需各自核来源/时点。 |
| `possible_forecast_or_target` | 23 | 保留为当时预判/目标，必要时分别核目标文件与后验结果。 |
| `ambiguous_or_extraction_damage` | 12 | 先取得可靠转写或表格列序，不从残缺字符串推断。 |

99 项仍均为 `review/pending_review`。本报告只为减少词面误报和排定下一核查，不激活、不弃用、不改变 `source_date`、`last_verified_at` 或访问层。没有寻找历史 PDF、联网或向外部 Provider 发送正文；没有修改 SOURCE、正式知识、四索引、根 marker、数据库、向量、Portable、Live 或 Current。

<!-- PAISHU_META created_at=2026-09-26 updated_at=2026-09-26 last_verified_at=2026-09-26 authority_scope=project-governance-evidence source_hash=sha256:a40db46ff911c7834c3cdd7a95214c0d53fc35de6a752fd5896a31f878cf66a5 freshness_status=current supersedes=none superseded_by=none -->
