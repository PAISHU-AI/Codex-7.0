# Rejected candidate P05 — direct installation

- Decision: reject.
- Source: `methodology/07-stage5-deliver.md`.
- Reason: build output existence does not authorize copying or symlinking into an active Skill root.
- Retained value: boundary evidence for candidate delivery and install-status reporting.
- Replacement behavior: emit an exact install proposal with `mutation_authority=false`; follow the separate Portable-first lifecycle only after applicable authorization.
