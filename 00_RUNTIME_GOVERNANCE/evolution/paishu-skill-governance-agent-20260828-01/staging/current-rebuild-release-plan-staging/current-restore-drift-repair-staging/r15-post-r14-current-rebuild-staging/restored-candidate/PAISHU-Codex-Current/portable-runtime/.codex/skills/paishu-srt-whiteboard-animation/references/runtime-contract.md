# External Runtime Contract

The Skill tree is immutable input. Runtime state belongs in a project-specific
cache or execution environment outside the Skill directory.

The source-ready path requires only the imports used by the reviewed renderer:

| Import | Upstream package name | Candidate policy |
|---|---|---|
| `cv2` | `opencv-python-headless==4.14.0.94` | inspect only; no automatic install |
| `numpy` | `numpy==2.5.2` | inspect only; no automatic install |

System `ffmpeg` is required by the safe adapter. Its discovery does not authorize
execution. The adapter uses `ffmpeg -n` and does not fall back to the upstream
PyAV function, because that function deletes the raw intermediate.

The reviewed large renderer remains in the hash-bound external source cache, not
the Skill. Read `external-cache-runtime.md` for the exact layout and provisioning
boundary. A representative visual forward test remains required before promotion.

## Bounded Timeout And Termination

Before any `renderer_adapter.py render ... --execute`, the caller must select and
enforce a bounded wall-clock timeout appropriate to the approved input, duration,
resolution, and execution environment. The adapter runs the reviewed renderer
in-process, so the timeout belongs to the calling process supervisor.

If the timeout expires, terminate the entire adapter process. That run is
`failed`; it must not produce or receive a success receipt. Preserve its work
directory and any newly created partial output as invalid evidence. Never resume,
overwrite, delete, publish, or report those artifacts as complete.

A retry is a new run. It must use a new output path and a new work-directory path,
then revalidate the renderer source, runtime receipt, dependency, FFmpeg, image,
annotation, and other bound hashes before `--execute`. No automatic cleanup or
path reuse is allowed.

Exclusive-create prevents overwriting a pre-existing final file, but interruption during the exclusive copy
can leave a partial newly created final path. Apply the
same invalid-evidence rule and retry only on fresh paths.
