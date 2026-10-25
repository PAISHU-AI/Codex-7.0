# RIA-TV++ governed workflow

Use this reference only for multi-Skill distillation from long-form sources.

## Stage 0 — whole-source comprehension

Create `SOURCE_OVERVIEW.md` with:

- source identity, version, fingerprint, locator scheme, and coverage statement;
- one-sentence thesis and 3–7 structural components with their relationships;
- core terminology in the creator's specific usage;
- 5–15 principal claims and the evidence chain joining them;
- at least three limitations where the source supports a critical assessment: time context, author position, unsupported assumptions, and strongest counterargument;
- which units appear method-like, which should remain evidence/examples, and a non-binding output-size estimate.

Do not advance until the overview is internally consistent and the user has confirmed any interpretation choice that would materially change the output set.

## Stage 1 — five independent extraction lanes

Each lane reads the overview plus the same governed source segments and writes only its own candidate ledger.

| Lane | Finds | Minimum evidence fields |
|---|---|---|
| Framework | reasoning models, decision processes, reusable inference structures | source locators, short excerpt or paraphrase, mechanism, tags |
| Principle | rules, checklists, maxims, yes/no constraints | source locators, instruction, conditions, tags |
| Case | source-grounded applications or worked examples | problem, method used, outcome, linked candidate IDs |
| Counterexample | failure modes, traps, warnings, admitted mistakes | mechanism, warning signs, linked candidate IDs |
| Glossary | source-specific concepts whose meaning differs from ordinary usage | source definition, distinction, downstream relevance |

For long sources, segment on natural boundaries. Give every lane the overview and a segment manifest. After segment scanning, merge only equivalent units and preserve every supporting locator.

Lane independence is semantic. Concurrency is optional and must follow the active Host budget, one-writer-per-artifact rule, and current Agent permissions. When parallelism is unavailable, execute clean lanes serially without carrying another lane's judgments into the extraction prompt.

## Stage 1.5 — triple verification

Deduplicate candidates, then record all three decisions:

1. **Independent support:** at least two genuinely independent source contexts support the same mechanism. For every support item record `support_context_id`, locator, `independence_basis`, and `shared_cause_check`. Two phrasings, excerpts, or consequences of one underlying case do not count as independent.
2. **Predictive transfer:** the mechanism can produce a useful, non-trivial answer for a new scenario not directly answered by the source.
3. **Distinctiveness:** the mechanism adds source-specific structure, counterintuitive ordering, terminology, or constraints beyond generic competent advice.

Only candidates passing all three become standalone Skill candidates. Use `merge` when the unit duplicates or sharpens another accepted mechanism, and `evidence_only` when it is useful but independence is borderline. Put other failures in `rejected/` with the failed gate, evidence, and whether the material remains useful as an example, boundary, or glossary entry. Show the accepted titles and rejected count for a lightweight user confirmation before expensive construction.

## Stage 2 — RIA++ construction

Construct each verified method as:

- **R — source anchor:** a short excerpt or precise paraphrase plus locator and rights note;
- **I — interpretation:** an original-language explanation of the mechanism, not a book report;
- **A1 — prior application:** one to three source-backed examples showing problem, application, conclusion, and outcome;
- **A2 — future trigger:** recognizable scenarios and language signals, plus exclusions and neighboring-Skill distinctions; distill this into the frontmatter description;
- **E — execution:** ordered actions with observable completion and stop conditions;
- **B — boundary:** non-applicable scenarios, counterexamples, creator limitations, and confusion risks.

Keep source anchors in a supporting reference when they would bloat the executable `SKILL.md`. Avoid unsupported frontmatter such as arbitrary `source_book`, `tags`, or relationship fields; record those in the pack manifest instead.

## Stage 3 — card links

Evaluate only three relationship types:

- `depends-on`: one Skill requires an output or concept from another;
- `contrasts-with`: the Skills answer similar requests through materially different choices;
- `composes-with`: the Skills form a useful sequence or combined procedure.

Write relationships to `INDEX.md` and the pack manifest. Back-propagate genuine distinctions into each Skill description and boundary. Keep the graph sparse; absence of a relationship is valid.

## Stage 4 — bait pressure testing

Create 6–10 cases per Skill across:

- 3–5 `should_trigger` requests;
- 2–3 `should_not_trigger` requests;
- at least one sibling-Skill decoy that should select another Skill;
- 1–3 ambiguous boundary requests.

Prefer an independent blind reviewer that receives only the candidate Skill, the user prompt, and the neighboring Skill names/descriptions. Do not reveal the expected label. Record `would_trigger`, selected Skill, reason, and proposed first action.

All negative/decoy cases must pass. Overall pass rate below 80% returns the candidate to RIA++ construction. At or above 80%, inspect every miss; fix the Skill when the trigger or procedure is ambiguous, and change a test only when its expected behavior is demonstrably wrong. Re-run affected cases and preserve both attempts.

## Stage 5 — candidate delivery

Generate:

- `DIGEST.md`, organized by the source's structure and including limitations;
- a pack manifest with source fingerprint, candidate hashes, relationships, validation, and license status;
- an installation proposal listing exact candidate and destination paths.

Generation is not installation. Any copy, symlink, Portable promotion, Live mirror, provider action, or Current rebuild stays outside this workflow until separately authorized and verified.
