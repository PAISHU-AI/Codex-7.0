# Source wave 1 candidate

Exactly two proposed source targets, recorded in FROZEN-SCOPE.json and CANDIDATE-MANIFEST.json. changes.patch contains the complete diff. No source apply performed.

restore_on_new_mac.sh: update precisely the two workspace_contract_drift checks (one replacement each) to the independently accepted current_package_contract.py hash c21292bbb3d8123966b65598048ac2190176942cafebb077a81e1e20c4a928ef. Preserve the historical package-transform hash and every other byte. Existing seven restore tests pass with isolated temporary HOME directories. A test-only PROJECT_ROOT override allows the staged script to read the real project context; this override is absent from the deliverable script. Both production hash-check statements are also executed against isolated copies of actual contract bytes; each rejects one-byte drift. The dry-run temporary capture behavior is unchanged and is not claimed to be zero-write globally.

Existing test_knowledge_governance.py: append the four accepted pruning tests in a discovery-compatible KnowledgeScanPruning class. The original 17-test class is AST-identical. Candidate test module plus the independently approved knowledge script candidate passes all 21 discovered tests. Against baseline knowledge script the same module yields 18 pass / 3 failures. test-support/ contains execution-only copies, not additional source targets. The knowledge script and AGENT_RUNTIME source promotion are owned by the parent integration wave.

VALIDATION.json confirms both source prehashes remain unchanged. Parent must recheck them before exact application. No task_queue, evolution, promoter or validator thresholds were changed.
