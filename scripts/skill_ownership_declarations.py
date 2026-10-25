"""Project user-declared ownership of exact reviewed materials, never bundle rights."""
from pathlib import Path
import rights_source_selection as source

PACKET_FIELDS = {'schema_version', 'baseline_review_sha256', 'baseline_records_sha256', 'declaration_receipt', 'ownership_reviews', 'mutation_authority'}
ROW_FIELDS = {'name', 'path', 'rights_holder', 'ownership_basis', 'ownership_review_status', 'independent_historical_authorship', 'third_party_rights_granted', 'ownership_evidence', 'retained_license', 'excluded_scope', 'whole_package_rights_closed', 'redistribution_grant_created'}
OWNERSHIP_FIELDS = {'rights_holder', 'ownership_basis', 'ownership_review_status', 'ownership_scope', 'ownership_evidence', 'independent_historical_authorship', 'third_party_rights_granted'}
EVIDENCE_FIELDS = {'declaration_id', 'declaration_raw_sha256', 'provided_material', 'source_absence_review_inline', 'source_absence_review_inline_sha256', 'source_absence_review_receipt_sha256', 'material_sha256', 'scope'}
SCOPE_DESCRIPTION = 'user-provided SKILL instruction text; bundled code/media/fonts/data/dependencies and separately attributed passages excluded'


def checked_declaration(receipt):
    source.exact(receipt, {'raw_utf8', 'raw_sha256', 'payload'})
    raw = receipt['raw_utf8'].encode('utf-8')
    source.need(source.sha(raw) == receipt['raw_sha256'], 'ownership_declaration_drift')
    value = source.decode(raw)
    source.need(value == receipt['payload'], 'ownership_declaration_payload')
    source.need(value.get('schema') == 'paishu/root-direct-user-material-ownership-declaration-v1', 'ownership_declaration_schema')
    source.need(value.get('holder_display_name') == 'PAISHU' and value.get('ownership_basis') == 'user_declaration', 'ownership_declaration_holder')
    source.need(value.get('existing_third_party_copyright_license_NOTICE_preserved') is True and value.get('MIT_selected_automatically_by_this_declaration') is False, 'ownership_declaration_boundaries')
    source.need(value.get('independent_historical_authorship_proven') is False, 'ownership_independent_authorship')
    return receipt['raw_sha256']


def checked_non_thirdparty_fields(review):
    observed = review.get('frontmatter_provenance_fields')
    source.need(isinstance(observed, list), 'ownership_provenance_shape')
    reviewed = review.get('reviewed_non_thirdparty_fields', [])
    source.need(isinstance(reviewed, list), 'ownership_non_thirdparty_review_shape')
    matched = []
    for item in reviewed:
        source.exact(item, {'field', 'value', 'review_basis'})
        source.need(item['review_basis'] in {'PAISHU_self_attribution', 'API_or_standard_reference', 'generic_compliance_wording'}, 'ownership_non_thirdparty_review_basis')
        matched.append({'field': item['field'], 'value': item['value']})
    source.need(matched == observed, 'ownership_non_thirdparty_review_binding')
    attribution = review.get('existing_attribution')
    if attribution is not None:
        accepted = review.get('existing_PAISHU_attribution')
        source.exact(accepted, {'evidence', 'rights_holder', 'review_basis'})
        source.need(accepted['evidence'] == attribution and accepted['rights_holder'] == 'PAISHU' and accepted['review_basis'] == 'PAISHU_self_attribution', 'ownership_attribution_review_binding')


