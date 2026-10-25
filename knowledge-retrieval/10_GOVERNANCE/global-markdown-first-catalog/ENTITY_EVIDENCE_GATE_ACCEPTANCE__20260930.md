# 实体证据门：本地候选验收

已在项目源码完成实体证据门，尚未部署。

## 行为

- ContextCompileRequest 可显式指定最多16个实体，每项最多200字，拒绝空白。
- 自动识别至少含2个字母和2个数字的完整ASCII标识，包括数字开头编号。
- 只核对实际保留的excerpt和输出citation知识ID，缺失则追加review理由及实体事实弃答约束。
- 通用上下文保留；出现实体不等于命题成立，全部分支claim_support保持not_assessed。
- 纯中文名称需显式提供，字面匹配不等于实体消歧；未证明下游模型一定执行弃答。

## 验证

最终40项服务测试通过、无跳过，含11项新测试。初次测试客户端缺httpx2，
已改为纯ASGI本地HTTP交换，未安装依赖。独立复核指出数字开头标识遗漏，
根已修复并新增正负测试，使用新源码重新取得最终证据。

原4个虚构实体负例的20个已返回chunk按ID和chunk_index只读取回，内容SHA匹配后
本地编译，4/4标记missing并要求实体事实弃答。没有重跑检索，也没有新线上请求。
审计保持344。既有排序结果6/8及7/8未改。

## 文件与边界

- `services/paishu-vector-knowledge-service/app/paishu_kb/knowledge_os.py`
  前：`d45964752df62a12c359d663029e93b1d5e422e6dd45c6d52aa986fee0f22339`
  后：`73a13572ad7ccd370d198d94bd21b26106238c3641d43fc7db8b434249ffae07`
- `services/paishu-vector-knowledge-service/app/paishu_kb/main.py`
  前：`4706859840607e282da71a9622ecb9cf77bc4fb3909a0c4d5c48009608e65840`
  后：`7166b2f6668f64eaa9ab8578bf4017a0463967bed8478fe6be6144043af2762f`
- `services/paishu-vector-knowledge-service/app/paishu_kb/evidence_gate.py`
  前：`absent`
  后：`ca27b1a0f2576ad1451688adad85365ba503f63979c3caf7371895951eec5542`
- `services/paishu-vector-knowledge-service/tests/test_entity_evidence.py`
  前：`absent`
  后：`2de3ba8454fe7ac844edc8a690f7e9bd2c4d0b83584cd3ba5b3623dab3e0bef4`
- `services/paishu-vector-knowledge-service/README.md`
  前：`54452aa34b82e37fccc1a706871e5aaf9bd3f079ce917ce3bb8f2fab2d746133`
  后：`12c04b82aac032e68d134ca00bd1be938785bb7757763535d73c1e99f5acdf93`

运行服务仍未获得此改动。新部署清单限定6个代码文件、代码前态备份、一次指定重启及6次context验收（增加6条读取审计），须精确授权和平台权限。

[本地验收证据](ENTITY_EVIDENCE_GATE_ACCEPTANCE__20260930.json) · [部署精确清单](ENTITY_EVIDENCE_GATE_DEPLOYMENT_PLAN__20260930.json)
