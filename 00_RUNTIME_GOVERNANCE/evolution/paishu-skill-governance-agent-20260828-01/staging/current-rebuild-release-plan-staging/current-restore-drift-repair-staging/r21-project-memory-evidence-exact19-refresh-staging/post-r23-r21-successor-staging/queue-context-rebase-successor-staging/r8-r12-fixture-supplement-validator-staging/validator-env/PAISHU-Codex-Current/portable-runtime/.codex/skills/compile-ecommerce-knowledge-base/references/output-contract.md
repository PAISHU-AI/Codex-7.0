# `commerce-master-kb` 输出契约

## 必需 payload

```json
{
  "product_or_service_name": "示例名称或【待补充】",
  "source_registry": [
    {
      "source_ref": "source-001",
      "label": "当前价目表 UTF-8 证据快照",
      "source_type": "document",
      "content_sha256": "bf421dc60bd5bae97ebf08a63de2079f2521864c49915d760a3470cf5d74748d",
      "evidence_excerpt": "当前售价为 199 元\n目标人群词：首次购买者\n用户痛点词：难以比较\n产品品类词：示例产品"
    }
  ],
  "facts": [
    {
      "fact_id": "fact-001",
      "statement": "当前售价为 199 元",
      "kind": "price",
      "source_ref": "source-001",
      "verified": true
    },
    {
      "fact_id": "fact-002",
      "statement": "目标人群词：首次购买者",
      "kind": "audience",
      "source_ref": "source-001",
      "verified": true
    },
    {
      "fact_id": "fact-003",
      "statement": "用户痛点词：难以比较",
      "kind": "pain",
      "source_ref": "source-001",
      "verified": true
    },
    {
      "fact_id": "fact-004",
      "statement": "产品品类词：示例产品",
      "kind": "category",
      "source_ref": "source-001",
      "verified": true
    }
  ],
  "modules": {
    "basic_info": {"status": "partial", "items": [{"label": "定价", "value": "199 元", "fact_ids": ["fact-001"]}], "missing_fields": ["交付方式"]},
    "customer_profile": {"status": "missing", "items": [], "missing_fields": ["购买动机"]},
    "competitor_comparison": {"status": "missing", "items": [], "missing_fields": ["主要竞争对手"]},
    "transaction_cases": {"status": "missing", "items": [], "missing_fields": ["典型案例"]},
    "sales_faq": {"status": "missing", "items": [], "missing_fields": ["高频异议"]},
    "content_materials": {"status": "missing", "items": [], "missing_fields": ["用户原话"]}
  },
  "audience_terms": [{"term": "首次购买者", "source_ref": "source-001", "fact_id": "fact-002"}],
  "pain_terms": [{"term": "难以比较", "source_ref": "source-001", "fact_id": "fact-003"}],
  "category_terms": [{"term": "示例产品", "source_ref": "source-001", "fact_id": "fact-004"}],
  "verified_numbers": [
    {"surface": "199 元", "value": 199, "unit": "CNY", "meaning": "current price", "fact_id": "fact-001", "source_ref": "source-001"}
  ],
  "claims": [
    {"claim": "当前售价为 199 元", "fact_id": "fact-001", "source_ref": "source-001", "allowed_use": "价格说明"}
  ],
  "diagnosis": [
    {"module": "basic_info", "status": "partial", "missing": ["交付方式"], "acquisition_action": "读取当前交付说明并标注版本", "priority": "high", "reason": "影响产品事实表达"},
    {"module": "customer_profile", "status": "missing", "missing": ["购买动机"], "acquisition_action": "访谈最近 10 位已成交客户并保留原话", "priority": "high", "reason": "阻塞人群钩子"},
    {"module": "competitor_comparison", "status": "missing", "missing": ["主要竞争对手"], "acquisition_action": "收集目标竞品当前公开产品页", "priority": "medium", "reason": "影响差异化表达"},
    {"module": "transaction_cases", "status": "missing", "missing": ["典型案例"], "acquisition_action": "从已脱敏成交记录提取可授权案例", "priority": "medium", "reason": "影响案例证明"},
    {"module": "sales_faq", "status": "missing", "missing": ["高频异议"], "acquisition_action": "收集客服近 30 天高频异议原话", "priority": "high", "reason": "影响转化话术"},
    {"module": "content_materials", "status": "missing", "missing": ["用户原话"], "acquisition_action": "整理已授权评论与访谈原话", "priority": "medium", "reason": "影响内容真实感"}
  ],
  "downstream_readiness": {
    "hook_script_forge": {
      "status": "ready",
      "blocking_fields": [],
      "reason": "五类脚本输入均已有可追溯内容"
    }
  },
  "upstream_evidence_projection": {
    "review_themes": [],
    "niche_entries": [],
    "whitespace_candidates": [],
    "priority_directions": []
  }
}
```

