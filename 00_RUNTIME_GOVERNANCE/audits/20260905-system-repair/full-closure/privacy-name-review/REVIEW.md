# Independent G13 sensitive-name review

Status: complete for exact name-hit coverage, partial/manual_check for privacy acceptance. Reviewer: CIO, independent of source implementation. Mutation authority: false.

## Coverage and result

Re-extracted the exact `scan_for_sensitive_names` and its exclusion helper from the current audit source using AST; no main audit, imported side effects or scripts from the target files were executed. The name function searches the complete relative path with a broad token/secret/oauth/session etc. expression and includes directories. The exact current hit set contains **22 entries: 21 regular UTF-8 files and 1 documentation directory**. All 21 files were read fully for this bounded review; the directory and its five exact-hit documentation children were checked. Coverage is **22/22**. No symlink was encountered. Final hashes for all 21 files match their initial review hashes.

| Actual category | Count | Interpretation |
| --- | ---: | --- |
| Unit-test source | 1 | Fresh-session settlement test code; unittest class structure |
| Private memory narratives | 8 | Thread metadata and Markdown summaries; not public templates |
| Design token source/reference | 3 | CSS custom properties, Figma token reference, semantic-token JavaScript |
| Provider Secrets Store documentation directory | 1 | Container for the five referenced docs below |
| Provider Secrets Store reference files | 5 | Markdown/API/configuration/pattern documentation, including code examples |
| Operational references | 2 | Session export and token-action usage documentation |
| Credential-handling program | 1 | JavaScript reading environment variables; program source, not proof of stored credentials |
| Sample workflow output | 1 | Explicit example-marked workflow document |
| Total | 22 | 21 files + 1 directory |

The existing credential-content expression produced **0 hits in these 21 files**, and the supplemental private-key-block check produced **0**. These are limited checks, not proof of absence of all credentials, private identifiers or proprietary content. No API calls, authentication tests, remote commands or secret validators were executed.

## Example literal refinement

The supplemental short-literal detector found one unknown-looking six-character password value in provider documentation. It was not automatically waived. Source readback at `patterns.md` lines 191–196 confirms a “Store JSON secret” section, valid JSON in a Bash code fence, and an explicit `<store-id>` placeholder in its associated command. This establishes a **documented example literal**, not an actual credential artifact. The raw literal and JSON body are not exported. Its separate `LITERAL-CONTEXT-REVIEW.json` preserves the context finding; the original conservative raw detector row remains unchanged.

The local structure supports “reference/example,” but upstream public provenance was not verified and is not asserted. No browser or external source was opened. This distinction applies to all examples: locally readable instructions and familiar product names do not prove public redistribution rights or validate the security of executing the example.

## Residual risk and disposition

- **8 private memory narratives remain manual_check for privacy/publication.** No recognized credential was detected, but these are user/project history, not public templates. This review does not authorize exporting their prose, sharing the package or declaring G13 entirely green.
- The other **13 files** are structurally classified source/reference/example files with no detected credential after the one explicit context refinement. The one directory is classified metadata. These findings are not permanent exemptions or an exclusion allowlist.
- The credential-handling JavaScript contains environment access and must retain its provider/authorization boundary if ever executed; it was not executed here.
- The broad name scan can match harmless design “tokens” and “session” test concepts. Renaming/deleting such files to remove the hit would conceal evidence instead of improving privacy.
- The content scanner skips files over 2,000,000 bytes, decodes with ignored errors and recognizes a finite pattern list. All files in this specific review were completely read as UTF-8, but this bounded result does not cover the rest of the package or establish a full G13 audit result.

No source, memory, exclusion table, filename, permissions, manifest, Live state, package or Queue was changed. Only this evidence directory was written. No HOME, sessions or plugin cache was scanned for this G13 subtask. No Skill was invoked from reviewed target files.

Evidence: REVIEW-EVIDENCE.json contains all 22 relative-path fingerprints, file hashes, category and structural findings without raw prose. LITERAL-CONTEXT-REVIEW.json records the sole refined example. FINAL-INTEGRITY.json proves unchanged reviewed source hashes. review_name_hits.py provides the read-only discovery/review procedure. Overall global privacy release status remains partial/manual_check.
