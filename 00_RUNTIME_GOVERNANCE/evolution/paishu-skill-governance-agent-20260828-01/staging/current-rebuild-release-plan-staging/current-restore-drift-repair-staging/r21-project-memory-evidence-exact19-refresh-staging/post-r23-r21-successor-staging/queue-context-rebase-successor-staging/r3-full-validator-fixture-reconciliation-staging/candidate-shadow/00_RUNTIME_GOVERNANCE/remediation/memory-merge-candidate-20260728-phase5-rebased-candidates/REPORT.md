# Phase 5 Rebased Candidates

生成时间：2026-07-28T22:10:36.647845+08:00

## 结论

- 状态：`rebased_candidates_ready_waiting_a2`
- `mutation_authority=false`
- `apply_authorized=false`
- 本阶段只生成项目本地候选和计划；未写 Portable / Live / `$HOME`，未重建 Current。
- `apply_ready_count=0`：所有候选仍等待后续 A2 exact-target 授权。

## 候选项

| Item | Action | Exact target | Target pre-hash | Candidate hash | Status |
|---|---|---|---|---|---|
| `phase5-create-skill-01` | `create_exact_file` | `portable-runtime/.codex/skills/knowledge-gated-ecommerce-article-delivery/SKILL.md` | `MISSING` | `sha256:d2e5554d21ba6eb658b388400394133adf1676e5e3cbf6a456b6e33b27e92a50` | `create_exact_file_candidate_waiting_a2` |
| `phase5-rebase-skill-02` | `replace_exact_file` | `portable-runtime/.codex/skills/paishu-content-file-design/SKILL.md` | `sha256:c109a2bf0840033222922b2fa953b1a180e14a7a6bf3e9feac624620e6a0cbfa` | `sha256:fb158884c5eecbc5f9044c65be017e5ca891e606bd80977b6fbb8ef00bd79e73` | `rebased_candidate_generated_waiting_a2` |

## 处理结果

- `knowledge-gated-ecommerce-article-delivery`：当前 Portable target 缺失，已沿用 Phase 3 candidate 生成 `create_exact_file` 计划候选，记录 exact directory 和 exact file target；仍需 A2。
- `paishu-content-file-design`：以当前 Portable `SKILL.md` 为底生成 no-loss 候选，仅补入显式 `pdfinfo` / 等价元数据检查；当前 Portable 全文是候选的有序子序列，未丢 final-output-rule、document visual design contract、PPTX visual enrichment、脚本/验证引用等治理内容。

## 输出文件

- `rebased-promotion-plan.json`：机器可读计划，`mutation_authority=false`、`apply_authorized=false`。
- `candidate/skills/knowledge-gated-ecommerce-article-delivery/SKILL.md`：create_exact_file 候选。
- `candidate/skills/paishu-content-file-design/SKILL.md`：基于当前 Portable 的 no-loss rebase 候选。
- `diff-summary/*.md`：每个候选的差异和边界说明。
- `ARTIFACTS.json`：输出文件 hash。

## 后续边界

- 下一步如要 apply，必须新建 A2 exact-target 授权：`knowledge-gated` 是 `create_exact_file`，`paishu-content-file-design` 是 `replace_exact_file`。
- apply 前必须重新检查 target 状态和 pre-hash；任何 drift 都要停止并重建候选。
- Live mirror、fresh-session discovery、Current rebuild、package freshness、checksum、release gate 都不属于本阶段，仍需单独授权和执行。
