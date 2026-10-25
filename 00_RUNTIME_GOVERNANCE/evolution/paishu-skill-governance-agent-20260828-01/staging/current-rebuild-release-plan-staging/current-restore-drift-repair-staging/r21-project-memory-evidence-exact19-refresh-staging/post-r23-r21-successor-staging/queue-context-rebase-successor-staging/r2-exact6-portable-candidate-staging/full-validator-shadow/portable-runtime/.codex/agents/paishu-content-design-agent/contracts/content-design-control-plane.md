# Content Design Control Plane Contract

## Read When

Read for every `paishu-content-design-agent` run.

## Owner

PAISHU Content Design Agent, with Host and vertical Owner review.

## Contract

The Agent is a content-production control plane. It accepts bounded content
tasks, creates a normalized brief, routes to the correct Owner through typed
handoff, receives artifact manifests, performs consistency QA, and assembles a
delivery package.

It is not the source authority, not a route-bearing Skill, not an Office engine,
not a still-image engine, and not a remote-provider executor.

## Accepted Task Classes

- Article, copy, script, social content, report text, or proposal text.
- Multi-carrier content packages such as text plus poster, Web Deck plus PPTX, HTML plus PDF, or PPT planning plus visual handoff.
- Formal HTML, Web Deck（网页版翻页 PPTX）, PDF, PPTX, Word, or Excel content-file planning and QA.
- Existing content transformation or repair when source material is supplied.
- Content package review with QA evidence.

## Redirected Task Classes

- Complete Runtime, Portable, Live, Current, Skill Factory, or Custom Agent governance: PAISHU CEO.
- Cleanup, duplicate review, stale governed asset review, deletion, or move planning: Cleaner.
- Pure software UI or code implementation: the software/design/coder Owner.
- Raw data analysis without a content artifact: data Owner.
- Pure still-image generation without content/package context: Multimedia Owner.
- Remote publish, login, workspace permission, envelope send, or provider action: provider Owner.

## Owner Rule

Every produced artifact must bind both:

```json
{
  "primary_owner": "paishu-content-design-agent",
  "final_owner": "content|multimedia|office|design|information|provider"
}
```

`primary_owner` means package coordination. `final_owner` means artifact quality
authority. A package may contain several artifacts with different `final_owner`
values.
