# 新公开来源头部定位范围

状态：hold_no_explicit_official_skill_origin_after_bounded_directory_heads；有界前台工作完成。

先冻结338路径coverage、安全/hold/symlink分类、allowread、不读与missing清单，再对252个未覆盖/nonhold canonical Skill执行321次限定prefix读取。累计prefix字节207269；精确路径、read-kind、长度及prefix SHA见PREFIX-READ-HASHES.json。

Frontmatter只到闭合---，上限8192 bytes/80行；README头部2048/24行，来源attribution4096/48行，LICENSE/NOTICE头部2048/32行。允许本地URL-only匹配，只输出URL、行号、标签与行hash，不向助手输出教程body或外发正文。匹配器131072 byte/12 URL上限。

出现三个GitHub URL：newapi description的QuantumNous/new-api，以及两个user-attachment图片链接。语义核验后官方Skill来源0：newapi指被帮助的软件平台，不声明Skill源自该repo；附件URL不证明官方仓库/版本/授权。完整逐URL结论见URL-SEMANTIC-DECISIONS.json。故网络0、许可候选0，不拿功能关联或目录名字猜上游。

首次prefix读数逻辑丢弃了不完整末行，冻结前修正为保留实际上限内prefix片段并重新hash核验；本次范围只算一次取证，不把修正扫描计额外进度。Source64f与旧SELECTED0/RESULT保持原hash，accept195未触碰。

Source/Live/Current/Queue/Memory/Root/UI/hook写0；未读取私有hold、Source档案、KB正文、账号/token或Home，无spawn/KB新资产。安全声明仅限定实际metadata检测与Root准许的public-file头部，并不证明整树公开分发权。

一轮hold后停止，不扩大body读集、不索材料、不循环既有holds。
