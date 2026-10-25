# A1 计划｜Batch34 全库处置导航 r06 精确续接

- 冻结时间：2026-09-25 20:23（Asia/Shanghai）；负责人 PAISHU。唯一允许变化的记录：`KB-51-AI-ENTERPRISE-DECISION-COGNITION-DOC-AA38AB8352F4`；依据 [Batch33 执行收据](AI_DECISION_SOURCE_DATE_V11_RECEIPT__20260925.md)。本计划只更新导航衍生物与确定性刷新器，不改正式 KB、SOURCE、资产索引、向量或权限。
- r05 JSON 真 SHA `14361893a76bc66ff35e1c02376dff067b2efd978b37e7e82db0e629a37a4c4e`，规范 digest `sha256:40870b78195f535446010f7961206198490ad273f7794e8daed03438306ad30a`；r05 MD 真 SHA `4ab5fb93a3dd149d0b12d74042d7d4acec5d1ebbfc7a39885bf1b128501cf67d`。两者只读，不能覆盖。
- 既有刷新脚本 `scripts/refresh_full_corpus_disposition_ledger.py` SHA `81394a43b46777b07a93cfb8780ca4fcf6ed361456fdef3503f85369e1557a06`；聚焦测试 `tests/test_refresh_full_corpus_disposition_ledger.py` SHA `57fe5448c0a8c73995d818d5d0205c425f248674a4b55e8cb26a130009b90552`。执行前分别再算，仓库外逐字备份。r06 JSON/MD 两路径现为 ABSENT。

## 严格差异门

现时全局目录只准相对 r05 的 `KNOWLEDGE_INDEX.md`、`SOURCE_INDEX.md`、`VERSION_INDEX.md`、`catalog.json` 四个输入变化；其余三个声明输入必须同 SHA。SOURCE_INDEX 的计划前后 SHA 分别为 `4bbb5cf961f860ef60a453407227c299c85cfcc659a40d7ddd977c3421b75067` 和 `f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c22588c1240a1e`，唯一源行从 `source_date=null` 补为 `2025-10-30`，来源路径、指纹和密级不变。只为本固定 r05 digest + 单 ID 开启这项四输入差异；历史 r02–r05 验证路径保持原行为。

该 ID 的 r05 旧当前 MD SHA `f2d9eda41250782fb5f1d405ab53083cca2569c18418be81404f61d132e35c43`；现时 v1.1 SHA `d011014bc6057c8042a20087cb9902aaa59dbea4247f7a7e298c86175c154f9e`；SOURCE SHA `0b6d03b6b33acb8157e00bcc38cd56fca9d77d0ce34ec7d9762e37174d2ae29d`。核对新旧路径、同一 `source_ref/source_ids`、状态 `review/pending_review/internal`、`last_verified_at=null`、`source_date=2025-10-30`、原件行号和不变的 762 条当前记录。不得把源日期加入台账的其他 ID 或改变任何处置类别。

只写刷新脚本、聚焦测试及全新 `FULL_CORPUS_DISPOSITION_LEDGER__r06__20260925.json/.md`；先测试、dry-run，再以本机 Asia/Shanghai 实际生成时间只应用一次，立刻 `--verify-existing` 逐字复算。r06 仅导航，不让本 ID 激活或向量化。输出后复验 763 个当前 ID、93/658/12 状态、80/80 G10、Markdown-first 774 MD/0 错；历史 r02–r05 Markdown 字节兼容。执行收据和全库控制台单独精确更新；任何差异门/测试/权限失败停手，脚本/测试用仓库外备份恢复，新 pair 保留仓库外，不扩写正式知识或数据库。

<!-- PAISHU_META created_at=2026-09-25T20:23:00+08:00 updated_at=2026-09-25T20:23:00+08:00 last_verified_at=2026-09-25T20:23:00+08:00 authority_scope=project-governance-plan source_hash=sha256:183e3a9cebc1b4b315d6f7195b2a10be83ce985e74ba9a9fd276f79ea172b961 freshness_status=current supersedes=none superseded_by=none -->
