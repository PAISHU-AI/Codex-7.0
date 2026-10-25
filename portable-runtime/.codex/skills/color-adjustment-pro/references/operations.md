# 14 项通用操作卡

参数属于本包 2.0 参考协议，不属于所有编辑器的通用滑块数值。默认值是中性/安全输入，不是最佳审美预设。完整机器规则见 assets/operation_registry.json；跨字段约束由 scripts/recipe.py 实际检查。

本页的工作域、公式和量纲描述的是实际 CPU 实现。真实图像效果必须按用途复验，不能仅凭参数表判定合格。

## brightness_contrast · 亮度与对比度

工作域：linear-sRGB EV, then encoded-sRGB tone。中性条件：brightness=0, contrast=1, exposure_ev=0。

先将 sRGB 解码为线性值应用 exposure_ev，再回编码域；之后 (x-pivot)×contrast+pivot+brightness。正 brightness 提亮；contrast=1 为中性，0 将输入压到枢轴再加偏移。

| 参数 | 中性/默认 | 类型与范围 | 单位或语义 |
|---|---|---|---|
| `brightness` | `0` | number；-1 至 1 | encoded offset |
| `contrast` | `1` | number；0 至 4 | factor |
| `pivot` | `0.5` | number；0 至 1 | encoded value |
| `exposure_ev` | `0` | number；-4 至 4 | EV |

限制与验收：不要把 brightness 当 EV；EV=1 表示线性倍率 2，但裁切仍不可恢复。强对比/偏移需检查黑白端点。

## color_adjustment · 色彩调整

工作域：encoded-sRGB。中性条件：temperature=tint=vibrance=0, saturation=1。

temperature 增红减蓝；tint 增红蓝、减绿；正 tint 指向洋红。二者是相对 RGB 偏移，非开尔文或相机白平衡标定。饱和度以编码 RGB 的加权灰为轴；vibrance 对低饱和区域增强更多。

| 参数 | 中性/默认 | 类型与范围 | 单位或语义 |
|---|---|---|---|
| `temperature` | `0` | number；-1 至 1 | relative; positive warm |
| `tint` | `0` | number；-1 至 1 | relative; positive magenta |
| `vibrance` | `0` | number；-1 至 1 | relative |
| `saturation` | `1` | number；0 至 3 | factor |

限制与验收：没有语义肤色保护，不识别人脸或品牌；指定对象保护必须有真实蒙版。saturation=1 中性，不是旧控件的 0。

## hue_saturation · 色相与饱和度

工作域：encoded-sRGB。中性条件：mode=master, hue_degrees=lightness=0, saturation=1。

hsl 与 hsv 分别使用 L 与 V。master/六色域以 hue_degrees 做色相增量、saturation 做倍率；lightness 正值向白/最大值靠近，负值压暗。色域权重采用圆周距离与平滑过渡，只作用有色度的区域。

| 参数 | 中性/默认 | 类型与范围 | 单位或语义 |
|---|---|---|---|
| `mode` | `"master"` | string；master / reds / yellows / greens / cyans / blues / magentas / colorize | 按操作语义 |
| `color_space` | `"hsl"` | string；hsl / hsv | 按操作语义 |
| `hue_degrees` | `0` | number；-180 至 180 | degrees |
| `saturation` | `1` | number；0 至 3 | factor |
| `lightness` | `0` | number；-1 至 1 | HSL L / HSV V relative |
| `overlap_degrees` | `30` | number；0.01 至 60 | degrees |
| `colorize_saturation` | `0.5` | number；0 至 1 | absolute |

限制与验收：colorize 使用绝对 hue_degrees（环绕后）与 colorize_saturation，不使用相对 saturation；其颜色空间选择真实生效。六色域不是对象选择，overlap_degrees 不是蒙版羽化像素。

## color_balance · 色彩平衡

工作域：encoded-sRGB。中性条件：all offsets=0; preservation means HSL L, not physical luminance。

按 HSL L 建立阴影 max(1-2L,0)、高光 max(2L-1,0)、中间调剩余权重，RGB 向量缩放为四分之一的相对偏移。preserve_lightness=true 时恢复输入 HSL L。

| 参数 | 中性/默认 | 类型与范围 | 单位或语义 |
|---|---|---|---|
| `shadows` | `[0,0,0]` | array；固定数组/控制点约束 | 按操作语义 |
| `midtones` | `[0,0,0]` | array；固定数组/控制点约束 | 按操作语义 |
| `highlights` | `[0,0,0]` | array；固定数组/控制点约束 | 按操作语义 |
| `preserve_lightness` | `true` | boolean；true / false | 按操作语义 |

限制与验收：只保留 HSL 明度，不是物理相对亮度、曝光或感知亮度完全不变。默认所有向量为零，不自动做冷阴影暖高光。

## levels · 色阶

