# CCO 五项有限许可证证据

状态：partial，审查产物完成，等待 Primary / Root 独立验收。
实际身份：paishu-cco-agent；任务：next_license_cco；模式：REVIEW。
实际调用：exec_command、web__run、Python urllib.request 官方只读 HTTPS。
没有执行 professional Skill；所读 SKILL.md 均为许可对象证据。

## 可决策结果

| 资产 | 原分类 | 固定官方内容关联 | 本轮结果 |
|---|---|---|---|
| i-have-adhd | 47 reviewed 中1项 | 58494af57962b2d7a996b4d419474380a299af5e | MIT LICENSE精确；适配差异与本地归属记录吻合。仅基准复核，不计新增升级。 |
| superpowers-verification-before-completion | 85 recorded 中1项 | 8ca22dba9a94f28898bbce59f2537ff4d87c747d | MIT LICENSE精确；正文的名称/Host adapter/metadata差异及既有NOTICE分层复核。没有新增Source候选。 |
| anthropic-frontend-design | 85 recorded 中1项 | 00756142ab04c82a447693cf373c4e0c554d1005 | 历史官方正文除名称完全相同；逐Skill Apache LICENSE精确。候选补显著修改说明及来源记录。 |
| anthropic-webapp-testing | 85 recorded 中1项 | 8a1541c4a3ffa5a20a5a91de0dcf3f0bab1d1ef4 | LICENSE及4个Python文件精确；SKILL仅名称、行尾空格和末尾换行不同。候选补显著修改说明及来源记录。 |
| supabase-postgres-best-practices | 85 recorded 中1项 | f4e22777fd8573537297b568c16e5a45a25927da | 34/35文件精确；唯一差异为_contributing一处尾空格。本地缺完整MIT notice，候选补官方LICENSE及来源记录。 |

历史匹配 commit 是已验证的内容关联快照，不伪称已证实的首次导入事件。
frontend-design 许可证没有明确版权年/主体声明，因此不补造版权字段；
webapp-testing 明确保留 Copyright 2026 Anthropic, PBC.。
Supabase 保留 Copyright (c) 2026 Supabase；MIT完整文本不能用前言字段替代。
MIT notice和Apache相关来源声明必须保留；Apache修改文件须带显著修改说明。

官方依据：
- https://github.com/ayghri/i-have-adhd/blob/58494af57962b2d7a996b4d419474380a299af5e/LICENSE
- https://github.com/obra/superpowers/blob/8ca22dba9a94f28898bbce59f2537ff4d87c747d/LICENSE
- https://github.com/anthropics/skills/blob/00756142ab04c82a447693cf373c4e0c554d1005/skills/frontend-design/LICENSE.txt
- https://github.com/anthropics/skills/blob/8a1541c4a3ffa5a20a5a91de0dcf3f0bab1d1ef4/skills/webapp-testing/LICENSE.txt
- https://github.com/supabase/agent-skills/blob/f4e22777fd8573537297b568c16e5a45a25927da/LICENSE
- https://www.apache.org/licenses/LICENSE-2.0

原始HTTPS访问时间、状态、完整字节SHA-256、官方路径、逐文件diff见
OFFICIAL-BYTE-OBSERVATIONS.json / HISTORICAL-BYTE-OBSERVATIONS.json。
LICENSE-PROOF-INDEX.json 给出五份官方许可证的SHA-256。
预检readset共52个Source文件，结束时全部hash保持。
SourceReview完整文件hash保持；分类仍206 manual /85 recorded /47 reviewed。
未对206 manual项作许可推断；未泛扫338个正文。

## 六个Source候选

CCO-LICENSE-DELIVERY.json 中 candidate_source_changes 列出精确目标、
存在/不存在前态、pre-hash、candidate hash和完整内容diff。
三份来源/NOTICE候选；两个Apache SKILL的显著修改声明候选；
Supabase完整MIT LICENSE候选。仅保存在本审计目录，没有应用。
三份 proposed row 只建议许可证/来源证据字段，保留原分类；
任何分类升级仍需真实落地及Primary/Root验收。

Apache仓库THIRD_PARTY_NOTICES包含fonts、Pillow、FFmpeg、imageio等，
本次限定目录不包含这些组件。该仓库notice不能覆盖不同Skill、
文档Skill专有许可、外部图像、字体或未来依赖安装。
404被记录为所试精确路径不存在，不当作完整仓库无NOTICE的证明。
Supabase的MIT范围依据本地SKILL MIT声明、固定快照逐文件关联与官方LICENSE，
不能推出独立链接文章或未携带资产的许可。

## 残余风险与下一步

较新Supabase正文已加RLS SECURITY DEFINER函数私有schema/执行权限说明。
本地历史文本与新版的技术安全差异已保留完整diff；交技术Owner后续判断，
本轮未更新功能正文。许可链可以核验，技术新鲜度另行验收。
不追溯PAISHU历史原创归属，不把local management owner当作copyright holder。
已存在superpowers NOTICE的自有贡献声明仅覆盖PAISHU拥有或可许可范围。
整个包、未知历史资产、匿名Owner路由、后台模型签证、外部账号均未验收。

Primary可验收本包并送Root决定六个Source候选的精确promotion。
Source promotion、台账分类、Live镜像、Current重建及外部发布各自有边界。
本轮不写Queue、Source、Live、Current或Host Memory；不运行953套；不spawn。
交付closeout由Primary统一完成，本子任务不启动另一条记忆或收尾链。