def checked_material(project, row, declaration_hash, baseline):
    source.exact(row, ROW_FIELDS)
    source.need(row['name'] in baseline and baseline[row['name']]['path'] == row['path'], 'ownership_unknown_or_mismatched_record')
    source.need(all(row[k] == v for k, v in {'rights_holder': 'PAISHU', 'ownership_basis': 'user_declaration', 'ownership_review_status': 'reviewed_user_declaration'}.items()), 'ownership_row_decision')
    source.need(all(row[k] is False for k in ('independent_historical_authorship', 'third_party_rights_granted', 'whole_package_rights_closed', 'redistribution_grant_created')), 'ownership_bundle_or_rights_upgrade')
    evidence = row['ownership_evidence']
    source.exact(evidence, EVIDENCE_FIELDS)
    source.need(evidence['declaration_raw_sha256'] == declaration_hash, 'ownership_declaration_binding')
    scope = evidence['scope']
    source.exact(scope, {'path', 'sha256', 'scope'})
    root = project / row['path']
    source.need(root.parent == project / 'portable-runtime/.codex/skills', 'ownership_noncanonical_root')
    source.need(scope['path'] == row['path'] + '/SKILL.md' and scope['scope'] == SCOPE_DESCRIPTION, 'ownership_material_scope')
    source.need(source.sha(source.read(project / scope['path'], project)) == scope['sha256'] == evidence['material_sha256'], 'ownership_material_drift')
    source.need(bool(evidence['provided_material']) and isinstance(evidence['provided_material'], list), 'ownership_missing_provided_evidence')
    review = evidence['source_absence_review_inline']
    source.need(isinstance(review, dict) and review.get('actual_thirdparty_marker') is None and review.get('held_body_not_read') is False, 'ownership_source_or_third_party_hold')
    checked_non_thirdparty_fields(review)
    source.need(source.sha(source.packed(review)) == evidence['source_absence_review_inline_sha256'], 'ownership_inline_review_drift')
    source.need(review.get('origin_counterevidence', []) == [], 'ownership_origin_counterevidence')
    for provided in evidence['provided_material']:
        source.need(isinstance(provided, dict) and provided.get('record_name') == row['name'], 'ownership_provided_record_binding')
        if provided.get('basis') == 'current_direct_user_declaration':
            source.need('origin_counterevidence' in review and review['origin_counterevidence'] == [], 'ownership_direct_origin_review_missing')
            source.need(provided.get('declaration_raw_sha256') == declaration_hash, 'ownership_direct_declaration_binding')
    source.need(bool(row['excluded_scope']) and isinstance(row['excluded_scope'], list), 'ownership_missing_exclusions')
    retained = row['retained_license']
    source.need(retained.get('declaration') == baseline[row['name']].get('license', '') and retained.get('no_license_conversion') is True, 'ownership_license_conversion')
    return {key: row[key] for key in OWNERSHIP_FIELDS if key in row} | {'ownership_scope': scope}



LICENSE_SUCCESSOR_FIELDS = {'schema_version', 'current_records_sha256', 'record_transitions', 'source_review_authority_sha256', 'scope', 'ownership_reviews_changed', 'third_party_rights_granted'}
LICENSE_TRANSITION_FIELDS = {'name', 'before', 'after', 'license_file'}
LICENSE_SUCCESSOR_NAMES = frozenset({'doubt-driven-development', 'idea-refine', 'interview-me'})
ADDY_MIT_SHA256 = '6f202f8bd568cd730dbb2b0d1f8e243bc74c2fa1f64dbce9b2c7ea08bd5c9fd7'


