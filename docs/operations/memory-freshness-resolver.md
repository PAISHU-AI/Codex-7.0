# Memory Freshness Resolver

Owner：CEO → CTO。作用域：项目内纯函数与显式输入的元数据预览。
脚本 `scripts/memory_freshness_resolver.py` 不读取默认记忆根、不写文件、
不合并正文、不生成批准，不修改 Host/Portable Memory、Queue、Live或Current。

## 公共接口

```python
resolve_pair(relative_path, left_bytes: bytes | None,
             right_bytes: bytes | None, review=None) -> dict
```

`relative_path` 是精确、规范化的相对标识，不用于访问文件。两输入均为
完整原始bytes或None；空bytes表示真实空文件，与不存在不同。两侧均
None、错误输入类型或非法相对标识分别抛ValueError/TypeError。函数无I/O，
不读取mtime或时钟，不修改传入review。

结果分类只有：

- `raw_identical`：两侧原bytes完全相同。
- `metadata_only_rollout_path`：限定头部路径值之外逐字节完全相同。
- `left_only` / `right_only`：只有一侧原件。
- `content_conflict`：其他两侧差异。

`raw_equal` 独立报告真实原bytes一致性；`sha256.left/right` 是各自原bytes
SHA，缺失侧为None。metadata-only不等于raw_equal，也不是原始字节验收通过。

`decision` 为select或hold；`selected_side/selected_bytes` 只引用一个完整
原件，从不生成去重、拼接或归一化的新正文。原bytes相同可选left，单侧
可选存在侧；差异需有效结构和绑定的caller review，否则hold。

`retained_inputs.left/right` 始终保留每侧完整原bytes，包括所有唯一附加
段、空白、行尾、二进制字节和历史内容。选active与保存history是两个动作：
较旧完整原件仍在retained_inputs，但不会因此成为active的一部分。
函数没有line-set merge，不能宣称active覆盖两侧独有语义或融合无冲突。

结果固定包含：

```text
review_trust = caller_declared_semantic_review_not_independently_verified
semantic_merge_verified = false
preservation = bytes_retained_only
mutation_authority = false
```

这些字段精确区分字节保全、caller声明的语义审查和真正独立语义验收。
`evidence_id`非空只证明调用方提交了标识，不证明来源存在或事实已核验。

## 最小review

根字典精确键：`relative_path`、`scope`、`as_of`、`left`、`right`。
每侧精确键：`sha256`、`scope`、`validity`、`effective_at`、`reviewed_at`、
`evidence_id`、`reason`。两SHA分别匹配当前完整原bytes，两侧scope必须
等于根scope，relative_path精确匹配；缺项、额外mtime或绑定漂移均hold。

```json
{
  "relative_path": "facts.md",
  "scope": "project:synthetic-example",
  "as_of": "2026-04-01T00:00:00Z",
  "left": {
    "sha256": "<left完整原bytes SHA>",
    "scope": "project:synthetic-example",
    "validity": "verified_valid",
    "effective_at": "2026-01-01T00:00:00Z",
    "reviewed_at": "2026-03-01T00:00:00Z",
    "evidence_id": "caller-left-review-reference",
    "reason": "调用方独立核对后的有效性声明"
  },
  "right": {
    "sha256": "<right完整原bytes SHA>",
    "scope": "project:synthetic-example",
    "validity": "verified_valid",
    "effective_at": "2026-02-01T00:00:00Z",
    "reviewed_at": "2026-03-01T00:00:00Z",
    "evidence_id": "caller-right-review-reference",
    "reason": "调用方独立核对后的有效性声明"
  }
}
```

validity精确取`verified_valid`、`verified_invalid`或`unknown`。
verified状态需非空evidence_id/reason及reviewed_at；valid还需effective_at。
invalid的effective_at可None；unknown的日期与证据可None，有日期时仍验证。
非None日期必须是timezone-aware ISO-8601，满足
`effective_at <= reviewed_at <= as_of`；非法、naive或晚于冻结as_of均hold。
纯函数以调用者as_of为校验边界，不隐式读取当前时钟；CLI额外拒绝将来as_of。

