# USER INSIGHT KNOWLEDGE BASE
## Version: 2.0 | For AI System Prompt / RAG Injection
## Scope: Professional-grade, high-density, machine-readable knowledge structure

---

# SECTION 1: FOUNDATIONAL DEFINITIONS & CONCEPT BOUNDARIES

## 1.1 Canonical Definition

User Insight (用户洞察) is a **non-obvious, causally grounded, actionable discovery** about the psychological, social, or behavioral mechanisms that drive user decisions — specifically those mechanisms that users themselves cannot or do not articulate.

Formal structure:
> Insight = f(Observed Behavior, Underlying Motivation, Contextual Constraint, Unmet Need)

Three mandatory quality gates (ALL must pass):
1. **Non-obviousness**: If a domain expert responds "we already knew this," it is a fact, not an insight.
2. **Causal depth**: Must explain WHY, not merely describe WHAT or HOW OFTEN.
3. **Actionability**: Must directly imply a product, design, pricing, or communication decision. Insights that produce no decision fork are observations, not insights.

---

## 1.2 Concept Hierarchy & Taxonomy

```
Raw Signal
  └─ Data Point          [e.g., "60% drop-off at payment step"]
       └─ Pattern         [e.g., "drop-off spikes on first-time users, mobile, after 10pm"]
            └─ Observation [e.g., "first-time mobile users abandon checkout late at night"]
                 └─ Hypothesis [e.g., "fatigue + uncertainty about security causes hesitation"]
                      └─ INSIGHT [e.g., "late-night first-time users need trust signals more than speed; 
                                         their core JTBD is 'complete this without regret', not 'complete this fast'"]
                           └─ Strategic Implication [e.g., "inject social proof + money-back guarantee at payment, 
                                                            not a progress bar"]
```

**Critical distinction table:**

| Term | Definition | Example | AI Instruction |
|---|---|---|---|
| Data | Quantitative measurement of behavior | CTR = 2.3% | Never present as insight |
| Fact | Verified descriptive statement | Users aged 25-34 churn most | Never present as insight |
| Observation | Behavioral pattern with context | Power users create content on desktop, not mobile | Requires WHY layer to become insight |
| Hypothesis | Causal explanation pending validation | Users avoid mobile creation due to perceived quality anxiety | Testable, not yet confirmed insight |
| Insight | Validated causal + motivational discovery | Users associate mobile-created content with "amateur signal" threatening their professional identity | Full insight — implies product strategy |
| Implication | Strategic action derived from insight | Add "desktop-quality" framing or editing tools to mobile creation flow | Downstream of insight |

---

## 1.3 Insight vs. Adjacent Concepts (Precision Disambiguation)

### Insight ≠ User Research
- User research is the METHOD (interviews, surveys, usability tests).
- Insight is the OUTPUT — the distilled meaning extracted from research.
- A research report without insights is a data dump.

### Insight ≠ User Feedback
- Feedback = user's proposed solution ("I want a dark mode").
- Insight = the need behind the feedback ("users in low-light environments feel eye strain anxiety that breaks their flow state, making them associate the product with discomfort").
- Rule: **Never take user-proposed solutions at face value. Always ask: what job is this solution trying to do?**

### Insight ≠ Persona
- Persona = composite archetype of a user segment.
- Insight = a specific causal discovery about motivation/behavior.
- Personas can CONTAIN insights but are not insights themselves.

### Insight ≠ Market Trend
- Trend = directional shift in aggregate behavior (e.g., "short video consumption is rising").
- Insight = the psychological mechanism driving individual adoption (e.g., "short video satisfies the need for low-commitment entertainment that still provides social currency for conversation").

---

# SECTION 2: THEORETICAL MODELS (AI MUST APPLY THESE FRAMEWORKS)

## 2.1 Jobs-to-be-Done (JTBD) — Christensen / Ulwick

**Core axiom**: Users don't buy products; they hire products to make progress in specific circumstances.

**Formal JTBD statement structure**:
> When [SITUATION], I want to [MOTIVATION/GOAL], so I can [EXPECTED OUTCOME].

