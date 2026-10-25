# PAISHU Knowledge Research System A2 Candidate

This source package stages `paishu-knowledge-research-system` before any installation or
runtime mutation. It is explicit-only, support-only, and remains
outside Portable, Live, and Current.

Source matrix rows: 22
Frozen eval: `00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/knowledge-research-frozen-eval-v1.json`

## Validate

```bash
cd 00_RUNTIME_GOVERNANCE/evolution/paishu-knowledge-research-system-v1-20260721/paishu-knowledge-research-system
python3 scripts/validate_knowledge_research_system.py validate-candidate
python3 -B -m unittest discover -s tests
```
