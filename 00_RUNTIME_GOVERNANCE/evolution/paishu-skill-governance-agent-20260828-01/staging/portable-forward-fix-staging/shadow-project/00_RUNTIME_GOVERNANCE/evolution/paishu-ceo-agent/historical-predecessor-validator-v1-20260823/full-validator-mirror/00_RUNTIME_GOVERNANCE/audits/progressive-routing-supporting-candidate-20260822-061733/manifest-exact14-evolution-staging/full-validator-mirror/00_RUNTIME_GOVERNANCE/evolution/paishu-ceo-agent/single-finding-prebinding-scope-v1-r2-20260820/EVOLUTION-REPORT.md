# Single-Finding Pre-Binding Scope Evolution R2

State: `WAITING_APPROVAL`

Mutation authority: `false`

## Outcome

The isolated candidate adds an explicit, hash-bound, audit-bound
`bind-prebinding-scope` operation. Without a packet, the old all-actionable
target-binding rule is unchanged. With a valid packet, selected Findings alone
enter target binding; omitted Findings remain visible as
`report_only_unbound`, with no targets, approval, claim, execution, accepted
risk, deletion, or removal.

## Evaluation

- Frozen cases: 12; held-out/negative/adversarial controls included.
- Baseline: 6/12.
- Candidate: 12/12.
- Strict gain: +6; frozen minimum: +5.
- Focused tests: 6/6.
- Effective full shadow: 500/500. 499 ran in the isolated shadow project; one
  absolute-path historical-termination fixture ran against its canonical
  immutable location and passed.
- Canonical portable-only validator: 494 tests and 35/35 eval cases green.
- Protected regressions: 0; critical failures: 0; side effects: 0.

## Exact Future Portable Targets

1. `contracts/status-audit-remediate-queue.md`
   - pre: `c4c19fcefe7a54489db5d541bae7ce76606a1fc71bacc86c4446f1121795edab`
   - post: `417976a8336127b00a5b832bc7c51d171b21db3b47739ddc304ea3c3f6ac6c63`
2. `scripts/task_queue.py`
   - pre: `6efdd4670d3f970784165b2f46096c7bec3fc800cc594a5dc80e60354e201c3c`
   - post: `11124d9b8d7b747d0eb35f270b7e6ac7808e75a06e178746ad7a60299b7985d6`

The focused test file remains evaluation evidence and is not a promotion target.

## Waiting Evidence

- Evaluation manifest: `9f0b8e72d70d9b812603028fdf34f30943ffbb93e6cae6389ed6be8297a2f93d`
- Candidate manifest: `01678b180188ea0b12a6e879d0f2184e9590379196a51e771c92986329f04aa5`
- Promotion plan: `8fbb37a94b1259c93309634ee068c67998a729e36f103c7a77449644d9f29494`
- Waiting packet: `d356a0ab83ae461c203f6b42abf9bee27ea3736819f53b1e406262fca01862b1`
- Waiting bundle: `3060e13335d41543dd8e51cfbe26aa42c64a4d22a61830bc23c430ba2150f2df`
- Waiting ledger: `11698b5200591e3a0c3b236975f628ef1a836ca5f2001d27b3315aed2b5fd2b3`
- Candidate hash: `354851b88baab8dbf87fa417589cfe689595d3d37d630f4908c045933e328c0f`
- Target-binding digest: `bb980de0319113c3918b095a716271a007eb4149af5c977f53910485ae14facd`

## Independent Rule Governor Boundary

The next transaction must independently rerun waiting readiness, recompute all
artifact/source/target hashes, verify the two Portable pre-hashes, build the
separate Rule Governor promotion bundle and exact A1 authorization, and obtain
host/platform filesystem permission. It may promote Portable only. Live,
Memory, Current, cleanup, package work, prompt/routing changes, and approval
manufacture remain forbidden and require later separate transactions.

<!-- PAISHU_META updated_at=2026-08-20T11:54+08:00 last_verified_at=2026-08-20T11:54+08:00 authority_scope=project source_hash=sha256:3060e13335d41543dd8e51cfbe26aa42c64a4d22a61830bc23c430ba2150f2df freshness_status=current supersedes=none -->
