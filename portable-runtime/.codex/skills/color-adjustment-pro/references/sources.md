# 来源、实现口径与核查记录

核查日期：2026-09-18。来源用于核对格式、颜色函数和库接口，不作为所有图像或宿主兼容的证明。

## 用户原始材料

已实际读取 `颜色调整.zip`、`颜色调整-专业生产级Skill.zip` 与 `颜色调整-SKILL.md`。前版标识 color-adjustment-pro，版本 1.0.0；保留并重新设计其 14 类业务能力。原材料没有被覆盖；文件哈希见 assets/migration-manifest.json。

本版是自有参数协议与 CPU 参考算法，不把旧 UI/GLSL 数值包装为跨软件标准。不重新分发原工作流源码，不擅自替原作者指定许可证或授予额外权利。

## 一手资料

**SRC-01 · Agent Skills 官方格式。** 核对目录、SKILL.md、name、description、metadata 字符串映射及按需资源组织。格式检查不代表实际宿主导入完成。

```text
https://agentskills.io/specification
```

**SRC-02 · Pillow 12.3.0 ImageCms。** 核对 ICC profile 对象、profileToProfile、相对色度意图与配置文件写入。本包只承诺代码与实测范围内的 RGB ICC→sRGB 路径；未做完整显示/印刷校准。

```text
https://pillow.readthedocs.io/en/stable/reference/ImageCms.html
```

**SRC-03 · Pillow ImageOps。** 核对 exif_transpose 对图像方向的实际处理。方向标准化与原始编码像素完全不变是不同要求。

```text
https://pillow.readthedocs.io/en/stable/reference/ImageOps.html
```

**SRC-04 · SciPy 1.17.0 ndimage。** 核对 gaussian_filter 的 sigma 单位、数组边界模式与 map_coordinates 插值参数。使用 NumPy 数组的 CPU 路径；没有通过设备后端推测 GPU 能力。

```text
https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.ndimage.gaussian_filter.html
https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.ndimage.map_coordinates.html
```

**SRC-05 · W3C CSS Color 4 颜色转换说明。** 参考分段 sRGB 转换与线性/编码颜色的区别。仅采用相应计算口径，不宣称本包实现整个 CSS Color 规范、HDR 或完整颜色管理。

```text
https://www.w3.org/TR/css-color-4/#color-conversion-code
```

**SRC-06 · NumPy 2.3 PCG64。** 核对明确 seed 的局部随机生成器。固定生成器不等于所有编辑器、不同滤波实现或不同编码文件逐字节相同。

```text
https://numpy.org/doc/2.3/reference/random/bit_generators/pcg64.html
```

在线 latest 文档可能高于运行库；本包实际使用版本以 requirements.txt、测试日志和报告环境字段为准。本次 Python 3.13.5、Pillow 12.3.0、NumPy 2.3.5、SciPy 1.17.0；未声称验证其他组合。
