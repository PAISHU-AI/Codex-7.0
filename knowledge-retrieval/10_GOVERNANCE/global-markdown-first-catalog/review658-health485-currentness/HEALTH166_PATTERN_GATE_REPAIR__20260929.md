# HEALTH166 首轮“敏感模式”验收失败后的独立修复补件

- 审查日：2026-09-29（Asia/Shanghai）；知识库唯一负责人：PAISHU；`mutation_authority=false`。本件由 Primary 直接修复首轮安全方法，不覆盖 [偶数83原报告](HEALTH166_PART0__20260929.md)、[奇数83原报告](HEALTH166_PART1__20260929.md)或[第一波集成](HEALTH485_WAVE1_INTEGRATED__20260929.md)；后三者关于“166项实质命题已审”的任何读法均不接受。
- 冻结输入：r22 台账 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；r07 队列 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`；既有脱敏定位 `REVIEW658_PATTERN299_REDACTED_TRIAGE__r02__20260929.json` 真 SHA-256 `5887f8d72a4707beeea73b832adf912a03c68aff156d37b91824ccd1cfd7d017`。首轮两个子报告真 SHA 分别 `5e8a75304d3fd9df76e1d72724e87d47bbfa83c3b16839accff077af6aa8c75e` / `213e454762a8ac911119b151ad66ed17fabb90ba46a7ba040d4827c9bc8e4675`。
- 精确口径：安全 HEALTH166 中 **110** 个完整 ID 与旧 pattern299 有交集（偶数58、奇数52）；旧脱敏记录对这110项的当前MD和SOURCE SHA与r07完全相同，无前态漂移，所以**复用旧证据，不重复读其正文或重扫模式**。它们仍是风险定位/hold，并非已证实个人信息或已审核命题。
- 对余下 **56** 个旧 pattern299 未覆盖 ID，只在本机登记 SOURCE 做严格去敏局部模式：先屏蔽 URL 和独立64位十六进制 SHA，再检测邮件形态、边界完整的11位手机号形态、以及带冒号的明确联系人/电话/邮箱标签；**不使用 business、普通“联系”、行业名称或题名关键词**。不输出任何命中值、联系人姓名、原文长段。严格命中 **23**，未命中 **33**；email形态20项、电话数字形态4项、明确标签13项，类别互有交叉。这些是自动信号而非PII鉴定；未命中也不是隐私放行。
- 与首轮宽模式逐ID比较：首轮新56中亦标风险23，但成员**不同**。首轮把 `KB-71-HEALTH-REPORT-E143EE97E1AB` 的一般 business 文本误归联系风险；严格模式在该项未命中，但它本身为内部商业计划，仍 `local-only hold`，绝不将其私题外搜。严格模式新增 `KB-71-HEALTH-REPORT-1F2381377BC8` 的明确联系标签风险，故不能凭首轮“未命中”放行。数字相同并不意味着等价重试。
- 集合承诺：完整 ID 升序加末尾换行的 UTF-8 SHA-256 分别为 old110 `ee8dd3b842678ddee0927ba7c2d0481ac4c3a31c74db02a77e0b9b2a7840d599`、new56 `fa2572c28321734a34e19da22df31f25c90b04a13f46427ead81c188c311bf6a`、all166 `01ca50c9c5c3ca644864b3d633e28e5f8a1e1d475b23face0ed6fe7fead1387c`、strict23 `1d7bd72d6b7f23bb307ab1f88a561171d8bf404ceef8bec44ccb6142bbf381e4`、nohit33 `7262bb033db150de5d7a2dccbe5fa07ce8041f61ad7c8fe2ad181b0b0e7fde88`。下面列出全部成员；每个当前 MD/登记 SOURCE 的完整真 SHA 和路径以 r07 同 ID 行为绑定，56项本轮实算再次匹配，110项由旧 r02 与 r07 无漂移验证。前缀只是人工校对展示。

## 旧 pattern299 交集 110：复用不重审

旧分类分布：`body_contact_labelled_pattern_hold` 37；`metadata_pattern_not_reproduced_or_ocr_uncertain_hold` 1；`body_or_mixed_unlabelled_pattern_hold` 24；`mixed_body_and_tail_pattern_hold` 24；`tail_unlabelled_pattern_hold` 9；`tail_contact_labelled_pattern_hold` 14；`digest_digit_shape_only_not_contact_evidence_hold` 1。全部 `claim_not_reviewed/hold`；不得把先前的一方书目页或文件名当成隐私清除与整文现时适用证据。

1. `KB-71-HEALTH-REPORT-02E036C96BFF`
2. `KB-71-HEALTH-REPORT-0BE5052A9B5F`
3. `KB-71-HEALTH-REPORT-10DA5FD368D6`
4. `KB-71-HEALTH-REPORT-12615B4E43A0`
5. `KB-71-HEALTH-REPORT-13E2EE4616BA`
6. `KB-71-HEALTH-REPORT-141E0EA82D50`
7. `KB-71-HEALTH-REPORT-190CF04603B9`
8. `KB-71-HEALTH-REPORT-22627E30914D`
9. `KB-71-HEALTH-REPORT-24AD013580CB`
10. `KB-71-HEALTH-REPORT-24B1473EFADE`
11. `KB-71-HEALTH-REPORT-24F25DD9E353`
12. `KB-71-HEALTH-REPORT-276FAF88E340`
13. `KB-71-HEALTH-REPORT-28AE7FE6CCAF`
14. `KB-71-HEALTH-REPORT-2A74EC676207`
15. `KB-71-HEALTH-REPORT-2EA0B634F501`
16. `KB-71-HEALTH-REPORT-3086BB3ADF3F`
17. `KB-71-HEALTH-REPORT-38D92E371CE2`
18. `KB-71-HEALTH-REPORT-3B05D2E29270`
19. `KB-71-HEALTH-REPORT-3BF47F493397`
20. `KB-71-HEALTH-REPORT-3DE1CA153433`
21. `KB-71-HEALTH-REPORT-41D22186B53A`
22. `KB-71-HEALTH-REPORT-45546FAA8D0B`
23. `KB-71-HEALTH-REPORT-480400226336`
24. `KB-71-HEALTH-REPORT-53A8E757B4AC`
25. `KB-71-HEALTH-REPORT-5AEA96EA691E`
26. `KB-71-HEALTH-REPORT-5B3353732DBE`
27. `KB-71-HEALTH-REPORT-6052FD7046D0`
28. `KB-71-HEALTH-REPORT-6200B8DDE4A4`
29. `KB-71-HEALTH-REPORT-636CF4D68D40`
30. `KB-71-HEALTH-REPORT-63B72A2B83D6`
31. `KB-71-HEALTH-REPORT-64363A8A4A6F`
32. `KB-71-HEALTH-REPORT-68298F815347`
33. `KB-71-HEALTH-REPORT-6D0107229C59`
34. `KB-71-HEALTH-REPORT-6E695963FF6A`
35. `KB-71-HEALTH-REPORT-6E991B2E4830`
36. `KB-71-HEALTH-REPORT-6F5DD5F8A1AE`
37. `KB-71-HEALTH-REPORT-7093EDAB6A81`
38. `KB-71-HEALTH-REPORT-763986221ACC`
39. `KB-71-HEALTH-REPORT-7768570A3B66`
40. `KB-71-HEALTH-REPORT-7825F6227B13`
41. `KB-71-HEALTH-REPORT-799CF7912004`
42. `KB-71-HEALTH-REPORT-7BA8E4603E36`
43. `KB-71-HEALTH-REPORT-7DB653C41435`
44. `KB-71-HEALTH-REPORT-7FE37C80742C`
45. `KB-71-HEALTH-REPORT-7FEEDA3A7718`
46. `KB-71-HEALTH-REPORT-8078DA358828`
47. `KB-71-HEALTH-REPORT-8599E1949CC7`
48. `KB-71-HEALTH-REPORT-85E682816E7E`
49. `KB-71-HEALTH-REPORT-887C849A14C2`
50. `KB-71-HEALTH-REPORT-8B450D5A3395`
51. `KB-71-HEALTH-REPORT-8D16BC931903`
52. `KB-71-HEALTH-REPORT-8E68544DD724`
53. `KB-71-HEALTH-REPORT-8E95141F9BFD`
54. `KB-71-HEALTH-REPORT-907107EC645A`
55. `KB-71-HEALTH-REPORT-92235DCA3290`
56. `KB-71-HEALTH-REPORT-961B969E5417`
57. `KB-71-HEALTH-REPORT-979C6D539417`
58. `KB-71-HEALTH-REPORT-992AD921012A`
59. `KB-71-HEALTH-REPORT-9A14A1DCF62C`
60. `KB-71-HEALTH-REPORT-9BC8F2D6D770`
61. `KB-71-HEALTH-REPORT-9D0165B6C4C3`
62. `KB-71-HEALTH-REPORT-9D3B6694B6EF`
63. `KB-71-HEALTH-REPORT-A0D3506287E3`
64. `KB-71-HEALTH-REPORT-A6154BDDC0B6`
65. `KB-71-HEALTH-REPORT-A646552F26C2`
66. `KB-71-HEALTH-REPORT-A65F0618404B`
67. `KB-71-HEALTH-REPORT-A83FC58C67F3`
68. `KB-71-HEALTH-REPORT-AB9E48B828E9`
69. `KB-71-HEALTH-REPORT-ADE2A77AB98E`
70. `KB-71-HEALTH-REPORT-AE1B072791BA`
71. `KB-71-HEALTH-REPORT-AE395EC66595`
72. `KB-71-HEALTH-REPORT-B6FBAA6CF3D0`
73. `KB-71-HEALTH-REPORT-B764F14ECE41`
74. `KB-71-HEALTH-REPORT-B903DBC8496C`
75. `KB-71-HEALTH-REPORT-B9B5BCEF99C8`
76. `KB-71-HEALTH-REPORT-BB24B34E34ED`
77. `KB-71-HEALTH-REPORT-BC8C7FA30DC3`
78. `KB-71-HEALTH-REPORT-BC94CAC0D642`
79. `KB-71-HEALTH-REPORT-BD08105C8B27`
80. `KB-71-HEALTH-REPORT-BD3C5608CBCA`
81. `KB-71-HEALTH-REPORT-BE150E9332A3`
82. `KB-71-HEALTH-REPORT-C19A65C20BCD`
83. `KB-71-HEALTH-REPORT-C3E0E72FE1B8`
84. `KB-71-HEALTH-REPORT-C3EEA3BE7805`
85. `KB-71-HEALTH-REPORT-C5C53E403CF5`
86. `KB-71-HEALTH-REPORT-C7D8376A4953`
87. `KB-71-HEALTH-REPORT-C9411D450C7D`
88. `KB-71-HEALTH-REPORT-CA6CB1871FFF`
89. `KB-71-HEALTH-REPORT-CAA05AD14D42`
90. `KB-71-HEALTH-REPORT-CEDB49BE78C1`
91. `KB-71-HEALTH-REPORT-CFD271787FB6`
92. `KB-71-HEALTH-REPORT-D2A4AF05DC64`
93. `KB-71-HEALTH-REPORT-D579DF700953`
94. `KB-71-HEALTH-REPORT-D94C8BB92FA8`
95. `KB-71-HEALTH-REPORT-DB02F029BF11`
96. `KB-71-HEALTH-REPORT-DB901956E3FC`
97. `KB-71-HEALTH-REPORT-DC5544374768`
98. `KB-71-HEALTH-REPORT-DEB5806BA8AD`
99. `KB-71-HEALTH-REPORT-DEF276EB2734`
100. `KB-71-HEALTH-REPORT-E0C33A431197`
101. `KB-71-HEALTH-REPORT-E2ECB59C5EC4`
102. `KB-71-HEALTH-REPORT-E680F9C3EA5E`
103. `KB-71-HEALTH-REPORT-F0EB337DA815`
104. `KB-71-HEALTH-REPORT-F18EC671F3EE`
105. `KB-71-HEALTH-REPORT-F5B70452FC8B`
106. `KB-71-HEALTH-REPORT-F65839271FF9`
107. `KB-71-HEALTH-REPORT-F6A80466ED41`
108. `KB-71-HEALTH-REPORT-F7D1F7D75CAC`
109. `KB-71-HEALTH-REPORT-F88627C449B0`
110. `KB-71-HEALTH-REPORT-FA29DD970A41`

## 新 56：严格模式与有限第一方审查

下表中的 `strict_nohit` 只表示该狭义规则未检出；无匹配同版原件、原始权利和整篇现时适用时继续 hold。SOURCE L2/L15 是登记元数据行，不是旧 PDF 页面。除明确提到的第一方页面外，其余没有在本补件中实际打开可支持对应旧件的一方原页，不能伪称来源不存在。

| 完整 knowledge_id | 严格局部模式 | MD SHA 前缀 | 登记 SOURCE ID / 真 SHA 前缀 | 修复后限定结论 |
| --- | --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-00AF1CA81040` | `email` | `7e1c1466ec44` | `SRC-20260917-001-0232` / `0d6eecd5fbcd` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-015A3C384E00` | `strict_nohit` | `39a75f7d0048` | `SRC-20260917-001-0095` / `a08a5f8ac583` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-07B86EEF724B` | `email+label` | `969093cfee68` | `SRC-20260917-001-0475` / `3a155f2c1eae` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-12F62F50BE56` | `email` | `5754faf92aa4` | `SRC-20260917-001-0473` / `74166a080a8a` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-1F2381377BC8` | `label` | `8887b2b3d393` | `SRC-20260917-001-0518` / `c8be8bbaa7e7` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-1FB3FB25974D` | `email+label` | `7754d1c7c89f` | `SRC-20260917-001-0326` / `19152b5fe625` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-20D23AE90249` | `strict_nohit` | `5c3653305b5e` | `SRC-20260917-001-0186` / `84cfa241e22d` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-2F6F3F9D1C96` | `email+label` | `2feb8abd43ea` | `SRC-20260917-001-0488` / `105fc85fc492` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-34BE2070B0C3` | `email` | `804cc75f0e24` | `SRC-20260917-001-0460` / `c77f219f3268` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-36FE4369C504` | `email` | `43598facf45a` | `SRC-20260917-001-0408` / `d9bf68e47468` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-3B0976BBD7D2` | `email+label` | `03fe95ba7b33` | `SRC-20260917-001-0320` / `2bbf52d44fcc` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-3D7E4F270405` | `strict_nohit` | `719cce15bc94` | `SRC-20260917-001-0145` / `25036b466236` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-4234BF9362D5` | `strict_nohit` | `cd72ec6fbd22` | `SRC-20260917-001-0338` / `ac70102e38a2` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-42479EF873C9` | `strict_nohit` | `368755645c76` | `SRC-20260917-001-0290` / `51f22dc75d3e` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-43C4C2B01D13` | `email+phone` | `aec62df84f65` | `SRC-20260917-001-0526` / `b52a8e330d08` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-5833CAFAFB4A` | `strict_nohit` | `5bfa8ed7400e` | `SRC-20260917-001-0309` / `9e9c5195ebb3` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-5D569B218BCB` | `strict_nohit` | `ad6b11d30cb6` | `SRC-20260917-001-0292` / `d6fb3f2bccdf` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-60068B7D4B26` | `strict_nohit` | `4f5620b54ad5` | `SRC-20260917-001-0009` / `84d209deecba` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-67F56D56171D` | `strict_nohit` | `4493d31d6bd4` | `SRC-20260917-001-0089` / `9086e8c3b980` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-707BB2EAB999` | `email+label` | `ee72bdb37c29` | `SRC-20260917-001-0499` / `ebf8604ecd8f` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-74179EC5503C` | `email+label` | `044fed6346d3` | `SRC-20260917-001-0463` / `dc33dd66c6a0` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-7769DE9099A0` | `strict_nohit` | `c954dc28d24c` | `SRC-20260917-001-0110` / `2775876c284b` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-7A2DB0A12023` | `email+label` | `51faab6e8ddd` | `SRC-20260917-001-0446` / `aad300ff9f7f` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-7E808BC017EA` | `strict_nohit` | `ae951193dd5f` | `SRC-20260917-001-0291` / `0c667771ff1e` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-800A59B0EF49` | `strict_nohit` | `d96d050392b6` | `SRC-20260917-001-0403` / `efd08da97364` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-8CBF9789DEBC` | `strict_nohit` | `e528da2fa27b` | `SRC-20260917-001-0426` / `fe562542767e` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-95D639EEE62F` | `strict_nohit` | `d1a84b129b80` | `SRC-20260917-001-0385` / `7f424a07b084` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-A1B1CFE58191` | `strict_nohit` | `79e9622891ab` | `SRC-20260917-001-0159` / `b857459c5a87` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-A36559B6EE7B` | `email+label` | `f62e92b2d95f` | `SRC-20260917-001-0471` / `9f05be7e9ed9` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-B17B68FB5744` | `email+label` | `35686bbb01a0` | `SRC-20260917-001-0500` / `d5ab732fcae8` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-BC627B5B2825` | `email` | `8ad9172c099d` | `SRC-20260917-001-0540` / `e99eb17f9e6f` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-BD22FB12A826` | `strict_nohit` | `4e38e9d5304d` | `SRC-20260917-001-0016` / `5f67df989937` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-BE1DA37DCB0D` | `strict_nohit` | `4d0cf845ee76` | `SRC-20260917-001-0130` / `37141256d54c` | `partial/hold`：AgeClub 同题原发页可读，SOURCE L15 却标京东；出版角色/同版未决。 |
| `KB-71-HEALTH-REPORT-C262B74ED4EB` | `strict_nohit` | `0ed6de37b78f` | `SRC-20260917-001-0096` / `f56fdf909a8d` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-C62A22645357` | `strict_nohit` | `018bb0f50c9f` | `SRC-20260917-001-0425` / `25d5f75e0bc4` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-C6C1DEF14FEB` | `strict_nohit` | `167370dea06e` | `SRC-20260917-001-0012` / `e6130e5a8bb5` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-CA061C585F1C` | `email+label+phone` | `c775bba120b4` | `SRC-20260917-001-0533` / `68ba09839886` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-CB0367F794D4` | `email` | `b6df4ebe8abe` | `SRC-20260917-001-0234` / `f940ed6f27d3` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-CCF2642C9C0C` | `email` | `689f140d3d29` | `SRC-20260917-001-0541` / `bab693a23874` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-CF2C580C1BD1` | `strict_nohit` | `9d0e3370232b` | `SRC-20260917-001-0131` / `680b08f0f1c2` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-CF2ECDEE3C9A` | `strict_nohit` | `4ccec7d18f3e` | `SRC-20260917-001-0115` / `ee2a3ef2095f` | `insufficient/hold`：中国平安 2025 页面属不同期资料，不证旧 PDF 同版或旧主张。 |
| `KB-71-HEALTH-REPORT-D055824F279F` | `phone` | `cd7c3a245eb5` | `SRC-20260917-001-0379` / `dee195412643` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-D359ED56F71E` | `phone` | `5fbb60bdb4ed` | `SRC-20260917-001-0380` / `59acefd98337` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-DAD86059790A` | `strict_nohit` | `1509b1110df3` | `SRC-20260917-001-0042` / `93725f977c94` | `supported/qualified`：SOURCE L2/L15 与 AgeClub 2021-10-15 原发页对应；仅历史发布身份，非旧 PDF 同版。 |
| `KB-71-HEALTH-REPORT-DCB9B5017419` | `strict_nohit` | `7a381352e7cd` | `SRC-20260917-001-0397` / `5a2e8ff87764` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-E1296CC0B6FD` | `strict_nohit` | `e7c3d874dbc4` | `SRC-20260917-001-0370` / `042a7994c9e4` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-E143EE97E1AB` | `strict_nohit` | `2cb0e505e613` | `SRC-20260917-001-0126` / `217bfbae78e9` | `local-only hold`：商业计划书；旧宽模式把 business 当联系风险，本轮未外搜私题，未读事实正文。 |
| `KB-71-HEALTH-REPORT-E6B49190D571` | `strict_nohit` | `159b62e8a922` | `SRC-20260917-001-0182` / `6afc5e09877e` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-E761EB68CCE3` | `email+label` | `82603289b95b` | `SRC-20260917-001-0454` / `6047d1f5be9c` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-E830B6F5B9D0` | `strict_nohit` | `7df13417765b` | `SRC-20260917-001-0146` / `79b80ce8bf28` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-E84FF33F9F80` | `strict_nohit` | `472f1e1c4ac1` | `SRC-20260917-001-0043` / `9174bdecaf7a` | `partial/hold`：AgeClub 同题原发页可读，SOURCE L15 却标京东；出版角色/同版未决。 |
| `KB-71-HEALTH-REPORT-EBB1435874A7` | `strict_nohit` | `d83d0b7477d5` | `SRC-20260917-001-0369` / `b902a499bb11` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-EE4CFD7EBF7A` | `strict_nohit` | `95793d18f0da` | `SRC-20260917-001-0262` / `d3cf7b97656e` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-F1E243970EC5` | `email+label` | `e08186e9fa6f` | `SRC-20260917-001-0489` / `8e1d46161f6c` | `hold`：明确联系形态局部风险，仅去敏定位，未审主张。 |
| `KB-71-HEALTH-REPORT-F2FBD96A0EC8` | `strict_nohit` | `108e4bca751e` | `SRC-20260917-001-0554` / `3fbc36aee2a1` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |
| `KB-71-HEALTH-REPORT-F7121108C686` | `strict_nohit` | `8dfe4255012c` | `SRC-20260917-001-0193` / `08f5cddf5526` | `hold`：严格模式未命中，但未取得可定位第一方原发；命题未审、隐私未放行。 |

