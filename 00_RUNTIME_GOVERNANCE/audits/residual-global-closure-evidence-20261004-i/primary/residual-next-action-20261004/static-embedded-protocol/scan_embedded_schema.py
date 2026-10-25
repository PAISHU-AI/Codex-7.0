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
        assert isinstance(entries, dict) and entries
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
    out = D / 'scan-output'
    assert not out.exists()
    out.mkdir(mode=0o700)
    attempts = []
    accepted = []
    cursor = 0
    capped = False
    for index in range(64):
        offset = data.find(MAGIC, cursor)
        if offset < 0:
            break
        cursor = offset + len(MAGIC)
        row = {'frame_offset': offset}
        try:
            plain, end = decode_frame(data, offset)
            value = json.loads(plain)
            inventory = validate_exports(value)
            row.update({'accepted_PrecomputedExports': True, 'compressed_length': end - offset,
                        'compressed_sha256': SHA(data[offset:end]),
                        'complete_json_bytes': len(plain), 'complete_json_sha256': SHA(plain),
                        'map_counts': {k: len(v) for k, v in inventory.items()}})
            frame = out / ('frame-' + str(offset))
            frame.mkdir(mode=0o700)
            (frame / 'SCHEMA-INVENTORY.json').write_text(json.dumps(inventory, indent=2) + '\n')
            # Keep only public generated JSON schema. TypeScript/internal bodies are not saved.
            for name, text in value['json_schema'].items():
                path = frame / 'public-json-schema' / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(text.encode('utf-8'))
            row['retained_schema_root'] = str(frame / 'public-json-schema')
            accepted.append(dict(row))
            cursor = end
            del plain, value, inventory
        except Exception as error:
            row.update({'accepted_PrecomputedExports': False,
                        'rejected_error_type': type(error).__name__})
            # Rejected plaintext is never saved or inspected further.
        attempts.append(row)
    else:
        capped = data.find(MAGIC, cursor) >= 0
    assert B.stat() == before and SHA(B.read_bytes()) == EXPECTED
    result = {'schema': 'local-executable-static-embedded-protocol-v1',
              'binary_path': str(B), 'binary_sha256': EXPECTED,
              'binary_unchanged_before_after': True, 'frame_scan_limit': 64,
              'frame_attempts': attempts, 'scan_cap_reached': capped,
              'accepted_frames': accepted,
              'claim': 'Static embedded protocol directories only; no executed export branch or Host RPC callability proof.',
              'binary_to_official_commit': 'unknown', 'CLI_executions': 0,
              'RPC_or_account_or_Memory_body_access': False,
              'TypeScript_or_rejected_plaintext_retained': False,
              'Source_Live_Current_Queue_Memory_writes': 0}
    receipt = out / 'STATIC-EMBEDDED-PROTOCOL-RECEIPT.json'
    receipt.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'receipt': str(receipt), 'sha256': SHA(receipt.read_bytes()),
                      'accepted_frames': len(accepted), 'attempted_frames': len(attempts)}))

if __name__ == '__main__':
    main()