工作域：encoded-sRGB。中性条件：black=0, white=1, gamma=1。

先将输入黑白点归一化，裁到 0–1，应用 y=x^(1/gamma)，再映射输出黑白点。gamma>1 提亮中间调，0<gamma<1 压暗；channel 可选 rgb/r/g/b。

| 参数 | 中性/默认 | 类型与范围 | 单位或语义 |
|---|---|---|---|
| `channel` | `"rgb"` | string；rgb / r / g / b | 按操作语义 |
| `input_black` | `0` | number；0 至 1 | relative |
| `input_white` | `1` | number；0 至 1 | relative |
| `gamma` | `1` | number；0.01 至 10 | relative |
| `output_black` | `0` | number；0 至 1 | relative |
| `output_white` | `1` | number；0 至 1 | relative |

限制与验收：输入与输出黑场都必须严格小于白场。端点范围为归一化 0–1，不是 0–255；有意反相不靠颠倒黑白点实现。

## curves · 色彩曲线

工作域：encoded-sRGB。中性条件：all point lists [[0,0],[1,1]]; single channels before master; piecewise linear。

每组控制点为 [x,y]。先分别处理 red/green/blue，再处理 master；使用分段线性插值，不猜任何编辑器的样条曲线。横坐标首尾 0/1 且严格递增；默认 y 单调非降。

| 参数 | 中性/默认 | 类型与范围 | 单位或语义 |
|---|---|---|---|
| `master` | `[[0,0],[1,1]]` | array；固定数组/控制点约束 | x strictly increasing; endpoints x=0,1; y monotone unless explicitly permitted |
| `red` | `[[0,0],[1,1]]` | array；固定数组/控制点约束 | x strictly increasing; endpoints x=0,1; y monotone unless explicitly permitted |
| `green` | `[[0,0],[1,1]]` | array；固定数组/控制点约束 | x strictly increasing; endpoints x=0,1; y monotone unless explicitly permitted |
| `blue` | `[[0,0],[1,1]]` | array；固定数组/控制点约束 | x strictly increasing; endpoints x=0,1; y monotone unless explicitly permitted |
| `allow_nonmonotonic` | `false` | boolean；true / false | 按操作语义 |

限制与验收：非单调 y 必须 allow_nonmonotonic=true，视为明确的创意映射。8 位输出仍可能出现色带，平滑控制点不等于高位深。

## sharpen · 锐化

工作域：encoded-sRGB。中性条件：amount=0。

四邻域拉普拉斯增强；邻域受 Alpha×有效蒙版权重限制；amount=0 不改变图像。

| 参数 | 中性/默认 | 类型与范围 | 单位或语义 |
|---|---|---|---|
| `amount` | `0` | number；0 至 2 | four-neighbor Laplacian factor |

限制与验收：不是超分或失焦恢复。强边缘可能产生光晕和新增裁切；与反锐化蒙版通常择一。

## unsharp_mask · 反锐化蒙版

工作域：encoded-sRGB。中性条件：amount=0 or radius_px=0; threshold=0 safely includes every nonzero difference。

计算原图与按 Alpha/蒙版权重归一化高斯图的差；最大绝对 RGB 差达到 threshold 时用 amount 放大。radius_px 是高斯 sigma。

| 参数 | 中性/默认 | 类型与范围 | 单位或语义 |
|---|---|---|---|
| `amount` | `0` | number；0 至 3 | factor |
| `radius_px` | `1` | number；0 至 64 | Gaussian sigma pixels |
| `threshold` | `0.02` | number；0 至 1 | max absolute encoded RGB difference |

限制与验收：threshold=0 在此实现中有明确、安全语义；amount=0 或 radius_px=0 为无效果。阈值不是智能噪声识别。

## blur · 图像模糊

工作域：linear-sRGB, alpha/mask normalized。中性条件：radius_px=0; rotational uses angle_degrees=0。

gaussian 在线性 sRGB 上按 radius_px=sigma 模糊；box 使用四舍五入半宽；rotational 围绕 center 以 angle_degrees 总角跨度、奇数 samples 采样。透明与保护范围参与有效取样归一化。

| 参数 | 中性/默认 | 类型与范围 | 单位或语义 |
|---|---|---|---|
| `mode` | `"gaussian"` | string；gaussian / box / rotational | 按操作语义 |
| `radius_px` | `0` | number；0 至 64 | Gaussian sigma / rounded box half-width pixels |
| `angle_degrees` | `0` | number；0 至 45 | total rotation span degrees |
| `center` | `[0.5,0.5]` | array；固定数组/控制点约束 | 按操作语义 |
| `samples` | `17` | integer；3 至 65 | integer |

限制与验收：高斯/方框只使用 radius_px，旋转只使用 angle_degrees/center/samples；不要把非激活模式参数当已生效。旋转不是径向拉伸景深，也不做自动前景分割。

