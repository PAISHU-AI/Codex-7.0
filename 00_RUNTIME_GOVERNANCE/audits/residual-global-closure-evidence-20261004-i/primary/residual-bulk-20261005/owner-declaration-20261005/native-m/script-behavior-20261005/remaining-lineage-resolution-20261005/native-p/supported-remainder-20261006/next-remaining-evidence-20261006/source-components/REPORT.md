# 第三方依赖固定版本补证（partial）

本批选择社交卡复合包 lock 明确登记的三项依赖，不重复 Addy、Motion 或 Anthropic 的既有映射。冻结后实际发起四次官方请求：三次 npm 固定版本元数据成功，第一次固定提交 LICENSE 请求 SSL 握手超时后停止，等价重试为零。

| 组件 | 本地明确版本 | 官方登记许可 | 官方 gitHead | 本次结论 |
| --- | --- | --- | --- | --- |
| playwright | 1.60.0 | Apache-2.0 | 87bb9ddbd78f329df18c2b24847bc9409240cd07 | 版本、tarball URL、integrity 登记字符串匹配；许可全文失败 |
| playwright-core | 1.60.0 | Apache-2.0 | 87bb9ddbd78f329df18c2b24847bc9409240cd07 | 同上；共用仓库许可请求，未重复获取 |
| fsevents | 2.3.2 | MIT | a7f5d00939b74e141a73131468c4ce48ee0f2197 | 元数据匹配；停止后许可请求未发出 |

本地锁文件 SHA：29058d4ebfcd2def1375c8f2952ca17723a0a385800f168a6a6a2269e090f7ec。package.json SHA：20b0d4fd6651846283c0678687949ec128a9137dcfdcc4bdb5658a1e11dfea92。其 ISC 字段不证明三个第三方依赖的许可证，也不能改变已登记的社交卡上游 AGPL 框架。

本次没有下载 tarball、重算包 integrity、读取本地已安装依赖正文或执行 vendor JS。本地 lock 只证明声明选择；已安装组件是否存在、是否与 tarball 同字节、全部 NOTICE、浏览器二进制及复合包完整范围均未验证。新增三个官方登记事实，新增权利闭环为零，可晋级 Source 候选为零，整包公开分发状态保持。

实际官方 URL、原响应 SHA/字节数、精确输入读集、冻结哈希及输入保护复核均在 RESULT.json。FIRST-FAILURE.json 保留原异常，PUBLIC-LICENSE-READSET.json 保留实际失败 URL；Primary 接管修复。本子任务没有 Source/Live/Current/Queue/Memory/DB/Root/header/ledger/UI/hook 写入。

边界偏差已披露：为处理已授权登记元数据，曾在 /private/tmp/cco-next-metadata.json 创建临时序列化副本；这超出所分配的唯一产出目录。未将其列作交付物、未实施清理，须由 Primary 审核。不能宣称写集完全合规。