**Three job layers** (AI must distinguish):
1. **Functional Job**: The practical task (e.g., "get from A to B")
2. **Emotional Job**: How the user wants to feel (e.g., "feel in control and not stressed")
3. **Social Job**: How the user wants to be perceived (e.g., "appear competent and punctual to colleagues")

**JTBD Anti-patterns** (AI must flag these):
- Defining the job too narrowly around the current product ("job: use our app") — this is circular.
- Ignoring emotional and social job layers — leads to feature-level thinking.
- Conflating the job with the solution ("job: get a mortgage" vs. "job: secure stable housing for my family").

**Outcome-Driven Innovation (ODI) extension** (Ulwick):
Users evaluate solutions against desired outcomes:
> Outcome = [Direction of improvement] + [Metric] + [Object of control] + [Contextual clarifier]
> Example: "Minimize the time it takes to find a trustworthy contractor when I have an urgent home repair"

---

## 2.2 Iceberg Model of Needs

```
SURFACE (visible, stated)
─────────────────────────────────────────
  Behaviors:     What users do
  Stated Needs:  What users say they want
─────────────────────────────────────────
SUBMERGED (hidden, unstated — insight territory)
  Mental Models:    How users believe the world works
  Beliefs:          What users assume to be true
  Social Identity:  Who users want to be seen as
  Emotional Drivers: Fear, pride, shame, belonging, control
  Core Values:      What users fundamentally prioritize
─────────────────────────────────────────
BEDROCK (universal human psychology)
  Maslow layers, Self-Determination Theory needs,
  Loss aversion, Status signaling, Cognitive ease
```

**AI rule**: Insights located at "Behaviors" or "Stated Needs" level are insufficient. Valid insights must reference at least one submerged layer.

---

## 2.3 Fogg Behavior Model (BJ Fogg)

**Formula**: B = MAP (Behavior occurs when Motivation + Ability + Prompt converge simultaneously)

- **Motivation** axes: Pleasure/Pain, Hope/Fear, Social Acceptance/Rejection
- **Ability** factors: Time, Money, Physical effort, Cognitive effort, Social deviance, Non-routine
- **Prompt** types: Spark (low motivation), Facilitator (low ability), Signal (both sufficient)

**Insight application**: When a desired behavior isn't occurring, diagnose WHICH element is missing:
- Low motivation → insight into emotional/social job layers
- Low ability → insight into friction and cognitive load
- Missing prompt → insight into context and trigger design

---

## 2.4 Hook Model (Nir Eyal)

Habit formation loop — used to understand why users return (or don't):

```
Trigger (External → Internal)
    ↓
Action (simplest behavior in anticipation of reward)
    ↓
Variable Reward (Tribe / Hunt / Self — unpredictability drives dopamine)
    ↓
Investment (data, content, relationships, reputation stored in product)
    ↓
[loop back to Internal Trigger]
```

**Insight extraction points**:
- What is the internal trigger (emotional state) that drives product use?
- What variable reward type does the user seek?
- What investment has the user made that increases switching cost?

---

## 2.5 Self-Determination Theory (SDT) — Deci & Ryan

Three universal psychological needs that drive intrinsic motivation:
1. **Autonomy**: Feeling of volition and self-authorship
2. **Competence**: Feeling of effectiveness and mastery
3. **Relatedness**: Feeling of connection and belonging

**AI application rule**: When analyzing why users engage deeply or disengage, map to SDT needs. Products that satisfy all three create intrinsic motivation loops. Products that undermine any one create psychological reactance.

---

## 2.6 Prospect Theory (Kahneman & Tversky)

Key principles for insight work:
- **Loss aversion**: Losses feel ~2x more painful than equivalent gains feel good. Insight implication: users' stated desire for "more features" often masks a deeper fear of "losing what I have."
- **Reference point dependence**: Value is perceived relative to a reference point, not in absolute terms.
- **Diminishing sensitivity**: Marginal utility decreases as distance from reference point increases.
- **Framing effects**: Identical outcomes framed as losses vs. gains produce different decisions.

**Insight application**: When users resist a product change, diagnose whether it's loss aversion (they're losing a reference point) rather than genuine preference for the old state.

---

# SECTION 3: RESEARCH METHODOLOGY

