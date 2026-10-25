"""Validate a complete input bundle mechanically; writes no formal seven files."""
from pathlib import Path
import argparse,json,hashlib,importlib.util,sys
HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[3]
VALIDATOR=PROJECT/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py'
AUDIT_ID='audit-20261001-093000'
POST_ID='audit-20261001-093001'
def unique_order(ids):
    return list(dict.fromkeys(ids))
def bound_file(path,expected):
    p=Path(path)
    if not p.is_absolute() or PROJECT not in p.parents or any(x.is_symlink() for x in [p,*p.parents]) or not p.is_file():raise ValueError('proof path containment/identity')
    if hashlib.sha256(p.read_bytes()).hexdigest()!=expected:raise ValueError('proof hash drift')
    return p

def check_typed_refs(domains,evidence,bindings):
    errors=[];table={x['id']:x for x in evidence};proof={x['evidence_id']:x for x in bindings}
    if len(table)!=len(evidence):errors.append('duplicate evidence IDs')
    if len(proof)!=len(bindings):errors.append('duplicate proof bindings')
    for row in domains:
        refs=row.get('evidence_ids',[])
        if refs!=unique_order(refs):errors.append(row['id']+' duplicate evidence refs')
        for ref in refs:
            if ref not in table or ref not in proof:errors.append(row['id']+' unresolved typed evidence '+ref);continue
            if table[ref].get('domain') not in {row['id'],'GLOBAL'}:errors.append(row['id']+' wrong evidence domain')
            b=proof[ref]
            if b.get('currentness') not in {'fresh_this_audit','historical_reviewed_current','history_only'}:errors.append('missing currentness '+ref)
            if b.get('claim_scope') not in {'metadata_hash_only','redacted_observation','static_contract','dynamic_local','external_manual'}:errors.append('missing scope '+ref)
            if row.get('status')=='pass' and b.get('currentness')=='history_only':errors.append('history-only evidence cannot establish current pass '+ref)
            if b.get('currentness')=='historical_reviewed_current':
                review=b.get('fresh_review_evidence_id')
                if review==ref or review not in proof or proof[review].get('currentness')!='fresh_this_audit':errors.append('fresh history revalidation missing '+ref)
    return errors

def validate_input(value):
    errors=[]
    expected_queue=PROJECT/'00_RUNTIME_GOVERNANCE/queues/queue-20261001-sol-remaining-lifecycle-successor.json'
    if value.get('queue_path')!=str(expected_queue):errors.append('sole new Queue path required')
    if value.get('strict_validator_sha256')!=hashlib.sha256(VALIDATOR.read_bytes()).hexdigest():errors.append('strict validator Source drift')
    if value.get('audit_id')!=AUDIT_ID or value.get('post_audit_id')!=POST_ID:errors.append('new exact pre/post audit IDs required')
    if value.get('production_authority') is not False:errors.append('template must not grant production authority')
    if value.get('all_domain_receipts_ready') is not True:errors.append('15 current domain receipts are not ready')
    if value.get('inventory_current_review_ready') is not True:errors.append('current inventory review not ready; historical25371 is not new coverage')
    artifacts=value.get('artifacts',{})
    if any(v is None for v in artifacts.values()) or len(artifacts)!=7:errors.append('all seven fully materialized inputs required')
    if errors:return errors
    spec=importlib.util.spec_from_file_location('strict_audit_template_gate',VALIDATOR);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
    if set(artifacts)!=set(m.EXPECTED_FILES):return ['strict seven artifact names required']
    status=artifacts['G01-G15-STATUS.json'];inv=artifacts['INVENTORY-PARITY.json'];evidence=artifacts['EVIDENCE-INDEX.jsonl'];findings=artifacts['FINDINGS.jsonl'];bindings=value.get('proof_bindings',[])
    if not isinstance(evidence,list) or not isinstance(findings,list):return ['JSONL inputs must be row lists']
    errors.extend(check_typed_refs(status.get('domains',[]),evidence,bindings))
    for b in bindings:
        try:bound_file(b['path'],b['sha256'])
        except (KeyError,ValueError,OSError) as exc:errors.append('bound proof rejected '+str(exc))
    if status.get('audit_id')!=AUDIT_ID or inv.get('audit_id')!=AUDIT_ID:errors.append('artifact pre audit ID drift')
    ctx=m.validate_status(status,errors);ev=m.validate_evidence(evidence,errors);fi=m.validate_findings(findings,ev,errors);ic=m.validate_inventory(inv,errors)
    if status.get('coverage',{}).get('static_inventory',{}).get('total_assets')!=ic['asset_count']:errors.append('inventory row-count mismatch')
    m.validate_references(ctx,ic,ev,fi,errors);m.validate_verdict(ctx,fi,errors)
    m.validate_report(artifacts['GLOBAL-AUDIT-REPORT.md'],ctx['verdict'],errors);m.validate_remediation_plan(artifacts['REMEDIATION-PLAN.md'],fi,errors);m.validate_summary(artifacts['VALIDATION-SUMMARY.md'],ctx['verdict'],ctx['coverage'],errors)
    texts={k:v if isinstance(v,str) else json.dumps(v,ensure_ascii=False) for k,v in artifacts.items()};m.scan_sensitive_texts(texts,errors)
    return errors

def pairs(items):
    out={}
    for k,v in items:
        if k in out:raise ValueError('duplicate JSON key')
        out[k]=v
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--input',type=Path,default=HERE/'INPUT-CONTRACT.json');args=parser.parse_args()
    value=json.loads(args.input.read_text(),object_pairs_hook=pairs);errors=validate_input(value);print(json.dumps({'ready_for_Primary_production_review':not errors,'audit_id':AUDIT_ID,'errors':errors,'formal_artifact_files_written':0},indent=2));return 0 if not errors else 1
if __name__=='__main__':sys.exit(main())
