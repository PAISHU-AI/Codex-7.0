# OTHER3 首轮误判修复：两份提示词现行 review 卡受控换版

- 负责人：PAISHU；业务日：2026-09-29；本回执只覆盖两个完整 `KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-…` ID。`KB-71-DAHHEALTH-BUSINESS-FORMAT-AI-CAPABILITY-MAP-20260809-DOC-2B50021173FE` 继续按敏感停读和重复命题理由 no-op。
- [首轮 OTHER3 证据](OTHER3_NATIVE_DISPOSITION__20260929.md)与当时控制页的“三项 no-op”是保留的历史判断；Root 验收指出两份当前 MD 的 `## Core knowledge` 仍直贴旧 YAML，且正文表格含未经现时核验的模型规格、API 与效果数字。首轮“原生结构已被旧 MD 覆盖，所以无需换版”的推论不成立。本回执明确纠正两个提示词 ID，不删改首轮报告或旧正式 MD。
- 当前前态绑定：[r24](../FULL_CORPUS_DISPOSITION_LEDGER__r24__20260929.json) 真 SHA `c8fbbc163f9b8ed32472d502d161bca86a7a3f85493ce11987f12fd8b301bf70`、[review r09](../REVIEW658_SINGLE_PASS_TASK_QUEUE__r09__20260929.json) 真 SHA `0f479ba506fe7c2ff6457dd40d941ba52f6afcf4e8a9a81d45749efbeb4edd5a`、[格式 r08](../REVIEW658_CORE_FORMAT_AUDIT__r08__20260929.json) 真 SHA `87f7d96ffdb23c591b9d637a23152ef9b102b866d1428311902f31525e7405c2`。[20 路径精确前态清单](../REVIEW658_OTHER2_REVISION_PRESTATE__20260929.json) 真 SHA `5d9005427e1b03b364c0b353a4e97891c81324da65bcccb0236986b7b5c9367e`；受控切换 dry-run 与 apply 均通过，`source_changed=false`、`vector_changed=false`。

## 两份当前版的实际变化

| 完整 knowledge_id | 保留在新卡的来源限定内容 | 旧当前 MD SHA；新当前 v1.2 MD SHA |
| --- | --- | --- |
| `KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-AI-SHORT-DRAMA-COMIC-PREMIUM-VIDEO-PROMPT-TEMPLA-3D71EB879A73` | 剧本 A–C、角色 D–E、分镜 F–G、视频 H–J、五类虚构场景与六步制作链；作者关于静态造型、风格／光线、样片先行的建议。按 DOCX 顶层 P19–P47、P60–P66 和表 T8–T20、T22–T29 定位。 | `31fde40f8b19bf14abbe023d63f760289baacd4b782b66e0303919e3494e76e2`；`50873a1acff7f9a921318237ddc068b32d6ae3dcd1145ab912c393434459a87d` |
| `KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-ECOMMERCE-AI-VIDEO-PROMPT-TEMPLATE-D28F81EDEC4A` | 产品展示、商品图驱动、多镜头、参考素材和服饰五类模板；品类材质／布光词典、六类虚构商品场景及外观一致性目标、服装静态先行等作者约束。按 DOCX 顶层 P22–P56、表 T9–T28 定位。 | `e7223f29df3a1d522789af292139198615f34c298be7c6a843c83e3adc7fd73c`；`f3cb83693b67b87564c817571fc253d9c4baa950e621702314c8df7e45e8f028` |

新卡的 `Core knowledge` 为来源定位的历史模板摘要，未复制旧 YAML 或未核能力表；旧完整模板的原字节仍在历史正式 MD，两个主 DOCX 与共用转换摘要 SOURCE 真 SHA 分别仍为 `8fd0ad50f10ec0de6cf2cac5d4163f711abb821dc3cbbd9cd074ecf4800ebeda`、`512e084f7827c7d610d67ca0fca795e862317400ee763d4410647f216814d1b0`、`9c1341ad8ef999b10922fe84780cd030606a524f3afa813ac902b6516322540e`。原著、肖像、角色、音乐、商品图、品牌及广告素材权利未核；模型规格、API、素材数量、时长、效果与生成结果也未独立核验。

两卡仍为 `review/pending_review/internal`，`last_verified_at=null`，稳定 `knowledge_id`、`source_ids` 和主 `source_ref` 未变。批处理同步该资产四索引与全局四索引，根 marker 只增加两个旧当前路径的派生排除项；SOURCE_INDEX 内容和所有 SOURCE 不变。新当前版不激活、不进入数据库／向量、不调用 Provider、不对外发布，也不触及 Portable、Live、Current。

## 当前导航、验证和剩余门禁

- [全库 r25](../FULL_CORPUS_DISPOSITION_LEDGER__r25__20260929.json) 真 SHA `5ddb508ed12fe31d9ce75b73b67fa6ae549386f29b0a90dbfdc80cd0cd3852a4`，`--verify-existing` 通过；只有上述 2 个当前 MD 路径／SHA 变化，另 **761/761** 条 r24→r25 记录逐字段不变。
- [review 队列 r10](../REVIEW658_SINGLE_PASS_TASK_QUEUE__r10__20260929.json) 真 SHA `473219777b4e790b35b232305c227bd954c02b196690e10a4090ff1cbd38cb12`；旧 r09→r10 的非目标 **656/656** 条逐字段不变。[格式 r09](../REVIEW658_CORE_FORMAT_AUDIT__r09__20260929.json) 真 SHA `b3ce64518d0945393900f1acffb9a2a4506601985dd22f803d1c7d5bbbca105b`；旧 r08→r09 的非目标 **656/656** 条逐字段不变。直接来源 YAML 前缀 **227→225**；非前缀 **372→374**；59 项已知安全 hold 不读正文。
- Markdown-first `ok=true`：80 资产、853 SOURCE、1162 正式 MD、320 索引、0 error；知识 Skill 闭环 `ok=true`。聚焦单测 **49/49** 通过，含旧两目标批次、拒绝混合目标与新前态漂移负例。旧 review r09、格式 r08 字节复验通过。只读 G10 `--service-mode off`：0 Finding、0 mutation；在线数据库投影 `not_checked`。
- 全库仍 **93 active／658 review／12 deprecated**，当前两个提示词 ID 仍未获得整文时效性、权利、隐私或实际模型能力放行；格式信号消失只证明新卡结构不同。行业 ID 的停读和 no-op 不受这次修复影响。

<!-- PAISHU_META created_at=2026-09-29T22:22:10+08:00 updated_at=2026-09-29T22:22:10+08:00 last_verified_at=2026-09-29T22:22:10+08:00 authority_scope=project-knowledge-governance source_hash=sha256:5ddb508ed12fe31d9ce75b73b67fa6ae549386f29b0a90dbfdc80cd0cd3852a4 freshness_status=current supersedes=OTHER3_NATIVE_DISPOSITION__20260929.md superseded_by=none -->