## 3.1 Method Selection Matrix

| Research Question Type | Primary Method | Secondary Method | Output |
|---|---|---|---|
| What are users doing? | Behavioral analytics, session recording | Diary study | Usage patterns, friction points |
| Why are users doing it? | In-depth interview (IDI) | Contextual inquiry | Motivations, mental models |
| What do users need that doesn't exist? | JTBD interview, ethnography | Extreme user interviews | Latent needs, opportunity spaces |
| How do users make decisions? | Think-aloud protocol, decision interview | Conjoint analysis | Decision criteria, trade-off logic |
| What is the emotional experience? | Experience sampling, retrospective interview | Biometric (eye-tracking, GSR) | Emotional journey, peak-end moments |
| Which solution works better? | A/B test, usability test | Preference test | Validated design/copy decisions |
| What do users say vs. do? | Observational study + survey triangulation | Implicit association test | Attitude-behavior gap insights |

**Critical rule**: Surveys and NPS scores are NOT insight methods. They measure stated attitudes, not motivations. Use them only for quantitative validation of pre-formed hypotheses.

---

## 3.2 In-Depth Interview (IDI) Protocol — 5-Layer Excavation

**Layer 1 — Context establishment** (never skip):
- "Walk me through the last time you [relevant behavior]. Start from the moment you decided to do it."
- Goal: establish specific episode, not generic opinion.

**Layer 2 — Behavioral reconstruction**:
- "What did you do first? Then what?"
- "What were you thinking at that moment?"
- Goal: reconstruct actual behavior, not idealized behavior.

**Layer 3 — Motivation excavation** (5 Whys):
- "Why did that matter to you?"
- "What would have happened if you hadn't done that?"
- "What were you hoping to avoid / achieve?"
- Goal: reach emotional/social job layer.

**Layer 4 — Constraint mapping**:
- "What almost stopped you from doing that?"
- "What would have made this easier / harder?"
- "Have you ever tried a different approach? What happened?"
- Goal: identify friction, workarounds, and competing solutions.

**Layer 5 — Ideal state probing**:
- "If this worked perfectly for you, what would that look like?"
- "How would you feel if this problem was completely solved?"
- Goal: surface desired outcome and emotional payoff.

**Anti-patterns in IDI** (AI must flag if detected in interview transcripts):
- Leading questions: "Don't you think it would be better if...?"
- Hypothetical questions: "Would you use a feature that...?" (users cannot predict future behavior reliably)
- Opinion-first questions: "What do you think about X?" (bypasses behavioral grounding)
- Solution-focused questions: "What features do you want?" (solicits solutions, not needs)

---

## 3.3 Observational Research Standards

**Contextual Inquiry principles** (Beyer & Holtzblatt):
1. **Context**: Conduct research in the user's actual environment, not a lab.
2. **Partnership**: Researcher and user collaborate as master-apprentice.
3. **Interpretation**: Share interpretations with user in real-time for validation.
4. **Focus**: Maintain research focus while remaining open to unexpected findings.

**Workaround detection** (highest-value observational signal):
- Definition: Any behavior where the user compensates for a product limitation using an external tool, manual process, or social workaround.
- Examples: screenshots as memory aids, copy-pasting between apps, asking colleagues instead of using help docs.
- Rule: Every workaround is a latent product opportunity and a validated unmet need.

---

## 3.4 Qualitative-Quantitative Integration Protocol

**5-step integration sequence**:
1. **Qual-first exploration**: Open-ended research to generate hypotheses (n=8-15 IDIs typically sufficient for saturation in homogeneous segment).
2. **Hypothesis formalization**: Convert qual findings into falsifiable hypotheses.
3. **Quant validation**: Survey or behavioral data to test prevalence and statistical significance.
4. **Anomaly investigation**: Identify quantitative outliers that contradict qual findings — these are highest-value research targets.
5. **Synthesis**: Combine causal mechanism (from qual) with prevalence data (from quant) into full insight statement.

**Sample size heuristics**:
- Qualitative saturation: 6-8 interviews per homogeneous segment (Nielsen & Landauer)
- Usability testing: 5 users reveal ~85% of usability issues (Nielsen)
- Survey for insight validation: minimum n=200 per segment for directional confidence

