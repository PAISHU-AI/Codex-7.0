#!/usr/bin/env python3
"""Compatibility entrypoint assembled from cohesive, hash-bound source parts.

The parts execute in this module namespace so existing imports, CLI behavior,
module-level patch points, and fail-closed transaction semantics remain stable.
The entrypoint hash transitively binds every part through the table below.
"""

import hashlib as _parts_hashlib
from pathlib import Path as _PartsPath

# Contract marker: TERMINAL_NOOP_TEMP_REMAINS
# Contract marker: finalize-terminal-noop-temps
# Contract marker: FINALIZATION_AUTHORIZATION_SCHEMA
_PARTS_ROOT = _PartsPath(__file__).with_name("apply_agent_evolution_promotion_parts")
_PART_SHA256 = {'part_01.py': 'd86280f1c2eb3a0b1cfd5e98dedc5ddce98dc88ea9c44d3c2268275aeb15ea96', 'part_02.py': '6c3a84fe94339db5dcb42e8be0c06577a34f16da7bbcef1464d833cfc9dfd34f', 'part_03.py': '60c557dfd90bf919bf38f99b853155fa8ec35401963a5217ca406c776af34445', 'part_04.py': 'bf91c4f6ae26238e63855124fcab86af09e333870b540115766d144fb951b7a8'}
for _part_name, _expected_sha256 in _PART_SHA256.items():
    _part_path = _PARTS_ROOT / _part_name
    if not _part_path.is_file() or _part_path.is_symlink():
        raise RuntimeError(f"missing or unsafe source part: {_part_path}")
    _part_bytes = _part_path.read_bytes()
    if _parts_hashlib.sha256(_part_bytes).hexdigest() != _expected_sha256:
        raise RuntimeError(f"source part hash mismatch: {_part_path}")
    _part_code = compile(_part_bytes, str(_part_path), "exec")
    exec(_part_code, globals(), globals())
del _expected_sha256, _part_bytes, _part_code, _part_name, _part_path
