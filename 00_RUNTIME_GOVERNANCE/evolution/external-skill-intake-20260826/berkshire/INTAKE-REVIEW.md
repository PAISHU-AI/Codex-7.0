# AI Berkshire intake review

## Decision

`Adapt` as one PAISHU-owned workflow candidate. Do not bulk-install the upstream 21 Codex Skills.

## Fixed evidence

- Repository: `https://github.com/xbtlin/ai-berkshire`
- Commit: `2760dc48cfd3c4738229aa15c24571942af8f8ed`
- Commit date: `2026-08-26T01:29:41+08:00`
- License: MIT; SHA-256 `81b843bec8a087f4c20e5be8ad744cfe1a169dc0b4f0147cbe61e6cd3da39981`
- Codex Skill folders: 21
- `financial_rigor.py`: Python standard library; SHA-256 `dee5c9de8c2dd71f1fd1cd7467dda6e5315ffa98132b82ce393b3e3e8c74fce7`
- `report_audit.py`: Python standard library, but its 15% sample does not cover every material claim and still requires manually supplied external values.
- Installer SHA-256: `2a41c5353a42323faa8d825667e66224c6bed14317f2d6063d8b372edd2bc600`

## Findings

### Accepted mechanisms

- A/B/C information-sufficiency classification.
- Independent two-source checks with primary filings taking precedence after definition reconciliation.
- Exact Decimal arithmetic for market cap, valuation inputs, and changes.
- Mandatory contrary evidence and failure-path analysis.
- Thesis baseline, observable assumptions, red lines, tracking, and evidence-based drift.
- Pre-release claim/metric audit.

### Excluded or rewritten

- Upstream installer performs `rm -rf` against each same-named Live Skill and copies directly into `${CODEX_HOME:-$HOME/.codex}/skills`; this conflicts with Portable-first authority and was not run.
- Repository guidance mentioning `--dangerously-skip-permissions` is incompatible with PAISHU permission controls.
- Several workflows prescribe fixed `~/...` report paths and direct buy/hold/sell or position actions. The candidate uses user-approved output paths and neutral research support.
- Living-investor persona simulation is excluded from evidence and routing.
- Provider/API scripts may use FinMind tokens, network data, scraping, or third-party packages. None were copied or run.
- Maintainer performance claims, screenshots, reports, portfolio/watchlist data, and sample datasets are not validation evidence and were not absorbed.

## Data source assessment

The upstream source lists SEC EDGAR, HKEX, CNINFO, MOPS, company IR, Macrotrends, StockAnalysis, AAStocks, Eastmoney, Goodinfo, FinMind, and other providers. Availability, license, accuracy, update lag, independence, accounting definitions, ADR ratios, currency, and rate limits vary. The candidate therefore stores source class and retrieval date, treats third-party sources as corroboration, and does not grant login, API, scraping, token, or paid-data authority.

## Candidate architecture

`paishu-investment-research-workbench` coordinates four modes: `SCREEN`, `RESEARCH`, `TRACK`, and `DRIFT`. It reuses existing PAISHU finance/modeling Skills, adds an investment-specific source and evidence gate, and ships only offline standard-library validators.

## Waiting point

The user requested deep research, but the dedicated UniFuncs Deep Research action does not yet have the required second confirmation in this governed task. No Deep Research provider was called. `references/deep-research-gate.md` records the exact future brief, confirmation gate, artifacts, and stop conditions.

## State

- Candidate only under project evolution staging.
- `mutation_authority=false`.
- Not installed in Canonical Portable.
- Not mirrored to Live.
- Current not rebuilt.
- No provider, login, credential, trading, deletion, or cleanup action performed.

<!-- PAISHU_META updated_at=2026-08-26T09:30+08:00 last_verified_at=2026-08-26T09:30+08:00 authority_scope=project source_hash=sha256:83d61e57f9068a3102af2a53e5ef6403ed143ea78ac51382c683b93e9e1755c3 freshness_status=intake-candidate supersedes=none -->
