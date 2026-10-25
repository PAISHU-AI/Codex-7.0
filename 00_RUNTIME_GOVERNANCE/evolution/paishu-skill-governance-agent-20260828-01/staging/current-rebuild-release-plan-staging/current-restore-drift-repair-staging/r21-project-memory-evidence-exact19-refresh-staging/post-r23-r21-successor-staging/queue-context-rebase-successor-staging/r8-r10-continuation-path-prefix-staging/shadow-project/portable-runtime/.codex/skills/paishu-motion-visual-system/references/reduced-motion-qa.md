# Reduced Motion QA

Motion must never be required to understand the content.

## HTML Checks

- Simulate `prefers-reduced-motion: reduce`.
- Confirm scenes resolve to instant reveal, opacity change, or static state.
- Confirm keyboard focus is visible.
- Confirm animated canvases or videos pause, simplify, or hide safely.

## PPTX Checks

- Confirm the first visible state is understandable.
- Confirm progressive reveal slides are named or ordered clearly.
- Confirm exported PDF or static preview still communicates the idea.
- Confirm any embedded media has a poster or adjacent static explanation.

## Closeout Statement

State which carrier has true runtime motion, which carrier uses progressive
reveal or media, and which unsupported effects were deliberately not promised.
