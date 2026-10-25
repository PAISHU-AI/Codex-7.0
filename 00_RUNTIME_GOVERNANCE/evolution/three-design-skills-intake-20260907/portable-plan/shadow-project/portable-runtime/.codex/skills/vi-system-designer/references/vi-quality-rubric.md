# VI quality review rubric

Rate only from current evidence. Use `pass`, `needs_work`, `manual_check`, or
`not_applicable` with a concise reason; do not fabricate a precise total.

| Dimension | Evidence question |
|---|---|
| Identity continuity | Can every controlled visual decision be traced to the approved strategy and identity lock? |
| Distinctiveness | Does the system avoid category cliches and unsupported imitation? |
| Core-system completeness | Are mark, type, color, composition, imagery, icon, and misuse rules covered when relevant? |
| Application fitness | Are selected applications specific to real contexts and production constraints? |
| Accessibility | Are contrast, legibility, scale, language, and interaction needs identified? |
| Editability and carriers | Are carrier-native editable layers, owners, and render checks explicit? |
| Production truth | Are unverified CMYK, spot color, material, font, and fabrication claims marked for checking? |
| Rights and governance | Are licensing, trademark, cultural, owner, provider, and authorization boundaries visible? |

## Hard failures

- No approved identity direction, or the user-selection lock was bypassed.
- An approved logo was silently redesigned or replaced.
- A static image was rendered or an external provider was called by this Skill.
- SVG, HTML/CSS, Canvas, Python, or screenshots were substituted for governed
  GPT-Image-2 output.
- HTML was treated as the universal DOCX or PPTX layout master, or Playwright
  was hard-coded as the PDF owner.
- File size or existence was used as the only carrier acceptance evidence.
- Exact Pantone, CMYK, trademark, originality, or production claims lacked the
  required verified evidence.
- A copyrighted agency or living designer was requested as an exact imitation.
- The Skill attempted installation, runtime edits, provider access, publishing,
  deletion, permissions, or owner-gate bypass.
