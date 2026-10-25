"""Exact reviewed Markdown user declarations; separate from Skill ownership v1/v2."""
from pathlib import Path, PurePosixPath
import unicodedata
import rights_source_selection as source
from skill_ownership_declarations import checked_declaration

SUPPLEMENT = '00_RUNTIME_GOVERNANCE/manifests/skill-material-ownership-supplement.json'
SCHEMA = 'paishu/skill-material-ownership-supplement-v1'
REVIEW_SHA = 'a6c4aee66be88b4a97e8f3574dde1b80da3178ad7eb4b6eb6bbf4ef608bf821f'
DECLARATION_SHA = '7c1f166dcacf2c1c0fd61c312afeb85eb74ae016a19562ece2bbce418a943a5c'
MEMBER_PATH = 'portable-runtime/.codex/skills/04-backend-design/references/service-boundaries.md'
MATERIAL_SHA = 'becf3e695e0c05dda599fbe9c14ddcc0ac839a93ae3550587197aaa6b25ff1f1'
PACKET_FIELDS = {'schema_version', 'declaration_receipt', 'review_receipt', 'members', 'excluded_scope', 'mutation_authority'}
ROW_FIELDS = {'path', 'canonical_sha256', 'rights_holder', 'ownership_basis', 'origin_basis', 'independent_historical_authorship', 'third_party_rights_granted', 'license_selected', 'whole_package_rights_closed', 'redistribution_grant_created', 'public_customer_colleague_redistribution_accepted'}
EXCLUDED = ['SKILL.md', 'licenses-and-NOTICE', 'generated-notes', 'code-media-data-dependencies', 'held-material', 'unreviewed-members']
DECISIONS = {'rights_holder': 'PAISHU', 'ownership_basis': 'user_declaration', 'origin_basis': 'current_direct_user_declaration', 'independent_historical_authorship': False, 'third_party_rights_granted': False, 'license_selected': '', 'whole_package_rights_closed': False, 'redistribution_grant_created': False, 'public_customer_colleague_redistribution_accepted': False}

def _receipt(receipt, expected_hash, label):
    source.exact(receipt, {'raw_utf8', 'raw_sha256', 'payload'})
    source.need(isinstance(receipt['raw_utf8'], str), 'supplement_' + label + '_raw')
    raw = receipt['raw_utf8'].encode('utf-8')
    source.need(source.sha(raw) == receipt['raw_sha256'] == expected_hash, 'supplement_' + label + '_binding')
    source.need(source.decode(raw) == receipt['payload'], 'supplement_' + label + '_payload')
    return receipt['payload']

def _evidence(packet):
    source.exact(packet, PACKET_FIELDS)
    source.need(packet['schema_version'] == SCHEMA and packet['mutation_authority'] is False, 'supplement_schema')
    source.need(packet['excluded_scope'] == EXCLUDED, 'supplement_exclusions')
    _receipt(packet['declaration_receipt'], DECLARATION_SHA, 'declaration')
    source.need(checked_declaration(packet['declaration_receipt']) == DECLARATION_SHA, 'supplement_direct_declaration')
    review = _receipt(packet['review_receipt'], REVIEW_SHA, 'review')
    source.need(review.get('schema') == 'paishu/root-exact-markdown-material-ownership-acceptance-v1', 'supplement_review_schema')
    source.need(review['canonical_relative_path'] == MEMBER_PATH and review['material_sha256'] == MATERIAL_SHA and review['full_text_read'] is True and review['applicable_standing_declaration'] == DECLARATION_SHA, 'supplement_review_scope')
    source.need(review['rights_holder'] == 'PAISHU' and review['ownership_basis'] == 'user_declaration' and review['ownership_review_status'] == 'reviewed_user_declaration' and all(review[k] is False for k in ('independent_historical_authorship', 'historical_intake_independently_verified', 'third_party_rights_granted', 'license_conversion', 'public_distribution_accepted')), 'supplement_review_decision')
    rows = packet['members']
    source.need(isinstance(rows, list) and len(rows) == 1, 'supplement_exact_member_count')
    row = rows[0]
    source.exact(row, ROW_FIELDS)
    relative = row['path']
    source.need(isinstance(relative, str) and relative == unicodedata.normalize('NFC', relative), 'supplement_path')
    p = PurePosixPath(relative)
    source.need(not p.is_absolute() and '..' not in p.parts and str(p) == relative and '\\' not in relative, 'supplement_path')
    source.need(relative == MEMBER_PATH and p.suffix == '.md' and p.name != 'SKILL.md', 'supplement_forbidden_or_unreviewed_member')
    source.need(row['canonical_sha256'] == review['material_sha256'] == MATERIAL_SHA, 'supplement_material_binding')
    source.need(all(row[k] == v and type(row[k]) is type(v) for k, v in DECISIONS.items()), 'supplement_rights_or_license_upgrade')
    return row

def _text(project, row, digest_field):
    data = source.read(Path(project) / row['path'], Path(project))
    source.need(source.sha(data) == row[digest_field], 'supplement_material_drift')
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError as exc:
        raise ValueError('rights_supplement_non_utf8') from exc
    source.need(bool(text.strip()) and '\x00' not in text, 'supplement_non_text')
    return data

def load_supplement(project, packet_path=None):
    project = Path(project)
    path = Path(packet_path) if packet_path is not None else project / SUPPLEMENT
    source.need(path == project / SUPPLEMENT, 'supplement_noncanonical_manifest')
    if not path.exists():
        source.need(not path.is_symlink(), 'supplement_symlink')
        return None
    raw = source.read(path, project)
    packet = source.decode(raw)
    source.need(raw == source.packed(packet), 'supplement_wire_format')
    row = _evidence(packet)
    _text(project, row, 'canonical_sha256')
    return packet

def metadata(packet):
    if packet is None:
        return None
    row = _evidence(packet)
    return {'schema_version': packet['schema_version'], 'scope': 'one-exact-reviewed-Markdown-member',
            'members': [dict(row)], 'declaration_sha256': DECLARATION_SHA, 'review_sha256': REVIEW_SHA,
            'independent_historical_authorship': False, 'third_party_rights_granted': False,
            'whole_package_rights_closed': False, 'redistribution_grant_created': False,
            'public_customer_colleague_redistribution_accepted': False}


def verify_natural_current(project):
    """Verify a naturally included companion without any hash re-labeling."""
    from current_package_contract import scrub_package_brand_bytes
    project = Path(project)
    packet = load_supplement(project)
    source.need(packet is not None, 'supplement_missing_companion')
    raw = source.read(project / SUPPLEMENT, project)
    row = packet['members'][0]
    material = _text(project, row, 'canonical_sha256')
    review_raw = source.read(project / source.REVIEW, project)
    source.need(source.decode(review_raw).get('material_ownership_supplement') == metadata(packet), 'supplement_review_metadata_drift')
    for label, data in [('companion', raw), ('material', material), ('source_review', review_raw)]:
        source.need(scrub_package_brand_bytes(data) == data, 'supplement_natural_scrub_drift_' + label)
    return {'canonical_material_sha256': source.sha(material),
            'packaged_material_sha256': source.sha(scrub_package_brand_bytes(material)),
            'companion_sha256': source.sha(raw),
            'source_review_sha256': source.sha(review_raw),
            'self_contained': True, 'canonical_and_package_bytes_equal': True,
            'whole_package_rights_closed': False, 'redistribution_grant_created': False}
