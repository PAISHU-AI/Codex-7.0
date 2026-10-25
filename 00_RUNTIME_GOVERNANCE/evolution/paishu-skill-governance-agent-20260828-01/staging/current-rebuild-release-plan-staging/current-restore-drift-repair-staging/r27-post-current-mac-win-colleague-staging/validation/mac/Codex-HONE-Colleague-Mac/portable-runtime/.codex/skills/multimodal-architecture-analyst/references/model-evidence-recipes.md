# CLIP And LLaVA Evidence Recipes

Verified from official repositories and model cards on 2026-07-19. These are evidence and
evaluation recipes only. No model, weight, image, or GPU job was downloaded or executed.
They do not create a Stable Diffusion, LLaVA, CLIP, or other still-image execution path;
<UserName> still-image generation remains GPT-Image-2 vertical to visual engine only.

## CLIP

Official source and limitations: [OpenAI CLIP](https://github.com/openai/CLIP) and
[model card](https://github.com/openai/CLIP/blob/main/model-card.md).

```python
model, preprocess = clip.load("ViT-B/32", device=device)
```

This may cause `DOWNLOAD/GPU`. Keep it unexecuted without exact model, data, and compute
authority. Evaluate zero-shot versus linear-probe baselines, prompt ensemble, image-text
retrieval R@k, calibration, domain shift, language/group bias, taxonomy stability, and
model-card exclusions. Similarity is not factual understanding, safety, or proof of a
product's internal architecture.

## LLaVA

Official source: [LLaVA](https://github.com/haotian-liu/LLaVA). A representative load:

```python
tokenizer, model, image_processor, context_len = load_pretrained_model(
    model_path="liuhaotian/llava-v1.5-7b",
    model_base=None,
    model_name="llava-v1.5-7b",
)
```

This is `LARGE_DOWNLOAD/GPU` and remains unexecuted. Lock code commit, checkpoint, base
model, vision tower, projector, tokenizer, image preprocessing, dataset and all licenses.
Evaluate VQA, OCR, grounding, image perturbation, no-image leakage, hallucination, and blind
human review. A conversational image response is not proof of unified architecture.

## Evidence boundary

Label observed outputs, controlled evaluation, architecture inference, hypothesis, and
unknown separately. Never infer a product's internal stack from one output or use these
recipes as media generation, model training, surveillance, face-recognition, or moderation
authority.

