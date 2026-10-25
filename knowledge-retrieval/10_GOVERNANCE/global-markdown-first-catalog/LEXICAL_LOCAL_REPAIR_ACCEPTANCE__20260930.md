# 中文 lexical 本地修复验收

## 结果

本地候选已接受，尚未部署。固定八题的预期 ID Hit@5 为 **7/8**。
原线上版本同题为 0/8；本次通过候选源码直接执行只读 SQL，不能把两者写成
已部署前后对比。ECOM-02 的固定预期 ID 仍未进前五，保留失败计分。

## 实际修改

仅修改项目服务源码 db.py，新增 lexical.py 和 test_lexical_recall.py。
中文问句采用相邻二字片段与拉丁词元，去重并限制输入为 512 字符、128 词元；
候选至少匹配 min(2,词元数)，按 eligible 内文档频率、标题权重和正文长度排序。
无专属问法词典、预期 ID 映射或阈值全局下调。
原非中文 trigram 路径及 exact/semantic/relationship 保留；eligible SQL 与其后
既有函数逐字节相同。SOURCE、知识正文、状态、索引、运行服务均未修改。

## 验证

- 服务测试 29/29 通过，0 skipped，其中新增 9 项。
- 5 项真实 PostgreSQL 行为测试使用 CTE 合成数据和只读事务，未建表或写入数据。
- 覆盖长正文、短词、英文旧路径、无关问题、特殊字符，以及机密、review、停用、
  inactive chunk、跨集合、未来、过期、metadata 与知识类型过滤。
- 固定八题 ranks：3、未命中、1、1、1、1、3、1。
- 当前 80 个 enabled 文档下，每题候选查询与重排耗时 140–204ms，非负载测试。
- 读取审计保持 336；数据库 chunks 保持 29847；enabled 保持 80。
- 本轮线上搜索 API 请求为 0，Provider 请求为 0。
- CIO Owner 独立只读审查接受候选，无阻断发现；痕迹保留检查 B2 为 no-op。

## 未闭合边界

运行服务仍使用旧 db.py。下一执行边界为精确绑定的服务更新与重启、对应备份及
权限，以及新线上请求产生的审计记录。本次未作这些操作。
ECOM-02 仍是排序缺口；本地 7/8 不能宣称全库准确率或全量检索闭环。
词元交叉扫描的开销随 eligible 规模增长，扩大语料前需重新验证执行计划与耗时。
诊断会话阈值不等于服务连接实测阈值，本次没有补造该证据。
知识格式治理已有闭合记录保持原指纹；本轮未修改知识，不重跑 G10。

## 文件指纹

- `services/paishu-vector-knowledge-service/app/paishu_kb/db.py`
  前：`67c4c0eabf4b9f6e4d9833abbc7653a245a0a6a26f1cc8da14b7d0cc99e8d412`
  后：`8f20d3165578fcd8759bb113faa4f6417ebcf67269cd22be38c1cbb7aecf0c40`
- `services/paishu-vector-knowledge-service/app/paishu_kb/lexical.py`
  前：`absent (new file)`
  后：`a7a3413ff44ed7a88b3194886cb5b947ae1abb7c0ea87710682103180f6b8982`
- `services/paishu-vector-knowledge-service/tests/test_lexical_recall.py`
  前：`absent (new file)`
  后：`41d40386fbf1a8486f64ae5029384fab6987b8316813e07a019cadd83ab00784`

完整逐题结果、实际测试日志、限制与绑定见 [LEXICAL_LOCAL_REPAIR_ACCEPTANCE__20260930.json](LEXICAL_LOCAL_REPAIR_ACCEPTANCE__20260930.json)。
