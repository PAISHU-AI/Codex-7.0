# Source Attribution — lengyi-seedance2.5-prompt

Read When: Before packaging, redistributing, auditing, or further modifying the `cinematic-30s.md` modules in this Skill.
Owner: Rule Governor.
Update Trigger: Any future absorption from `woyin2024/lengyi-seedance2.5-prompt`, license review, or redistribution decision.
Validation: Verify the fixed snapshot hash and rerun `python3 scripts/generate_skill_source_review.py --check`.

## Source Snapshot

- Source repository: `https://github.com/woyin2024/lengyi-seedance2.5-prompt`
- Fixed commit reviewed: `a43cdfd3bfa5ee7900f71584b2b04f0143abb381`
- Review date: 2026-07-31
- Local review path: `/private/tmp/lengyi-seedance25-prompt-a43cdfd`

## Reviewed Files

| File | SHA-256 |
|---|---|
| `SKILL.md` | `a2dbfc7f179afae463b8d47e0e176f14e19420cbf69a8e89ebb7a02a54eff9d8` |
| `references/templates.md` | `089958f6255c5f04e8c919c65f6a9d0a810b3b3578220b57915d82c73bf1609d` |
| `README.md` | `657a62706b99427b59448f7b4903bf59de02b31298fedfafcf08c45d0f66dc33` |
| `README.zh.md` | `cdf6bbb33282187ea7195f7e811c3df2e9f976d55752c049ab2ddc33701f684c` |
| `LICENSE` | `25eddb7c829cdc518dab455e4262f909eb671136872b43280738d33519088f31` |

## Intake Decision

Decision: selective mechanism fusion into the existing <UserName>-owned `seedance-prompt` Skill.

Accepted mechanisms:

- 20-30 second cinematic multi-shot mode for idea/theme/story/novel inputs.
- Asset-first subject and scene anchoring with T2I prompts before video prompting.
- Shot count derived from story rhythm and shot types rather than a preset number.
- Pure-picture shot bodies: action, camera movement, and environmental/light dynamics.
- Anti-chaos-cut rhythm rules and 4000-character output budget.

Rejected or not copied:

- No second active Skill installation.
- No broad default trigger that competes with `seedance-prompt`.
- No public images, QR codes, author profile material, or promotion assets.
- No claim that 720p/1080p/4K quality hierarchy is an official Seedance 2.5 rule.
- No API model ID, pricing, enum, region, or console availability inference.

## License Notice

The upstream repository includes this MIT notice:

```text
MIT License

Copyright (c) 2026 冷逸 (woyin2024)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
