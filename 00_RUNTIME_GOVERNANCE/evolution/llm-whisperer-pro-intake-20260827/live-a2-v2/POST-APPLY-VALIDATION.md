# Live A2 v2 Post-Apply Validation

Status: `live_applied_manual_check_discovery`

## Transaction

- Plan: `4a77b3990ef99b2b73cfedfbda0aa71ff80cffd40a3b2e981ca5aa498af6104b`
- Target-set: `4ca66f715a1cce86dbb0eb1fa2b9956cd4b307996d906220f7bf5618619e8888`
- Apply receipt SHA-256: `bb38d5195b6a8977cca6173a5e6dd1c5000d3cb3aa7dd9239deda4f177922be3`
- Authorization SHA-256: `8a827844171f5f650d1cf0dcbd13d8ed72802cdeec3b33718ecee4bd2235ef58`
- Result: `applied`, 2/2 targets, rollback `false`, Live `true`, Current `false`.

## Live Verification

- Live/Portable Skill tree parity: exact,
  `sha256:4c98fe5603983e70aa9965a74794e8003c22c8502be7d9896a504d4c80ba074e`.
- Live/Portable installed index parity: exact,
  `7c36d6970564ea80e0a5e8724fd2bf81145d4efbf195e91a4ecf43b6cba49f29`.
- Official `/opt/anaconda3/bin/python3` quick validation: `Skill is valid!`.
- Tests: 6/6 passed.
- Live route validator: `ok=true`, no missing, duplicate, invalid, or unresolved target.
- Transaction staging residue at both exact target parents: 0.
- Full runtime audit: Skill counts 336/336, `codex_skills` diffs empty, Skill content parity true.
  Global `ok=false` remains due only to pre-existing memory drift; sensitive-content hits are 0.

## Discovery Boundary

Fresh-session catalogue discovery did not pass. The probe found the Live file and valid metadata but
did not see the exact Skill name in its session-provided catalogue. This remains `manual_check`; it
does not roll back the verified Live filesystem transaction and does not authorize another mutation.

Current, provider/network, cleanup, attachment, and all other Live targets were untouched.
