# CCO 第二波十项有限许可证据

状态：partial。实际 CCO 同一命名会话完成审查，等待 Primary / Root 验收。
本轮独占 license-batch2；第一波目录由 Primary 修复，本轮未覆写。
仅选元数据/NOTICE/来源记录已有明确官方 URL、commit 或 ZIP 版本的十项。
冻结范围：7 recorded、3 manual，151 个 Source 文件；未泛扫338正文。

## 已执行的官方核验

| 资产 | 固定来源关联 | 实际证据与判断 |
|---|---|---|
| superpowers-finishing-a-development-branch | obra/superpowers 8ca22dba | MIT LICENSE 精确；SKILL 名称、Host adapter、metadata 与清理权限规则差异已有完整diff；贡献NOTICE仍限定可许可权利。 |
| superpowers-receiving-code-review | 同一8ca22dba | MIT LICENSE 精确；SKILL 适配和外部回复授权说明差异完整保留。 |
| superpowers-requesting-code-review | 同一8ca22dba | MIT LICENSE 精确；SKILL及code-reviewer模板的Owner/Host适配差异完整保留。 |
| superpowers-systematic-debugging | 同一8ca22dba | 12个上游比较文件中10个精确；SKILL与find-polluter.sh有完整diff。未运行任何供应商/诊断脚本。 |
| superpowers-using-git-worktrees | 同一8ca22dba | MIT LICENSE 精确；SKILL的权限拒绝、ignore-file、安装与Host适配差异完整保留。 |
| paishu-editable-html-generator | PAISHU-AI/Claude-design-html-to-pptx 6f9fa6df + 四个固定NPM版本 | 来源SKILL/reference两个SHA及MIT LICENSE精确；四个vendor主JS与本地许可证均精确匹配官方版本tarball。主实现权利和内嵌依赖未全审，保留manual。 |
| professional-skill-factory | kangarooking/cangjie-skill 5f03a4cd | 原始SKILL/许可证SHA精确，现存provenance的MIT权限正文除空白完全相同；本地改编方法非原文精确复制，整体内部用途许可证的外部许可条件仍有效。 |
| qiaomu-bento-ppt | joeseesun/qiaomu-bento-ppt 55c63c83；nyblnet/bento 030a81a9 /v1.0.10 | 原始Skill37/43文件精确，6个修改/改名文件均已定位原版并保留diff；Bento壳、3份文档与许可证5/5精确。字体/OFL和头像/二维码等资产许可不可被代码MIT替代。 |
| quarkclouddrive | 官方ZIP 1.0.20 | 初HTTPS握手超时后curl真实成功；档案SHA与来源记录完全一致。CRC/路径检查通过，14/15可比文件精确，唯一SKILL差异保留。ZIP无许可证文件，继续manual。 |
| web-design-guidelines | vercel-labs/agent-skills 063bee94 | 包装器字节精确，README声明MIT；最新HEAD仍同一commit，LICENSE精确路径404。完整许可/版权声明缺失，继续manual，不拿另一个指南仓库许可证替代。 |

所有官方URL、原始访问时间、HTTP结果、固定版本、字节SHA和完整diff见：
OFFICIAL-BYTE-OBSERVATIONS.json、SUBCOMPONENT-OBSERVATIONS.json、
QUARK-ARCHIVE-OBSERVATION.json、QIAOMU-PATH-RENAME-OBSERVATION.json。
夸克ZIP：4e57e4328c80cf539caf518d6e773b4efee4a096f9822bf46acd0201762cfc24。
最初网络失败及原改名路径404均保留；成功续查分别保存，不覆写失败事实。

## 版权及NOTICE边界

- Superpowers原权利声明保持 Copyright (c) 2025 Jesse Vincent；
  当前NOTICE的PAISHU贡献仅覆盖其拥有或可许可部分，非历史title证明。
- HTML/PPTX机制来源保持 Copyright (c) 2026 PAISHU_AGI，不改写为PAISHU。
  NPM主库版权及许可证逐文件保留；JSZip MIT/GPL可选只作用于JSZip，
  pako等内嵌依赖仍有独立notice范围，不能由主包MIT代替。
- cangjie固定许可证只有 Copyright (c) 2026，没有具名权利人；
  不把GitHub账号补为法律版权人，也不以它解除工厂自有部分内部用途限制。
- Qiaomu版权保持向阳乔木；Bento版权保持The Bento authors。
  壳明确声明Fraunces和Instrument Sans字体OFL-1.1；现有壳未附完整OFL正文。
  原始图片字节对应仅证明公开源关联，代码MIT声明不是具体图片/肖像授权。
- Quark来源和安装范围不证明分发许可证；Vercel依赖指南不是包装器自身来源。
- 本轮没有新增许可授予，没有追溯归属，没有整包分发结论。

## 八个精确Source候选

CCO-LICENSE-BATCH2-DELIVERY.json列出七份新证据/NOTICE补充候选：
五个Superpowers、Qiaomu、HTML vendor范围各一份。
另有完整skill-source-review.json候选，仅改五个Superpowers的
source_review与attribution_evidence两个证据字段，指向现存NOTICE；
全部redistribution_status及其余333行保持。

每个候选有精确目标、不存在/现存前态、pre-hash、完整内容、完整diff与SHA。
所有候选仅保存在本审计目录，Source apply=0。
台账起始分类206 manual /85 recorded /47 reviewed；最终实际观察为206/82/50。
本波十行及151个Source文件均未变，本CCO新增升级0。
七份说明不会解除字体、图片、自有改编、transitive依赖或供应商许可缺口。
即使Root接受本证据包，也不能据此称完整十项Skill已获外部分发权。

## 实际调用与下一步

真实身份为paishu-cco-agent，复用原命名会话；未fresh-spawn，未派生子Agent。
实际工具：exec_command、web__run、Python HTTPS/npm档案选择读取、curl、
zipfile/tarfile在内存中有限读取；未安装、未运行所审Skill。
注册配置及实际职责产物可支持一次named CCO行为证据；
不能推出隐名路由、后台模型、外部账号、实际沙盒强制策略或全系统验收。

Primary先验收官方字节和逐文件判断，再送Root决定八个具体Source候选。
Source分类、Live镜像、Current、Queue、Memory、provider/account写入均为0。
151个Source文件hash保持；全台账发生并发漂移，首次self-validation退出1。
基准527489724d36597883a210421d30fc8fc899d28cea983930bd82df6052bba0cf
变为48d248c72198c43c6f2972829ab2a837193371909f6715f6a8c0bda8e08dfbc1。
本波selected row未变；全manifest候选旧prehash失效，不得应用。
Primary应在自身当前基准重建五行证据字段候选，保留其他已发生的变更。
七个新增说明候选前态仍有效。Current不重建，953不运行。
收尾由Primary统一执行，本子任务不建立另一条记忆/closeout链。

<!-- PAISHU_META updated_at=2026-10-03T09:39:03.050296+00:00 last_verified_at=2026-10-03T09:39:03.050357+00:00 authority_scope=project source_hash=sha256:527489724d36597883a210421d30fc8fc899d28cea983930bd82df6052bba0cf freshness_status=intake-candidate supersedes=none superseded_by=none -->
