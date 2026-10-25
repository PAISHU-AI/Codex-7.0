---
name: human-ai-semantic-translator
description: >-
  Translate bidirectionally between incomplete human language and precise AI/model-ready
  language, while completing safe missing context without inventing facts. Use when a
  user wants natural language converted into a prompt, task specification, structured
  instruction, terminology map, acceptance criteria, or machine-facing schema; or wants
  AI output, technical jargon, logs, code explanations, legal clauses, design language,
  office terminology, strategy language, or structured model responses explained in
  clear natural language. Covers software, AI/agents, data, design, office, legal and
  compliance, product, planning, operations, marketing, finance, research, education,
  and other professional domains. Do not use for literal multilingual translation only,
  source-of-truth factual research, or silently making high-risk decisions for the user.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# Human-AI Semantic Translator

Bridge human intent and model-executable language without changing the underlying goal.
This is semantic translation, not merely word substitution or Chinese-English translation.

## Core contract

1. Preserve the user's intent, commitments, tone, and protected constraints.
2. Separate explicit source content from inferred completion and unresolved gaps.
3. Add only the minimum context needed for the target reader to act correctly.
4. Translate domain terms by meaning and consequence, not by surface synonym.
5. Match detail, format, and vocabulary to the target reader.
6. Never present inferred or invented content as something the user explicitly said.

## Modes

| Mode | Direction | Output |
|---|---|---|
| `AUTO` | Detect from request | Select the narrowest applicable mode |
| `H2M` | Human -> AI/model | Model-ready task specification |
| `M2H` | AI/model -> human | Plain-language meaning, impact, and next action |
| `TERM` | Bidirectional terminology | Term map with context, equivalents, and traps |
| `ROUNDTRIP` | Both directions | Translation plus semantic-loss check |

Default to `H2M` when the user asks to make vague language easier for an AI to execute.
Default to `M2H` when the user asks what model output, jargon, code, or a technical passage
means. Use `ROUNDTRIP` when wording will become a reusable prompt, contract, SOP, API
instruction, policy, or other high-consequence artifact.

## Completion gate

Classify every missing element before filling it:

| Level | Meaning | Action |
|---|---|---|
| `G0 Normalize` | Wording is messy but meaning is explicit | Rewrite directly |
| `G1 Infer` | One low-risk interpretation is strongly implied | Fill and label `[inferred]` |
| `G2 Branch` | Several plausible interpretations exist | Give conditional variants |
| `G3 Ask` | Choice affects safety, money, rights, production, or core scope | Ask before finalizing |

Read [completion-policy.md](references/completion-policy.md) when the request is materially
incomplete or domain risk is medium/high.

## H2M workflow

### 1. Recover intent

Extract:

- desired outcome and target reader/model;
- current situation and relevant inputs;
- constraints, exclusions, preferences, and risk boundaries;
- expected artifact and level of detail;
- acceptance evidence or decision criterion.

Do not force every request into a giant prompt template. Include only fields that change
execution quality.

### 2. Resolve vocabulary

Detect overloaded, colloquial, vague, or domain-specific terms. Translate each into an
operational meaning. For example:

```text
"高级一点" -> refined visual hierarchy, restrained palette, consistent spacing,
                production-quality states, no decorative excess [inferred]
```

If the term changes meaning by domain, state the selected meaning or branch it.

### 3. Complete bounded gaps

Apply `G0-G3`. Common safe completion targets include:

- actor and audience;
- input and output format;
- workflow stages;
- quality criteria;
- edge cases and failure behavior;
- non-goals;
- evidence required before claiming completion.

Never invent budgets, deadlines, jurisdictions, APIs, customer facts, legal positions,
business metrics, credentials, or approvals.

### 4. Emit model-ready language

Use this compact order when applicable:

```text
Objective -> Context -> Inputs -> Constraints -> Required process
-> Output contract -> Acceptance criteria -> Assumptions -> Open questions
```

Use imperative, testable statements. Replace vague adjectives with observable criteria.
Keep source facts and inferred additions visibly distinct.

## M2H workflow

### 1. Identify the true content type

Classify the input: explanation, proposed action, generated artifact, code/log, structured
data, policy/contract language, design rationale, analytical conclusion, or uncertainty.

### 2. Decode in consequence order

Explain:

1. what it says;
2. what it means in this context;
3. why it matters;
4. what the user needs to decide or do;
5. what remains uncertain or risky.

Do not preserve jargon merely because the source uses it. Preserve exact identifiers,
quoted clauses, field names, commands, and error messages when precision depends on them.

### 3. Match the user's register

- Beginner: concrete language, one concept at a time, short example.
- Practitioner: concise explanation plus implications and action.
- Expert/executive: decision impact, tradeoffs, evidence, and exceptions.

## Domain routing

Read [domain-map.md](references/domain-map.md) only for the relevant domain. Supported
families include:

- software engineering, AI/agents, data, security, DevOps, and APIs;
- product, UX/UI, brand, media, content, and marketing;
- documents, spreadsheets, presentations, reports, and administrative workflows;
- legal, compliance, policy, contracts, finance, procurement, and risk;
- strategy, planning, operations, sales, customer service, HR, research, and education;
- industrial, manufacturing, scientific, and other specialist terminology when sources
  provide enough grounding.

For current facts or authoritative domain definitions, verify the source separately. This
skill improves expression and interpretation; it does not turn unsupported content into
truth.

## Output contracts

Choose the smallest useful output:

- `clean`: only the translated text;
- `annotated`: translated text + explicit/inferred/open labels;
- `dual`: source meaning + target translation side by side;
- `packet`: structured JSON for downstream systems;
- `roundtrip`: translation + back-translation + semantic-loss report.

Read [output-contracts.md](references/output-contracts.md) for schemas and examples.

For JSON packets, validate with:

```bash
python3 scripts/validate_semantic_packet.py packet.json
```

## High-risk boundaries

- Legal/compliance: preserve jurisdiction, date, document status, exceptions, and quoted
  language; do not turn explanation into legal advice or fabricate authority.
- Finance/procurement: preserve currency, period, tax basis, assumptions, approval limits,
  and source provenance.
- Security/production: do not complete secrets, permissions, destructive commands, or
  deployment approval from context.
- Health/safety: explain terminology but do not infer diagnosis or treatment.
- Employment/HR: distinguish policy text, interpretation, and decision authority.

Use `G3 Ask` whenever completion could create a commitment, waive a right, spend money,
publish externally, modify production, or act on sensitive personal data.

## Quality checks

Before delivery, verify:

- **faithfulness**: objective and protected constraints did not change;
- **completeness**: target reader has enough context to act;
- **traceability**: explicit, inferred, branched, and unknown content are distinguishable;
- **operability**: vague wording became actions, formats, or pass/fail criteria;
- **register fit**: vocabulary and detail suit the target reader;
- **risk fit**: uncertainty and high-risk gaps were not silently filled;
- **economy**: no template fields or jargon were added without execution value.

## Routing boundaries

| Need | Route |
|---|---|
| Human language <-> model-ready language, bounded completion, terminology decoding | `human-ai-semantic-translator` |
| Literal Chinese/English or multilingual translation | ordinary language translation |
| Prompt register/state architecture as a reusable prompt system | `prompt-register-forge` |
| Project context packaging and token/context optimization | `context-engineering` |
| Repeated deterministic extraction from semi-structured documents | `structured-text-pipeline` |
| Authoritative domain research or current legal/technical facts | matching research/domain skill |

