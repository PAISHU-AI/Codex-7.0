# 技术依据与来源

核验日期：2026-09-12。以下是原始规范、官方文档或研究论文，不是抠图质量背书；本 Skill 的默认参数、文件命名、返修次数和验收流程是自行定义的工作流约定。

## S1. Agent Skills Specification

发布方：Agent Skills。

用途：`SKILL.md`、YAML 元数据、目录命名以及 scripts／references 分层结构。

<https://agentskills.io/specification>

## S2. Portable Network Graphics (PNG) Specification, Third Edition

发布方：W3C。

用途：Alpha 含义、PNG 透明表示、非预乘 Alpha。重点参见 Alpha representation 及相关 tRNS 定义。PNG 并不因扩展名为 .png 就自动具有有效透明背景。

<https://www.w3.org/TR/png-3/>

## S3. Deep Image Matting

作者：Ning Xu、Brian Price、Scott Cohen、Thomas Huang。2017。

用途：图像与 trimap 输入、Alpha 估计及后续精修的区分；不能把粗选区直接等同于完整抠图结果。

<https://arxiv.org/abs/1703.03872>

## S4. TOM-Net: Learning Transparent Object Matting from a Single Image

作者：Guanying Chen、Kai Han、Kwan-Yee K. Wong。CVPR 2018。

用途：透明物体的物体掩膜、衰减掩膜和折射流表示；据此区分普通 RGBA 外观素材与带折射信息的透明物体表示。本 Skill 不捆绑或默认推荐该论文的历史代码环境。

<https://arxiv.org/abs/1803.04636>

## S5. Colored Transparent Object Matting from a Single Image Using Deep Learning

作者：Jamal Ahmed Rahim、Kwan-Yee Kenneth Wong。2019。

用途：彩色透明物体的颜色滤波与折射流建模，解释标量 Alpha 对彩色透射与换背景折射的表达局限。

<https://arxiv.org/abs/1910.02222>

## S6. Refine your selection and mask

发布方：Adobe。所读页面显示更新日期 2026-02-23。

用途：黑底、白底、黑白蒙版、透明图层等预览模式；对复杂背景上的头发、毛发使用相应精修模式。引用的是功能文档，并不假设当前 Agent 拥有 Adobe 的任何操作权限。

<https://helpx.adobe.com/photoshop/desktop/make-selections/refine-modify-selections/refine-your-selection-and-mask.html>

## S7. Pillow — Image module

发布方：Pillow 项目。编写和测试时运行环境为 Pillow 12.3.0。

用途：真实图像格式读取、verify 后重新打开、Alpha 通道与直方图读取、解压像素安全限制。脚本自行限制处理范围，不声称覆盖所有 PNG 精度与动画功能。

<https://pillow.readthedocs.io/en/stable/reference/Image.html>

## 来源使用边界

本文不提供某个模型的商业质量排行榜，不保证任何工具在未测试图像上的成功率。单张源图的固有限制不等于全部任务不可做；可在明示近似、目标背景与工具限制的前提下完成可用交付。
