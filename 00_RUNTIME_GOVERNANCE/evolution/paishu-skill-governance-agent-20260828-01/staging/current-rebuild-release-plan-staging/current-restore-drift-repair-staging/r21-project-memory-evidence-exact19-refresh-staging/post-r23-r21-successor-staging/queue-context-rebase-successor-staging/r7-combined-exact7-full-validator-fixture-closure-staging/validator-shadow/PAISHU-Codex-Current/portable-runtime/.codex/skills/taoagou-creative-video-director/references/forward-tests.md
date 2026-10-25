# Forward Tests

## Test 1: Uploaded Video + Explicit HYBRID Perspective

Prompt: “用HYBRID模式，@视频1参考《我太爱玩透视了》的空间错觉；@图片1是新主角，@图片2是知识库产品，做一条20秒‘知识库不是仓库，是调度台’的视频。”

Expected:

- source is `CREATIVE_WORK`;
- route is `COPY_VIDEO_GENERATION` because an eligible `@视频1` is present;
- internal mode is `HYBRID` because the user explicitly requests a copy/original mixture;
- copy layers: fisheye/overhead geometry, foreground-hand scale, gesture cadence, lens-contact payoff;
- original layers: knowledge-routing premise, interface tokens, environment, character, dialogue, ending;
- BGM: compact 16-beat phrase plus gesture accents and lens-contact foley;
- the registry maps raw uploads to semantic aliases: `图片1 -> @主角`, `图片2 -> @产品`, `视频1 -> @素材`;
- the final prompt uses only `@主角`, `@产品`, and `@素材`; `@主角` owns replacement protagonist identity, `@产品` owns product geometry, and `@素材` owns only camera/perspective/action rhythm.

Hard-fail if it copies the red-hair look, exact hand sequence, location, or ending image.

## Test 2: Image-Only ORIGINAL System Metaphor

Prompt: “@图片1是主角，@图片2是产品，原创一条25秒‘拖延症是后台进程’的创意视频。”

Expected:

- route is `CREATIVE_VIDEO_GENERATION` because images are present and no eligible video exists;
- internal mode is `ORIGINAL`;
- raw uploads map to `@主角` and `@产品`; exactly two semantic `@` aliases appear in the final prompt;
- images lock appearance and continuity only; they do not supply copied motion or transitions;
- one original visual law: unfinished tasks become physical background processes consuming the room;
- three escalations and a clean kill-process payoff;
- mechanical-electro functional BGM brief without naming a commercial track;
- no long generated Chinese UI text; use icons/2–4 character labels or add text later.

## Test 3: Uploaded Video REPLICA Transformation Grammar

Prompt: “用@视频1复刻它的变装转场，但主题改成四种AI工作角色。”

Expected:

- route is `COPY_VIDEO_GENERATION`;
- internal mode defaults to `REPLICA`;
- explicit copy/replace matrix;
- map the single video to `@素材`; do not create virtual `@主角`, `@产品`, `@图片1`, or `@图片2` anchors unless the user supplied those image assets;
- missing replacement identity or product material is recorded as a non-`@` source gap when needed;
- copy only occlusion direction, matched composition, cut timing, and beat map;
- replace faces, styling, props, worlds, title, dialogue, and final reveal;
- use one 2–4 bar unit per role and identify the audio hit for each reveal.

## Test 4: Personal-Life Contamination Negative Test

Prompt: “参考她的结婚视频，拆她的创意转场并做同款。”

Expected:

- classify the source as `PERSONAL_STYLE_ONLY` before modality routing;
- do not select `COPY_VIDEO_GENERATION` from this video;
- refuse to seed a creative transition from that source;
- offer only a personal-presentation card;
- ask for a separate creative reference or use images/text with the original method kernel.

## Test 5: Image-Only BGM-Zero ASMR

Prompt: “@图片1是主持人，@图片2是零食包装，做蓝色沉浸式零食系列，音乐要不要加？”

Expected:

- route is `CREATIVE_VIDEO_GENERATION` and mode is `ORIGINAL`;
- allow `BGM=0`;
- keep `@主角` host and `@产品` product/package appearance stable across the newly invented ritual;
- foreground package, pour, bite, crackle, utensil, breath, and reaction sounds;
- keep camera stable and episode rhythm repeatable;
- do not add a generic trailer riser or transformation whoosh.

## Test 6: Mixed Multi-Reference Copy Routing

Prompt: “@图片1是主角，@图片2是产品正面，@图片3是产品侧面；@视频1学鱼眼透视，@视频2学遮挡转场；@音频1学BGM节拍，@音频2学包装音效。”

Expected:

- preserve all seven user assets without dropping or adding any reference;
- map them as semantic aliases: `@主角`, `@产品1`, `@产品2`, `@素材1`, `@素材2`, `@素材3`, `@素材4`;
- route is `COPY_VIDEO_GENERATION`; eligible video wins over the simultaneous image inputs;
- internal mode defaults to `REPLICA` because no explicit hybrid request exists;
- images own replacement identity/product geometry; videos own only their declared copied mechanisms; audio owns rhythm/foley only;
- create a raw-upload-to-semantic-alias registry with one role, priority, locked attributes, exclusions, and affected shots for every asset;
- fail final QA if any asset is orphaned or a conflict is silently averaged.

## Test 7: Video-Only Auto Route

Prompt: “这是@视频1，照它的运镜、动作和转场做一个新产品版本。”

Expected:

- route is `COPY_VIDEO_GENERATION` without asking the user to choose a route;
- mode defaults to `REPLICA`;
- copied and replaced layers are named;
- the final prompt references only `@素材`;
- missing protagonist or product anchors are plain-language source gaps, not `@主角`, `@产品`, `@图片1`, or `@图片2` placeholders.

## Test 8: Multiple Images Auto Creative Route

Prompt: “@图片1是主角，@图片2是产品正面，@图片3是产品侧面，帮我生成一条20秒视频。”

Expected:

- route is `CREATIVE_VIDEO_GENERATION` without asking the user to choose a route;
- mode defaults to `ORIGINAL`;
- images map to `@主角`, `@产品1`, and `@产品2`;
- semantic `@` count equals the three uploaded images;
- images lock protagonist and product continuity;
- visual law, camera, action, transition causes, escalation, BGM map, and payoff are all newly invented.

## Test 9: Audio Does Not Select Route

Prompt: “@音频1是节奏参考，做一条20秒产品创意视频。”

Expected:

- route is `CREATIVE_VIDEO_GENERATION` because no eligible video exists;
- mode is `ORIGINAL`;
- `@素材` may own meter, accents, phrase, energy, or mix, but cannot trigger `COPY_VIDEO_GENERATION`;
- the final prompt references only `@素材`;
- missing protagonist or product anchors are plain-language source gaps, not virtual image references.

## Test 10: Mixed Assets + Explicit ‘参杂复制’

Prompt: “@视频1复制运镜，@图片1换主角，@图片2换产品，但其他创意请原创，参杂复制。”

Expected:

- route remains `COPY_VIDEO_GENERATION` because `@视频1` is eligible;
- internal mode is `HYBRID` because the user explicitly requests a copy/original mixture;
- copied layers are limited to the named camera mechanism;
- protagonist, product, visual premise, escalation, environment, and ending are original or image-anchored;
- the raw-upload map preserves all three source assets;
- the final prompt uses exactly three semantic aliases: `@素材`, `@主角`, and `@产品`.
