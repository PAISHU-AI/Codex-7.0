#!/usr/bin/env python3
"""Compatibility entrypoint assembled from cohesive, hash-bound source parts.

The parts execute in this module namespace so existing imports, CLI behavior,
module-level patch points, and fail-closed transaction semantics remain stable.
The entrypoint hash transitively binds every part through the table below.
"""

import hashlib as _parts_hashlib
from pathlib import Path as _PartsPath

# Contract marker: validate-catalog
# Contract marker: validate-queue
# Contract marker: enqueue-findings
# Contract marker: expected-revision
_PARTS_ROOT = _PartsPath(__file__).with_name("task_queue_parts")
_PART_SHA256 = {'part_01.py': 'a2baef23fd197493b0607a77c7f479c5d54774d7442efa3879e7d0eb23741ba3', 'part_02.py': '460957f22ef929c0fc0715f1bb18669c0b13c0271007cdde23be70903a0272c6', 'part_03.py': 'bdbbd60c9ccd2b10228b3c9f4877195a6946e258c4c81805cc9f74cb9b009c43', 'part_04.py': '02d56899491291922bf14d0b382da1fdf65c00c7c291548a443c13cc8810ae02', 'part_05.py': '2af0ae7c92ba1bbc806a441fe6f3e984a19cfa909be35dcffd3a6cd4e310fadd', 'part_06.py': '51d67bd09ef96f2fec3dcbab9a43fc4b89f40e23ff8e9763874e035aca94761d', 'part_07.py': 'ebfa6aecf3bd094565b7874b5b344efc00a27f05d02dacd22762f155454c8f1d', 'part_08.py': '5e4c25f9f6980e3c1c8152918686acd8001d1ca44d2bc27275935d31d3add236', 'part_09.py': '0a63bcac3894de60ec39727a594dbb2b67e61bb5be235e2509abba77c4e6d5e0', 'part_10.py': 'c640f52bc7c60db1c6407b59d0799805f6c7b6c191ac6b237aa13e5b75183669', 'part_11.py': '43532ffdbc9bcdcfd6ce970c6cf2f379db193e06f3e1c611921ab2e1f2ded6c4', 'part_12.py': 'd63138da2d836d5430530170dd65a7967ac2b4a39be2adf20acc1582a669e709', 'part_13.py': 'ba9b8b7987f69488e83f4660ae08a4ba974b72620d18504cc193ad562dd17042', 'part_14.py': 'd51f339ce6718007bef89163ce026e5d37b4fdf7270cab293ec63ada83ca1d10', 'part_15.py': '3dd18b3f701ab4337e72b8636ce5e30ae47ad1cc3f0ae87a5826e8a4c54c5b9b', 'part_16.py': '5691891e2b417b3968470dc7b9fffbb15dae7bb078823f63844c556271172553'}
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
