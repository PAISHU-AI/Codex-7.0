# Markdown-First Knowledge Index Templates

Copy each section into the matching file under
`20_治理索引_GOVERNANCE/`. Replace placeholders with verified values; do not
leave an example row in a live index.

## KNOWLEDGE_INDEX.md

```markdown
# Knowledge Index

| knowledge_id | title | scope | current_version | current_file | status | freshness_status | source_ids | last_verified_at | review_due_at | owner |
|---|---|---|---|---|---|---|---|---|---|---|
| KB-STABLE-ID | 知识主题 | 适用范围 | v1.0 | `10_知识文档_KB/知识主题__YYYYMMDD.md` | review | current | SRC-YYYYMMDD-001-01 | null | YYYY-MM-DD | PAISHU |
```

## SOURCE_INDEX.md

```markdown
# Source Index

| source_id | relative_path | sha256 | source_date | registered_at | access_tier | linked_knowledge_ids | status |
|---|---|---|---|---|---|---|---|
| SRC-YYYYMMDD-001-01 | `00_知识源文件_SOURCE/SRC-YYYYMMDD-001/原文件名.ext` | `sha256:<real lowercase digest>` | null | YYYY-MM-DD | internal | KB-STABLE-ID | registered |
```

## VERSION_INDEX.md

```markdown
# Version Index

| knowledge_id | version | file | generated_at | updated_at | supersedes | superseded_by | is_current |
|---|---|---|---|---|---|---|---|
| KB-STABLE-ID | v1.0 | `10_知识文档_KB/知识主题__YYYYMMDD.md` | YYYY-MM-DD | YYYY-MM-DD | null | null | true |
```

## TAG_INDEX.md

```markdown
# Tag Index

| tag | knowledge_ids | current_files | updated_at |
|---|---|---|---|
| 受控标签 | KB-STABLE-ID | `10_知识文档_KB/知识主题__YYYYMMDD.md` | YYYY-MM-DD |
```

## GOVERNANCE.md

```markdown
# Governance

- contract: `paishu/markdown-first-knowledge-asset-v1`
- owner: PAISHU
- access_tier: internal
- review_cadence: 待补充
- source_mutation_policy: registered originals are immutable
- legacy_layout: false
- projection_status: projection_pending
- validation: `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root <registered-root> --format json`
```

<!-- PAISHU_META updated_at=2026-09-17T22:16:41+08:00 last_verified_at=unknown authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
