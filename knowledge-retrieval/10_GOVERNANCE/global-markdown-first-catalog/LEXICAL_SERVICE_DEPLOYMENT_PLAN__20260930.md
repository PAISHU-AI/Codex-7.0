# 本机 lexical 服务更新审批清单

状态：准备完成，等待精确 A2 授权及独立平台权限。尚未写入运行服务。

## 更新范围

同步已验收的 db.py 与新增 lexical.py 到本机部署源码副本和 Python 已安装副本，共 4 个文件。
所有路径、现时前态和候选 SHA-256 绑定于配对 JSON，执行前必须重新校验。

- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/app/app/paishu_kb/lexical.py`
  前：`absent`
  后：`a7a3413ff44ed7a88b3194886cb5b947ae1abb7c0ea87710682103180f6b8982`
- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/app/app/paishu_kb/db.py`
  前：`67c4c0eabf4b9f6e4d9833abbc7653a245a0a6a26f1cc8da14b7d0cc99e8d412`
  后：`8f20d3165578fcd8759bb113faa4f6417ebcf67269cd22be38c1cbb7aecf0c40`
- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/venv/lib/python3.12/site-packages/paishu_kb/lexical.py`
  前：`absent`
  后：`a7a3413ff44ed7a88b3194886cb5b947ae1abb7c0ea87710682103180f6b8982`
- `/Users/hinchamtsang/Library/Application Support/PAISHU/knowledge-service/venv/lib/python3.12/site-packages/paishu_kb/db.py`
  前：`67c4c0eabf4b9f6e4d9833abbc7653a245a0a6a26f1cc8da14b7d0cc99e8d412`
  后：`8f20d3165578fcd8759bb113faa4f6417ebcf67269cd22be38c1cbb7aecf0c40`

## 执行顺序及验收

1. 复核全部前态、候选、服务 plist 及冻结题目指纹。
2. 在 JSON 指定的知识服务外部 backups 路径建立唯一代码前态包，校验内容；
   仅含待替换代码及清单，不含凭据、知识或数据库内容。
3. 先落 lexical.py，再替换 db.py；逐文件验证与候选字节相同。
4. 仅重启 gui/501/com.paishu.vector-knowledge-service；不改 plist 或备份任务。
5. 绕过代理直连本机健康检查。固定 8 题各执行一次 lexical 请求，
   internal、top_k=5、as_of=2026-09-30；预计新增 8 条读取审计。
6. 对账知识数据、集合和 chunk 计数，记录实际命中与失败。
   当前本地候选为 7/8，ECOM-02 仍须保留失败，不承诺 8/8。

已有数据库备份目录可读，未进行恢复测试，且不覆盖备份后的读取审计。
本计划不修改知识数据或数据库 schema，更新前另备份精确代码前态。
任一前态漂移、备份验证失败或健康失败均停止，不自动扩大修复或重发测试。

## 授权理由

用户最初明确排除了从普通“继续”推定服务／数据库等变更获批，要求绑定精确目标、
现时前态、权利、备份及权限。paishu-vector-knowledge-service 的 operations 也要求
部署使用单独 A2 授权。本清单完成可审批准备；平台权限仍独立检查。

可批准范围：上述四文件更新、指定代码备份、一次指定服务重启和八次固定验收请求。

[机器执行边界](LEXICAL_SERVICE_DEPLOYMENT_PLAN__20260930.json)
