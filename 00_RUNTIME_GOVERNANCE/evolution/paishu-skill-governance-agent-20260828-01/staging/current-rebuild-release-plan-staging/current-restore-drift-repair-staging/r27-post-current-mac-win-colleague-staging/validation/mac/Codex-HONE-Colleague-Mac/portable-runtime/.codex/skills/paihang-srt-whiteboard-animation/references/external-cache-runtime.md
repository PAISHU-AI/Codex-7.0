# External Cache Runtime

The candidate expects a derived cache outside all Skill roots. The cache path is
supplied at runtime; no literal home path belongs in the Skill.

```text
<<UserName>_WHITEBOARD_CACHE_ROOT>/
  sources/geeklee-srt-whiteboard-animation/
    696a7243c0e6ffb6827676e539c2ca5ebae2bf6b/
      scripts/render_stream_whiteboard.py
      scripts/stream_render.py
  envs/whiteboard-py314-lock-v1-copies/
    bin/python
```

The exact source hashes are embedded in `renderer_adapter.py`. The dependency
versions and provisioning gates are in `runtime/dependency-lock.json` and
`runtime/provisioning-plan.json`.

Provisioning is a separate, approval-bound action. It must download wheels to a
temporary external wheelhouse, record every selected wheel filename and SHA-256,
reject source distributions, create the environment outside the Skill tree with
`venv --copies`, prove it contains zero symlinks before and after installation,
run imports, and emit a receipt. This candidate does not execute those steps.

Render usage after provisioning:

```text
<locked-python> scripts/renderer_adapter.py check --source-root <commit-root>
<locked-python> scripts/renderer_adapter.py render --source-root <commit-root> \
  --image <approved.png> --annotation <approved.annotation.json> \
  --output <new-output.mp4> --work-dir <new-run-directory> \
  --runtime-receipt <complete-runtime-receipt.json> --execute
```

Both `--output` and `--work-dir` must not exist. The work directory is retained
for audit, including the raw MP4. Removal, retention rotation, or cleanup is a
separate exact-path workflow.

The receipt must use `paihang-whiteboard-runtime-receipt/v1`, bind
`whiteboard-py314-lock-v1`, be `complete`, and match the current interpreter,
installed package versions, wheel hashes, FFmpeg path/binary/version hashes, and
both fixed renderer source hashes. A plan or incomplete dependency lock is not a
receipt.
