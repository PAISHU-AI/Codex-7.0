# Composio Awesome Codex Skills Review

Read When: Before revisiting `ComposioHQ/awesome-codex-skills`,
`composio-community/awesome-codex-skills`, Rube/Composio automation skills, or the
PAISHU mechanisms adapted from this catalogue.
Owner: Rule Governor.
Update Trigger: The source repository is reviewed again, the Rube/Composio capability
boundary changes, or an adapted owner changes materially.
Validation: Skill validation, route verification, lifecycle audit, source-review
generation, portable/live parity audit, and final release gate pass.

## Source

| Field | Value |
|---|---|
| Requested repository | `https://github.com/ComposioHQ/awesome-codex-skills` |
| Canonical repository after redirect | `https://github.com/composio-community/awesome-codex-skills` |
| Reviewed commit | `9c9da64cf1bbea611d43dd14a10788d55369b353` |
| Commit date | `2026-05-15T11:54:46+05:30` |
| Actual `SKILL.md` files | 880 |
| Top-level skills | 48 |
| Generated `composio-skills/` adapters | 832 |
| Root license | None present |
| Per-folder licenses among top-level skills | 18 |
| Symlinks | None |

The README also links to external repositories. Those links are catalogue entries outside
the reviewed repository tree; they were not recursively cloned or installed.

## Final Decision

The first pass adapted one independently useful capability:

- Source `mcp-builder` -> PAISHU `mcp-server-builder`.

The source folder carries Apache-2.0. The PAISHU adaptation keeps agent-centric MCP
design, bounded output, typed contracts, actionable errors, safe transport, and layered
evaluation while adding current-documentation, authority, secret, SSRF, path,
arbitrary-execution, cancellation, host-security, and postcondition gates. Upstream
scripts, static SDK references, external-model evaluation, and dependency assumptions
were excluded.

The second pass did not add another active skill folder. It reviewed the 47 remaining
top-level skills for mechanism-level gaps and merged useful provider-neutral behavior
from 18 source entries into five existing PAISHU owners:

- `github-ops`
- `enterprise-collaboration-workbench`
- `observability-and-instrumentation`
- `migration-deprecation-pro`
- `deployment-patterns`

Final top-level accounting is exact: 1 independent adaptation + 18 mechanism
contributors + 29 non-contributors = 48. The active Codex skill count remains 239 and
`PAISHU Source Route` remains the only active route.

## Second-Pass Mechanism Fusion

| PAISHU owner | Reviewed source entries | Retained mechanisms | Explicit exclusions |
|---|---|---|---|
| `github-ops` | `gh-address-comments`, `gh-fix-ci`, `issue-triage`, `pr-review-ci-fix` | Numbered review-thread selection, bounded PR/check evidence, external-check scoping, local fix/test flow, dry-run issue batches, exact mutation and read-back gates | Composio CLI, automatic login, bundled scripts, implicit comment/label/rerun/commit/push/merge loops |
| `enterprise-collaboration-workbench` | `email-draft-polish`, `internal-comms`, `meeting-insights-analyzer`, `meeting-notes-and-actions`, `support-ticket-triage`, and four `notion-*` skills | Artifact-type and audience intake, meeting lifecycle, evidence-led research, knowledge capture, spec-plan-task traceability, support triage, format-aware internal communication | Notion MCP setup/OAuth, provider schemas, direct remote create/update/send, bundled examples/templates, unsupported personality judgments |
| `observability-and-instrumentation` | `datadog-logs`, `langsmith-fetch`, `sentry-triage` | Scope-first aggregate-to-exemplar investigation, trace path reconstruction, local source/change mapping, ranked clusters, confidence and missing-evidence reporting | Provider commands, credentials, exports, cron/digests, issue mutation, automatic resolution/deploy |
| `migration-deprecation-pro` | `codebase-migrate` | Frozen transform and inventory, reviewable batches, structured codemods, residual accounting, exception classification, batch stop/recovery gates | Composio tracking, automatic branches/issues/PRs/pushes/merges, source scripts |
| `deployment-patterns` | `deploy-pipeline` | Cross-system dependency graph, per-node authority and terminal states, postcondition-gated progress, dependency-aware recovery, verified communication | Fixed vendor order, Stripe/Supabase/Vercel commands, auto-login, automatic production deployment or announcement |

