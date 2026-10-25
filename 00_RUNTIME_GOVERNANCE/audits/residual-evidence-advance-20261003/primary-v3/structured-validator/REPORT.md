# Structured validator candidate acceptance

Status: complete for this candidate-only technical scope; prospective Source promotion remains waiting exact Root target/hash approval.

The canonical Source script is unchanged at SHA-256 `4563da8c96ac321cd16265dad309a400babf36fbbf53a51a209eba08e5866905`.
The one prospective script candidate has SHA-256 `d056fe0546862df9466bcd14732d6158c780d3f724f68f02eb2bb2badbd04208`.

Minimal future changes:
- Remove the loose `version: v2.0` substring requirement for parser_skill and validate the unique controlled plain frontmatter metadata.version as exact v3.0. Reject old/wrong versions, forged body text and duplicate metadata/version blocks. This helper deliberately supports the currently controlled plain two-space metadata version form; it is not a general YAML parser and quoted versions are rejected.
- Preserve the real core's relative import by loading the actual service __init__.py and knowledge_os.py in `_paishu_knowledge_os_source_contract`. Its .evidence_gate is the actual canonical evidence_gate.py. The installed application's paishu_kb namespace is not changed. No core/query/guard is mocked.

Baseline: actual canonical load_core raised ImportError `attempted relative import with no known parent package`. The candidate's real package-context load and real query checks succeeded. Exact/relationship/hybrid route receipts and local semantic fallback checks are retained in ACTUAL-TEST-OUTPUT.json.

Isolated execution used env -i with only PATH and LC_ALL and Python -I -B -S. All five meaningful checks passed, exit 0, stderr 0 bytes. No parser 15-method suite was repeated. Candidate code, actual source inputs and final SKILL hashes before and after are equal.

The full candidate main uses deterministic root input mapping: because the staged file's __file__ points at its actual evidence path, the test sets PROJECT/SERVICE/FILES to the real project's source input roots. The sole content substitution is parser_skill pointing at Primary's final v3 Skill, SHA-256 5dfc84ac2637aaa592d0849c9cd48bce275ee181d75dac7dd8250ebaed7a61f2. The other 17 FILES entries remain actual canonical Source files. __file__, load_core, query checks and validation guards are not overwritten. Main returned actual ok=true, errors=[], state=A1_source_ready and runtime_validation=not_checked_by_source_validator. This is candidate-full-main acceptance, not execution of a promoted canonical Source script.

Real package hash bindings:
- __init__.py: 3deccdf431e11ae842ab989131033d0eb7a772a3ff3ef43a8d8a994edfd659f7
- evidence_gate.py: ca27b1a0f2576ad1451688adad85365ba503f63979c3caf7371895951eec5542
- knowledge_os.py: 63402569fbc265433dfe468f894a5afa8986b6def77d2d2a07bc978658aa8edc

No Source/service, Live, real Queue, Current, Memory or provider writes were performed. The test is deterministic source validation and not service deployment, DB/provider execution, knowledge ingestion, real-corpus acceptance, fresh Host semantic selection, rights adjudication or runtime acceptance. Passing checks grants no promotion authority. Additional source script target must join the final seven Skill targets under a separately approved exact eight-target plan.

Trace guard: B0 is the real canonical validator; B1 is the approved pin/package-context candidate; B2 cleanup is no-op. Required checks, error capture, runtime-active boundaries and release exclusions remain in the code. This is CTO local technical review; Primary/Root acceptance is separate.

<!-- PAISHU_META created_at=2026-10-03T06:26:47.711308+00:00 updated_at=2026-10-03T06:26:47.711308+00:00 last_verified_at=2026-10-03T06:26:47.711308+00:00 authority_scope=taskowned-candidate source_hash=sha256:4563da8c96ac321cd16265dad309a400babf36fbbf53a51a209eba08e5866905 freshness_status=intake-candidate supersedes=none superseded_by=none -->
