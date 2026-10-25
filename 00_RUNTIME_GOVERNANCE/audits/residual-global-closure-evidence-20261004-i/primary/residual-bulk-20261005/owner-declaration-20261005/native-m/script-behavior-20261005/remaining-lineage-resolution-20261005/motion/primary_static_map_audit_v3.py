"""Static Source Map v3 observation only; never execute JavaScript."""
from pathlib import Path
import base64
import hashlib
import json
import re
import tarfile

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
D = Path(__file__).resolve().parent
E = D.parent.parent / 'remaining-evidence-expansion-20261005' / 'cco' / 'public'
LOCAL = P / 'portable-runtime/.codex/skills/paishu-ppt-skill-main/assets/motion.min.js'
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(LOCAL.read_bytes()) == '45615c1e7639fb9828942d0689c897e745690b0f6df13022223c9409fc01557c'
assert sha((D / 'local-bundle-source.map').read_bytes()) == 'f2a1928829c22b96c2a752ab4b9a06c6d628b0f4d7643b54d6c3ffbc22cf9f1f'
sm = json.loads((D / 'local-bundle-source.map').read_text())
assert sm['version'] == 3 and len(sm['sources']) == len(sm['sourcesContent']) == 186
assert len(sm['names']) == 0
text = LOCAL.read_text()
assert text.startswith(sm['sourcesContent'][0])
assert 'sourceMappingURL=/sm/d5d4bfa5a3f292edc74ce2b856e25f03ebbfa4c4c22aa37e3f75ca1dabe374b0.map' in text

def units(line):
    return line.encode('utf-16-le')

generated = [units(x) for x in text.split('\n')]
original = [[units(x) for x in c.split('\n')] for c in sm['sourcesContent']]
alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'

def vlq(segment):
    values, value, shift = [], 0, 0
    for c in segment:
        digit = alphabet.index(c)
        value |= (digit & 31) << shift
        if digit & 32:
            shift += 5
            assert shift <= 35
        else:
            values.append(-(value >> 1) if value & 1 else value >> 1)
            value, shift = 0, 0
    assert shift == 0
    return values

segments = []
source_index = source_line = source_column = 0
for line_no, line in enumerate(sm['mappings'].split(';')):
    column = 0
    for raw in filter(None, line.split(',')):
        values = vlq(raw)
        assert len(values) in (1, 4)
        column += values[0]
        assert line_no < len(generated) and 0 <= column <= len(generated[line_no]) // 2
        row = {'generated_line0': line_no, 'generated_column_utf16': column, 'mapped': len(values) == 4}
        if len(values) == 4:
            source_index += values[1]
            source_line += values[2]
            source_column += values[3]
            assert 0 <= source_index < 186
            assert 0 <= source_line < len(original[source_index])
            assert 0 <= source_column <= len(original[source_index][source_line]) // 2
            row.update(source_index=source_index, original_line0=source_line, original_column_utf16=source_column)
        segments.append(row)

