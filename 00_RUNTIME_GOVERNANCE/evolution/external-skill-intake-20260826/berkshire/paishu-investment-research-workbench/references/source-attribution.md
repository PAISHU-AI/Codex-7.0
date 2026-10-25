# Source attribution and adaptation record

## Upstream snapshot

- Repository: `https://github.com/xbtlin/ai-berkshire`
- Fixed commit: `2760dc48cfd3c4738229aa15c24571942af8f8ed`
- Commit date: `2026-08-26T01:29:41+08:00`
- License: MIT, copyright 2026 xbtlin
- License SHA-256: `81b843bec8a087f4c20e5be8ad744cfe1a169dc0b4f0147cbe61e6cd3da39981`
- README SHA-256: `83d61e57f9068a3102af2a53e5ef6403ed143ea78ac51382c683b93e9e1755c3`
- Upstream `financial_rigor.py` SHA-256: `dee5c9de8c2dd71f1fd1cd7467dda6e5315ffa98132b82ce393b3e3e8c74fce7`
- Upstream `install-codex-skills.sh` SHA-256: `2a41c5353a42323faa8d825667e66224c6bed14317f2d6063d8b372edd2bc600`

The fixed snapshot contains 21 folders under `codex-skills/`. Its stated canonical workflow source is `skills/*.md`; most Codex Skills are generated adapters.

## Mechanisms adapted

- information/source-sufficiency grading;
- two-independent-source reconciliation and primary-filing preference;
- exact Decimal arithmetic for material calculations;
- explicit contrary case and failure-path analysis;
- thesis baseline, observable assumptions, red lines, and evidence-based drift;
- pre-release checking of financial claims.

The candidate wording and scripts are PAISHU-owned adaptations, not a bulk copy of the upstream 21 Skills. The scripts use Python standard-library concepts also present upstream, but were rewritten for a smaller offline validation contract.

## Deliberately excluded

- upstream install scripts that replace `$HOME/.codex/skills/<name>` with `rm -rf` and copy directly to Live;
- `dangerously-skip-permissions` guidance;
- fixed report writes under the user's home directory;
- automatic network/API/data-provider calls, token handling, scraping, login, or trading;
- simulated living-investor personas and prescriptive buy/sell/position actions;
- historical performance screenshots and maintainer claims as proof of future returns;
- all sample reports, datasets, images, fonts, logos, watchlists, and portfolio files.

## License note

MIT permits use and adaptation subject to retaining its copyright and permission notice in copies or substantial portions. If future packaging copies upstream source code or substantial text, include the upstream LICENSE verbatim. This staging candidate preserves an attribution record but does not claim that its new PAISHU-authored instructions are upstream code.