## 字段规则

- 六个 `modules` 键必须全部存在。
- 模块 `status` 只能是 `complete`、`partial`、`missing`。
- `complete` 必须有条目且 `missing_fields=[]`；`partial` 必须同时有条目和明确缺失字段；`missing` 必须没有条目且至少列出一个缺失字段。
- `diagnosis` 必须恰好覆盖六个模块一次；每项 `status` 与 `missing` 必须分别和对应模块的 `status` 与 `missing_fields` 完全一致。
- `facts` 中的 `fact_id` 必须唯一。
- `facts.source_ref` 必须出现在顶层 `source_refs` 和 `source_registry`。
- 顶层每个 `source_ref` 都必须在 `source_registry` 登记。
- 原始材料登记必须包含小写 64 位 `content_sha256` 与非空 `evidence_excerpt`；哈希对应实际 UTF-8 证据文件的原始 bytes，摘录必须逐字存在于该文件。
- `source_type=pipeline-artifact` 只用于 `artifact:` 引用并继续由 `--upstream` 校验；它不使用原始文件哈希替代上游 artifact 校验。
- 每个原始事实 `statement` 必须逐字存在于对应登记项的 `evidence_excerpt`。需要归一化表达时，应另做展示字段，不得改写事实账本中的证据陈述。
- `audience_terms`、`pain_terms`、`category_terms` 必须是数组，不可省略。
- 顶层 `status=ready` 只表示知识库本身已有可用且可追溯的事实，不等于第 5 阶段已就绪。
- 一般知识库 `ready` 允许三个词表、`verified_numbers` 或 `claims` 为空；这些空缺由 `downstream_readiness.hook_script_forge` 单独审计。
- 每个词条必须有 `term`、`fact_id`、`source_ref`，且引用必须解析到同一事实。
- 每个词条原文必须能在所引事实的 `statement` 中解析。
- `verified_numbers` 每项必须有 `surface`、`value`、`unit`、`meaning`、`fact_id` 与 `source_ref`。
- `surface` 是不可改写的数字证据快照；经 Unicode 与空白归一化后必须完整出现在对应事实 `statement` 中。
- `surface` 还必须逐字存在于对应原始来源的 `evidence_excerpt`；数字不得引用 `pipeline-artifact` 登记项冒充原始产品事实。
- `value` 必须精确匹配 `surface` 中的规范化数字 token；`unit` 必须在 `surface` 和事实 `statement` 中可识别。允许归一化全半角、千位分隔符和尾随零，不允许单位换算或近似替换。
- `claims` 每项必须有 `fact_id` 与 `source_ref`。
- 数字或主张引用的 `fact_id` 必须存在，并指向同一 `source_ref`。
- `diagnosis` 必须覆盖六个模块，每项提供具体补齐动作、优先级和理由。
- `downstream_readiness` 必须只包含 `hook_script_forge`；其对象必须恰好包含 `status`、`blocking_fields` 和 `reason`。
- 只有顶层知识库为 `ready`，且 `audience_terms`、`pain_terms`、`category_terms`、`verified_numbers`、`claims` 五类输入均非空时，`hook_script_forge.status` 才可为 `ready`，此时 `blocking_fields=[]`。
- 任一脚本输入为空时，`hook_script_forge.status` 必须为 `needs-input` 或 `needs-review`，并在 `blocking_fields` 列出每一个实际空字段。
- 完全未提供材料的 `needs-input` 骨架允许空产品名、`source_refs=[]`、`source_registry=[]` 与空事实/词表，但必须保留六模块、六项诊断、下游阻塞说明和四个空投影数组，并在 `unknowns` 列出缺口。

