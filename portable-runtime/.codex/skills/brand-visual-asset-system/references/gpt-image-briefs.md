# ChatGPT gpt-image Briefs

Read When: 需要为 HTML、PPT、PDF、Word 或海报生成原创配图时读。
Owner: PAISHU content production workflow.
Update Trigger: 新增图像场景、提示词表现不稳定、内置图像能力来源标识规范变化。
Validation: 只使用 `softwareAgent.name = ChatGPT`、`softwareAgent.version = gpt-image` 标识的内置图像能力；不复制参考 PDF 原图；不生成原品牌 Logo、明星肖像或未经授权的真实商业素材。

## 默认参数

- softwareAgent.name: `ChatGPT`
- softwareAgent.version: `gpt-image`
- quality: `high` 用于终稿，`medium` 用于草稿。
- output_format: `png`
- background: `auto`
- 横版页面配图: `1536x1024`
- 竖版海报配图: `1024x1536`
- 方形系统板: `2048x2048`

## P1 复古国潮产品 KV

Scene: 产品主推页、封面、品牌升级页。

Chinese Prompt:

```text
为一个原创运动休闲品牌生成横版品牌主视觉。画面是复古国潮街头运动风，红、黑、白为主色，粗颗粒胶片质感，产品是一双原创运动休闲鞋，侧面轮廓清晰，放在画面右侧作为主视觉。背景有抽象街头海报拼贴、运动轨迹、红色几何块和轻微做旧纹理。左侧保留大面积排版留白，用于后续放置中文标题。不要出现真实品牌 Logo、明星、真实人物肖像或可识别商标。整体像高端品牌介绍 PPT 封面，强识别、年轻、克制、有商业完成度。
```

English Prompt:

```text
Create a horizontal brand key visual for an original sports-lifestyle brand. Retro Chinese streetwear energy, red, black, and white palette, subtle grainy film texture. The main subject is an original sneaker with a clear side silhouette, placed on the right side. The background uses abstract street poster collage, motion traces, red geometric blocks, and lightly aged paper texture. Leave generous layout space on the left for a future Chinese headline. Do not include real brand logos, celebrities, identifiable portraits, or recognizable trademarks. The image should feel like a premium brand-introduction deck cover, distinctive, youthful, restrained, and commercially polished.
```

Checks:

- 鞋型必须原创，不像具体品牌联名款。
- 左侧要有可排标题的留白。
- 不要让画面变成杂乱潮牌海报。

## P2 极简品牌态度黑白图

Scene: 一句话态度页、品牌主张页。

Chinese Prompt:

```text
生成一张横版黑白品牌叙事照片。画面表现一个日常物件被重新设计后的安静瞬间，主体可以是衣物标签、织物边缘、包装开口或手触摸材料的局部，但必须是原创、不可识别品牌。构图极简，大面积暗部或浅灰留白，人物不露脸，情绪克制，像高端品牌手册中的态度页背景。保留左上或中左区域干净空间，用于后续放置一句中文大标题。不要添加任何文字、Logo、水印。
```

English Prompt:

```text
Create a horizontal black-and-white brand narrative photograph. Show a quiet moment where an everyday object feels thoughtfully redesigned: a clothing tag, fabric edge, package opening, or a hand touching material, all original and brand-unidentifiable. Minimal composition, large dark areas or soft gray negative space, no visible face, restrained emotion, like a premium brand handbook attitude-page background. Keep clean space in the upper-left or middle-left area for a future large Chinese headline. Do not add text, logos, or watermarks.
```

Checks:

- 不能出现蕉内原有符号或商标。
- 图片服务于大字观点，不抢标题。

## P3 极简章节色块背景

Scene: 章节页、目录页、封底。

Chinese Prompt:

```text
生成一张横版极简章节背景图。单一高明度黄色为主色，画面只有极少的白色细线几何图形和轻微纸张质感，右上角留出可以放大号章节编号的空间，左上角留出章节标题区域，底部预留小品牌条区域。不要添加任何文字、Logo 或具体品牌符号。整体干净、明亮、像现代消费品牌手册章节页。
```

English Prompt:

```text
Create a horizontal minimalist chapter background. Use a single bright yellow field as the main color, with only a few thin white geometric line shapes and subtle paper texture. Leave clear space in the upper-right for a large chapter number, clear space in the upper-left for a chapter title, and a small bottom area for a brand strip. Do not add text, logos, or specific brand symbols. Clean, bright, modern consumer-brand handbook chapter style.
```

