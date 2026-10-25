# web-design-guidelines: new official license observation

Status: complete bounded review; rights partial; NOOP_NO_NEW_APPLICABLE_LICENSE_EVIDENCE.

Actual public fetches: 2. Additional exact license/statement fetches: 0. No old SKILL.md or README.md request. No private payload, local path, credential or authentication was sent.

1. https://api.github.com/repos/vercel-labs/agent-skills/license
   Observed 2026-10-06T05:58:24.101711+00:00: HTTP404.
   Response SHA-256: 6c0109c2ac75f1f264b61da6aff1737f7bc7eac254e6396710ff81a4139f32b1.
   This is the current API result, not an old-version or retrospective license grant.

2. https://api.github.com/repos/vercel-labs/agent-skills/git/trees/063bee94c3f4df8453406c830b0a7df0f2860278?recursive=1
   Observed 2026-10-06T05:58:24.744306+00:00: HTTP200.
   Fixed SHA: 063bee94c3f4df8453406c830b0a7df0f2860278.
   Response SHA-256: e2177b3b1fe9f05d499cbab6915bdd93f00fde455faf43a941380ff5e1468e70.
   481 members, truncated=false. No member path matched license/notice/copyright/legal/permission.
   Wrapper member blob SHA-1: ceae92ab319216a68274168fba9b63b998b65997; size 1231 bytes.
   Existing verified wrapper SHA-256 remains f4647ca866a3accf763777f83e7682954f0187cd6bea7eea0399796652414e8f. Its byte correspondence comes from the already verified prior proof; the current tree query does not refetch wrapper content.

No new license blob/text or applicable maintainer statement was identified. licenseSHA: null. Current/head licensing cannot be applied retrospectively without an explicit applicability basis. No default PAISHU/MIT selection and no substitute dependency LICENSE. The existing historical README-only MIT declaration is unchanged; complete permission text and copyright notice are still missing in examined evidence.

Limits: these findings concern the two official endpoints and legal-looking tree paths. They do not assert that every repository body or all possible maintainer communications were examined. No guessed author hunt, broad issue search or equivalent retry.

Candidates: 0; new closed rows: 0; manual-review-required remains unchanged. Source14/Current mainline is not blocked or mutated by this subordinate report. Later consideration requires genuinely new exact official complete license or applicability statement for the fixed old wrapper.

Writes limited to this own directory: existing BRIEF.json preserved; new OFFICIAL-FETCH-OBSERVATIONS.json, FIXED-COMMIT-TREE.json, RESULT.json and REPORT.md. No Source/Live/Current/Queue/Mem/DB/Root/UI/hook/tmp/Home writes, dependency installation or child Agents.
