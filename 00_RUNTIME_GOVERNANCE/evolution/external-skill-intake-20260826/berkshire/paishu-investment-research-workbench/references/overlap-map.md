# Capability overlap and disposition

| Upstream capability | Existing PAISHU capability | Disposition |
|---|---|---|
| financial statement interpretation | `financial-statement-analysis` | reuse; do not duplicate |
| linked forecasts | `3-statement-model` | reuse |
| intrinsic valuation | `dcf-model` | reuse |
| peer valuation | `comps-analysis` | reuse |
| official/primary data planning | `official-data-research-workbench` | reuse with CDO support |
| public claim audit | `content-evidence-auditor` | reuse with CQO/content support |
| accounting/bookkeeping | `accounting-bookkeeping` | out of scope for this Skill |
| budget/cash operations | `budget-forecasting`, `cashflow-reporting` | out of scope unless decision context requires them |
| source sufficiency grading | no single dedicated investment workflow | absorb |
| two-source metric reconciliation | partial existing coverage | absorb as investment-specific gate |
| exact Decimal checks | no shared investment CLI found in compared Skills | absorb minimal offline script |
| bear/failure path | partial risk support | absorb and hand off to CRO when consequential |
| thesis tracker/drift | no direct equivalent found | absorb |
| release sampling | `content-evidence-auditor` is claim-oriented | absorb investment-ledger validator; do not replace full content audit |

This candidate is a workflow coordinator, not a replacement for the existing finance modeling Skills.