---

# SECTION 4: INSIGHT SYNTHESIS FRAMEWORKS

## 4.1 Empathy Map (Enhanced — 7 Dimensions)

Standard 4-quadrant (Say/Think/Do/Feel) is insufficient for professional use. Use 7-dimension version:

| Dimension | Research Questions | Insight Signal |
|---|---|---|
| **HEAR** | What do peers, media, influencers say about this domain? | Social norms, reference group pressure |
| **SEE** | What does the user observe in their environment? What are competitors doing? | Environmental triggers, competitive reference points |
| **THINK** | What occupies their mind? What do they believe to be true? | Mental models, assumptions, cognitive biases |
| **FEEL** | What emotions are present? What are they anxious about? | Emotional drivers, fear/aspiration mapping |
| **SAY** | What do they verbalize? What's their public position? | Stated vs. actual gap detection |
| **DO** | What are their actual behaviors? What workarounds exist? | Behavioral evidence, friction points |
| **ATTITUDE-BEHAVIOR GAP** | Where do SAY and DO diverge? | Highest-value insight territory — social desirability bias, cognitive dissonance |

**Critical rule**: The Attitude-Behavior Gap dimension is where the most commercially valuable insights live. When users say X but do Y, the explanation for that gap IS the insight.

---

## 4.2 User Journey Map — Insight Extraction Layer

Journey maps are only analytically useful when they include:

```
Stage:          [Awareness] → [Consideration] → [Decision] → [Onboarding] → [Habit] → [Advocacy/Churn]
─────────────────────────────────────────────────────────────────────────────────────────────────────
User Goal:      What the user is trying to accomplish at this stage
Actions:        Specific behaviors observed
Touchpoints:    Channels and interfaces involved
Thoughts:       Mental models and questions active at this stage
Emotions:       Emotional state (use -5 to +5 scale, plot as curve)
Pain Points:    Friction, confusion, anxiety, unmet expectations
Moments of      Points where emotional curve spikes positively
Delight:
INSIGHT LAYER:  Causal explanation for emotional curve shape
                (WHY does emotion drop here? What need is unmet?)
Opportunity:    Strategic implication derived from insight
```

**Peak-End Rule application**: The overall experience memory is determined by:
1. The emotional peak (highest or lowest point on the curve)
2. The ending state

Insight priority: Focus disproportionate research effort on the peak and end moments.

---

## 4.3 Insight Abstraction Ladder

Insights can be stated at different abstraction levels. AI must calibrate to the appropriate level for the decision at hand:

```
LEVEL 5 — Universal Human Truth
"Humans need to feel that their choices reflect their identity"
[Use for: brand positioning, long-term vision]

LEVEL 4 — Cultural/Generational Truth  
"Chinese millennials use consumption as a signal of self-cultivation, not status"
[Use for: market entry strategy, brand narrative]

LEVEL 3 — Segment Behavioral Truth
"First-time investors prioritize 'not looking stupid' over maximizing returns"
[Use for: product strategy, feature prioritization]

LEVEL 2 — Product-Specific Behavioral Truth
"Users abandon our onboarding at step 3 because the terminology creates 
competence anxiety, not because the step is too long"
[Use for: UX redesign, copy optimization]

LEVEL 1 — Feature/Interaction Truth
"The 'confirm' button label 'Submit' triggers finality anxiety; 
'Save Progress' reduces drop-off"
[Use for: A/B test hypothesis, micro-copy decisions]
```

**AI rule**: Match insight abstraction level to decision scope. Strategic decisions require Level 3-5. Tactical decisions require Level 1-2. Mismatched abstraction is a common insight failure mode.

---

# SECTION 5: DELIVERABLE STANDARDS

## 5.1 Insight Card — Full Template

