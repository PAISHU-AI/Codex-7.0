# Global Memory Update: HTML and PDF Full-Background QA Gate

## Evidence

- User explicitly authorized this refresh on 2026-08-20 after a formal HTML/PDF package exposed a background-coverage QA gap.
- Existing global rule already requires full-page PDF background, a 20-22mm live area, and separation of page background, content frame, and paragraph/card indentation.

## Update

For every formal PAISHU HTML plus PDF package where a page background is specified:

1. Treat HTML screen rendering and PDF print rendering as separate release gates. A passing PDF never substitutes for a passing HTML screen check.
2. Keep the HTML viewport background, `html`, `body`, and document canvas on the intended page background; the live area and paragraph/card indentation must not define or expose the background boundary.
3. Before release, test HTML at 1440x1000, 1365x768, 430x932, and 375x812. Verify continuous left/right/bottom background coverage, equal computed backgrounds for `html`/`body`/document canvas, and no horizontal overflow.
4. For the PDF, raster-check every page corner. Cover pages may use their approved cover color; each body page must show the approved page background at all four corners while content remains within the 20-22mm live area.
5. Any exposed viewport gutter, white edge, gray seam, collapsed background/live-area/indentation layer, or missing HTML/PDF evidence is P1 and blocks release until corrected.

## Scope

- Cross-project formal HTML/PDF production and QA only.
- Do not treat this note as a project-specific fact, a new carrier standard, or permission to alter content sources.
