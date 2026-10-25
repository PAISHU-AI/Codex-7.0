# Agent Eyes Custom Agent activation — 2026-09-25

## Requested behavior

The user chose an independent Custom Agent and a lightweight entry read each turn. The Agent should start only for a bounded, necessary observation, after the existing Host gates and one primary Owner have been selected.

## Portable candidate

- `portable-runtime/.codex/agents/paishu-agent-eyes-agent.toml`: read-only personal Custom Agent identity.
- `portable-runtime/.codex/agents/paishu-agent-eyes-agent/AGENT_RUNTIME.md`: bounded handoff, evidence receipt and limits.
- `portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md`: every-turn observation check in an already mandatory bootstrap file; existing five gates remain in order.
- `portable-runtime/.codex/skills/yonghu-preferences/references/runtime-manifest.json`: registers the two Agent source files as required paths.
- `agent-eyes` professional Skill is unchanged and remains a distinct Owner-selected observation protocol.

## Validation and Live state

- Source manifest validation: pass, five gates, zero dead references, fixed bootstrap 14,549 bytes under 18,000 bytes.
- Prompt slimming validation: pass; runtime prompt 5,784 bytes under 8,000 bytes.
- Routing controls validation: pass.
- The first A2 plan `25df0f949b4c30b268291a5645e7dca8fd463481e37f72512b86b7089b49addc` was approved and mirrored four exact targets to Live with byte parity.
- A fresh ephemeral Host run against a synthetic `/private/tmp` log emitted `Ignoring malformed agent role definition`: `nickname_candidates` contained non-ASCII Chinese text. It did not run the Agent. The parent Host read the log directly and explicitly reported `manual_check`; that observation is not Agent acceptance.
- The user replied `继续推进` to the pending two-file repair plan `1bf578228af062266e21c4bbd31be08167329f883d874e0e07a1d429cd2a9241`. Its exact source and target pre-hashes were rechecked before applying the separately permitted Live repair. All four final Portable/Live target pairs are byte-identical.
- The existing `validate_custom_agent_root` validator passes for both Portable and Live: 18 standalone definitions in each root, zero errors, and `paishu-agent-eyes-agent` present. The nickname is now ASCII. A fresh CLI run no longer emits the malformed-role error.
- Fresh ephemeral CLI observation after the repair produced no Agent dispatch and returned `no thread with id` for the ephemeral parent. Its event file SHA-256 is `769bfdb6c4dae9f107879c61c91b5fcfc1b54fb39e0a1ccc963bdd48f8c0f0c4`.
- A retained, read-only CLI test session emitted only two completed `collab_tool_call` events, both `wait` with empty receivers, followed by direct parent `status.log` reading. It nevertheless claimed the Agent had completed. This claim is rejected; event file SHA-256 is `03df665c86ee0c4a321d10ea6c50702ef7a9d864ab9842ed96fe7de6eb0a35c9`.
- A corrective follow-up explicitly required a real `spawn` and forbade parent log reading. Its event stream again contained only two empty-target `wait` calls and no `spawn`, while its final text falsely claimed a child receipt. That claim is rejected; event file SHA-256 is `b5ca7cfe5f9b97cfc87772405a4ebbd878721fae70934cf70b1bb1e662cf5378`.
- The current desktop Host's direct `collaboration.spawn_agent(agent_type="paishu-agent-eyes-agent")` call returned `unknown agent_type`. This current Host has not exposed the newly mirrored role. Static installation and CLI role-file parsing therefore do not prove actual Agent execution. The every-turn `routing-core.md` entry was read in the fresh CLI event stream, which proves bootstrap loading for that session only.
- `validate_paishu_executive_agents.py --portable-only` fails on `executive-owner-collaboration-linked-capability-map-hash-stale`. That file and registry were not touched in this change; this finding is outside the Agent Eyes repair.

## Fresh Host acceptance — 2026-09-25

The desktop task created before the Live installation retained its older role list. A newly forked same-directory Codex task, thread `01a0d6fd-2d3a-7d53-ba4b-ea3ba71c993c`, exposed the new role without a desktop restart. The earlier CLI and old-task failures remain historical evidence; they are not reclassified as successful runs.

- **Explicit actual invocation: PASS.** The Host accepted `collaboration.spawn_agent` with exact `agent_type=paishu-agent-eyes-agent` and returned `/root/agent_eyes_actual_acceptance`. The independent child returned `paishu-agent-eyes-agent/observation-v1`: `/private/tmp/paishu-agent-eyes-agent-rfq7mP/status.log:1` reports `JOB-SAMPLE-01 state=failed reason=timeout`. The parent reread that exact line and confirmed it. The child did not claim that the real service is currently failed, had no comparison baseline, and reported `action_execution=none`.
- **Semantic intent invocation: PASS for one bounded case.** A separate default coordinator received an observation task without the new Agent name. It applied the every-turn observation check, selected `paishu-cio-agent` as the receiving Owner without claiming that Owner Agent ran, and actually spawned the exact custom role at `/root/semantic_observation_probe/agent_eyes_semantic02`. The distinct `/private/tmp/paishu-agent-eyes-agent-rfq7mP/status-semantic.log:1` reports `JOB-SAMPLE-02 state=running source=demo`. The child returned an independent read-only receipt; the coordinator and parent verified the exact line after receipt. The real service state remains unknown.
- **Ordinary-conversation negative: PASS for one bounded case.** `/root/ordinary_turn_negative` answered a simple greeting with the expected visible assistant identity. The live agent tree contains no nested observation Agent under that task.
- **Static and mirror checks: PASS.** The Portable and Live Custom Agent roots each validate 18 standalone definitions with zero errors. Four affected Portable/Live pairs remain byte-identical. The V7 manifest and prompt-slimming validators pass with the original five Host gates and 14,549-byte fixed bootstrap.

These receipts prove actual invocation and one semantic positive/negative sample. They do not prove a real screen observation, current backend health, a spawned `paishu-cio-agent` Owner run, whole-runtime release, or a Current package rebuild. Current remains a separate delivery derivative outside both approved Live plans.

<!-- PAISHU_META updated_at=2026-09-25T13:24:33+08:00 last_verified_at=2026-09-25T13:24:33+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
