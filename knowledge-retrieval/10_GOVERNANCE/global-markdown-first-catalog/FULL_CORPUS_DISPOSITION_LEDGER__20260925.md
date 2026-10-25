# PAISHU 全库 763 个当前知识 ID 的处置台账

- 生成时间：2026-09-25T04:57:59+08:00；唯一知识库负责人：PAISHU。
- 机器清单：`FULL_CORPUS_DISPOSITION_LEDGER__20260925.json`；摘要 SHA-256：`sha256:482e2802ab2f73b3d23ba2bb5bfb0231ab94c908f26a3897346d1ba1de5b1a84`。JSON 的 `ledger_digest` 是对去掉该字段后、按键排序且紧凑 UTF-8 JSON 加末尾换行计算的 SHA-256。
- 范围：全局目录当前 763 个 `knowledge_id`，每 ID 恰好一行；新文件只是治理投影，不修改正式知识、已登记来源、四索引、目录或数据库。

## 主分类（互斥且穷尽）

| 类别 | 含义 | ID 数 |
|---|---|---:|
| `active_internal_published` | 已激活且 internal 发布 | 80 |
| `active_confidential_local` | 已激活但 confidential 本地保留 | 13 |
| `deprecated` | 已弃用 | 12 |
| `review_health_pdf_missing` | 待复核：历史 PDF 原件缺失 | 533 |
| `review_health_nonpdf_missing` | 待复核：历史非 PDF 原件缺失 | 18 |
| `review_health_pdf_mismatch` | 待复核：现存 PDF 与历史指纹不符 | 8 |
| `review_other` | 其他待复核 | 99 |
| **合计** | 当前 ID | **763** |

`review_health_pdf_missing` 指 phase7 清单里**历史原 PDF**缺失，不等于当前没有任何官网新来源。`KB-71-HEALTH-REPORT-047A28960710` 已于 2026-09-25 登记不同指纹的友邦官网 PDF 并切换为待复核摘要 `v1.1`；其历史原 PDF 仍未找回，故仍留在该历史分流，但 JSON 明示 `phase7_snapshot_drift=true`、`current_registered_pdf=true`。旧 phase7 库存未改写。

## 交叉安全标签（不改变主分类）

| 主类别 | 已知第三方插页命中 | 来源/知识访问级别冲突 |
|---|---:|---:|
| `active_internal_published` | 0 | 0 |
| `active_confidential_local` | 0 | 0 |
| `deprecated` | 0 | 0 |
| `review_health_pdf_missing` | 72 | 0 |
| `review_health_nonpdf_missing` | 0 | 1 |
| `review_health_pdf_mismatch` | 2 | 0 |
| `review_other` | 0 | 0 |
| **合计** | **74** | **1** |

插页 74 是按当前正式 Markdown 中已知四个资料社群标记计算的检出下限，不能推断为全部插页。访问级别冲突 1 对应 `KB-71-HEALTH-REPORT-78828578DD37`：SOURCE Markdown 明示 `restricted`，当前正式知识为 `internal`；本台账只记录布尔标志，不复制联系方式原值。该知识仍为 `review`，不在 80 份活动向量清单。

## 对账、快照漂移与例外

- 当前目录：763 ID，状态为 93 active、658 review、12 deprecated。已发布清单 80 条全部是 `active/internal` 且每条路径和 SHA-256 与当前文件一致；其余 13 条 active 均为 `confidential`，不在 internal 发布清单。
- phase7 历史库存 559 ID 均在当前目录；533/18/8 三类分流完整映射。仅 `KB-71-HEALTH-REPORT-047A28960710` 与 2026-09-24 旧快照相比存在 `document_path, document_sha256, source_ids, source_ref` 变化；状态和 access tier 未变。这是已登记新版摘要的受控漂移，不改写老库存。未分类 ID：`0`；来源与当前记录不一致：`0`。
- 全局四索引及 `catalog.json` 与当前受治理资产重编译结果逐字节一致；当前文件 frontmatter、所有关联 SOURCE ID、实际来源字节指纹与当前目录逐条核对。JSON 行仅存身份、类别、状态、权限、路径、来源编号、指纹和布尔安全标签，不包含正文或联系方式。
- 在线只读 G10：`0` Finding，证据摘要 `sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f`；集合 `paishu-global-v4-siliconflow-qwen3-text06b` 的发布清单/活动文档 80/80，缺失 0、多余启用 0、未知多余 0。这证明活动投影对账，不证明 658 份 review 已可发布。

## 可复核规则和下一步

输入文件真实 SHA-256 固定在 JSON 的 `source_inputs_sha256`；脚本先验完整目录与四索引，再以状态、权限和 80 条精确发布清单分配 active/deprecated，以 phase7 559 ID 的历史来源分流分配 review，其余 review 为 `review_other`。机器验收要求主类别之和 763、唯一 ID 763、80/13 活动权限隔离、74/1 安全标签、仅 `047A` 一项已知历史快照漂移和 G10 零 Finding；任一不符不得将台账当作已验收。

在项目根目录可只读复算清单摘要、唯一 ID、类别总数与输入指纹：

```bash
python3 -c 'import hashlib,json; from pathlib import Path; p=Path("knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/FULL_CORPUS_DISPOSITION_LEDGER__20260925.json"); x=json.loads(p.read_text(encoding="utf-8")); d=x.pop("ledger_digest"); b=(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode(); r=x["records"]; assert "sha256:"+hashlib.sha256(b).hexdigest()==d; assert len(r)==len({v["knowledge_id"] for v in r})==sum(x["summary"]["category_counts"].values())==763; assert all("sha256:"+hashlib.sha256(Path(k).read_bytes()).hexdigest()==v for k,v in x["source_inputs_sha256"].items()); print("ledger_integrity_ok")'
```

本台账不自动激活、弃用、合并、清理或向量化任何条目。后续按主类别和安全标签安排核验：先处理访问冲突与插页，再对历史原件缺失类按可取得的第一方新版分别登记来源、生成独立知识版本、核对适用性与权利；不得把新报告冒充旧原件或把不同年份的调查静默覆盖。

<!-- PAISHU_META updated_at=2026-09-25T04:58:30+08:00 last_verified_at=2026-09-25T04:58:30+08:00 authority_scope=project source_hash=sha256:482e2802ab2f73b3d23ba2bb5bfb0231ab94c908f26a3897346d1ba1de5b1a84 freshness_status=current supersedes=none superseded_by=none -->
