---
name: podcast-production-studio
description: >-
  Plan, govern, review, and package podcast series and episodes from concept through
  research, guest preparation, rundown, recording plan, edit map, transcript, show notes,
  chapters, clip map, rights, metadata, release preflight, and performance review. Use when
  a podcast or interview episode needs a traceable production packet rather than only a
  script. Do not record, clone voices, edit media, license music, log in, publish remotely,
  or imply guest consent without explicit tools, rights, and authorization.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# Podcast Production Studio

Coordinate a complete podcast episode without losing research, consent, editorial intent,
rights, accessibility, or release verification between production stages.

## Ownership boundary

This Skill owns the provider-neutral podcast production packet. It does not own audio
recording, voice generation, media editing, hosting accounts, RSS delivery, or remote
publication.

| Need | Owner |
|---|---|
| Series concept, episode packet, rundown, show notes, chapters, clip map | `podcast-production-studio` |
| Claim and source verification | `content-evidence-auditor` as support |
| Interview or spoken script drafting | the matching writing or interview Skill |
| Audio or video editing and transcription | selected non-ChatCut media tool with explicit authority |
| Remote publishing or workspace action | selected provider adapter with explicit authority |

Keep one user-facing final owner for each phase. Media tools return files and receipts to
the packet; they do not silently change editorial meaning.

## Modes

| Mode | Use when | Result |
|---|---|---|
| `SERIES` | A show concept and repeatable format are needed | series charter and format bible |
| `EPISODE` | One episode must be prepared | production-ready episode packet |
| `INTERVIEW` | A guest episode needs research and consent | guest brief and question path |
| `POST` | Recorded media needs editorial packaging | edit map, chapters, transcript, show notes |
| `REPURPOSE` | Approved material needs clips or derivatives | claim-locked clip and reuse map |
| `REVIEW` | An episode needs release or performance review | blockers, decision, and next experiment |

Default to a local packet. Recording, editing, distribution, and publishing are separate
actions with their own authority and tool checks.

## Required references

Read [output-contract.md](references/output-contract.md) before returning a structured
episode packet. Read [source-attribution.md](references/source-attribution.md) for
provenance or redistribution questions.

## Workflow

### 1. Lock the show and episode charter

Record show purpose, audience, listener state, episode objective, format, language, target
duration, channel, cadence, host, accountable editor, release window, and intended next
action. State what this episode must not promise or disclose.

### 2. Build the research and claim map

Collect approved sources, guest background, terminology, current facts, counterpoints, and
sensitive areas. Give material claims stable IDs and source links. Separate facts, host
interpretation, guest opinion, sponsor copy, and illustrative examples.

Use live authoritative verification for time-sensitive facts. A spoken claim remains a
claim even when it sounds conversational.

### 3. Govern guest, participant, and voice rights

Confirm participant identity, release status, recording consent, quote and clip use,
embargoes, attribution, pronouns and pronunciation, excluded topics, privacy constraints,
and correction path. Do not infer consent from attendance or an informal conversation.

Voice cloning, synthetic guest speech, music licensing, and third-party clips require
separate explicit rights and tooling.

### 4. Design the rundown

Create timed segments with purpose, owner, transition, proof needs, and fallback. Typical
flow includes opening promise, context, main exploration, tension or counterpoint,
practical synthesis, listener action, and close. The total time budget must fit the target
duration without relying on impossible speaking speed.

### 5. Prepare host and guest packets

Give the host pronunciation, claim, disclosure, transition, timing, and recovery notes.
Give the guest the approved purpose, topic boundaries, logistics, consent state, and broad
question path without scripting fake answers. Prepare follow-ups that test specificity,
baseline, examples, and limits.

### 6. Define the recording plan

Specify local or remote setup, tracks, microphones, room and connection check, backup,
monitoring, file naming, consent capture, accessibility needs, and stop conditions. Detect
available tools before use. Do not install software, open accounts, or upload recordings
without authority.

### 7. Build the post-production map

After recording, preserve the original file and create a timecoded edit decision list.
Mark removals, corrections, sensitive material, fact checks, levels, noise issues, music,
transitions, and accepted imperfections. Keep a transcript with uncertain passages and
speaker labels; do not rewrite a quotation into words the speaker did not say.

### 8. Package discovery and accessibility assets

Create title, summary, show notes, source links, disclosures, chapters, transcript plan or
transcript, guest credits, rights register, accessibility notes, and provider-neutral RSS
metadata. Titles and clips may be compelling but cannot misrepresent the episode.

### 9. Design a claim-locked clip map

For each candidate clip, record source timecode, editorial purpose, context needed, claim
IDs, title, caption, format, and destination. Reject fragments that reverse meaning,
remove a material qualification, expose private information, or imply an endorsement.

### 10. Preflight, authorize, and learn

Run research, consent, rights, editorial, accessibility, metadata, and playback gates.
Remote publication requires the exact approved assets, destination, schedule, rollback or
correction path, and explicit authority. After release, reconcile the provider receipt and
visible result, then review completion, retention, listener actions, corrections, and the
next bounded experiment.

## Delivery

Return:

1. show and episode charter;
2. research, claim, guest, consent, and rights registers;
3. timed rundown and host or guest packets;
4. recording and contingency plan;
5. edit map, transcript state, chapters, and show notes;
6. clip and reuse map;
7. release decision, approvals, and provider-neutral handoff;
8. verification, correction, and performance-review plan.

Validate a JSON packet with:

```bash
python3 scripts/validate_podcast_packet.py podcast-packet.json
```

## Quality gate

- Episode objective, audience, format, duration, owner, and next action are explicit.
- Timed segments are ordered, non-overlapping, and fit the declared duration.
- Material facts and claims link to registered sources.
- Participant, quote, clip, music, and voice rights are explicit.
- Production-ready status has no unresolved consent, research, or rights blocker.
- Release-ready status includes transcript, show notes, chapters, and passed review gates.
- Clips retain context, qualification, privacy, and attribution.
- Remote publication never occurs without exact-target authorization and verification.
