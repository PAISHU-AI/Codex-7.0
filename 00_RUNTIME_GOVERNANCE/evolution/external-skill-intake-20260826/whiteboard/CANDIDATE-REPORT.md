# PAISHU SRT Whiteboard Animation Candidate Report

## Decision

`complete / runtime_validated_candidate`. The external runtime is provisioned,
the safe adapter rendered a representative MP4, and visual QA passed. Portable,
Live, Current and final Skill installation remain outside this branch.

The first default venv was retained as invalid evidence because it contained four
Python entrypoint symlinks. The active environment was rebuilt with `venv
--copies`, verified at zero symlinks, and reproduced the exact same MP4 SHA-256.

## What landed

- A PAISHU-owned `paishu-srt-whiteboard-animation` candidate under the single
  `PAISHU Source Route`.
- A standard-library SRT parser adapted from the MIT source.
- Deterministic annotation validation and a read-only runtime probe.
- A GPT-Image-2-only typed handoff for missing scene images.
- Source, license, dependency, overlap, file-hash, and risk evidence.
- A hash-bound external-cache renderer adapter with no-overwrite, no-delete,
  runtime-receipt, symlink, input-integrity and resource-bound gates.
- An exact-version dependency lock, approval-bound provisioning plan, and
  representative SRT/annotation fixtures.

## What was deliberately excluded

- `prepare_env.py`: creates `.venv` in the Skill and runs unpinned `pip install`.
- The 543-line scene renderer and 1,792-line stream engine are not duplicated in
  the Skill. They remain fixed-commit, fixed-hash external-cache source and are
  callable only through the safe adapter.
- `preview.html`: writes annotation files and was paired with an implicit browser
  launch in the upstream workflow.
- Example media and the 802 KB drawing-hand asset: not needed for candidate
  routing and not yet independently reviewed for production reuse.

## Validation

| Check | Result |
|---|---|
| Upstream fixed commit | `696a7243c0e6ffb6827676e539c2ca5ebae2bf6b` |
| License | MIT, hash recorded in `source-review.json` |
| Candidate unit tests | 14/14 passed |
| Python source compile | 4/4 passed through in-memory `compile()` |
| Fixed renderer source check | 2/2 files and hashes passed |
| Representative fixtures | SRT parsed; annotation valid |
| Missing/stale receipt, symlink and source drift | all fail closed |
| `openai.yaml` static contract | passed |
| Runtime probe | `ready=true`; ffmpeg, `cv2` and `numpy` available |
| External offline installation | exact binary wheels, `--no-index --require-hashes` |
| Representative MP4 | H.264, 480×270, 60fps, 516 frames, 8.6 seconds |
| Visual QA | five key frames plus full-frame statistics passed |
| Governed normalized-tree SHA | `sha256:37f2744322e17a4e0378d7c8331ea3b47475ad5d36b9dfcff64b028ceabd77ff` |
| Digest algorithm evidence | `scripts/build_pai_zong_nb_live_sync_plan.py:37-46`, script SHA-256 `971525e8...05aa` |
| System `quick_validate.py` | passed: `Skill is valid!` using cached PyYAML 6.0.3 environment |
| Skill/Live/Current writes | none |

## Timeout And Interrupted Copy Boundary

The adapter still runs the renderer in-process, so the caller must impose a
bounded wall-clock timeout and terminate the whole adapter process on expiry. A
terminated run is failed; its work directory and partial artifacts remain as
evidence and cannot receive a success receipt. Retry uses new work and output
paths after all hashes are revalidated.

The exclusive final copy prevents overwrite, but interruption after opening the
new target can leave a partial final file. It must be treated as invalid retained
evidence—never resumed, overwritten, deleted automatically, or released.

## Next safe action

Create an independent frozen Portable-first promotion plan for the validated
candidate. Live synchronization and Current rebuild remain separate actions.

<!-- PAISHU_META updated_at=2026-08-27T00:00+08:00 last_verified_at=2026-08-27T00:00+08:00 authority_scope=project source_hash=sha256:37f2744322e17a4e0378d7c8331ea3b47475ad5d36b9dfcff64b028ceabd77ff freshness_status=intake-candidate supersedes=none -->
