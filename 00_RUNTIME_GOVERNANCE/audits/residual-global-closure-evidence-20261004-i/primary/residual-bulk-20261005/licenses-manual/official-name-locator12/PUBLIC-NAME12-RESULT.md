# 官方名称定位 12 项结果

状态：partial；本轮定位已完成，权利闭环未完成。

实际进行了 11 个公开名称检索，并固定两个官方项目的完整 Git tree、实际 Skill blobs 与许可文件。官方名称仅作线索；未发送本地正文。

anthropics/financial-services-plugins 真实 API 重定向至 anthropics/financial-services；当前固定提交 574ed3624aebd0418c7e96cd101262f30210ab26。NousResearch/hermes-agent 固定提交 af90026aa09949579bd423d24def3d38f743cde0。

3-statement-model、comps-analysis、dcf-model、lbo-model、merger-model 找到官方同名文件。当前 19 个公共 Skill blobs 的 SHA 全部不同于本地历史/当前 SHA。Nous 2026-05-07/08 两个历史固定版本的 10 个公共 blobs 同样不匹配；仅移除额外元数据、移除 attribution、引用描述的公共变换也未产生精确 SHA 匹配。

本地这 5 个 Skill 约 2.3–2.5KB，历史官方版本约 5.4–49.3KB。此差异说明必须补足实际改编/摘要来源链；同名、描述相同和领域相似都不能替代。

完整官方 Apache-2.0 许可已保留。Nous Skill 明确作者为 Anthropic、经 Nous Research 改编且声明 Apache-2.0；其仓库根 MIT 不覆盖该来源声明。完整固定树中对应根/finance 范围未发现 NOTICE 文件；Apache 附录的版权占位符不作为真实 copyright owner 证明。

| Skill | 本批分类 |
| --- | --- |
| 3-statement-model | official-same-name-licensed-files-found-byte-lineage-unresolved |
| accounting-bookkeeping | no-exact-name-file-in-two-complete-official-fixed-trees |
| budget-forecasting | no-exact-name-file-in-two-complete-official-fixed-trees |
| cashflow-reporting | no-exact-name-file-in-two-complete-official-fixed-trees |
| comps-analysis | official-same-name-licensed-files-found-byte-lineage-unresolved |
| data-cleaning-table | no-exact-name-file-in-two-complete-official-fixed-trees |
| dcf-model | official-same-name-licensed-files-found-byte-lineage-unresolved |
| financial-statement-analysis | no-exact-name-file-in-two-complete-official-fixed-trees |
| invoice-reconciliation | no-exact-name-file-in-two-complete-official-fixed-trees |
| lbo-model | official-same-name-licensed-files-found-byte-lineage-unresolved |
| merger-model | official-same-name-licensed-files-found-byte-lineage-unresolved |
| statistics-analysis | no-exact-name-file-in-two-complete-official-fixed-trees |

结果：候选 0，具体权利证据缺口 12，安全排除 0。其他 7 项仅能记录本次两个完整官方树没有同名文件，不能声称全球不存在。

SourceReview 与 24 个本地文件 SHA 保持不变；上一批全部证据哈希保持一致，NEXT11 仍未深审。未写 Source、Live、Current、Queue、Memory、Root/UI/hook；未调用专业 Skill 或启动额外测试/构建。

下一步：由 Primary 接受本次新增官方定位证据，追溯绑定实际本地 SHA 的 global-codex-sync 原始安装/编写回执及逐组件改编链；只有该链成立后才提出许可/attribution 修复候选。

官方固定来源：[Anthropic LICENSE](https://github.com/anthropics/financial-services/blob/bb4a2b3e53cf27f8900b33ed6a2d95ed32e57f1d/LICENSE)、[Nous 历史 3-statement Skill](https://github.com/NousResearch/hermes-agent/blob/fce58cbe2e02728377935e5e329f34b61474c1de/optional-skills/finance/3-statement-model/SKILL.md)。
