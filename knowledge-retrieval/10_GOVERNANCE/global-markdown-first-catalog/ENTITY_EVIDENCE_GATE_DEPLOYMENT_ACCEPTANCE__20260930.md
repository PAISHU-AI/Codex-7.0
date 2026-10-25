# 实体证据门部署验收

## 结果

已按精确授权完成六文件更新、代码前态备份、一次指定服务重启与六次固定 context 验收。
六次接口契约验收 **6/6通过**；这不是答案准确率或检索命中率。

- CROSS-01、CROSS-04：not_requested，未把通用问题误标为实体缺失。
- NEG-01至NEG-04：missing，review要求复核，实体专属事实弃答约束为true。
- NEG-02：显式中文 required_entities 已通过真实接口传递并列入缺失实体。
- 所有响应 claim_support=not_assessed，execution_authority=false，无 embedding 请求。
- 通用上下文保留；没有生成最终答案，未测试生成模型是否遵循约束。

## 对账

读取审计 344 → 350，恰新增6条。
文档与集合摘要、启用数量及chunk数量前后相同；启用文档80。
六请求各一次，无重放；未调用Provider、未改排序或知识状态、SOURCE、向量、集合。
服务重启退出0，直连health正常；六目标文件逐项与批准候选SHA一致。

## 未闭合边界

已闭合的是本次部署及上下文证据约束契约。纯中文实体需显式传入，字面出现不等于
实体消歧或命题成立。下游生成模型是否遵循弃答尚未验证；此前7/8和6/8检索结果、
ECOM-02及CROSS-03/06排序缺口均保持，不因本轮6/6而改写。

## 文件与证据

- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/app/app/paishu_kb/evidence_gate.py`
  前：`absent`
  后：`ca27b1a0f2576ad1451688adad85365ba503f63979c3caf7371895951eec5542`
- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/app/app/paishu_kb/knowledge_os.py`
  前：`d45964752df62a12c359d663029e93b1d5e422e6dd45c6d52aa986fee0f22339`
  后：`73a13572ad7ccd370d198d94bd21b26106238c3641d43fc7db8b434249ffae07`
- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/app/app/paishu_kb/main.py`
  前：`4706859840607e282da71a9622ecb9cf77bc4fb3909a0c4d5c48009608e65840`
  后：`7166b2f6668f64eaa9ab8578bf4017a0463967bed8478fe6be6144043af2762f`
- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/venv/lib/python3.12/site-packages/paishu_kb/evidence_gate.py`
  前：`absent`
  后：`ca27b1a0f2576ad1451688adad85365ba503f63979c3caf7371895951eec5542`
- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/venv/lib/python3.12/site-packages/paishu_kb/knowledge_os.py`
  前：`d45964752df62a12c359d663029e93b1d5e422e6dd45c6d52aa986fee0f22339`
  后：`73a13572ad7ccd370d198d94bd21b26106238c3641d43fc7db8b434249ffae07`
- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/venv/lib/python3.12/site-packages/paishu_kb/main.py`
  前：`4706859840607e282da71a9622ecb9cf77bc4fb3909a0c4d5c48009608e65840`
  后：`7166b2f6668f64eaa9ab8578bf4017a0463967bed8478fe6be6144043af2762f`

代码前态备份：`/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/backups/entity-evidence-deploy-preimage-20260930.zip`
SHA-256：`7086bace3e247b1f8c4f983291e197e870dc1ee29de7192cd1d20eabc7225b39`

[ENTITY_EVIDENCE_GATE_DEPLOYMENT_RECEIPT__20260930.json](ENTITY_EVIDENCE_GATE_DEPLOYMENT_RECEIPT__20260930.json)
SHA-256：`9c68ca28c7bf8bfa8a65550d3c141b73121123e9f89dea8038f3f0067fe75968`

[ENTITY_EVIDENCE_GATE_ONLINE6__20260930.json](ENTITY_EVIDENCE_GATE_ONLINE6__20260930.json)
SHA-256：`1f359fb9376c615212e2ddb30199299b5ce6181aa6a959be7f02244794898b87`
