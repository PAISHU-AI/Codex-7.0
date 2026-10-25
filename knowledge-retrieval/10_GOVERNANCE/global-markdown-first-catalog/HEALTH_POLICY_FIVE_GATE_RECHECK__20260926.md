# 五健康政策候选：旧 A1 精确事务合并门禁复核（2026-09-26）

## 结论

旧 [`HEALTH_POLICY_FIVE_ID_EXACT_LOCAL_TRANSACTION__20260926.md`](HEALTH_POLICY_FIVE_ID_EXACT_LOCAL_TRANSACTION__20260926.md) 本轮实算 SHA-256 `11b7b36ae2cfc514720a4653c7b94a029749ed8f46085e2a6d0c1507c1d19a9e`，文件与其 22 目标预态**没有机械哈希漂移**：先检查脚本仅读文件后，实际运行 `python3 -B scripts/preflight_health_policy_five_candidates.py --project-root .` 返回 `ok=true`、`mode=read_only`、业务日 `20260926`、5 对旧/候选 MD 和 SOURCE、14 个前态文件、22 个精确目标（10 改、12 新）、0 碰撞，摘要仍为 `2730183658dd467661a0825b4cd49860e946554805f1a81b5890af665534735c`；同时明确 `execution_ready=false`、`mutation_authority=false`。

决定性的**不是字节漂移，而是后续语义/路线裁定**：[`HEALTH_POLICY_FIVE_SEMANTIC_IDENTITY_GATE__20260926.md`](HEALTH_POLICY_FIVE_SEMANTIC_IDENTITY_GATE__20260926.md) 真 SHA `18f470e3ee483385ec8fe0a6abbc49a191b10f2b04110ab76a8f7fcf9f9e7ca5` 判旧五草稿只纠正局部政策句，不能继承整篇行业/项目报告稳定 ID；[`HEALTH_POLICY_FIVE_SPLIT_ROUTING_DECISION__20260926.md`](HEALTH_POLICY_FIVE_SPLIT_ROUTING_DECISION__20260926.md) 真 SHA `1746b199c06285465f284ce5bcd239def5bb4fef95652eeb8df92d6f490e74e3` 已选择“五条独立政策卡候选＋旧五 ID 留 review”的后继路线。旧 22 目标/旧摘要因此**语义失效、不得执行或作为新路线 A1 授权绑定**，即使后来备份与平台权限齐备亦然。没有正式事务、授权、SOURCE 登记、索引切换或向量发布。

## 冻结与本轮只读检查