Checks:

- 只生成背景，不要生成文字。
- 适合后期在 PPT/HTML/PDF 中叠加章节信息。

## P4 年轻快消强色产品图

Scene: 食品、美妆、健康、营养类产品 KV。

Chinese Prompt:

```text
为一个原创年轻快消品牌生成横版产品广告图。主色为深蓝和白色，辅以少量红色强调。主体是一组原创瓶装或袋装健康食品产品，包装不能包含真实品牌名，只能使用抽象图形和占位色块。产品位于画面右侧或中央，光线干净、影子真实，背景有年轻、清爽、实验室感和时尚感的混合气质。左侧保留大面积留白用于后期放置数据标题。不要出现真实商标、真实明星或可识别媒体截图。
```

English Prompt:

```text
Create a horizontal product advertising image for an original youth-oriented FMCG brand. Main palette: deep blue and white, with small red accents. The subject is a set of original bottled or pouch-packaged health food products; packaging must not include real brand names, only abstract graphics and placeholder color blocks. Place the products on the right or center, with clean lighting and realistic shadows. The background should mix youthful freshness, laboratory clarity, and fashion energy. Leave generous blank space on the left for future data headlines. Do not include real trademarks, celebrities, or recognizable media screenshots.
```

Checks:

- 包装必须原创。
- 左侧留白用于数据背书页。

## P5 产品力细节拆解图

Scene: 成分、科技、材质、功能说明页。

Chinese Prompt:

```text
生成一张横版产品力拆解视觉。画面中央是一件原创消费品或包装产品，周围用 4 个干净的视觉细节区展示材料、结构、功能和使用场景。不要生成长文字，只保留抽象小图标和可后期替换的空白标注区。整体是白底、浅灰网格、商业摄影灯光、清晰阴影，适合放进品牌介绍 PDF 或 PPT 的产品力页面。
```

English Prompt:

```text
Create a horizontal product-strength breakdown visual. Place one original consumer product or package in the center, with four clean visual detail zones around it showing material, structure, function, and use scenario. Do not generate long text; only use abstract small icons and blank label areas that can be replaced later. White background, light-gray grid, commercial studio lighting, crisp shadows, suitable for a product-strength page in a brand PDF or PPT deck.
```

Checks:

- 文字后期排版，不依赖模型生成小字。
- 图标只做抽象提示。

## P6 零售空间展示图

Scene: 门店、展厅、快闪、品牌空间。

Chinese Prompt:

```text
生成一张横版原创零售品牌空间展示图。空间是现代运动休闲或新消费门店，红黑白或深蓝白为主色，中央有陈列台，墙面有抽象品牌图形但没有真实 Logo。镜头为室内广角，干净商业摄影，灯光均匀，空间有可落地的零售设计质感。画面适合放在品牌方案中的门店形象页。不要出现真实品牌、真实店名、真实商标。
```

English Prompt:

```text
Create a horizontal original retail brand-space visualization. The space is a modern sports-lifestyle or new-consumer store, using either red-black-white or deep-blue-white as the main palette. A central display table, abstract brand graphics on the wall, but no real logo. Interior wide-angle camera, clean commercial photography, even lighting, realistic retail design quality. Suitable for a store-image page in a brand proposal deck. Do not include real brands, store names, or trademarks.
```

Checks:

- 空间要真实可落地，避免科幻展厅。
- 不能出现可识别商标。

## P7 证明墙背景图

Scene: KOL、媒体、用户、渠道、奖项证明页。

Chinese Prompt:

```text
生成一张横版证明墙视觉背景。画面由抽象媒体卡片、用户评价卡片、奖项徽章占位、产品小图占位组成，形成整洁的网格墙。所有卡片内容都必须是不可读的占位元素，不能出现真实媒体名、真人头像或真实商标。整体白底，辅以蓝色或黑色标题区，商业、可信、整洁，适合后期在 PPT 或 HTML 中替换真实证据。
```

English Prompt:

```text
Create a horizontal proof-wall background visual. Build a clean grid wall made of abstract media cards, testimonial cards, award-badge placeholders, and small product-image placeholders. All card content must be unreadable placeholder elements, with no real media names, real portraits, or trademarks. White background with a blue or black heading area, commercial, credible, and tidy, suitable for replacing with real evidence later in PPT or HTML.
```

Checks:

- 用占位结构，不生成假媒体。
- 后期再替换为真实授权素材。