- 我实际打开 [AgeClub 2021-10-15 同题发布页](https://www.ageclub.net/article-detail/3158)：只可支持 `DAD86059790A` 登记来源 L2/L15 的历史发布主体/题名线索；对 `BE1DA37DCB0D`、`E84FF33F9F80` 的“京东单一 publisher”字段构成待核角色差异，不证明三份旧 PDF 同版。页面含转载授权提示，本补件不复制其联系值或报告长文。
- 我也复用已实际打开的 [中国平安 2025 页面](https://www.pingan.cn/zh/common/cn_news/1766731108110.shtml)，它是不同期自述，不得据此支持 `CF2ECDEE3C9A` 的旧报告现时效果。其他严格未命中的28项仍因无本轮可定位同版一方原页、私人/版权边界或未审命题而 hold；严格无模式不自动触发公开搜索。
- 首轮六条 `supported/qualified` 在本补件中仅保留 `DAD86059790A` 的**狭义历史发布身份**为 `qualified`。另四条处于旧110风险定位集合、一条 `BE1DA37DCB0D` 有出版角色冲突，均降为 `hold`，直到安全命题与权利另证；不是否认其网页存在。**166/166 正式知识仍 review、whole_document_reviewed=false、activation_ready=false，知识状态和 `last_verified_at` 均不变。**
- 此补件不追认“166条代表命题实审”。可复算成果仅为旧110风险证据复用、新56严格分类、1条狭义历史书目候选与其余165的明确缺口。下一步若要推进，应针对本报告中未完成安全命题审查者另建互斥任务，先逐ID剔除联系行±2与私有素材，取得第一方原文/版本/权利后再审，不循环重扫同一批哈希。

<!-- PAISHU_META updated_at=2026-09-29 last_verified_at=null authority_scope=local-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=partial supersedes=none superseded_by=none -->

