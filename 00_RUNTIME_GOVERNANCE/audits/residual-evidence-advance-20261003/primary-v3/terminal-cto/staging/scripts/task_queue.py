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
_PART_SHA256 = {'part_01.py': 'a2baef23fd197493b0607a77c7f479c5d54774d7442efa3879e7d0eb23741ba3', 'part_02.py': '460957f22ef929c0fc0715f1bb18669c0b13c0271007cdde23be70903a0272c6', 'part_03.py': 'bdbbd60c9ccd2b10228b3c9f4877195a6946e258c4c81805cc9f74cb9b009c43', 'part_04.py': '02d56899491291922bf14d0b382da1fdf65c00c7c291548a443c13cc8810ae02', 'part_05.py': '2f130a32443a2848a9b431059829c29c51d08e2ad8dc8dd551c62b862c38d9c3', 'part_06.py': '51d67bd09ef96f2fec3dcbab9a43fc4b89f40e23ff8e9763874e035aca94761d', 'part_07.py': '42ca8f232f9cb482aadfb013a1c88d3502df5042d667085924f35950636100ce', 'part_08.py': '9105a796c615da07ecea1c9061b6a5cc6c84c5b879644bf6ce152d91ea48d023', 'part_09.py': 'cbd314b16cbccc72decfc59c8d9bbdaebf0404e954d027f08f059ee19a7d1508', 'part_10.py': 'ea423b1f5295fb622ad7458caf11870f1867592c795fa15697b5bb63b7b3309b', 'part_11.py': 'afe76ae2ff03dce94eddde8a973dc8989a6c26da21fabb086ad22bfb277a8b76', 'part_12.py': '74e6d6d5facb4e37281b34452102f68368f403cfd4aae44c75f5d72bbb0d6879', 'part_13.py': 'ba9b8b7987f69488e83f4660ae08a4ba974b72620d18504cc193ad562dd17042', 'part_14.py': 'd51f339ce6718007bef89163ce026e5d37b4fdf7270cab293ec63ada83ca1d10', 'part_15.py': '1ddfce6a02dd73ac3d18b71d6fb4f7749f439c5e4399644b65ff1c227802f7b1', 'part_16.py': '4b4bc94f3b352e497679a59ff5e535f1289f2f3f91716a06c735d82a3c7bd2ac', 'part_17.py': '6a5e0333b6976a25f2c392d98bfb8629a0e0850f10b12cf2e4fb27d4b310eff9'}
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
