# E5 · 电商图像任务编译交接

> **职责**：把已批准的产品策略、文案、参考图、SKU与平台约束整理成
> `gpt-image-ecommerce-visual-studio` 可消费的垂直简报。E5 不执行图片生成，
> 不选择模型，也不输出外部服务或代码渲染后备路径。

## 固定路由

```text
ecommerce-content-factory
  -> gpt-image-ecommerce-visual-studio
  -> paishu-image-job/v1
  -> gpt-image-visual-engine
  -> paishu-image-result/v1
```

只有 `gpt-image-visual-engine` 可以调用由 `softwareAgent.name = ChatGPT`、`softwareAgent.version = gpt-image` 标识的系统内置图像能力。内置能力不可用
时返回 `unavailable` 或 `manual_check`。

## 输入简报

- 交付类别：主图、场景图、细节图、SKU、包装、食品摄影或比例变体。
- 已批准产品事实、卖点和合规边界。
- 产品、包装、SKU、品牌和必要参考图。
- 平台、比例、裁切安全区、变体数量与使用场景。
- 必须保持、允许变化、禁止出现的项目。
- 画面内精确文字清单；每个字形都要单独 QA。
- 透明背景需求；未确认时先问，不做静默 alpha 处理。

## 输出

仅输出结构化垂直简报，由 `gpt-image-ecommerce-visual-studio` 编译正式
`paishu-image-job/v1`。生成结果必须按产品保真、SKU区分、包装文字、食品
合理性、事实与比例逐项验收。

精确布局的商品卡、详情页和代码渲染页面属于独立交付类别，不得标记为
GPT-Image 生成结果。
