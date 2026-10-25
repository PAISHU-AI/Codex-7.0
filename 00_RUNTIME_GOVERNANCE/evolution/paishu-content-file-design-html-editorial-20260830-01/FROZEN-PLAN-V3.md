# PAISHU Editable HTML Generator PPTX Absorption Plan V3

Read When: Before absorbing mechanisms from `PAISHU-AI/Claude-design-html-to-pptx` into the isolated `paishu-editable-html-generator` candidate.

Owner: Host -> paishu-cto-agent -> skill-creator.

Update Trigger: The source commit, target candidate hashes, PptxGenJS version, browser/PPTX contract, or validation boundary changes.

Validation: Recompute source and target hashes, build an offline HTML fixture, run Chrome downloads, inspect PPTX OOXML/editable text, render PPTX through LibreOffice to PDF/all-slide PNG, and rerun all prior HTML export checks.

## Supersession

This plan supersedes `FROZEN-PLAN-V2.md` only for the current candidate revision. The prior validated candidate remains the preimage baseline; no Canonical Portable, Live, Current, route, or installed Skill is modified.

## User Intent Lock

`吸收融入` means:

- copy no active invocation dependency on the upstream Skill;
- do not require a second Skill call;
- absorb relevant formulas, failure modes, browser-compatible implementation, provenance, and QA into `paishu-editable-html-generator` itself;
- do not install or preserve the upstream repository as a runtime dependency.

## Source Binding

- Repository: `https://github.com/PAISHU-AI/Claude-design-html-to-pptx`
- Reviewed commit: `6f9fa6df806d072094fc6b8e3745b3ff309b18d9`
- Upstream `SKILL.md` SHA-256: `76f43ec5cd7ad1c74e9e84217b0747b9657888167201e04db8652e71a24ea067`
- Upstream `reference.md` SHA-256: `f194279c71bc9edd7e0e82955041ae5dc062db801891c16d0d8e1ab725e6f90d`
- Upstream license SHA-256: `6122086b061da5d92d17cfeef69df6b301dafa4c8ade5064298eeb4d2219105c`
- License: MIT; retain attribution in the candidate.

## Candidate Preimage Binding

- Candidate: `candidate/paishu-editable-html-generator/`
- File count: `15`
- Normalized tree SHA-256: `53f24334fa6cbb3fd33ed71fd128ec58e9158b68f79d2df947a548fc7b8e9a1a`

Exact pre-hashes:

| Target | SHA-256 |
|---|---|
| `SKILL.md` | `ba11d681b0605914c0195344bb66e5a86dc1ca7d6014de0b089e0aa7cb6e57a3` |
| `assets/template.html` | `01fac953f1653f20bdd2a299f7e2468bf538350510db6ae5ef16318a28718c65` |
| `assets/html-editorial/vendor-manifest.json` | `6d00d0aff4ca9a9cca2e122e7b90017f332d51f9e6c01f8989150335542ce81b` |
| `scripts/build_editable_html.mjs` | `789b61ea48a1515472877c8df30d4bee4a6d4e5b8747c3746b7a094682cc679b` |
| `scripts/validate_editable_html.mjs` | `59e5bea4745dc55c5b256666f699d6e7a73a2d40cd9a0e3882d51be41fbcb9ff` |
| `tests/browser_test.mjs` | `cd482cc70a73af5e12cdb2c644fc94bf01e96a9ac5887c74fc4ba77abbdde6b6` |
| `tests/static_test.mjs` | `d0273a46f08d27f38da838824eb5b7385f350a65907edc344f80536e3d9d08a5` |

## Absorbed Mechanisms

1. Add `导出 PPTX` as the sixth real output carrier and eighth top-level control.
2. Vendor and inline PptxGenJS `4.0.1` browser bundle:
   - bundle SHA-256 `4fb9eac5cfefb213e2d8743c2b7151025f31bfb3f834c73c12062916daa0f3f8`;
   - license SHA-256 `7a2bfe96150786ed1908b8e63f98ebab88875c1e79e28faff6649e0f11f77e52`.
3. Browser-side semantic mapping for `[data-paishu-slide]`, `section.slide`, or the formal export root:
   - custom layout preserves source aspect ratio;
   - px to inches uses `slide_width_in / source_width_px`;
   - CSS font px to points uses the same spatial scale times 72;
   - computed letter-spacing px converts to absolute points;
   - editable text becomes native PPTX text boxes;
   - images remain separate replaceable image objects;
   - simple tables become native tables;
   - decorative backgrounds/gradients are baked to one background image while text and replaceable media are hidden during capture.
4. Preserve explicit lossy boundaries for CSS effects that cannot be represented natively.
5. Validate the browser-generated PPTX as OOXML ZIP with editable text in slide XML, then render it through LibreOffice/PowerPoint/Keynote before any cross-application release claim.

## Explicit Non-Absorption

- No upstream Skill invocation or dependency.
- No original Node `build.template.js`, Python Pillow generators, PowerShell COM script, or PyMuPDF script copied into runtime execution.
- No global npm/pip install instructions.
- No claim that arbitrary HTML becomes pixel-perfect editable PPTX.
- No automatic PPTX export for email, WeChat no-script, Web Apps, third-party pages, or CSP-blocked carriers.
- No change to Canonical Portable, Live, Current, existing `Codex-design-html-to-pptx`, `html-to-editable-pptx`, or route tables.

## Acceptance Gates

1. Offline generated HTML has eight controls: one text-edit toggle plus seven actions.
2. Six output carriers are real: PNG, DOCX, MD, PDF, PPTX, HTML.
3. PptxGenJS is inlined, version/hash/license-bound, and produces zero remote requests.
4. PPTX begins with ZIP signature and contains `[Content_Types].xml`, `ppt/presentation.xml`, `ppt/slides/slide1.xml`, and native `<a:t>` text matching edited HTML.
5. The PPTX is accepted by LibreOffice and renders to PDF/PNG with visible Chinese text and no editor chrome.
6. Existing PNG/DOCX/MD/PDF/HTML browser tests remain green.
7. The saved editable HTML reopens offline with all eight controls and all four inlined libraries.
8. Firefox, Safari, iOS, Microsoft PowerPoint, Apple Keynote, and Google Slides remain `[未验证]` unless actually run.

<!-- PAISHU_META updated_at=2026-08-30T02:08+08:00 last_verified_at=2026-08-30T02:08+08:00 authority_scope=project source_hash=sha256:6f9fa6df806d072094fc6b8e3745b3ff309b18d9 freshness_status=current supersedes=FROZEN-PLAN-V2.md -->