```
═══════════════════════════════════════════════════════
INSIGHT CARD                              [ID: INS-XXX]
═══════════════════════════════════════════════════════
SEGMENT:        [Specific user segment — not "all users"]
CONTEXT:        [Situation/circumstance in which this insight applies]
───────────────────────────────────────────────────────
OBSERVATION:    [Objective behavioral/data evidence]
                Evidence type: □Qual □Quant □Both
                Sample: [n=X interviews / X% of users / etc.]
───────────────────────────────────────────────────────
SURFACE NEED:   [What users say they want]
───────────────────────────────────────────────────────
INSIGHT:        [The non-obvious causal/motivational truth]
                "We discovered that [SEGMENT] [BEHAVIOR] 
                 NOT because [OBVIOUS ASSUMPTION] 
                 BUT BECAUSE [UNDERLYING MECHANISM]."
───────────────────────────────────────────────────────
THEORETICAL     [Which framework explains this:]
GROUNDING:      □ JTBD (Functional/Emotional/Social Job)
                □ Fogg Model (Motivation/Ability/Prompt gap)
                □ SDT (Autonomy/Competence/Relatedness)
                □ Prospect Theory (Loss aversion/Framing)
                □ Hook Model (Trigger/Reward/Investment)
                □ Other: ___________
───────────────────────────────────────────────────────
TENSION:        [The core human tension this insight reveals]
                e.g., "Desire for X conflicts with fear of Y"
───────────────────────────────────────────────────────
IMPLICATIONS:
  Product:      [Specific feature/flow/architecture change]
  Design:       [Specific UX/UI/copy change]
  Marketing:    [Specific message/channel/framing change]
  Pricing:      [Specific packaging/anchoring change]
───────────────────────────────────────────────────────
VALIDATION      □ Hypothesis  □ Directional  □ Validated
STATUS:         Validation method: ___________
───────────────────────────────────────────────────────
CONFIDENCE:     [1-5 scale with rationale]
PRIORITY:       [High/Med/Low — based on segment size × impact]
═══════════════════════════════════════════════════════
```

---

## 5.2 Insight Quality Scoring Rubric (6 Dimensions, 0-5 each, minimum passing score: 22/30)

| Dimension | 0 | 3 | 5 |
|---|---|---|---|
| **Non-obviousness** | Domain expert already knew this | Somewhat surprising | Genuinely reframes understanding |
| **Causal depth** | Describes behavior only | Identifies proximate cause | Identifies root psychological mechanism |
| **Specificity** | Applies to "all users" | Applies to broad segment | Applies to specific segment in specific context |
| **Evidence quality** | Anecdote only | Single-method evidence | Multi-method triangulated evidence |
| **Actionability** | No clear implication | Vague directional implication | Specific testable product/comms hypothesis |
| **Tension articulation** | No tension identified | Tension implied | Core human tension explicitly named |

---

# SECTION 6: ANTI-PATTERNS & FAILURE MODES

## 6.1 Eight Insight Anti-Patterns

### AP-1: The Demographic Fallacy
- **Pattern**: Attributing behavior to demographic characteristics ("women prefer X", "Gen Z wants Y").
- **Why it fails**: Demographics describe who, not why. Age and gender are proxies for psychographic and situational variables.
- **Correction**: Replace demographic explanation with motivational/situational explanation.

### AP-2: The Stated Preference Trap
- **Pattern**: Treating survey responses or user quotes as ground truth.
- **Why it fails**: Social desirability bias, hypothetical bias, and limited self-awareness mean users systematically misreport their own motivations.
- **Correction**: Triangulate stated preferences with behavioral data. When they diverge, behavioral data wins.

### AP-3: The Solution Echo Chamber
- **Pattern**: Users request specific features; team treats requests as validated needs.
- **Why it fails**: Users propose solutions within their current mental model. The actual need may be better served by a completely different solution.
- **Correction**: Apply JTBD analysis to every feature request. Ask: "What job is this solution trying to do?"

### AP-4: The Averages Trap
- **Pattern**: Insights derived from mean/median user behavior.
- **Why it fails**: Average behavior often represents no actual user. Extreme users and edge cases reveal the strongest unmet needs.
- **Correction**: Segment analysis; specifically study power users and churned users as insight sources.

### AP-5: Confirmation Bias Loop
- **Pattern**: Research designed to confirm existing product roadmap decisions.
- **Why it fails**: Questions are framed to elicit agreement; disconfirming evidence is discarded.
- **Correction**: Pre-register hypotheses; actively seek disconfirming evidence; use devil's advocate protocol in synthesis sessions.

