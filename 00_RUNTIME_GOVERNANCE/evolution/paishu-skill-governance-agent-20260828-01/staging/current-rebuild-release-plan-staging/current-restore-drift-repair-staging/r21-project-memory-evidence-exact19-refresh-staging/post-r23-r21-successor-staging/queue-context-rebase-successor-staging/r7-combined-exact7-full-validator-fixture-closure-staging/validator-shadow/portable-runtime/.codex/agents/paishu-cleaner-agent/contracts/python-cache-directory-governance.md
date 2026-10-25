# Python Cache Directory Governance Candidate v1

This candidate does not relabel Python caches as P0. A cache may move from P3 to P1 only when every entry is a plain, single-link `.pyc`, every filename has a supported interpreter cache tag or an explicit regeneration proof, and every `.pyc` has a hash-bound direct source or explicit proof. Unknown entries fail closed.

Approval is exact per item: item ID, target path, plan SHA-256 and one non-replayed receipt ID. A list or batch approval conveys no privilege. Mutation additionally requires explicit host/platform authority.

The directory transaction is: validate current tree and closed state; rename to a random quarantine name in the same parent; verify root inode and complete content-bound tree fingerprint; recursively unlink only the verified quarantine tree. Drift restores the original name. A restore conflict preserves quarantine and reports `blocked`. A partial unlink failure preserves the remaining quarantine tree and a complete blocked receipt. Symlinks, hardlinks, special files, open entries, unknown tags and unknown `.pyc` names block.

The candidate is fixture-only and has no authority to mutate the fourteen real targets.
