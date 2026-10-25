# 五份已登记PDF的版本核对试点

## 身份与关联

以下只核对当前已登记文件的真实字节、首页可见标题、页数与知识文档关系。封面身份相符不等于与历史原PDF版本逐页相同，也不刷新任何知识文档的 `last_verified_at`。

| 已登记PDF | 页数 | 当前PDF真实SHA-256 | 关联review知识数 | 首页可见身份 |
|---|---:|---|---:|---|
| `SRC-20260922-002/a-i7967e.pdf` | 108 | `635f779352e2ea31a8e1e4d92feff9c5b22ff4050caf3a992b0752b4a7c0c5bd` | 1 | FAO，Africa Regional Overview of Food Security and Nutrition 2017 |
| `SRC-20260922-003/a-i8194e.pdf` | 80 | `76a4e51111006de22fc909e141cf156846189bfc45a1bc50f2faaecfb20e9836` | 1 | FAO，The State of Food Security and Nutrition in Europe and Central Asia 2017 |
| `SRC-20260922-004/Summary-of-Third-Expert-Report-2018.pdf` | 116 | `7d063e71452ff99961cd7e8a169862e440b5c02ff88e93c5aab2135c158726aa` | 1 | WCRF/AICR，Diet, Nutrition, Physical Activity and Cancer 摘要 |
| `SRC-20260922-005/jmylghh.pdf` | 75 | `1e1a8f652d89391aa2dc42dc13f0ffabd7d6092bdbb5780a757d98194334b331` | 3 | 中国太保与中国社科院世界社保研究中心，《居民养老规划与风险管理白皮书》 |
| `SRC-20260922-006/ZGRXG9DX.pdf` | 23 | `6df59d726a2e31320663ce3f778d7d362deff08fc634411845ebf68c097e89a5` | 2 | IBM商业价值研究院，《医疗保健的“强心针”》 |

## 8份转写的版本关系

- 8份知识文档内记载的历史原件SHA-256均与当前指向的已登记PDF真实SHA-256不同；不能把当前PDF自动冒充历史原件。
- 养老白皮书的3份转写中，`KB-71-HEALTH-REPORT-4798E4272FF3` 与 `KB-71-HEALTH-REPORT-D2FCDB5630B4` 的完整转换文本逐行相同；第三份 `KB-71-HEALTH-REPORT-E6FF4F7B77EF` 与前两份的去空白行序列相似度约0.9988。
- IBM报告的2份转写 `KB-71-HEALTH-REPORT-55300EC7432F` 与 `KB-71-HEALTH-REPORT-74E0B9706D57` 的完整转换文本逐行相同。
- 上述相似度只证明当前转写内容高度相近，不能证明旧原PDF字节相同、授权相同、页码完全一致，也不自动决定哪个知识ID应保留。
- PDF全文机器抽取出现字体、交叉引用和解压警告；首页视觉检查可辨标题，但抽取文本不能作为逐页一致性的唯一证据。

## 下一批处理顺序

1. 先核对养老白皮书的3份转写与当前75页PDF：逐页抽样、日期、图表、缺页和权利；形成一份去重/版本裁定提案。此批一次可处理三个重复候选。
2. 再核对IBM报告的2份转写与当前23页PDF，明确是否只是同文异文件名。
3. 三份单例报告逐份核对；涉及医学、营养或癌症判断时，只能保留历史研究语境，当前适用性须另查权威更新，不能凭2017–2018报告直接激活为当下建议。

本试点为只读来源核验；5个PDF、8份知识文档、SOURCE_INDEX、知识状态和向量均未修改。完整559份机器清单见 `INVENTORY.json`，摘要为 `a1ea2d16aa848cf31dc934e0ea06f3eee1e90c981e51df75b056de3ad4d1bb9a`。

<!-- PAISHU_META updated_at=2026-09-24T02:53:05+08:00 last_verified_at=2026-09-24T02:53:05+08:00 authority_scope=project source_hash=a1ea2d16aa848cf31dc934e0ea06f3eee1e90c981e51df75b056de3ad4d1bb9a freshness_status=current supersedes=none superseded_by=none -->