## License Boundary

Seven directly adapted source folders have explicit licenses in the reviewed tree:

- Apache-2.0: `gh-address-comments`, `gh-fix-ci`, `internal-comms`.
- MIT: `notion-knowledge-capture`, `notion-meeting-intelligence`,
  `notion-research-documentation`, `notion-spec-to-implementation`.

Their applicable notices and commit-pinned attribution are stored with the receiving
owners. The other 11 contributing folders have no source-folder license. They were used
only to identify capability gaps; no source wording, scripts, examples, assets, tool
slugs, provider schemas, or command sequences were retained. The resulting
provider-neutral contracts are independently authored PAISHU material.

## Top-Level Entries With No Retained Mechanism — 29

### Existing PAISHU Owners Are Already Stronger — 19

- `brand-guidelines`
- `canvas-design`
- `changelog-generator`
- `competitive-ads-extractor`
- `content-research-writer`
- `create-plan`
- `image-enhancer`
- `invoice-organizer`
- `lead-research-assistant`
- `paperjsx`
- `raffle-winner-picker`
- `skill-creator`
- `skill-installer`
- `slack-gif-creator`
- `spreadsheet-formula-helper`
- `tailored-resume-generator`
- `template-skill`
- `theme-factory`
- `webapp-testing`

These add no material workflow beyond the existing PAISHU brand/content/image,
documentation/release, planning, Office/PDF/spreadsheet, skill-governance, multimedia,
research, and browser-testing owners.

### Provider Or Authority Conflict — 6

- `connect-apps`
- `connect`
- `developer-growth-analysis`
- `helium-mcp`
- `linear`
- `skill-share`

These require Composio/Rube setup, private-history reads, external delivery, provider
authentication, or a vendor-owned workflow. `developer-growth-analysis` additionally
reads private Codex history and proposes automatic Slack delivery. `helium-mcp` combines
current news and financial analysis without an installed authorized server.

### Not Promoted — 4

- `agent-deep-links`: useful concept but no source-folder license and host-specific routes
  require live verification.
- `domain-name-brainstormer`: narrow utility, no clear source-folder license, and
  availability checks require current external data.
- `file-organizer`: broad filesystem mutation/deletion surface, no clear source-folder
  license, and existing terminal/project governance already owns scoped organization.
- `video-downloader` (`youtube-downloader` frontmatter): external downloader dependency,
  copyright and source-authorization risk, network side effects, and no clear
  source-folder license.

## Generated Composio Adapter Set

All 832 folders under `composio-skills/` remain rejected as active PAISHU skills:

- all 832 declare an Rube MCP dependency;
- 780 directly instruct connection management/authentication;
- 758 directly instruct remote multi-tool execution;
- the set has no per-adapter license files and the repository has no root license;
- each provider folder would add trigger and registry noise while duplicating PAISHU
  collaboration, commerce, cloud, data, media, and Agent owners;
- the current runtime does not expose an authorized Rube MCP capability;
- setup links, login state, provider scopes, remote writes, spending, uploads,
  communication, and destructive operations require separate authority.

No generic Composio adapter was created because a plan-only adapter without a callable,
authorized capability adds no executable value. If Rube or Composio becomes available,
it must be reviewed as one replaceable provider adapter under `provider-adapter-style.md`,
not as 832 active routes.

## Safety And Cleanup Boundary

- No Composio CLI, Rube MCP, package dependency, authentication flow, remote connection,
  or provider action was installed or run.
- No upstream scripts, evaluation harness, static SDK guides, image assets, template
  skills, provider commands, or linked external repositories are retained.
- The checkout is temporary intake material and must be deleted after portable/live
  parity and the rebuilt Current package validate.
- Only the five PAISHU owner changes, retained third-party notices, current audit,
  manifests, evidence, and closeout memory remain after validation.
