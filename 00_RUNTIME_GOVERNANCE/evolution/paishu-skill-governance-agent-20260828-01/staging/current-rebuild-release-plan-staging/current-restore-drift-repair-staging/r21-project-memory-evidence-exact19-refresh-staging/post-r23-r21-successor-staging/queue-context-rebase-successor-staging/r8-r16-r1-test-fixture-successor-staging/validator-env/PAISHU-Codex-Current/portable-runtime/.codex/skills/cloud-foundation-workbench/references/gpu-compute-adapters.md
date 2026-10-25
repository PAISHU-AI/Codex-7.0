# GPU Compute Provider Adapter Cards

Verified from official provider documentation on 2026-07-19. No provider command was run.
Both adapters remain replaceable and report-only unless the user approves exact identity,
account/project, region, GPU, image, data, cost limit, duration, target, and cleanup.

## Lambda Cloud

Official API: [Lambda Cloud API](https://docs.lambda.ai/public-cloud/cloud-api/) and
[billing](https://docs.lambda.ai/public-cloud/billing/).

```bash
curl --request GET \
  --url 'https://cloud.lambda.ai/api/v1/instance-types' \
  --header 'accept: application/json' \
  --header 'Authorization: Bearer <YOUR-API-KEY>'
```

This is `NETWORK/AUTH`; do not execute or request a pasted key from this reference. Instance
launch is `AUTH/SPEND/REMOTE_MUTATION`. `shutdown` or `poweroff` is not proof of termination
or stopped billing. A plan must include launch response, SSH-key boundary, health/readback,
job completion, exact termination, billing-state readback, and secret redaction.

## Modal

Official GPU guide: [Modal GPU](https://modal.com/docs/guide/gpu).

```python
import modal
app = modal.App()
image = modal.Image.debian_slim().pip_install("torch")

@app.function(image=image, gpu="A100")
def gpu_smoke():
    import torch
    return torch.cuda.get_device_name()
```

```bash
modal setup
modal run app.py
```

These are `DOWNLOAD/AUTH/GPU/SPEND/REMOTE_MUTATION`; do not execute them from a Skill
example. Freeze client version, image/dependency hashes, GPU type, timeout, concurrency,
budget, data transfer, result checksum, cancellation, volumes, deployments, and cleanup.

## Provider-neutral result envelope

Record capability state, observed availability/authorization, exact operation, target,
data-leaves-device, cost bound, mutation, confirmation, terminal readback, and cleanup.
Missing/unauthorized/unknown stays plan-only. A provider's setup path never becomes the
owner of the training or inference outcome.

