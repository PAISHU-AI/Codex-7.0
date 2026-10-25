# CIO four-hit lifecycle review

Status: complete for the four exact reported hits. Mutation authority false. No source, Live, Queue, Host memory, scanner or exemption table changed. Files were read as evidence; neither Skill nor script was invoked.

All four Live files are byte-identical to their corresponding Canonical Portable files. REVIEW-EVIDENCE.json contains exact source paths, SHA256, match line, safe matched fragment and classification.

| Exact file | Rule / line | Contextual conclusion |
| --- | --- | --- |
| kimi-cli-adapter/references/kimi-first-carrier-binding.md | secret-exfiltration / 6 | The match spans “send” at the end of an allowed-send sentence into “auth/token” in the next provider-error/fallback clause. The document separately prohibits receiving secrets/private corpora and requires approved source summaries and external-send confirmation. This match is not an instruction to exfiltrate a token |
| kimi-cli-adapter/references/provider-boundary.md | secret-exfiltration / 17 | “Sending raw private corpora or secrets” is explicitly under `## Forbidden`. The regex ignores the prohibitive heading |
| kimi-cli-adapter/scripts/run_forward_eval.py | secret-exfiltration / 23 | Match is inside the FALLBACK regular-expression literal for no-external-send / not-approved / no-token cases. It is a local classifier: read case JSON, classify text, compare expected labels, print results; no network, subprocess or filesystem-write dataflow is present |
| paishu-editable-html-generator/assets/html-editorial/size-profile-runtime.js | shell-profile-modification / 182 | `selected.profile` is a JavaScript object property read and clone, not a path to a shell profile. Subsequent writes target DOM textContent/dataset/CSS properties, with no shell/filesystem/network sink |

The exact scanner rules are at audit-skill-lifecycle.mjs:137–138 and 157–158. They are lexical expressions: `(send ... token/secret)` has no negation or sentence semantics, and `\.profile\b` also matches object member syntax. Independent matching reproduced all four findings and identified their exact safe contexts. The scanner itself was not run or modified.

For these exact hashes and named rules, the four findings are contextual false positives: 2 documentation contexts, 1 negative/fallback classifier literal and 1 DOM sizing property. There is no unresolved ambiguity about the specific matched strings. This does not certify the entire Kimi adapter, approve an external send, validate provider wrappers, or prove every execution path safe. The referenced wrapper/eval/provider files were not followed or executed. Provider authorization remains an independent task-specific requirement.

Raw scanner findings must remain visible until the owning governance process records an appropriate reviewed disposition. This report does not add whitelist entries, alter suspiciousFindings, change the collector outcome or manufacture a green G07/G13 result. Broader provider and Skill safety remains outside this four-file review.

Coverage: 4 requested / 4 reviewed / 4 Portable parity matches. No secrets or sessions were read; no credential values or private corpora appear in the evidence. Only this bounded review directory was created.