## 实际源文件绑定

`ready` 必须至少有一个原始材料登记项、一个引用该来源的原始事实，以及该来源对应的实际 UTF-8 证据文件。
只有上游 artifact 投影而没有实际原始来源，不能把总知识库标为 `ready`。

独立验证：

```bash
python3 scripts/validate_artifact.py /path/to/commerce-master-kb.json \
  --source-file 'source-001=/path/to/product-evidence.txt'
```

多个原始来源时重复 `--source-file`。左侧必须与 `source_registry.source_ref` 完全一致；右侧必须是实际用于计算 `content_sha256` 的 UTF-8 文件。
Python 调用使用 `validate(data, upstreams=None, source_documents={"source-001": text_or_bytes})`。

验证器执行以下不可分割检查：

- 实际文件 bytes 的 SHA-256 必须等于登记哈希。
- `evidence_excerpt` 必须是解码后文件文本的精确子串。
- 原始事实 `statement` 必须是对应 `evidence_excerpt` 的精确子串。
- 数字 `surface` 必须是对应 `evidence_excerpt` 的精确子串，且其值、单位继续与事实绑定。
- 同步修改 `statement`、模块值、`surface/value` 与 `claim`，但实际文件仍保留旧数字，必须验证失败。

当前可信边界只接受 UTF-8 文本证据文件；二进制 PDF、图片和 OCR 提取不属于此验证器。需要处理这些材料时，先生成忠实的 UTF-8 证据快照并把该快照作为实际来源登记。

## 组合调用的证据投影

完整闭环必须同时传入 `review-pain-map`、`niche-entry-map`、`content-whitespace-map` 三个真实 `--upstream` 文件，并把三条 artifact 引用登记到 `source_refs` 与 `source_registry`。
验证器会按真实链路调用前三刀各自的校验器；仅有非空数组名称的上游空壳不合格。

组合调用时 `upstream_evidence_projection` 必须逐项覆盖：

```json
{
  "review_themes": [
    {"theme_id": "theme-001", "pain": "上游原文", "fact_id": "fact-101"}
  ],
  "niche_entries": [
    {
      "entry_id": "entry-001",
      "target_segment": "上游原文",
      "core_pain": "上游原文",
      "target_segment_fact_id": "fact-102",
      "core_pain_fact_id": "fact-103"
    }
  ],
  "whitespace_candidates": [
    {"entry_id": "entry-001", "verdict": "validated", "rationale": "上游原文", "fact_id": "fact-104"}
  ],
  "priority_directions": [
    {"rank": 1, "entry_id": "entry-001", "direction": "上游原文", "fact_id": "fact-105"}
  ]
}
```

- 四组投影必须覆盖对应上游实体且每个 ID 恰好一次；第三刀没有优先方向时，`priority_directions` 可为空。
- 快照字段必须与上游完全一致，不得摘要改写。
- 每个投影事实必须以对应上游 artifact ref 为 `source_ref`，且事实 `statement` 必须保留快照原文。
- 独立调用时四个投影数组全部置空。

## 状态规则

- `ready`：知识库本身结构通过，且至少已有一个绑定实际 UTF-8 文件、哈希和精确摘录的原始来源与原始事实；不代表脚本阶段就绪。
- `needs-input`：只能交付知识库骨架，尚无足够材料形成可用事实资产。
- `needs-review`：来源冲突、时效或合规问题需要用户或明确证据裁定。

不要用顶层 `ready` 表示第五刀就绪、可发布、可投放或已获平台批准；第五刀只读取独立的 `downstream_readiness.hook_script_forge.status`。
