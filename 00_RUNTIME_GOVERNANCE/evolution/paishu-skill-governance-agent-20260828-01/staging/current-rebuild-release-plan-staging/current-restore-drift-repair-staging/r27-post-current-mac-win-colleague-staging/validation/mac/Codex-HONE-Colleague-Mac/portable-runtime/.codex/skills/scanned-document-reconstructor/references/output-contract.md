# Scan Reconstruction Manifest v1

```json
{
  "schema_version": "scan-reconstruction-manifest/v1",
  "status": "verified",
  "source": {
    "reference": "scans/report.pdf",
    "sha256": "sha256:example",
    "page_count": 2,
    "source_type": "scanned-pdf"
  },
  "outputs": [
    {"id": "O1", "reference": "output/report.docx", "format": "docx"}
  ],
  "pages": [
    {"page_number": 1, "text_confidence": 0.97, "layout_confidence": 0.93, "regions": []},
    {
      "page_number": 2,
      "text_confidence": 0.82,
      "layout_confidence": 0.91,
      "regions": [
        {"id": "P2-R1", "type": "handwriting", "confidence": 0.55, "status": "reviewed", "source_bbox": [20, 30, 220, 90], "output_ref": "O1"}
      ]
    }
  ],
  "visual_qa": [
    {"page_number": 1, "status": "pass", "evidence": "render compared"},
    {"page_number": 2, "status": "pass", "evidence": "render and handwriting review compared"}
  ],
  "omissions": [],
  "privacy_notes": ["processed locally"],
  "unknowns": []
}
```

Statuses: `needs-input`, `extracted`, `needs-review`, `verified`. Region statuses:
`accepted`, `reviewed`, `unresolved`. Visual-QA statuses: `pass`, `fail`, `not-run`.

