# PAISHU Runtime 适配

来源：用户提供的 paishu-gpt-image-master.zip；包内 Skill 名为 `paishu-gpt25-image-master`，原包版本 1.0.2。PAISHU 已确认其资产身份；权利声明见 `../LICENSE`。Current 与对外分发不在本次接入范围。

本 Skill 在 PAISHU 按静态图任务意图自动作为创意简报和质量检查辅助。它不成为第十四个图像垂直 Owner，不注册 demand class，不直接调用任何生图、修图或外部 provider 工具。图像任务由当前注册的 `gpt-image-*` 垂直 Owner 编译 `paishu-image-job/v1`，再由 `gpt-image-visual-engine` 调用系统内置 GPT-Image。用户明确要求只给创意方向或审查时，可单独使用本 Skill 的文字方法。

原包里“直接调用图像工具”“外部 API 或设计连接器”“Python 精排出图”等叙述仅是上游跨宿主方案，在 PAISHU 的图像执行路径中不适用。`compose_text.py` 可保留为来源代码，但不得用其产物代替内置 GPT-Image 结果。任何真实出图仍须遵守当前引擎、工具与内容知识门。
