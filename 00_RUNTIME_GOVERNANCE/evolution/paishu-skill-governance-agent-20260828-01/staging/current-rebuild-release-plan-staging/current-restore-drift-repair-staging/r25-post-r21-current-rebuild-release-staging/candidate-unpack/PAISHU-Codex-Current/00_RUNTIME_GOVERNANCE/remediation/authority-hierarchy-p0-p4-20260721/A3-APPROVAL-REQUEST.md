# Exact A3 Approval Request

schema_version: paishu-ceo-agent/a3-approval-request-v1
mutation_authority: false
queue_id: queue-cd120f45851f4501f853e46e
queue_revision: 98
catalog_sha256: df004b45f62b6d178736e3bc7fa8f41519fefc2639cb4c5736902ab392438208
plan_digest: 0ff61f5a53ba59b54f5fb9984d15f55e61644a4040560d355f184f6ea774d857
target_bindings_digest: c06d8a798761158216d694d5a633bd4d3d20d82544b79803edc01c51f0ccb0af
phase_slice_bindings_digest: c3d65c6c0b245ee9a8b835c1e7a2f45830d1efd4bda67ffcca2eede83d2a9589
candidate_manifest_sha256: e1810f08e0247fd4a15f5985e49e041a34df1a6abf4021ce42a95f7316513b2d
queue_engine_sha256: eb064634a873dad2bbeb3526ec922d1839ad1b1cf7c67f2d4f06c04ac42d4247

## Requested authority

Approve only the exact 69-target A3 project/Canonical-Portable post-images declared by the refreshed candidate manifest: 44 targets for `G02-AUTHORITY-HIERARCHY-CONTRACT-DRIFT` and 25 targets for `G12-CLEANER-P0-P4-SCHEMA-MIGRATION`.

This approval does not authorize G09 evidence mutation, managed-memory promotion or mirroring, Live synchronization, Current rebuild/replacement, fresh-session verification, package cleanup/deletion, provider action, permission changes, or any target absent from the manifest. Platform workspace-write permission remains an independent gate before claim.

Suggested exact reply:

`批准 queue-cd120f45851f4501f853e46e rev98 的 A3：plan 0ff61f5a53ba59b54f5fb9984d15f55e61644a4040560d355f184f6ea774d857，targets c06d8a798761158216d694d5a633bd4d3d20d82544b79803edc01c51f0ccb0af，slices c3d65c6c0b245ee9a8b835c1e7a2f45830d1efd4bda67ffcca2eede83d2a9589，manifest e1810f08e0247fd4a15f5985e49e041a34df1a6abf4021ce42a95f7316513b2d，仅授权该 69 个 A3 目标。`
