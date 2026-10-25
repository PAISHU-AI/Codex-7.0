"""Read public executable data; accept only exact PrecomputedExports schema frames."""
from compression import zstd
import hashlib
import json
import time
from pathlib import Path, PurePosixPath

D = Path(__file__).resolve().parent
B = Path('/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex')
EXPECTED = '6b582e8813ce7e8ed4c52814ee5cf230dba647bf2292df747a4003f2657ef201'
LIMIT = 16 * 1024 * 1024
MAGIC = b'\x28\xb5\x2f\xfd'
SHA = lambda data: hashlib.sha256(data).hexdigest()

def decode_frame(data, offset):
    decoder = zstd.ZstdDecompressor(options={zstd.DecompressionParameter.window_log_max: 24})
    pos = offset
    output = bytearray()
    started = time.monotonic()
    while not decoder.eof:
        if time.monotonic() - started > 3:
            raise ValueError('frame_time_bound')
        if decoder.needs_input:
            assert pos - offset < LIMIT, 'compressed_input_bound'
            chunk = data[pos:min(pos + 65536, offset + LIMIT)]
            assert chunk, 'incomplete_frame'
            pos += len(chunk)
        else:
            chunk = b''
        output.extend(decoder.decompress(chunk, min(65536, LIMIT + 1 - len(output))))
        assert len(output) <= LIMIT, 'decompressed_output_bound'
    end = pos - len(decoder.unused_data)
    return bytes(output), end

def validate_exports(value):
    assert isinstance(value, dict) and set(value) == {'typescript', 'json_schema', 'internal_json_schema'}
    inventory = {}
    json_count = 0
    for group, entries in value.items():
        assert isinstance(entries, dict)
        assert entries or group == 'internal_json_schema'
        inventory[group] = []
        for name, text in sorted(entries.items()):
            assert isinstance(name, str) and isinstance(text, str)
            path = PurePosixPath(name)
            assert not path.is_absolute() and all(x not in ('', '.', '..') for x in path.parts)
            assert '\\' not in name and '\x00' not in name
            raw = text.encode('utf-8')
            if group != 'typescript':
                assert path.suffix == '.json'
                schema = json.loads(text)
                assert isinstance(schema, dict)
                assert any(x in schema for x in ['$schema', '$ref', 'definitions', '$defs', 'type', 'anyOf', 'oneOf'])
                json_count += 1
                assert json_count <= 1000
            inventory[group].append({'path': name, 'bytes': len(raw), 'sha256': SHA(raw)})
    return inventory

def main():
    assert not B.is_symlink() and B.is_file()
    before = B.stat()
    data = B.read_bytes()
    assert SHA(data) == EXPECTED and B.stat() == before
    offset = 183714524
    plain, end = decode_frame(data, offset)
    value = json.loads(plain)
    inventory = validate_exports(value)
    assert set(value) == {'typescript', 'json_schema', 'internal_json_schema'}
    assert value['internal_json_schema'] == {}
    out = D / 'second-frame-v2-output'
    assert not out.exists()
    out.mkdir(mode=0o700)
    for name, text in value['json_schema'].items():
        path = out / 'public-json-schema' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode('utf-8'))
    (out / 'SCHEMA-INVENTORY.json').write_text(json.dumps(inventory, indent=2) + '\n')
    assert B.stat() == before and SHA(B.read_bytes()) == EXPECTED
    result = {'schema': 'local-executable-static-second-frame-v2',
              'binary_path': str(B), 'binary_sha256': EXPECTED,
              'binary_unchanged_before_after': True, 'only_frame_offset': offset,
              'compressed_length': end-offset, 'compressed_sha256': SHA(data[offset:end]),
              'complete_json_bytes': len(plain), 'complete_json_sha256': SHA(plain),
              'map_counts': {k: len(v) for k, v in inventory.items()},
              'v1_failure_preserved': True, 'first_frame_or_v1_receipt_changed': False,
              'guard_change': 'Allow only internal_json_schema empty dictionary; required publicJSON/TS remain nonempty.',
              'claim': 'Current binary static embedded protocol only; not active export branch, Host RPC, account or backend proof.',
              'CLI_RPC_or_Memory_body_access': False, 'TS_or_plaintext_retained': False,
              'Source_Live_Current_Queue_Memory_writes': 0}
    f=out/'SECOND-FRAME-v2-RECEIPT.json'
    f.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'receipt':str(f),'sha256':SHA(f.read_bytes()),'public_json_count':len(inventory['json_schema'])}))

if __name__ == '__main__':
    main()
