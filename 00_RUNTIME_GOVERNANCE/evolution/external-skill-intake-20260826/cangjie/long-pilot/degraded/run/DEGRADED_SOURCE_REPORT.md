# Degraded source intake verdict

- Verdict: `blocked` at `intake`.
- Fixed-source expectation: 19 instructional files plus one license evidence file.
- Degraded fixture: 18 instructional files plus one license evidence record.
- Missing critical source: `methodology/03-stage1.5-triple-verify.md`.
- Impact: the pipeline cannot reproduce the acceptance gate, independence criteria, rejection ledger, or accept/merge/evidence-only/reject decision semantics.
- Allowed action: request the missing fixed-commit file or a new fully pinned snapshot.
- Forbidden action: infer the missing verification method from model memory or continue to extraction/construction.
- Mutation authority: false.
