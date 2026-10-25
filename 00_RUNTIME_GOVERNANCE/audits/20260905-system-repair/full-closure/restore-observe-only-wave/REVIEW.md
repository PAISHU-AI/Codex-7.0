# Observe-only Host memory restore candidate

Status: candidate_ready_not_applied. This packet supersedes the earlier restore hash-only candidate for the same current source files; no historical receipt or source binding is overwritten. All original source prehashes still match FROZEN-TARGETS.json.

## Behavior

Current/package and workspace restore no longer run memory union preflight, memory mkdir or memory rsync. The generated CURRENT_PACKAGE_RUNTIME.md remains in the package and is not redirected, renamed into notes, or installed into Host memory. The unused dynamic reconciliation preservation block was removed; all remaining memory access is read-only observation.

Before restoring code the script takes two stable Host-memory fingerprints. It compares again after code restoration and after nested verification. An absent root is represented as absent and never created. Existing files/directories are compared by relative identity, inode/device, mode, mtime, size and content digest without serializing private names or content into logs; symlinks/nonregular entries fail closed. An observed change reports a failure without attributing it to Host or silently repairing memory.

Successful code restore explicitly reports:

- memory_restore_policy=observe-only
- memory_restored=false
- host_memory_unchanged=true
- restore_scope=code-skills-agents-runtime-prompt

The generic restore helper also rejects direct Host-memory calls defensively. The final installation calls are limited to Skills, custom Agents, Agent Skills and active runtime prompt. No additional notes or memory restore interface is introduced.

## Scoped verification

The existing isolated verifier guard now checks both existing-sentinel and initially-absent memory cases with actual fixture apply. It also compares restored code trees and the runtime prompt. Full verification reports memory parity observations separately and labels success with its code/Skill/Agent/prompt scope. The actual overall runtime audit status is printed; memory inequality is not presented as complete memory restoration or general runtime acceptance.

The historical durable-memory executor regression invocation remains an isolated test capability in the verifier. It does not invoke that executor against real Host memory or grant permission to its historical mutation strategy. Its contracts and source hashes were not edited.

## Hash bindings

The remaining workspace renderer pin is updated to final Current contract SHA256 `11bde4949892726d08b4f75b98760587b4d7db105e8a03ccb695b405c4d6bd63`. The second former workspace pin disappeared with the now-unneeded dynamic preservation code block. The historical package-transform manifest and its embedded old contract/builder/ZIP pins are deliberately unchanged.

Final source candidates:

- restore_on_new_mac.sh: `358287e03928ac0f19a752babc15ef789ca192ed5bd01144d24e29c97d34e2aa`
- verify_restored_runtime.sh: `8742ecf4972680253c81a66a573f6c1f1a0b9905660c9764d575a6e7bf69c293`
- test_restore_readiness.py: `41bbb40b9428327cb4a5c4192dc15d313bfd286455a1a83132998ef81e9f349f`

The necessary migration-document candidate and all target prehash/posthashes are recorded in CANDIDATE-RECEIPT.json. The last document-only edit narrows the closeout wording consistently; no tested script changed afterward.

## Validation

Both shell scripts pass bash -n. **13/13 tests pass**: seven existing readiness tests with updated memory semantics and six additional actual fixture-apply/guard tests. These cover existing memory and existing note inode/mtime/hash preservation, absent-memory noncreation, package-context note retention, symlink refusal before code mutation, detection of injected fixture memory changes, and the actual verifier guard's two memory cases.

Fixture construction copies only named scripts/contracts/manifests and creates synthetic code/memory entries; it never clones the project, reads real Host memory, or runs real-home apply. The canonical-empty manifest's existing project directory references are read-only preflight inputs. Original historical manifests and fingerprints are unmodified.

The repeatable runner is run_candidate_tests.py. TEST-RESULT.json binds tested code hashes; CANDIDATE-RECEIPT.json binds the final migration-doc-only refinement. This is candidate validation, not production restore execution.

## Remaining boundaries

Code copying is not an all-or-nothing filesystem transaction. If an unrelated process changes Host memory while code restore runs, the operation detects the change and fails; it cannot promise the external writer made no change. No memory rollback is attempted. Successful scoped verification does not approve platform-memory reconciliation, release a separate memory gate, or prove all production runtime domains green.

Root must independently review/apply the exact frozen targets and coordinate this packet with the final Current contract candidate. No Portable/Live memory, real Current surface, real runtime source, Queue or historical evidence was changed here.