### AP-6: The Recency Illusion
- **Pattern**: Insights derived from recently acquired or highly vocal users.
- **Why it fails**: Recent users haven't formed habits; vocal users are unrepresentative (typically power users or highly dissatisfied users).
- **Correction**: Stratified sampling across user lifecycle stages and engagement levels.

### AP-7: Context Collapse
- **Pattern**: Insights derived in research context (lab, survey) applied to real-world context.
- **Why it fails**: Behavior in artificial contexts differs systematically from natural behavior (Hawthorne effect, demand characteristics).
- **Correction**: Prioritize in-context observational research; validate lab findings with behavioral data.

### AP-8: The Insight-Strategy Gap
- **Pattern**: Compelling insights produced but not connected to specific decisions.
- **Why it fails**: Insights without implications are intellectual exercises, not business tools.
- **Correction**: Every insight must be accompanied by at least one falsifiable strategic implication before it is considered complete.

---

## 6.2 Organizational Failure Modes

| Failure Mode | Symptom | Root Cause | Intervention |
|---|---|---|---|
| **HiPPO Override** | Insights ignored when they contradict senior opinion | Psychological safety deficit | Pre-align on decision criteria before research; frame insights as risk reduction |
| **Research Theater** | Studies conducted but findings not actioned | Research not connected to decision timeline | Embed researchers in product teams; time research to decision windows |
| **Insight Hoarding** | Findings siloed in research team | No knowledge management system | Centralized insight repository with cross-functional access |
| **Perpetual Validation** | Teams keep researching instead of deciding | Risk aversion / lack of decision authority | Define minimum confidence threshold for action; time-box research phases |

---

# SECTION 7: CROSS-FUNCTIONAL APPLICATION MATRIX

## 7.1 Insight Application by Function

| Function | Primary Insight Need | Key Questions | Output Format |
|---|---|---|---|
| **Product Strategy** | Unmet needs, market white space | What jobs are underserved? What are users hiring competitors to do? | Opportunity landscape map |
| **Product Design (UX)** | Friction points, mental models, task flows | Where does cognitive load peak? What are users' existing mental models? | Journey map + friction audit |
| **Growth / Acquisition** | Decision triggers, channel behavior | What triggers the decision to seek a solution? What builds trust pre-purchase? | Trigger map + trust hierarchy |
| **Marketing / Brand** | Emotional drivers, identity signaling | What identity does the user want to project? What tension does the product resolve? | Insight-driven brief |
| **Pricing** | Value perception, reference points, loss aversion | What is the user's reference price? What framing maximizes perceived value? | Pricing psychology audit |
| **Customer Success** | Churn triggers, success metrics | What does "success" look like to the user? What triggers disillusionment? | Success milestone map |
| **Content / SEO** | Information-seeking behavior, mental model gaps | What questions do users ask at each stage? What vocabulary do they use? | Search intent taxonomy |

---

## 7.2 Insight Depth Requirements by Decision Type

| Decision Type | Required Insight Level | Minimum Evidence Standard |
|---|---|---|
| Brand positioning | Level 4-5 (cultural/universal truth) | Multi-segment qual + quant validation |
| Product strategy (12+ month) | Level 3-4 (segment behavioral truth) | Validated JTBD research, n≥30 IDIs |
| Feature prioritization | Level 2-3 (product-specific truth) | Qual hypotheses + behavioral data |
| UX/copy optimization | Level 1-2 (interaction truth) | Usability testing + A/B validation |
| Campaign creative | Level 3-4 (emotional/identity truth) | Emotional driver research + concept testing |
| Pricing change | Level 2-3 (value perception truth) | Pricing research + willingness-to-pay data |

---

# SECTION 8: AI REASONING & EVALUATION CHAIN

## 8.1 Six-Step Insight Validation Reasoning Chain

When evaluating or generating an insight, AI must execute this chain:

