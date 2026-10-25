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
_PART_SHA256 = {'part_01.py': 'a2baef23fd197493b0607a77c7f479c5d54774d7442efa3879e7d0eb23741ba3', 'part_02.py': '460957f22ef929c0fc0715f1bb18669c0b13c0271007cdde23be70903a0272c6', 'part_03.py': 'bdbbd60c9ccd2b10228b3c9f4877195a6946e258c4c81805cc9f74cb9b009c43', 'part_04.py': '02d56899491291922bf14d0b382da1fdf65c00c7c291548a443c13cc8810ae02', 'part_05.py': '2f130a32443a2848a9b431059829c29c51d08e2ad8dc8dd551c62b862c38d9c3', 'part_06.py': '51d67bd09ef96f2fec3dcbab9a43fc4b89f40e23ff8e9763874e035aca94761d', 'part_07.py': '42ca8f232f9cb482aadfb013a1c88d3502df5042d667085924f35950636100ce', 'part_08.py': '855e779bad515d82b48e8550c49c881917df607ac4c625bbedae9d90dd4aae14', 'part_09.py': 'e2fd1dc492108ebffde8219cf3ae5a77329d857100b53e77e6fbba0d2f5f5130', 'part_10.py': 'df5bd14cedc45e518b1fa2f03e15cd5de848c6001396cb29b6c0f7e13835ed08', 'part_11.py': '3b8fb53e6da6ff643b4ce401fbfff2c207ac8a09a4d973332f1b4735d057f798', 'part_12.py': '74e6d6d5facb4e37281b34452102f68368f403cfd4aae44c75f5d72bbb0d6879', 'part_13.py': 'ba9b8b7987f69488e83f4660ae08a4ba974b72620d18504cc193ad562dd17042', 'part_14.py': 'd51f339ce6718007bef89163ce026e5d37b4fdf7270cab293ec63ada83ca1d10', 'part_15.py': '1ddfce6a02dd73ac3d18b71d6fb4f7749f439c5e4399644b65ff1c227802f7b1', 'part_16.py': '4b4bc94f3b352e497679a59ff5e535f1289f2f3f91716a06c735d82a3c7bd2ac', 'part_17.py': 'a1ee52c49557b564eccb2b30340da36c1f5444ed37855dcf35899f63536908d5'}
for _part_name, _expected_sha256 in _PART_SHA256.items():
    _part_path = _PARTS_ROOT / _part_name
    if not _part_path.is_file() or _part_path.is_symlink():
        raise RuntimeError(f"missing or unsafe source part: {_part_path}")
    _part_bytes = _part_path.read_bytes()
    if _parts_hashlib.sha256(_part_bytes).hexdigest() != _expected_sha256:
        raise RuntimeError(f"source part hash mismatch: {_part_path}")
    _part_code = compile(_part_bytes, str(_part_path), "exec")
    if _part_name == 'part_17.py':
        _postbuild_original_name = __name__
        # Load all V8 definitions before either import bootstrap or CLI main.
        if __name__ == '__main__':
            globals()['__name__'] = '_paishu_deferred_cli_main'
        try:
            exec(_part_code, globals(), globals())
        finally:
            globals()['__name__'] = _postbuild_original_name
        _POSTBUILD_MODULE_SHA256 = {'postbuild_resume.py': '540660719ea20a1c6a03bb1364ef820716f81ab0f4d39354c89a019e17ca08bd', 'postbuild_resume_bridge.py': '4551dd99a8bb71b9d3b0bbcda7549e291ce7c9f08cce9875d159a3a7ac6216a4', 'postbuild_resume_cli.py': '808db497037a0f2049fa685716715306c78f8a69b916dd8973fbcd42e59773b0', 'postbuild_terminal_partial.py': 'ed485a3ced9389be19929a051cbe2cb7f2e4a891040f26be9aa1b92e6aff9378'}
        import sys as _postbuild_sys
        for _postbuild_module_name, _postbuild_expected in _POSTBUILD_MODULE_SHA256.items():
            _postbuild_path = _PartsPath(__file__).with_name(_postbuild_module_name)
            if (_postbuild_path.is_symlink() or not _postbuild_path.is_file()
                    or _parts_hashlib.sha256(_postbuild_path.read_bytes()).hexdigest() != _postbuild_expected):
                raise RuntimeError('postbuild source module hash drift: ' + _postbuild_module_name)
        _postbuild_sys.path.insert(0, str(_PartsPath(__file__).resolve().parent))
        from postbuild_resume_cli import bootstrap as _postbuild_bootstrap
        for _postbuild_module_name in _POSTBUILD_MODULE_SHA256:
            _postbuild_loaded = _postbuild_sys.modules.get(_postbuild_module_name[:-3])
            if (_postbuild_loaded is None or _PartsPath(_postbuild_loaded.__file__).resolve()
                    != _PartsPath(__file__).with_name(_postbuild_module_name).resolve()):
                raise RuntimeError('postbuild imported module path drift')
        _postbuild_runtime = _postbuild_sys.modules.get(__name__)
        if _postbuild_runtime is None:
            # Preserve existing importlib callers that omit sys.modules registration.
            from types import SimpleNamespace as _postbuild_namespace
            _postbuild_runtime = _postbuild_namespace(**globals())
            _postbuild_bootstrap(_postbuild_runtime)
            for _postbuild_binding in ('load_queue', 'handler_argv', 'validate_queue_data',
                                       'current_profile_exit_gate', 'atomic_write', 'V8_ROOT_PROFILE_CONTEXT',
                                       'POSTBUILD_NATIVE_BRIDGE'):
                if hasattr(_postbuild_runtime, _postbuild_binding):
                    globals()[_postbuild_binding] = getattr(_postbuild_runtime, _postbuild_binding)
        else:
            _postbuild_bootstrap(_postbuild_runtime)
        from postbuild_terminal_partial import install_write_barrier as _postbuild_terminal_barrier
        _postbuild_terminal_barrier(_postbuild_runtime)
        # Unregistered importlib callers execute parts in this globals namespace.
        globals()['atomic_write'] = _postbuild_runtime.atomic_write
        if __name__ == '__main__':
            raise SystemExit(main())
    else:
        exec(_part_code, globals(), globals())
del _expected_sha256, _part_bytes, _part_code, _part_name, _part_path