token = re.compile(r'[A-Za-z_$][A-Za-z0-9_$]*|\d+(?:\.\d+)?|[^\s]', re.ASCII)
exact_token_checks = exact_tokens_equal = 0
module_stats = {i: {'mapping_points': 0, 'generated_intervals_utf16': 0} for i in range(186)}
intervals = []
for index, row in enumerate(segments):
    line = row['generated_line0']
    start = row['generated_column_utf16']
    end = (segments[index + 1]['generated_column_utf16']
           if index + 1 < len(segments) and segments[index + 1]['generated_line0'] == line
           else len(generated[line]) // 2)
    assert end >= start
    if row['mapped']:
        st = module_stats[row['source_index']]
        st['mapping_points'] += 1
        st['generated_intervals_utf16'] += end - start
        g = generated[line][start * 2:].decode('utf-16-le', errors='replace')
        o = original[row['source_index']][row['original_line0']][row['original_column_utf16'] * 2:].decode('utf-16-le', errors='replace')
        a, b = token.match(g), token.match(o)
        if a and b:
            exact_token_checks += 1
            exact_tokens_equal += a.group() == b.group()
    intervals.append({**row, 'generated_end_column_utf16': end,
                      'generated_slice_sha256': sha(generated[line][start * 2:end * 2])})

packages = {}
for name, registry, archive in [
    ('motion', E / 'motion-11.11.17.json', E / 'motion-11.11.17.tgz'),
    ('framer-motion', D / 'framer-motion-11.11.17.json', D / 'framer-motion-11.11.17.tgz'),
]:
    meta = json.loads(registry.read_text())
    data = archive.read_bytes()
    actual = 'sha512-' + base64.b64encode(hashlib.sha512(data).digest()).decode()
    assert actual == meta['dist']['integrity']
    packages[name] = {'registry_sha256': sha(registry.read_bytes()), 'tarball_sha256': sha(data),
                      'integrity_match': True, 'version': meta['version'], 'gitHead': meta.get('gitHead'),
                      'dependencies': meta.get('dependencies', {}), 'peer_dependencies': meta.get('peerDependencies', {})}

modules = []
with tarfile.open(E / 'motion-11.11.17.tgz', 'r:gz') as motion, tarfile.open(D / 'framer-motion-11.11.17.tgz', 'r:gz') as framer:
    licenses = {}
    for name, archive in [('motion', motion), ('framer-motion', framer)]:
        member = next(m.name for m in archive.getmembers() if m.name in ['package/LICENSE', 'package/LICENSE.md'])
        licenses[name] = archive.extractfile(member).read()
        packages[name]['license_member'] = member
        packages[name]['license_sha256'] = sha(licenses[name])
        packages[name]['NOTICE_members'] = [m.name for m in archive.getmembers() if Path(m.name).name.upper().startswith('NOTICE')]
    for i, path in enumerate(sm['sources'][1:], 1):
        prefix = '/npm/motion@11.11.17/dist/es/framer-motion/'
        assert path.startswith(prefix)
        suffix = path[len(prefix):]
        fm_member = 'package/' + suffix
        motion_member = 'package/dist/es/framer-motion/' + suffix
        content = sm['sourcesContent'][i].encode()
        assert content == framer.extractfile(fm_member).read() == motion.extractfile(motion_member).read()
        modules.append({'source_index': i, 'source_map_path': path, 'sources_content_sha256': sha(content),
                        'framer_member': fm_member, 'motion_member': motion_member, 'byte_identical_in_both_packages': True,
                        **module_stats[i]})
    assert len(modules) == 185
    # Preserve each package's distinct original LICENSE, including formatting.
    assert all(b'Permission is hereby granted' in b for b in licenses.values())

out = {'schema': 'paishu/primary-static-bundle-map-v1', 'local_bundle_sha256': sha(LOCAL.read_bytes()),
       'map_sha256': sha((D / 'local-bundle-source.map').read_bytes()), 'map_file': sm['file'],
       'same_local_source_mapping_url': True, 'literal_header_match': True,
       'mapped_module_count': 185, 'exact_module_bytes_in_both_fixed_packages': True,
       'VLQ_segments_valid': len(segments), 'generated_position_bounds_valid': True,
       'original_position_bounds_valid': True, 'matching_start_tokens': exact_tokens_equal,
       'token_comparisons': exact_token_checks, 'modules': modules, 'packages': packages,
       'mapped_generated_utf16_units': sum(s['generated_intervals_utf16'] for s in module_stats.values()),
       'scope': '185 Framer source modules plus literal jsDelivr header. Mapping positions/tokens checked against actual local bundle; minification not independently reproduced.',
       'unverified': ['Unmapped/minifier-generated glue and export scaffolding are not independently rebuilt.',
                      'Declared dependency/peer versions do not establish embedded modules absent from the map.',
                      'This map is not whole wrapper/asset/public redistribution permission.'],
       'vendor_JS_executed': False, 'dependencies_installed': False, 'runtime_mutation': False}
for name, value in [('PRIMARY-STATIC-MODULE-MAP.json', out), ('PRIMARY-VLQ-GENERATED-RANGES.json', intervals)]:
    target = D / name
    assert not target.exists()
    target.write_text(json.dumps(value, indent=2) + '\n')
print(json.dumps({'modules': len(modules), 'segments': len(segments), 'matching_tokens': exact_tokens_equal,
                  'token_checks': exact_token_checks, 'map_receipt_sha256': sha((D / 'PRIMARY-STATIC-MODULE-MAP.json').read_bytes())}))