- r08 JSON 真 SHA `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；原同 ID 预发布包 README 的 SHA 由旧预检核对为 `ece6fc286c5230b7665af4ee66a732cdfa12d1e5fbc325311069690aca642dc2`。当前五份旧正式 MD/SOURCE 仍是下表真字节，`review / pending_review / internal`、`last_verified_at=null`；旧来源是转写，不因政策一方原页找到就变成政府 SOURCE。
- 独立卡候选包 [`health-policy-five-independent-prepublication/README.md`](health-policy-five-independent-prepublication/README.md) 本轮真 SHA `c8d225155d16448ee59bd89e1eaabc0351578b2b3cede4cc6017ddc68994c441`；其五草稿/五 URL 引用的当前 SHA 已逐个再算，均与该 README 表一致。五拟用 `81` 资产目录本轮均不存在，候选 ID 未分配、SOURCE 编号未登记。第五草稿现为 `046a32b4d30216ce40ae71b528384c3cabb4f0e6344c53e648749262338ee563`；早期第五补证回执载的 `a378c8...` 是先前候选版本，不可当现字节。
- 本轮仅重读既有项目一方审计与来源权利记录，**未在此 QA 重新打开外部网页**。下表 URL/正文身份继承 [`HEALTH_POLICY_12_FIRST_PARTY_CURRENTNESS__20260926.md`](HEALTH_POLICY_12_FIRST_PARTY_CURRENTNESS__20260926.md)、[`HEALTH_POLICY_FIVE_SOURCE_RIGHTS_SCOPE__20260926.md`](HEALTH_POLICY_FIVE_SOURCE_RIGHTS_SCOPE__20260926.md)、[`HEALTH_POLICY_DRUG_SHARE_TARGET_PRIMARY_RECOVERY__20260926.md`](HEALTH_POLICY_DRUG_SHARE_TARGET_PRIMARY_RECOVERY__20260926.md) 的已读范围；搜索摘要与 403/超时页不算已读。当前各政策的法律/医学现行适用性未由本报告再认证。

| 旧完整 ID（仍为 review） | 旧 MD 当前真 SHA-256／已登记旧 SOURCE 真 SHA-256 | 独立政策候选键（非 ID）与本轮一方证据边界 |
| --- | --- | --- |
| `KB-71-HEALTH-REPORT-074FD6402746` | `c3240e701df4975057362f511c361492898ba882d622620b3bd223938bac2b2a`／`SRC-20260917-001-0355`: `46420bf6e6a83db76328922744141646e2caacd8fdaaaf3766e9a62ae2be7e6a` | `CAND-81-PORTLAND-FRT-EXCEPTIONS`；既有审计已读 Portland [§34.10.030](https://www.portland.gov/code/34/10/030)、[§34.10.040](https://www.portland.gov/code/34/10/040)，可窄述私人实体公共场所/例外。历史版次、个案法律适用和页面再版许可未闭合；不能替代中信证券 2020 安防全报告。 |
| `KB-71-HEALTH-REPORT-775C81CD57D6` | `b91320b3588521bffec76c5af5638796989c9490bce252722d7461f9489caeb3`／`SRC-20260917-001-0249`: `dd5cd908f4535956abe01532ad27ae512d8cb22e78e06eacb37028c2c1c2618b` | `CAND-81-CN-ESSENTIAL-MEDICINES-VERSIONS`；2012 目录仅历史版，2026 新通知称 2026-09-01 施行。中央 [通知页](https://www.gov.cn/zhengce/zhengceku/202607/content_7074868.htm) 在不同核验轮次有 403/可读差异；独立包此次以新疆卫健委可读转载锁版，正式 SOURCE 必须按实际可读主体命名，附件品种/地方执行未核。旧“基药扩容投资判断”不随版次卡获准。 |
| `KB-71-HEALTH-REPORT-DCB9B5017419` | `7a381352e7cdfa297e3c08056e77c1adbb4ee996d61b918c103dfd4df9c50e29`／`SRC-20260917-001-0397`: `5a2e8ff8776451aa8da3c6b3ab4504a6be9bf13c9fae06fc58d170ba42498814` | `CAND-81-SH-9073-HISTORICAL-SCOPE`；[上海市规划](https://www.shanghai.gov.cn/shssewzxgh/20200820/0001-22403_597381.html) 支持上海十二五地方“9073”，所读国家规划不证“全国统一”；无全国全域排他查证，旧项目人口/客群与可行性未验。 |
| `KB-71-HEALTH-REPORT-F396C4ADFBDA` | `c6315536f2f08064cd43cfe3173bf4441da4ca24310a72a2aa5a44dbf736324f`／`SRC-20260917-001-0555`: `11e9ac18ee68ecb2550add25622ee43f9ac407e167b5ce292c3d75d507c1bbf6` | `CAND-81-CN-FOOD-12TH-OUTPUT-TARGET`；[工信部规划 PDF](https://www.miit.gov.cn/cms_files/filemanager/oldfile/miit/n1146290/n1146402/n7039597/c7062937/part/7062938.pdf) 的一万亿元是 2015 **产值目标**，非后验实绩/2026 市场规模；旧高盛高华整篇研报权利和增长判断未闭合。 |
| `KB-71-HEALTH-REPORT-F493DE88FB31` | `071a126e43bcb0dab7d4c4345e49b89f8c131054a5bed8abf9c999b1b5ba67c2`／`SRC-20260917-001-0366`: `8d6284f365d270eac02e19e69ae2bfc4e65d9eb8a3e08425d90dd4eca64fb683` | `CAND-81-CN-PUBLIC-HOSPITAL-DRUG-SHARE-2017`；补证已读 [国办发〔2017〕37 号第 25 项](https://app.www.gov.cn/govdata/gov/201705/05/404103/article.html)，只支持前四批试点城市公立医院**总体**到约 30% 的历史目标。2017 的 31% 后验和 2026 现行考核仍未在独立候选中获证，不能写每院硬阈值或替代康复器械报告。 |

## 合并门禁清单：什么可机器查，什么仍等 Owner

| 门 | 当前只读结果／可机械复验 | 尚需 PAISHU 判断或新授权 |
| --- | --- | --- |
| 旧计划指纹、空位、计数 | 旧专属预检 `ok=true`，14 前态、5 旧 MD/SOURCE、10 候选、0 碰撞、22 目标摘要吻合；其脚本只检字节/结构，不检主题。 | 语义身份门已否决同 ID 替代。**停止引用旧 22 目标摘要**；不得因脚本通过而授权执行。 |
| 路线唯一性和 ID | 后继决议明确独立政策主题；旧五正式卡保持 review。五个拟用 81 目录和当前目录均未见正式落盘；新卡 SHA/URL 引用可机械核。 | 知识 Owner 对独立五卡的正文级去重、`81.xx` 映射、稳定新 `knowledge_id`、每资产新 SOURCE ID **首次分配**作最终决定；若改回整篇修订需另编同范围报告摘要，不可两路并行。 |
| 一方/适用性 | 已有 12 政策一方窄审：Portland 例外、2012/2026 目录版本、上海地方范围、2015 产值目标、2017 试点总体目标。第五独立卡仅 2017 目标口径补证；当前草稿哈希已变更并由新 README 记录。 | 正式卡逐句锁定原发布/政府转载身份、读到的正文版本/页条、事件时间与施行时间；获取失效/现行更新或只限定历史。药占比 31% 后验/2026 规则、基药附件品种、旧项目/行业预测不得偷渡。法律、医学、投资高影响不授 `usable`。 |
| 来源权利与敏感 | [`HEALTH_POLICY_FIVE_SOURCE_RIGHTS_SCOPE__20260926.md`](HEALTH_POLICY_FIVE_SOURCE_RIGHTS_SCOPE__20260926.md) 已区分短事实/URL 引用与全文复制；未找到可重发官方网页/PDF 全文或旧商业报告的许可。 | PAISHU 审各新来源卡是否只含必要短事实、作者/机构署名、商用/翻译/图表/Provider 边界和敏感级别；必要许可未得则仅内部 review，外发和全文镜像 hold。 |
| 事务引擎、目标与备份 | [`HEALTH_POLICY_FIVE_INDEPENDENT_LANDING_PREFLIGHT__20260926.md`](HEALTH_POLICY_FIVE_INDEPENDENT_LANDING_PREFLIGHT__20260926.md) 指出现有全局目录构建器不支持对现有目录原子增量，旧 ledger 刷新器又绑定旧五 ID；新资产/索引/全局视图的事务能力尚未验证。 | 先开发并测试**新 ID** 的确定性增量目录/台账及失败补偿；冻结每个创建/修改目标、即时 prehash、排除与空位；在工作区外做精确可恢复备份并实测恢复清单。此处不能照抄旧方案的 22 目标，也不能预设根 marker 必改。 |
| 授权、平台、验收 | 旧 A1 摘要只是计划标识，`execution_ready=false`；预检未写正式资产。 | 取得与新目标集/环境/摘要绑定的 **新 A1** 及独立平台权限后才可落盘；源、KB、每资产四索引、全局 ASSET/四索引/REVIEW_QUEUE/catalog/新台账须同事务。验收唯一当前 ID、旧五不变、来源真 SHA、Markdown-first/G10、活动向量不变。向量/Provider/Live/Current/删除另立门；失败不得用未授权递归删除。 |

若将来只新增五个各含一 SOURCE 的独立 review 资产，历史预检估算为 763→768 当前 ID、658→663 review、853→858 SOURCE、782→787 正式 MD、320→340 索引；这只是条件性验收目标，不是现况或执行承诺。旧报告仍需各自的来源/权利和现时适用性审查。当前可推进的是新路线的只读证据补齐、Owner 语义/权利决议与事务引擎预演；**无一正式 KB/SOURCE/索引切换已获本门禁放行**。
