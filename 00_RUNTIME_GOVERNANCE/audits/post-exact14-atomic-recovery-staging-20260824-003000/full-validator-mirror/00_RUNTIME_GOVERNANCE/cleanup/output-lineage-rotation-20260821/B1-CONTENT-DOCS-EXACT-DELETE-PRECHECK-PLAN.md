# B1-CONTENT-DOCS 精确删除预检计划

- Schema: `paishu-cleaner/exact-delete-precheck-plan-v1`
- Session ID: `output-lineage-rotation-20260821`
- Batch ID: `B1-CONTENT-DOCS`
- Zone ID: `output-content-docs`
- Run ID: `cleaner-13608567-ddb2-4f4b-9ccc-bd12ff1ef4b1`
- Plan SHA-256: `2453500fcc241c754a626e9bcfb26799d707f112e018fa4f55e6fc8ba4e8b77d`
- `mutation_authority=false`
- `deletion_authority=false`
- 状态：`manual_check`；本计划不授权也不执行删除。

## 版本线与保留项

已证明版本线：大健康投资人报告 HTML/PDF（仅精确文件，不包含整个版本目录）。

| 顺序 | 处置 | 精确路径 | SHA-256 |
|---:|---|---|---|
| v5 | KEEP_CURRENT | `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/内容文档/大健康投资包_AI新业态投资人终版_v5/AI加大健康新业态_投资人报告_核验终版_v5.html` | `cfb4a437e8ebf19792636f887cbd3436e8447cc04b248eece3ed17184ee73088` |
| v5 | KEEP_CURRENT | `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/内容文档/大健康投资包_AI新业态投资人终版_v5/AI加大健康新业态_投资人报告_核验终版_v5.pdf` | `446d03f448f99ea802c0bc39ddca8847dbc979b11049d24a440a134fadb3a336` |
| v4 | KEEP_PREVIOUS | `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/内容文档/大健康投资包_权威来源标准化终版_v4/大健康业态投资人方案_权威来源标准化终版_v4.html` | `93d3835892952ac8e829c621f6d2e549f67e9e1fe0f61a1580030bac338a53e3` |
| v4 | KEEP_PREVIOUS | `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/内容文档/大健康投资包_权威来源标准化终版_v4/大健康业态投资人方案_权威来源标准化终版_v4.pdf` | `e1404903956825ccfb441a53d18189fd1f29acad6b741fbdfa46b89209acae1c` |

## 精确候选

| 候选 | lstat / fingerprint | 预计空间 | 对应保留两版 |
|---|---|---:|---|
| D1 `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/内容文档/大健康投资包_全网数据审校版_v3/大健康业态投资人方案_全网数据审校版_v3.html` | `dev=16777232;ino=219881796;mode=0o644;nlink=1;size=42221;allocated=45056;mtime_ns=1786269487560654369;sha256=e66189fe010a443d3e89c099887f3238c2eae982933fe438cb1c1c9722045c25;fingerprint=ebd0137afd0070ce951da27bd97bdbb708604a91b579b2187423ffa93903d67c` | 42221 B logical / 45056 B allocated | v4 `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/内容文档/大健康投资包_权威来源标准化终版_v4/大健康业态投资人方案_权威来源标准化终版_v4.html`; v5 `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/内容文档/大健康投资包_AI新业态投资人终版_v5/AI加大健康新业态_投资人报告_核验终版_v5.html` |
| D2 `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/内容文档/大健康投资包_全网数据审校版_v3/大健康业态投资人方案_全网数据审校版_v3.pdf` | `dev=16777232;ino=219889411;mode=0o644;nlink=1;size=2714620;allocated=2715648;mtime_ns=1786269518180510680;sha256=e68628c3a1407134ae218d6097abc7ad5aa70951e75f4d37abcfdbaf59fab960;fingerprint=b4ec15dc1071ecaf133504536e08464febbe4a22626fb47136aaf5e9fb3cb6f4` | 2714620 B logical / 2715648 B allocated | v4 `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/内容文档/大健康投资包_权威来源标准化终版_v4/大健康业态投资人方案_权威来源标准化终版_v4.pdf`; v5 `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/内容文档/大健康投资包_AI新业态投资人终版_v5/AI加大健康新业态_投资人报告_核验终版_v5.pdf` |

预计释放：**2756841 logical bytes / 2760704 allocated bytes**。实际释放：`0`；`writes_performed=false`。

## 排除项

- v3 整个目录不是候选；`qa/`、evidence ledger、视觉合同、QA summary、思维导图及其渲染证据全部保留。
- `source`、`QA/qa`、`assets`、`rendered`、`preview`、`scripts`、`设计源` 类目录或文件不进入本计划。
- 只有 1–2 版、不同载体、不同交付线或 lineage 证据不足的 10 组项目均为 P3/P4。
- 三个 symlink 只记录 lstat，未跟随，也不是候选。
- `输出/PPT与演示` 未审计。

## 删除前复核条件

- 重新执行同一 bounded zone 的 fresh SCAN 并确认 Run ID/plan digest/路径集合未漂移
- 逐项复核 realpath、device、inode、mode、nlink、size、mtime_ns、SHA-256 与 fingerprint
- 确认 KEEP_CURRENT 与 KEEP_PREVIOUS 仍存在且 manifest/QA 状态未失效
- 确认无 open handle、hold、symlink、mount、hard-link 或权限漂移
- 取得独立、精确、计划绑定的删除授权与 host/platform permission
- 当前 shipped Cleaner 不提供本计划的删除执行路径；本文件不能作为 mutation token

本计划没有确认 token，不可提交给 APPLY_P0；P0-P4 仅为清理优先级，不是授权或平台权限。
