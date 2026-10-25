# Compensation / Rollback Boundary

No retained rollback line is created. A later approved Portable-first promotion must capture same-transaction preimages for exactly the three bound canonical targets before its first write. On any write, hash, or test failure it must restore only those preimages, refuse to overwrite third-party drift, and report `COMPENSATION_BLOCKED` if exact restoration is unsafe.

After verified promotion, temporary preimages must be deleted. Any later regression creates a forward-fix candidate. This candidate authorizes no compensation, promotion, Live mirror, Current rebuild, Queue write, deletion, cleanup, or provider action.
