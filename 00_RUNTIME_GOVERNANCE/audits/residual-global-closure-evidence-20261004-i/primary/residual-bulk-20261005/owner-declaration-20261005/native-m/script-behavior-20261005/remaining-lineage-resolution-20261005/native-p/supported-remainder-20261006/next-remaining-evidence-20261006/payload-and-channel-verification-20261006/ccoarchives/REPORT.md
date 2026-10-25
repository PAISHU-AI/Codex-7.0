# 官方依赖许可载体核验

本次精确三个官方 tarball 在内存完成验证，实际请求3次，命令退出0，stderr为空。完整 argv、stdout、stderr、退出码均先保存，随后才解析 proof。三个实际 SHA-512 base64 均与冻结 lock SRI 完全一致，未把此前字符串比对当作包字节验证。

| 包 | 版本 | tar 成员 | 声明展开字节 | 固定仓库 LICENSE 逐字节匹配 | 已读根法律载体 |
| --- | --- | ---: | ---: | --- | --- |
| playwright | 1.60.0 | 62 | 4912098 | 是 | LICENSE、NOTICE、ThirdPartyNotices.txt |
| playwright-core | 1.60.0 | 106 | 12469960 | 是 | LICENSE、NOTICE、ThirdPartyNotices.txt |
| fsevents | 2.3.2 | 6 | 156422 | 是 | LICENSE |

Playwright两份 LICENSE SHA256：45873d00a0dd243596deb4aa23b2493b3d1f0671921bf2538ea431d7380220eb。
fsevents LICENSE SHA256：2a8a5d6197bb97a018b8a190dd3ed853d750ca87c8e80c17aad41d6c6ff448e1。
三个 package/package.json 名称与版本均匹配指定包；只保留允许的包元数据字段。fsevents 的完整已解析有界 tar 头集中，没有发现所列 LICENSE/NOTICE 名称之外的法律载体；这不是对其他分发路径或完整复合包 NOTICE 义务的无条件结论。

实际读取三个 tar 的全部有界目录头；每包≤25MiB压缩、≤1000成员、声明展开≤50MiB。拒绝绝对/遍历/链接/特殊成员及重复路径。只读取精确 package 根法律文件和 package.json，未读取其他 vendor 成员正文，未运行或导入 vendor code。tarball 未落盘、未解压到文件系统；法律文本原字节保存在本目录。没有临时目录或 HOME 写入，没有修改来源、运行态、Current、Queue、Memory、DB、Root、UI或hook。

本任务 complete 仅指上述许可载体核验范围，等待 Primary 独立接受。实际包内哪些依赖被装入本地/Current、是否逐字节匹配及完整复合包分发条件，仍需 CTO 证据和独立权利审查。本批不产生新许可授权、不升级整包 rights 状态、不建立 Source 晋级候选。

全部实际 URL、响应大小/哈希/SRI、法律成员 SHA、命令回执及输入 pre/post 哈希均在 RESULT.json 和 ACTUAL-PROOF.json。
