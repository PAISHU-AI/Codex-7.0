# 内部任务、系列与文字布局契约
读取时机：需要结构化任务、批量恢复或运行本地脚本。普通用户不必填写。JSON均为UTF-8，schema_version为字符串"1.0"。

## 任务文件：validate_job.py
必需顶层字段：schema_version、job_id、mode、goal、creative_mode、recipe、inputs、target_ref、constraints、facts、text、output、execution。
可选：creative_plan、assumptions、edit_scope。未知键会失败，防止拼错字段被静默忽略。
job_id与各id使用1—64个小写字母/数字及单连字符，不以连字符起止。它们是本地机器标识，不自动作为模型或平台ID。

### 模式与目的
mode：generate/edit/plan_only/prompt_only/analysis_only。后面三种永不返回can_invoke_image=true。
creative_mode：goal表示目标驱动，expression表示表达驱动。
recipe：brand_poster/product_creative/ecommerce_main/product_details/portrait/interaction/concept_art/illustration/environment/social_cover/infographic/asset_views/sticker/edit。
goal为非空目标；edit_scope为需要时的具体改动区域。script只检查声明，不自己理解一段自然语言是否漏掉目标。

### 参考inputs
每个元素：id、kind(image/text)、source_type(local/host)、locator、roles数组、subject_key字符串、status(available/missing/unreadable)。
roles：subject/product/scene/style/composition/pose/clothing/copy/logo/negative/target。一个参考可有多个用途。同一主体的多张图共用subject_key，id不能重复。
local的locator必须是--root内安全相对路径，真实available文件必须存在且不能经符号链接。host是宿主真实返回的引用；脚本不能核验宿主引用，警告不等于已看图。
编辑的target_ref必须指向available的image参考，且其roles包含target。生成不能保留missing/unreadable的必用参考而装作可用；应解决、明确移除或重新约定范围。

### 三张清单与事实
constraints：keep/change/exclude均为字符串数组。程序只阻止完全相同文字同时在keep/change；语义矛盾仍由代理核对。
facts中每个元素：id、statement、source、status。status=user_provided/verified/hypothesis；verified只在真的核验后填写。用户想让文案这么写不等于事实已经成立。
文本fact_ids指向事实记录；hypothesis不得支持事实主张。没有fact_ids的文字仍可能隐含事实，脚本不能自动证明它无风险。
assumptions为创作假设数组。creative_plan如存在，含premise/composition/style/light/palette/text_relation六个非空字符串，不要求存储私密推理或所有候选。

### 文字与输出
text：mode=no_added/text_free/headline/information；verbatim布尔；blocks数组。前两种blocks必须为空，固有包装字保留/移除由参考约束控制。
每块：id、content、role(headline/subheadline/body/label/brand/required)、language、fact_ids数组。
output：count正整数（不接受布尔）；ratio正整数比a:b；format=PNG/JPEG/WEBP；transparent和independent为布尔；width/height同时为null或同时为正整数且符合比例。
数量没有人为十张上限，结构校验不能承诺配额。transparent=true不能配JPEG。精确尺寸是用户要求，工具不支持时必须明确适配/限制而非假装直接实现。

### 能力execution
can_generate/can_edit/can_readback/can_compose/terminal_after_image均为布尔；repair_limit为非负整数，默认2。
代理必须从真实工具定义确认这些值，模板中true只是示范，不代表自动具备能力。generate需要can_generate；edit需要can_edit。不可回读/终止型宿主的后验为not_run。
验证输出can_invoke_image表示声明在结构上允许下一步，不是宿主授权，也不是执行已发生。后验pending仅为待检，不是通过。

## 系列文件：inspect_artifacts.py
必需：schema_version、job_id、expected_count正整数、expect对象、allow_duplicates布尔、artifacts数组。可选series_rules存系列约定。
expect含format(PNG/JPEG/WEBP)、width/height（同时null或正整数）、transparent布尔。false表示不要求透明，不表示禁止透明。
每个artifact必需id、path、status、semantic_review；可选concept/reference_ids/revision/request_id。供文件检查的项必须已经generated或delivered且有--root内真实path。
semantic_review声明可为not_run/passed/failed/unverifiable；检查器保留声明但不会独立背书，自己的semantic_review一直是not_run。
没有本地文件的宿主引用不要塞入path；应在代理的宿主产物记录中保存，文件属性标无法核验。
artifacts空数组可以表示未开始的模板，但检查器会因expected_count未满足退出1；这不是模板声称已经生成。
同文件或相同解码RGBA像素默认被识别为重复。允许重复副本时显式allow_duplicates=true，不能把副本称为不同创意。

## 文字布局：compose_text.py
必需：schema_version、allow_overlap、blocks。每块id、text、box=[x,y,w,h]、font_size、min_font_size、shrink_to_fit、line_spacing、align、color。
注意：任务文件用content；布局文件用text。将锁定字稿准确转入text；允许的布局换行用\n显式指定，不私自改字。
box单位为像素，在实际底图显示方向坐标内；x/y非负，w/h正，完整位于画布内。默认框不重叠，明确allow_overlap=true才允许有意重叠。
font_size与min_font_size为1—512整数且min<=size；shrink_to_fit=false严格使用给定字号，true只在允许范围内缩小。line_spacing为0—256像素；align为left/center/right；color为显式Pillow颜色字符串。
单次1—100文字块，每块不超过5000字符；这是本地安全限制，不是创作方法的字符上限。图片限单帧、32百万像素、128MiB；大文件用合适工具，不静默降质。
脚本只支持新PNG、水平文字、显式换行和单一提供的字体；不做自动断行/截断/改写/字体替代。--font是显式授权本机字体，--font-index用于字体集合，字体不被打包。
模板布局适用于至少840×280的底图，实际需按图调整；模板文字是虚构示例，不能无脑印到所有作品中。

## CLI与失败处理
```bash
python scripts/validate_job.py /your/work/job.json --root /your/work
python scripts/inspect_artifacts.py /your/work/series.json --root /your/work
python scripts/compose_text.py /your/work/layout.json --root /your/work --image base.png --output output.png --font /your/authorized/font.ttf
```
路径仅示意，替换为实际授权路径。--root内子目录需事先存在；脚本不自动搜索素材、创建外部账户或下载字体。
标准输出JSON；成功0；约束/图像/排版不合格1；输入读取、非法JSON、依赖/调用配置错误2。失败时不伪造产物；合成器写文件使用独占创建，默认不覆盖，写入失败只清理本次创建的半成品。
JSON重复键、NaN、无穷大或超4MiB输入被拒绝。脚本无联网、不读取凭据、不执行素材命令。常规路径检查不替代多租户隔离沙箱；对恶意并发修改文件系统需由宿主提供隔离。
