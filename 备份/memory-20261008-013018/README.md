# PAISHU 当前记忆备份

用户指定保存位置。Host和Portable分别备份，不合并、不覆盖原始记忆。

- host-memory.zip：170个选中文件。
- portable-memory.zip：325个选中文件。
- 两包均已实读校验，并在新建临时目录完整恢复、逐件核对原始字节；临时恢复副本已删除。
- 每包带SHA256侧车，BACKUP-RECEIPT.json记录实际结果，selection.json记录精确范围。
- 包含三份聚合记忆、摘要、memory skills、用户注记及五份已存在补充文件。
- 不含原始sessions、archived_sessions、登录配置或Computer History扩展。记忆正文可能包含个人/项目内容，本包为私人数据，未做全包脱敏或加密。
- 备份目录权限0700，ZIP与清单0600。当前工作区不是Git仓库；预置.gitignore供未来建仓时忽略此目录内容，未执行Git级忽略验证。
- 这是同机同磁盘备份，不防磁盘损坏。文件前后读取一致不代表宿主数据库原子快照。
- 用户已放弃的七份旧版本没有重新寻找或生成。本包保留现在实际存在的文件。

## 校验

在本目录执行：

```sh
shasum -a 256 -c host-memory.zip.SHA256.txt
shasum -a 256 -c portable-memory.zip.SHA256.txt
```

可用随包memory_backup.py进行逐成员校验。示例中的SHA从侧车或独立保留的回执取值，不使用来源不明的替换侧车：

```sh
python3 -B memory_backup.py verify --archive host-memory.zip --sha256 <已知SHA256>
python3 -B memory_backup.py restore-test --archive host-memory.zip --sha256 <已知SHA256> --output /private/tmp/paishu-memory-restore-new
```

恢复目标必须不存在，父目录必须存在；脚本拒绝.codex和portable-runtime目标。不要把隔离恢复直接当作Host恢复流程。没有安装调度器、后台任务或自动覆盖机制。
