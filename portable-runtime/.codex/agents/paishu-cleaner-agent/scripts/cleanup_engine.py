#!/usr/bin/env python3
"""Compatibility entrypoint assembled from cohesive, hash-bound source parts.

The parts execute in this module namespace so existing imports, CLI behavior,
module-level patch points, and fail-closed transaction semantics remain stable.
The entrypoint hash transitively binds every part through the table below.
"""

import hashlib as _parts_hashlib
from pathlib import Path as _PartsPath


_PARTS_ROOT = _PartsPath(__file__).with_name("cleanup_engine_parts")
_PART_SHA256 = {'part_01.py': 'a580c7abd05f5cc0067aa3c6f4d5af2702ea1969c9044d221ca2c72848c1d86b', 'part_02.py': '07dbf3fd8e2d666d29cef0d6951eea7c191556138dc20f346663b12d3e1f7267', 'part_03.py': 'e9eecd8e9f0a7d0e1c45a50238a08228c36fbd47b907e4726d45ab8ce1658dd5', 'part_04.py': '3f4a288252aa6a0a1d1dbb4c92a13617269fe0bc90d409c0e35c9db087b50cd6', 'part_05.py': '70887fe5ff25dae122e0bff3be1506d654be4f68c4f287b787e4e79dfb5dd70c', 'part_06.py': 'ffd48ae2a58d773b8f52cfd279eb71bf5ffaf91d31b4487887feac82a6f54827'}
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