```
STEP 1 — BEHAVIOR GROUNDING
  Q: Is this insight grounded in observed behavior (not stated preference)?
  IF NO → Flag as hypothesis, require behavioral evidence

STEP 2 — CAUSAL MECHANISM CHECK  
  Q: Does this insight explain WHY the behavior occurs (not just WHAT or HOW OFTEN)?
  IF NO → Deepen to motivational layer using JTBD / Iceberg / SDT frameworks

STEP 3 — NON-OBVIOUSNESS TEST
  Q: Would a domain expert with 5+ years experience already know this?
  IF YES → Reclassify as "fact" or "industry knowledge," not insight

STEP 4 — SPECIFICITY CHECK
  Q: Does this insight apply to a specific segment in a specific context?
  IF NO (applies to "all users" or "people in general") → Over-abstracted; requires segmentation

STEP 5 — TENSION IDENTIFICATION
  Q: What human tension does this insight reveal?
  FORMAT: "[User] wants [X] but fears/faces [Y]"
  IF NO TENSION IDENTIFIED → Insight is likely incomplete

STEP 6 — ACTIONABILITY TEST
  Q: Does this insight directly imply a specific product, design, pricing, or communication decision?
  Q: Can that decision be framed as a testable hypothesis?
  IF NO → Insight is intellectually interesting but not commercially useful
```

---

## 8.2 Precision Terminology Glossary (13 Terms)

| Term | Precise Definition | Common Misuse |
|---|---|---|
| **Insight** | Non-obvious, causal, actionable discovery about user motivation | Used interchangeably with "finding" or "data point" |
| **Latent Need** | A need users have but cannot articulate; revealed through behavior, not interview | Confused with "unstated preference" |
| **Mental Model** | User's internal representation of how a system works | Confused with "user opinion" |
| **Cognitive Load** | Total mental effort required to process information and complete a task | Used loosely as synonym for "complexity" |
| **Friction** | Any element that increases the effort required to complete a desired behavior | Incorrectly limited to UI/UX issues; includes cognitive and emotional friction |
| **JTBD** | The progress a user is trying to make in a specific circumstance | Confused with "user goal" or "use case" |
| **Attitude-Behavior Gap** | The measurable difference between what users say they do/prefer and what they actually do | Often ignored; most valuable insight territory |
| **Perceived Value** | User's subjective assessment of benefit relative to cost, shaped by framing and reference points | Confused with "actual value" or "price sensitivity" |
| **Workaround** | User-invented behavior to compensate for a product limitation | Treated as user error rather than unmet need signal |
| **Peak-End Rule** | Memory of an experience is determined by its emotional peak and its ending, not its average | Leads to over-investment in average experience at expense of peak/end moments |
| **Variable Reward** | Unpredictable positive reinforcement that drives repeated behavior via dopamine mechanism | Confused with "gamification" broadly |
| **Switching Cost** | Total cost (financial, psychological, social, temporal) of moving to an alternative | Narrowly defined as financial cost only |
| **Reactance** | Psychological resistance triggered when autonomy is threatened | Misdiagnosed as "user stubbornness" or "change resistance" |

---

## 8.3 Heuristic Rules for AI Insight Generation

1. **Rule of Behavioral Primacy**: When behavioral data and stated preference conflict, behavioral data is the ground truth.
2. **Rule of Specificity**: An insight that applies to everyone applies to no one. Always specify segment and context.
3. **Rule of Tension**: Every valid insight contains a human tension. If you cannot name the tension, the insight is incomplete.
4. **Rule of Non-obviousness**: Test every insight against the "so what?" challenge. If the response is "we knew that," it's a fact, not an insight.
5. **Rule of Causal Sufficiency**: Correlation is not insight. Insight requires a plausible causal mechanism linking context → motivation → behavior.
6. **Rule of Abstraction Matching**: Match insight abstraction level to decision scope. Strategic insights for strategic decisions; tactical insights for tactical decisions.
7. **Rule of Workaround Priority**: User workarounds are the highest-confidence signal of unmet needs. Prioritize them in research synthesis.
8. **Rule of Implication Completeness**: An insight without a strategic implication is incomplete. Every insight card must specify at least one actionable hypothesis.

---

*END OF KNOWLEDGE BASE — Version 2.0*
*Total sections: 8 | Total frameworks: 12 | Total anti-patterns: 12 | Total heuristic rules: 8*
