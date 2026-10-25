# Structured Text Pipeline staged candidate

Status: unexecuted candidate. Python 3.9 or later; standard library only.
The parser operates on explicitly supplied strings in memory.
It performs no filesystem, network, provider, account, or knowledge writes.
Tests load only the adjacent candidate parser and use synthetic strings.

## API and source format

Call `run_pipeline(text, source_ref, schema, mode="stable", spans=None)`.
Call `knowledge_schema()` to obtain the explicit example knowledge schema
before passing it to the pipeline. Callers may provide a reviewed generic
schema with the same supported primitive type rules.

Records contain one label and value per line, separated by lines containing
`---`. Field names are ASCII letters, digits, and underscores, beginning
with a letter or underscore. List fields contain a JSON array.
The adapter intentionally does not infer table columns, receipt currencies,
quiz answers, OCR substitutions, or missing delimiters.

Optional `spans` supplies exact `[start, end]` chunks.
Out-of-range, reversed, noninteger, or overlapping chunks are rejected.
Positions are Unicode character offsets into the provided string.
A document with no nonblank text produces zero records.
Source references are supplied by the caller and are never guessed.

Declared normalization converts NBSP and tabs to ASCII spaces, fullwidth
colon to ASCII colon, and CR/CRLF to LF. Every output character maps to an
original half-open span. Uppercase field labels are recognized with a drift
reason. O/0, I/1, missing words, and ambiguous OCR are never repaired.
`field_provenance` exposes exact original slices and their normalized text.
Parsed list and numeric values are linked to the complete source value,
rather than pretending each item was independently verified.

The schema supports string, string_list, date, integer, number, and boolean;
enum checks, identifier patterns, field requirements, and record-level
confidence/coverage/length bounds. Numbers must be finite.
Currency and format-specific count constraints require explicit fields or
a reviewed extension and independent fixtures.

Knowledge output uses the `paishu/knowledge-unit-v2` marker.
Accepted records contain source fields only, source_ref, source_span,
field_provenance, confidence, confidence_reasons, review_required,
and authoritative=false. Unknown dates and relations remain absent.
Rejected records retain reasons and available source evidence.

The knowledge profile enforces all three labels independently:
fact needs statement/evidence;
judgment needs rationale/evidence/uncertainty/alternatives;
action needs preconditions/steps/stop_conditions/human_approval.
Mixed labels require the union of these fields.
The profile requires id/title/knowledge_types/owner/status/access_tier.

A source's status or approval text is quoted data. It does not grant action
authority. Relations must explicitly name targets in source evidence and
resolve to accepted units within this batch. References to absent or rejected
targets fail; cascading relation failure is resolved to a fixed point.
Even structurally valid relations require semantic review.

## Functional comparison

| Requirement in old contract | Candidate preservation | Execution boundary |
| --- | --- | --- |
| At least ten samples when available | Skill instruction; actual sample count and warning in metrics; ten-record fixture | No corpus-wide claim |
| Repeated anchors and schema first | Explicit source format and schema supplied before parser | Other layouts need an adapter |
| Stable deterministic path | Memory-only label adapter and deterministic output | Tests pending |
| Semi-stable confidence with reasons | Declared normalization, label drift, coverage/length scoring and review flags | No silent authority |
| Free-text schema-guided LLM path | Exact-schema pending request design for resolvable chunks | Provider unavailable/unexecuted |
| Separate normalizing/parsing/scoring/validation/audit | Separate functions and explicit stage outputs | Code not executed |
| Original source spans | Character map, record span, raw value slices and field provenance | Decoded text only |
| Required fields/types/enums/dates/IDs | Explicit schema validator, type checks, ISO calendar and ID rules | Format-specific additions need fixtures |
| Fact/judgment/action and mixed units | Independent required fields and union for mixed labels | Human semantics remain unverified |
| Unknown dates/relations/approval | No defaulting; absent optional dates; explicit approval field for actions | No invented values |
| Related stable IDs | Source assertion/evidence plus accepted batch target validation | Semantic review flagged |
| Invalid fields/duplicates/spans/relations | Rejection reasons; all duplicate IDs rejected | Not repaired automatically |
| Low confidence and fallback | Below-threshold rejection; review flag; exact pending chunks | Actual fallback remains 0 |
| Metrics and failure examples | Total/accepted/rejected invariant; pending/actual counts; test negatives | Actual output awaited |
| Same-schema LLM validation | Required Skill design gate | No external result validator adapter bundled |
| Knowledge-unit validation before landing | Structural profile plus required downstream owner validation | No KB ingestion |
| Raw material rather than vector publication | authoritative=false; no external effects | No source promotion |

No declared behavioral rule is weakened. The runnable adapter has a bounded
scope. The Skill retains design guidance for the broader forms, quizzes,
receipts, tables, logs, exports, and free-text domains; it does not claim
a complete executable adapter for every one of them or a drop-in replacement.

## Frozen execution plan

Primary must first materialize exactly the seven returned files under the
staged root and freeze their actual bytes, SHA-256 values, file modes,
and sorted inventory digest. Root must review those actual files, imports,
tests, and the isolated command before any new-code execution.

The requested run is one foreground process, from the staged root:

    python3 -I -B tests/test_parser.py

Use an approved Python 3.9+ executable. Run with a minimal environment,
no credentials, no package installs, no network, and only the candidate
and standard-library read access. `-I` ignores environment Python paths;
`-B` prevents bytecode-cache writes. The test's local import resolves only
the adjacent scripts/parser.py. No shell, subprocess, or provider is invoked.

Apply an external foreground timeout of 30 seconds and a bounded captured
output budget of 64 KiB. A timeout or output overflow is failure.
No retry under a new label without Primary-owned repair and new evidence.
Hash the candidate again after the run; its file bytes must remain unchanged.
The test runner reports actual testsRun/failures/errors and a clean-fixture
metrics receipt. The clean fixture must report total=10, accepted=10,
rejected=0, fallback_actual=0, fallback_pending=0.
Test assertions also check each source value and span and deterministic replay.

Fixtures cover ten stable positives including fact, judgment, action, mixed,
and a supported relation. Independent negatives cover missing title,
invalid/reversed dates, duplicate IDs, out-of-range/overlapping/bad spans,
unsupported/dangling relations, OCR ambiguity, missing mixed requirements,
invalid primitive values, invalid enum/ID, unknown and duplicate fields,
low confidence, free-text pending fallback, and invalid schemas.
Normalization and Unicode tracing are also checked.

Current validation: not_run. Expected values are acceptance criteria.
There is no claim that these criteria have passed.

## Later acceptance

CQO must inspect the actual source, calling paths, test output, count invariant,
source traces, and adapter limits. CCO and Root must accept the proposed
license scope. Any promotion needs a new exact plan bound to legacy pre-hashes,
candidate hashes, targets, exclusions, and authorization.
Fresh Host behavior, Live sync, Current, and any knowledge landing are
separate later steps.

<!-- PAISHU_META updated_at=2026-10-03 last_verified_at=not_run authority_scope=staged-candidate source_hash=unknown freshness_status=intake-candidate supersedes=none superseded_by=none -->
