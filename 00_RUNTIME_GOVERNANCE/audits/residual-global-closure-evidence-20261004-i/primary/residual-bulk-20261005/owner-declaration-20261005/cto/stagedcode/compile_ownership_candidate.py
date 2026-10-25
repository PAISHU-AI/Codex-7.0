"""Compile a staged preview only; never writes governed Source or Current."""
import argparse
import datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

STAGED = Path(__file__).resolve().parent
PROJECT = next(p for p in STAGED.parents if (p / 'scripts/rights_source_selection.py').is_file())
sys.path.insert(0, str(PROJECT / 'scripts'))
sys.path.insert(0, str(STAGED))
import rights_source_selection as source
import skill_ownership_declarations as ownership


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def compile_candidate(cco_path, expected_cco_hash):
    raw = source.read(cco_path, PROJECT)
    source.need(source.sha(raw) == expected_cco_hash, 'cco_candidate_drift')
    cco = source.decode(raw)
    review_path = PROJECT / source.REVIEW
    review_raw = source.read(review_path, PROJECT)
    source.need(source.sha(review_raw) == cco['source_review_pre_sha256'], 'ownership_prestate_drift')
    review = source.decode(review_raw)
    source.need(len(review['records']) == review['record_count'] == 338, 'ownership_record_count')
    for row in cco['ownership_reviews']:
        evidence = row['ownership_evidence']
        if 'source_absence_review_sha256' in evidence:
            evidence['source_absence_review_receipt_sha256'] = evidence.pop('source_absence_review_sha256')
        evidence['source_absence_review_inline_sha256'] = source.sha(source.packed(evidence['source_absence_review_inline']))
    packet = {
        'schema_version': 'paishu/skill-ownership-declarations-v1',
        'baseline_review_sha256': source.sha(review_raw),
        'baseline_records_sha256': source.sha(source.packed(review['records'])),
        'declaration_receipt': cco['declaration_receipt'],
        'ownership_reviews': cco['ownership_reviews'],
        'mutation_authority': False,
    }
    destination = STAGED.parent / 'candidate/00_RUNTIME_GOVERNANCE/manifests'
    packet_path = destination / 'skill-ownership-declarations.json'
    write_json(packet_path, packet)
    fields = ownership.load_ownership(PROJECT, packet_path)
    source.need(len(fields) == cco['eligible_material_count'], 'ownership_candidate_count')
    for row in review['records']:
        row.update(fields.get(row['name'], {}))
    review['generated_at'] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    write_json(destination / 'skill-source-review.json', review)
    spec = importlib.util.spec_from_file_location('candidate_generator', STAGED / 'generate_skill_source_review.py')
    generator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(generator)
    generator.OUT = destination
    generator.build_records = lambda: review['records']
    generator.parse_args = lambda: argparse.Namespace(check=False, internal_current_selection=None, internal_current_selection_sha256=None)
    generator.main()
    summary = {'schema': 'cto/staged-ownership-preview-v1', 'record_count': 338, 'declared_owner_count': len(fields), 'source_write_count': 0, 'cco_sha256': expected_cco_hash, 'candidate_packet_sha256': source.sha(packet_path.read_bytes()), 'candidate_review_sha256': source.sha((destination / 'skill-source-review.json').read_bytes()), 'side_effect': 'staged CTO candidate files only'}
    write_json(STAGED.parent / 'CANDIDATE-SUMMARY.json', summary)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cco-path', type=Path, required=True)
    parser.add_argument('--cco-sha256', required=True)
    args = parser.parse_args()
    compile_candidate(args.cco_path, args.cco_sha256)