## edge_preserving_blur · 保边模糊

工作域：encoded-sRGB。中性条件：radius_px=0; resource budget enforced。

双边式滤波同时使用空间高斯权重与编码 RGB 的颜色差权重；sigma_color 越大，越允许跨颜色差异平滑。step 控制邻域离散采样，中心点总被包含。

| 参数 | 中性/默认 | 类型与范围 | 单位或语义 |
|---|---|---|---|
| `radius_px` | `0` | integer；0 至 20 | pixels |
| `sigma_color` | `0.1` | number；0.001 至 1 | encoded RGB distance |
| `sigma_space_px` | `2` | number；0.1 至 32 | pixels |
| `step` | `1` | integer；1 至 20 | integer |

限制与验收：radius_px=0 为无效果。大半径计算成本高，执行前估计采样预算；超过预算报错，不静默减小分辨率。不是自动美容/肤质重建。

## glow · 辉光

工作域：linear-sRGB。中性条件：intensity=0。

在线性 sRGB 按相对亮度筛选发光源；threshold 越高，参与源越亮。源图像按权重归一化模糊，乘线性色 tint，再以 intensity 控制混合。add、screen、lighten 使用各自数值混合。soft_light/overlay 的无发光基色设为 0.5，以保证零发光为中性。

| 参数 | 中性/默认 | 类型与范围 | 单位或语义 |
|---|---|---|---|
| `intensity` | `0` | number；0 至 2 | factor |
| `radius_px` | `8` | number；0 至 64 | Gaussian sigma pixels |
| `threshold` | `0.75` | number；0 至 1 | linear relative luminance threshold; positive restricts brighter sources |
| `tint` | `"#ffffff"` | string；^#[0-9a-fA-F]{6}$ | 按操作语义 |
| `mode` | `"screen"` | string；add / screen / soft_light / overlay / lighten | 按操作语义 |

限制与验收：intensity=0 或 threshold=1 时无发光。lighten 使用 max(原色,辉光)，低强度时可能完全无变化；require_change 可发现这一点。不改变原 Alpha，不在透明区扩展光晕；不是场景重打光。

## film_grain · 胶片颗粒

工作域：encoded-sRGB。中性条件：amount=0; local PCG64 seed, no global RNG mutation。

局部 PCG64 生成器使用显式 seed；smooth 对噪声平滑，grainy 形成较直接的颗粒。按可计算方差归一化，退化小图不以近零方差放大噪声。color_amount 在单色与彩色噪声之间混合；shadow_bias 增大使亮部颗粒减弱。

| 参数 | 中性/默认 | 类型与范围 | 单位或语义 |
|---|---|---|---|
| `amount` | `0` | number；0 至 0.25 | noise amplitude in encoded RGB |
| `size_px` | `1` | number；0.5 至 16 | pixels |
| `color_amount` | `0` | number；0 至 1 | relative |
| `shadow_bias` | `0` | number；0 至 1 | relative |
| `mode` | `"smooth"` | string；smooth / grainy | 按操作语义 |
| `seed` | `0` | integer；0 至 4294967295 | integer |

限制与验收：amount=0 为无效果；不是消除原噪声。size_px 是本参考实现的纹理尺度，不能照搬其他软件；grainy 小于等于 1 的尺寸不会生成超越像素网格的新细节。没有帧/时间轴算法。

## chromatic_aberration · 镜头色散效果

工作域：encoded-sRGB。中性条件：amount_px=0; this ADDS color fringing, not a correction。

红蓝通道按相反方向做归一化有效采样，绿色保持原位置。linear 横向、diagonal 对角、radial 径向、barrel 随半径增强、swirl 切向；amount_px 是单侧位移上限。

| 参数 | 中性/默认 | 类型与范围 | 单位或语义 |
|---|---|---|---|
| `amount_px` | `0` | number；0 至 32 | maximum one-sided channel displacement pixels |
| `mode` | `"linear"` | string；linear / radial / barrel / swirl / diagonal | 按操作语义 |
| `center` | `[0.5,0.5]` | array；固定数组/控制点约束 | 按操作语义 |

限制与验收：这是添加通道错位效果，不是镜头校正或 ΔE。无效采样回退原位置，边界不环绕。文字、标识或产品色精确任务默认不用。

## channels · 通道诊断

工作域：encoded-sRGB。中性条件：RGB result unchanged; R/G/B/A diagnostic grayscale outputs。

保留彩色主图，在末端额外将 R/G/B/A 各写为 8 位 L 灰度 PNG。A 图的灰度值表示输入透明度，不等于这张灰度图本身具有透明度。

限制与验收：不抠图、不重新合成通道、不自动判断颜色准确。必须是末端诊断，不把某一灰度输出无意继续当彩色主图。