def checked_license_successor(project, packet, current):
    """Bind three reviewed license records without rewriting historical ownership."""
    successor = packet['license_review_successor']
    source.exact(successor, LICENSE_SUCCESSOR_FIELDS)
    source.need(successor['schema_version'] == 'paishu/ownership-license-review-successor-v1', 'ownership_successor_schema')
    source.need(successor['scope'] == 'Addy3-license-metadata-only' and successor['ownership_reviews_changed'] is False and successor['third_party_rights_granted'] is False, 'ownership_successor_scope')
    source.need(successor['source_review_authority_sha256'] == 'a196d1b547c8dc972e471144675cda65961ee1b63c6d8f59c7f290629b657113', 'ownership_successor_authority_binding')
    source.need(source.sha(source.packed(current)) == successor['current_records_sha256'], 'ownership_successor_current_drift')
    transitions = successor['record_transitions']
    source.need(isinstance(transitions, list) and len(transitions) == 3, 'ownership_successor_transition_count')
    by_name = {row['name']: row for row in current}
    source.need(len(by_name) == len(current), 'ownership_duplicate_baseline')
    owner_names = {row['name'] for row in packet['ownership_reviews']}
    previous = [dict(row) for row in current]
    previous_by_name = {row['name']: row for row in previous}
    seen = set()
    for transition in transitions:
        source.exact(transition, LICENSE_TRANSITION_FIELDS)
        name = transition['name']
        source.need(name in LICENSE_SUCCESSOR_NAMES and name not in seen and name not in owner_names, 'ownership_successor_name_or_owner')
        seen.add(name)
        before, after = transition['before'], transition['after']
        source.need(isinstance(before, dict) and isinstance(after, dict) and set(before) == set(after) and not (set(before) & OWNERSHIP_FIELDS), 'ownership_successor_record_shape')
        source.need(name in by_name and by_name[name] == after and before['name'] == after['name'] == name and before['path'] == after['path'] == 'portable-runtime/.codex/skills/' + name, 'ownership_successor_record_binding')
        changed = {key for key in before if before[key] != after[key]}
        source.need(changed == {'license', 'license_evidence', 'redistribution_status'}, 'ownership_successor_columns')
        source.need(before['license'] == '' and before['license_evidence'] == '' and before['redistribution_status'] == 'manual-review-required' and after['license'] == 'MIT' and after['redistribution_status'] == 'license-recorded-review-before-sharing', 'ownership_successor_license_status')
        evidence = transition['license_file']
        source.exact(evidence, {'path', 'sha256'})
        source.need(evidence['path'] == after['path'] + '/LICENSE' == after['license_evidence'] and evidence['sha256'] == ADDY_MIT_SHA256, 'ownership_successor_license_binding')
        source.need(source.sha(source.read(project / evidence['path'], project)) == evidence['sha256'], 'ownership_successor_license_bytes')
        previous_by_name[name].clear()
        previous_by_name[name].update(before)
    source.need(seen == LICENSE_SUCCESSOR_NAMES, 'ownership_successor_names')
    source.need(source.sha(source.packed(previous)) == packet['baseline_records_sha256'], 'ownership_successor_historical_drift')
    return previous

def load_ownership(project, packet_path):
    if not packet_path.exists():
        return {}
    packet = source.decode(source.read(packet_path, project))
    version = packet.get('schema_version')
    source.exact(packet, PACKET_FIELDS | ({'license_review_successor'} if version == 'paishu/skill-ownership-declarations-v2' else set()))
    source.need(version in {'paishu/skill-ownership-declarations-v1', 'paishu/skill-ownership-declarations-v2'} and packet['mutation_authority'] is False, 'ownership_packet_schema')
    baseline_raw = source.decode(source.read(project / source.REVIEW, project))
    legacy = [{k: v for k, v in record.items() if k not in OWNERSHIP_FIELDS} for record in baseline_raw['records']]
    if version == 'paishu/skill-ownership-declarations-v2':
        legacy = checked_license_successor(project, packet, legacy)
    else:
        source.need(source.sha(source.packed(legacy)) == packet['baseline_records_sha256'], 'ownership_baseline_records_drift')
    baseline = {record['name']: record for record in legacy}
    source.need(len(baseline) == len(legacy), 'ownership_duplicate_baseline')
    declaration_hash = checked_declaration(packet['declaration_receipt'])
    source.need(isinstance(packet['ownership_reviews'], list), 'ownership_records_shape')
    result = {}
    for row in packet['ownership_reviews']:
        source.need(row.get('name') not in result, 'ownership_duplicate_name')
        result[row['name']] = checked_material(project, row, declaration_hash, baseline)
    return result
