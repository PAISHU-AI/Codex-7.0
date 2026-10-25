# 排序确定性补丁部署验收

已按用户精确批准完成两份db.py更新、前态备份、指定服务重启及三次固定检索。
两目标SHA与批准候选一致；ZIP前态逐项验证；重启退出0、health正常。

## 结果

- ECOM-02、CROSS-03、CROSS-06各执行一次lexical/internal/top5，均返回5个资料块。
- 15个返回均在现有active/internal manifest内，来源可追溯。
- 三个固定expected均未进前五，保留原标签，不宣称召回质量改善。
- 读取审计350→353，恰新增3条；文档与集合摘要、启用数量和chunk数量不变。
- 本轮无Provider调用、无知识正文或状态修改、无向量/集合变更。

41项部署前测试及源码审查支持有界排序确定性修复。三次线上请求仅验证部署后
接口可用、返回边界及审计，不是重复请求稳定性试验，也不是全库检索质量认证。
此前消费者6/6是固定样本结果，知识两份修订及r35/r21/r19保持有效。

## 完整指纹

- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/app/app/paishu_kb/db.py`
  前：`sha256:8f20d3165578fcd8759bb113faa4f6417ebcf67269cd22be38c1cbb7aecf0c40`
  后：`sha256:239ec0c3c9b07907ab29c0ed05ed725c0ba85243728c55a4c6fd5c6e11c3dd61`
- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/venv/lib/python3.12/site-packages/paishu_kb/db.py`
  前：`sha256:8f20d3165578fcd8759bb113faa4f6417ebcf67269cd22be38c1cbb7aecf0c40`
  后：`sha256:239ec0c3c9b07907ab29c0ed05ed725c0ba85243728c55a4c6fd5c6e11c3dd61`

备份：`/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/backups/ranking-order-deploy-preimage-20260930.zip`
SHA：`sha256:4a50d25dc012379996b20117a3c95b8ddaf7b2e1836541391c4d623399d81b9e`

[部署收据](RANKING_ORDER_DEPLOYMENT_RECEIPT__20260930.json) · [三次线上记录](RANKING_ORDER_ONLINE3__20260930.json)