选择规则：双方valid时仅effective_at严格较新者可选；有效日期相同仍hold，
reviewed_at较新不能打破冲突。valid与invalid可选valid；任一unknown或双方
invalid均hold。时间与有效性仍是caller声明；effective_at不是批准、
source authority或应用权限。调用方须遵守Canonical及scope边界，完成
实际事实/来源审查；函数只能验证结构、日期关系和精确字节绑定。

## 唯一metadata比较例外

只识别`rollout_summaries/<单层文件名>.md`的完整起始四字段header：
唯一`thread_id`或`rollout_id`为有效UUID、`updated_at`为有时区的有效
ISO-8601、唯一`rollout_path`及`cwd`为绝对且非空、NUL-free的路径。
四字段后必须blank分隔正文；全篇同名rollout_path或头部任何重复/未知/
非法字段都拒绝例外。所有头部字段完整验证后才mask路径比较值，
其余每个原bytes和行尾必须相同。合法路径尾空格原样保留，不strip。

```text
rollout_id: 019c6e27-e55b-73d1-87d8-4e01f1f75043
updated_at: 2026-03-01T00:00:00Z
rollout_path: /absolute/rollout.jsonl
cwd: /absolute/project

原始正文
```

比较视图不返回、不落盘、不成为selected_bytes。普通facts.md即使伪装
四字段头部也不会获此分类。CLI输入仅regular文件，final symlink/FIFO
拒绝；不提供输出或应用路径。

正文路径行、非头部、重复字段、伪相似键、换行/空白变化或其他内容变化
都不能因此归为metadata-only。标题/frontmatter/ZKK5包装不扩展归一化；
不能确认者作为content_conflict并保留全原件。独有附加信息同样保留，
可hold或按精确绑定的caller有效性/新鲜度审查选择，不能去掉附加内容。

## CLI：只预览显式输入

```bash
python3 -B scripts/memory_freshness_resolver.py \
  --relative-path facts.md \
  --left /absolute/synthetic-left.bin \
  --right /absolute/synthetic-right.bin \
  --review /absolute/synthetic-review.json
```

left/right至少提供一个，省略表示该侧不存在，不隐式寻找文件。review可
省略；输入仅按显式路径读取。stdout仅分类、原SHA、大小、选择侧与理由、
caller review信任边界和false权限字段；不输出selected_bytes/retained_inputs
正文。不存在output/apply/Host目标、批量根、递归或写回开关；未知参数拒绝。
CLI返回0表示预览完成，hold是正常决定；读取/输入错误返回2。

CLI逐个输入以O_NOFOLLOW/O_NONBLOCK打开regular文件，读取前后核对
FD fstat及路径lstat的device、inode、mode、size、mtime_ns、ctime_ns。
完整读取期间身份或元数据变化即拒绝。输出前再次核对全部显式输入，
包括review以及重复路径/别名的每次观察；任何漂移返回2，stdout为空，
不emit分类或选择。mtime/ctime只用于检测读取漂移，不是有效性或新鲜度证据。

这些是有限的读取前后与输出前观察窗口，不是原子多文件snapshot、锁或
后台监控。最后一次lstat到stdout输出仍有TOCTOU窗口；观察之后的改动
不受阻止，不能将成功预览视为文件今后不变或提供应用权限。
漂移回归测试以确定性inprocess hook修改真实临时文件；这验证拒绝路径，
不宣称复现了Host进程并发、创建隔离锁或证明原子性。resolve_pair纯函数未改。

真实pair输入由Root按冻结范围在RAM处理，工具不默认读取Host summary或
真实记忆，不把示例作为真实审查事实。测试只使用synthetic TemporaryDirectory，
把完整retained与active原bytes分别写入测试临时文件并重读逐字节/SHA核验。

## 交付边界

本次写集只有脚本、对应测试与本文。项目Source新增可能使旧Current源码
投影过时，不能沿用旧包验收声称覆盖新能力；Current评估/重建由Root另行
决定，本工具不自动重建。不存在Host或Portable记忆迁移/应用路径。

<!-- PAISHU_META updated_at=2026-10-08T13:33:49.624218+00:00 last_verified_at=2026-10-08T13:33:49.624218+00:00 authority_scope=project source_hash=sha256:3d4afa43766376545dc68dfff48954a40f0f087cc5059c6290b1eef47858256a freshness_status=current supersedes=cli-reader-without-output-time-input-recheck superseded_by=none -->
