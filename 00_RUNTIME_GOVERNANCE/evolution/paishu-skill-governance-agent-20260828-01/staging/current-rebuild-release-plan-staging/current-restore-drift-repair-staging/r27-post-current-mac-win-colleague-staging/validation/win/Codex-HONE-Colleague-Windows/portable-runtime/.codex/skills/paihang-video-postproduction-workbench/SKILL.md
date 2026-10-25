---
name: paihang-video-postproduction-workbench
description: >-
  Plan and quality-check an explicitly requested local video postproduction task,
  such as trimming, sequencing, subtitles, audio mix, or export verification.
  It never downloads media, logs in, uploads, installs dependencies, or edits a
  project unless the user separately authorizes the exact operation.
license: Proprietary
metadata:
  version: "1.0.0"
  author: paihang
  active_route: "<UserName> Source Route"
  source_attribution: "external-mechanism-review-only"
---

# <UserName> Video Postproduction Workbench

Use this explicit-only Skill for local postproduction planning or QA after the user has identified lawful local source media and the intended output. It is a workflow owner for the plan and checks, not a downloader, publisher, account operator, or media-generation tool.

## Preflight

1. Confirm exact local input paths, permission to edit, target platform, aspect ratio, duration, captions, audio policy, and output path.
2. Inspect available local tools without installing or upgrading them. Report a missing dependency as `manual_check` or `waiting_input`.
3. Freeze a reversible edit list: trim points, clip order, transition intent, subtitle source, sound adjustments, and required export settings.

## Workflow

1. Build a timeline ledger with source ranges, purpose, visual continuity, audio continuity, and caption or brand constraints.
2. Prefer the smallest deterministic local operation. Keep source media unchanged and use a new user-approved output path.
3. Require human review before any irreversible overwrite, upload, publish, account action, cloud render, or third-party media use.
4. QA duration, frame size, aspect ratio, audio peaks, caption timing, scene boundaries, color consistency, and platform-safe export settings.

## Do Not

- Download from video platforms, read browser cookies, use an API key, or bypass access controls.
- Automatically install FFmpeg, Whisper, plugins, Python packages, or any CLI.
- Invoke VectCut, CapCut, Jianying, a cloud editor, or another provider without a separately authorized explicit adapter workflow.

<!-- <UserName>_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=canonical-portable source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
