#!/usr/bin/env python3
"""Read-only Next-Read 3.0 suite/packet checks; no routing or model calls.

This is a local engineering validator, not an authorization verifier, semantic
classifier, official certification, or host integration test. Uses the reviewed
adjacent validate_skill.py and its PyYAML dependency. Never imports target code.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys
from typing import Any
import yaml
from validate_skill import UniqueKeyLoader, validate_skill

Q='qixindongnian'; H='human-ai-0to1-1to100'; F='professional-skill-factory'
NAMES={Q,H,F}; PROTOCOL='next-read/3.0'; VERSION='3.0.0'; MAX_HOPS=8
PAIRS={
 'Q_TO_MODEL':(Q,H,'problem_ready'), 'Q_RETURN_FACTORY':(Q,F,'return_to_factory'),
 'Q_RETURN_MODEL':(Q,H,'return_to_model'), 'H_TO_INTENT':(H,Q,'need_problem'),
 'H_TO_FACTORY':(H,F,'release_to_skill'), 'H_RETURN_REVIEW':(H,F,'review_return'),
 'H_RETURN_BLOCKED':(H,F,'blocked_return'), 'F_TO_INTENT':(F,Q,'need_problem'),
 'F_TO_MODEL':(F,H,'need_method'),
}
MODES={'Q_TO_MODEL':'return_or_forward','Q_RETURN_FACTORY':'return','Q_RETURN_MODEL':'return','H_TO_INTENT':'delegate','H_TO_FACTORY':'return_or_forward','H_RETURN_REVIEW':'return','H_RETURN_BLOCKED':'return','F_TO_INTENT':'delegate','F_TO_MODEL':'delegate'}
REQUIRED_KINDS={'Q_TO_MODEL':['problem_candidate'],'H_TO_FACTORY':['methodology_release']}
SHARED=('references/next-read-protocol.md','references/next-read-routes.json','assets/next-read-handoff.json')
STATUSES={'ready','reading','received','blocked_input','blocked_tool','blocked_permission','blocked_version','awaiting_decision','handoff_only','loop_guard','terminal'}
NOT_CHECKED=['natural-language routing','truth of evidence or authorizations','LLM behavior','host import or execution']

def result(errors: list[str], warnings: list[str] | None=None) -> dict[str,Any]:
    return {'ok':not errors,'errors':errors,'warnings':warnings or [],'not_checked':NOT_CHECKED}

def nonempty(x: Any) -> bool:
    return isinstance(x,str) and bool(x.strip())

def load_json(path: Path) -> Any:
    if path.is_symlink() or not path.is_file(): raise ValueError(f'Not a regular non-symlink JSON file: {path}')
    if path.stat().st_size>2*1024*1024: raise ValueError('JSON exceeds local 2 MiB limit')
    def unique(pairs):
        obj={}
        for k,v in pairs:
            if k in obj: raise ValueError(f'Duplicate JSON key: {k}')
            obj[k]=v
        return obj
    return json.loads(path.read_text(encoding='utf-8'),object_pairs_hook=unique)

def validate_registry(data: Any) -> dict[str,Any]:
    errors=[]
    if not isinstance(data,dict):return result(['Registry must be an object'])
    if data.get('protocol')!=PROTOCOL:errors.append('Unknown registry protocol')
    if data.get('suite_version')!=VERSION:errors.append('Suite version must be 3.0.0')
    if type(data.get('max_hops_per_user_turn')) is not int or data['max_hops_per_user_turn']!=MAX_HOPS:errors.append('Unexpected hop budget')
    skills=data.get('skills')
    if not isinstance(skills,dict) or set(skills)!=NAMES:return result(errors+['Registry must contain exactly the three known skill names'])
    for n,m in skills.items():
        if not isinstance(m,dict) or m.get('version')!=VERSION or m.get('entry')!='SKILL.md' or m.get('resolution')!='host_catalog_exact_name':errors.append(f'Invalid skill binding: {n}')
    routes=data.get('routes')
    if not isinstance(routes,list):return result(errors+['routes must be an array'])
    seen=set()
    for r in routes:
        if not isinstance(r,dict):errors.append('Route must be an object');continue
        rid=r.get('id')
        if not isinstance(rid,str) or rid not in PAIRS:errors.append('Unknown route id');continue
        if rid in seen:errors.append(f'Duplicate route: {rid}')
        seen.add(rid)
        if (r.get('from'),r.get('to'),r.get('gate'))!=PAIRS[rid]:errors.append(f'Route binding or guard mismatch: {rid}')
        if r.get('path')!='SKILL.md':errors.append(f'Cross-skill read must target SKILL.md: {rid}')
        if r.get('handoff_mode')!=MODES[rid]:errors.append(f'Invalid handoff mode: {rid}')
        kinds=r.get('required_artifact_kinds')
        if kinds!=REQUIRED_KINDS.get(rid,[]):errors.append(f'Invalid artifact kinds: {rid}')
        if not nonempty(r.get('when')):errors.append(f'Missing route condition: {rid}')
    if seen!=set(PAIRS):errors.append('Missing required route(s)')
    return result(errors)

def validate_packet(p: Any, registry: Any) -> dict[str,Any]:
    errors=[]
    rr=validate_registry(registry)
    if not rr['ok']:return result(['Invalid route registry']+rr['errors'])
    if not isinstance(p,dict):return result(['Packet must be an object'])
    required={'protocol','workflow_id','work_item_id','input_revision','owner_skill','request','state','artifacts','facts','assumptions','constraints','unresolved','decisions','permissions','return_to','continuation_stack','next_read','route_status','read_receipt','trace'}
    missing=required-set(p)
    if missing:return result(['Missing fields: '+', '.join(sorted(missing))])
    if p['protocol']!=PROTOCOL:errors.append('Unknown packet protocol')
    for k in ('workflow_id','work_item_id'):
        if not nonempty(p[k]):errors.append(f'{k} must be nonempty')
    if type(p['input_revision']) is not int or p['input_revision']<1:errors.append('input_revision must be a positive integer')
    if not isinstance(p['owner_skill'],str) or p['owner_skill'] not in NAMES:errors.append('Unknown owner_skill')
    if not isinstance(p['route_status'],str) or p['route_status'] not in STATUSES:errors.append('Unknown route_status')
    for k in ('request','state','permissions'):
        if not isinstance(p[k],dict):errors.append(f'{k} must be an object')
    for k in ('artifacts','facts','assumptions','constraints','unresolved','decisions','continuation_stack','trace'):
        if not isinstance(p[k],list):errors.append(f'{k} must be an array')
    if errors:return result(errors)
    req=p['request']; state=p['state']; perms=p['permissions']
    for k in ('text','source_ref'):
        if not nonempty(req.get(k)):errors.append(f'request.{k} must be nonempty')
    if req.get('deliverable') not in ('analysis','methodology','sop','agent','skill','execution'):errors.append('Unknown deliverable')
    if req.get('scope') not in ('analyze','create','update','review_only','execute_approved'):errors.append('Unknown scope')
    if state.get('proposal_status') not in (None,'DROP','PARK','VERIFY','PROMOTE'):errors.append('Unknown proposal_status')
    if state.get('methodology_release') not in ('not_evaluated','blocked','experimental','operational','validated-in-scope'):errors.append('Unknown methodology_release')
    if state.get('artifact_status') not in ('not_created','draft','ready','delivered','blocked'):errors.append('Unknown artifact_status')
    for k in ('allowed','denied'):
        if not isinstance(perms.get(k),list) or any(not nonempty(v) for v in perms.get(k,[])):errors.append(f'permissions.{k} must be a string array')
    if not nonempty(perms.get('source_ref')):errors.append('Permissions must reference existing authority; validator does not verify its truth')
    if errors:return result(errors)
    allowed=set(perms['allowed']); denied=set(perms['denied'])
    if allowed & denied:errors.append('Conflicting permissions')
    if req['scope']=='review_only' and allowed-{'read','analyze'}:errors.append('review_only cannot gain write or execution permission')
    ids={}
    for a in p['artifacts']:
        if not isinstance(a,dict) or any(not nonempty(a.get(k)) for k in ('id','kind','version','source_ref','summary')):errors.append('Malformed artifact');continue
        if a['id'] in ids:errors.append('Duplicate artifact id')
        ids[a['id']]=a
    for f in p['facts']:
        if not isinstance(f,dict) or any(not nonempty(f.get(k)) for k in ('id','text','source_ref')) or f.get('status') not in ('user_stated','verified','unverified'):errors.append('Malformed fact')
    for a in p['assumptions']:
        if not isinstance(a,dict) or any(not nonempty(a.get(k)) for k in ('id','text','status')):errors.append('Malformed assumption')
    for k in ('constraints','unresolved'):
        if any(not nonempty(x) for x in p[k]):errors.append(f'{k} must contain strings')
    for d in p['decisions']:
        if not isinstance(d,dict) or not nonempty(d.get('topic')) or d.get('status') not in ('confirmed','proposed','pending','rejected') or not nonempty(d.get('source_ref')) or type(d.get('blocks_release')) is not bool:errors.append('Malformed decision')
    frames=p['continuation_stack']; ret=p['return_to']
    for fr in frames:
        if not isinstance(fr,dict) or fr.get('skill') not in (Q,H,F) or not nonempty(fr.get('resume_at')) or fr.get('work_item_id')!=p['work_item_id']:errors.append('Invalid continuation frame')
    if ret is not None and (not isinstance(ret,dict) or ret.get('skill') not in (Q,H,F) or not nonempty(ret.get('resume_at'))):errors.append('Invalid return_to')
    if frames:
        top=frames[-1]
        if not isinstance(top,dict) or not isinstance(ret,dict) or any(top.get(k)!=ret.get(k) for k in ('skill','resume_at')):errors.append('return_to must match continuation stack top')
    elif ret is not None:errors.append('return_to requires a matching continuation frame')
    for event in p['trace']:
        if not isinstance(event,dict) or not nonempty(event.get('route_id')) or event.get('route_id') not in PAIRS or not nonempty(event.get('work_item_id')) or type(event.get('input_revision')) is not int or event.get('input_revision',0)<1 or event.get('outcome') not in ('read','accepted','completed','blocked') or not nonempty(event.get('source_ref')):errors.append('Malformed trace event')
    if errors:return result(errors)
    nr=p['next_read']; active=p['route_status'] in ('ready','reading','received')
    if nr is None:
        if active:errors.append('Active route needs a next_read object')
        if p['read_receipt'] is not None:errors.append('No pending next_read: consumed receipts belong in trace, not read_receipt')
        return result(errors)
    if not isinstance(nr,dict):return result(errors+['next_read must be null or one object, never an array'])
    if p['route_status'] in ('terminal','loop_guard'):errors.append('Terminal/loop_guard cannot schedule another read')
    rid=nr.get('route_id')
    if not isinstance(rid,str) or rid not in PAIRS:return result(errors+['Unknown next_read route'])
    rule=next(r for r in registry['routes'] if r['id']==rid)
    if p['owner_skill']!=rule['from'] or nr.get('target_skill')!=rule['to']:errors.append('Route owner/target mismatch')
    if nr.get('path')!='SKILL.md':errors.append('Only exact SKILL.md is allowed for a cross-skill target')
    for k in ('reason','resume_at'):
        if not nonempty(nr.get(k)):errors.append(f'next_read.{k} must be nonempty')
    aids=nr.get('required_artifact_ids')
    if not isinstance(aids,list) or any(not nonempty(x) for x in aids):return result(errors+['required_artifact_ids must be a string array'])
    if any(x not in ids for x in aids):errors.append('Required artifact pointer does not exist')
    if errors:return result(errors)
    if active:
        if 'read' not in allowed:errors.append('Read permission is required')
        if len(p['trace'])>=MAX_HOPS:errors.append('Per-turn hop budget exhausted')
        for ev in p['trace']:
            if (ev['route_id'],ev['work_item_id'],ev['input_revision'])==(rid,p['work_item_id'],p['input_revision']):errors.append('Repeated route without input progress')
        kinds={ids[x]['kind'] for x in aids}
        if not set(rule['required_artifact_kinds'])<=kinds:errors.append('Missing required artifact kind')
        gate=rule['gate']
        if gate=='problem_ready':
            if state['proposal_status']!='PROMOTE':errors.append('Problem must be PROMOTE, not a methodology release')
            if req['deliverable']=='analysis' and not (ret and ret['skill']==H):errors.append('Analysis-only request does not authorize model continuation')
        if gate in ('return_to_factory','review_return','blocked_return') and (not ret or ret['skill']!=F):errors.append('Expected a factory return frame')
        if gate=='return_to_model' and (not ret or ret['skill']!=H):errors.append('Expected a model return frame')
        if gate=='review_return' and req['scope']!='review_only':errors.append('Review return requires review_only scope')
        if gate=='blocked_return' and state['methodology_release'] not in ('blocked','not_evaluated'):errors.append('Blocked return cannot masquerade as a production handoff')
        if gate=='release_to_skill':
            release=state['methodology_release']
            if release not in ('experimental','operational','validated-in-scope'):errors.append('Blocked/unreviewed method cannot be compiled as a release')
            if req['deliverable']!='skill' or req['scope'] not in ('create','update'):errors.append('Skill creation/update must be in the requested scope')
            if not {'write_local','package'}<=allowed:errors.append('Local writing and packaging permission required')
            confirmed=any(d['topic']=='methodology_release' and d['status']=='confirmed' and d.get('value')==release for d in p['decisions'])
            if not confirmed:errors.append('Human methodology release decision needs an existing source')
            if any(d['blocks_release'] and d['status']!='confirmed' for d in p['decisions']):errors.append('Unresolved core human decision')
    receipt=p['read_receipt']
    if p['route_status']=='received':
        if not isinstance(receipt,dict):errors.append('received requires a read receipt')
        elif (receipt.get('target_skill')!=rule['to'] or receipt.get('observed_name')!=rule['to'] or receipt.get('observed_version')!=VERSION or receipt.get('observed_protocol')!=PROTOCOL or receipt.get('content_available') is not True or not nonempty(receipt.get('source_ref'))):errors.append('Read receipt identity/version/content mismatch')
    elif receipt is not None:
        errors.append('Receipt is only attached to received; otherwise preserve it in actual trace when consumed')
    return result(errors)

def validate_suite(roots: dict[str,Path], require_all: bool=True) -> dict[str,Any]:
    errors=[];warnings=[];copies={k:[] for k in SHARED}
    if not isinstance(roots,dict) or set(roots)-NAMES:return result(['Unknown suite roots'])
    missing=NAMES-set(roots)
    if missing:
        (errors if require_all else warnings).append('Companion roots not checked: '+', '.join(sorted(missing)))
    for name,path in roots.items():
        root=Path(path)
        vr=validate_skill(root)
        errors.extend(f'{name}: {e}' for e in vr['errors'])
        warnings.extend(f'{name}: {w}' for w in vr['warnings'])
        if not vr['ok']:continue
        try:
            text=(root/'SKILL.md').read_text(encoding='utf-8');front=text.split('---',2)[1]
            meta=yaml.load(front,Loader=UniqueKeyLoader)
            if meta.get('name')!=name or meta.get('metadata',{}).get('version')!=VERSION or meta.get('metadata',{}).get('next-read-protocol')!=PROTOCOL:errors.append(f'{name}: entry version/protocol mismatch')
            for rel in SHARED:
                p=root/rel
                if p.is_symlink() or not p.is_file():errors.append(f'{name}: shared file missing/unsafe: {rel}')
                else:copies[rel].append((name,p.read_bytes()))
            registry=load_json(root/'references/next-read-routes.json')
            errors.extend(f'{name}: {e}' for e in validate_registry(registry)['errors'])
            packet=load_json(root/'assets/next-read-handoff.json')
            errors.extend(f'{name}: example {e}' for e in validate_packet(packet,registry)['errors'])
            for rel in ('references/next-read-protocol.md','references/next-read-routes.json','assets/next-read-handoff.json','evals/next-read-cases.json'):
                if rel not in text:errors.append(f'{name}: root entry does not reference {rel}')
        except (OSError,ValueError,TypeError,yaml.YAMLError,RecursionError) as exc:errors.append(f'{name}: {exc}')
    for rel,items in copies.items():
        if items and any(content!=items[0][1] for _,content in items[1:]):errors.append(f'Shared contract drift: {rel}')
    return result(errors,warnings)

def main() -> int:
    ap=argparse.ArgumentParser(description=__doc__)
    group=ap.add_mutually_exclusive_group()
    group.add_argument('--suite-dir',type=Path,help='Explicit directory containing the three named skill roots')
    group.add_argument('--skill-dir',type=Path,help='One skill root; companion checks are explicitly unverified')
    ap.add_argument('--packet',type=Path,help='Existing handoff JSON to check structurally, without executing it')
    args=ap.parse_args()
    if not (args.suite_dir or args.skill_dir or args.packet):ap.error('provide --suite-dir, --skill-dir, or --packet')
    reports=[]
    try:
        if args.suite_dir:reports.append(validate_suite({n:args.suite_dir/n for n in sorted(NAMES)}))
        if args.skill_dir:reports.append(validate_suite({args.skill_dir.name:args.skill_dir},require_all=False))
        if args.packet:
            registry=load_json(Path(__file__).resolve().parents[1]/'references/next-read-routes.json')
            reports.append(validate_packet(load_json(args.packet),registry))
        out={'ok':all(r['ok'] for r in reports),'checks':reports,'not_checked':NOT_CHECKED}
    except (OSError,ValueError,TypeError,KeyError,yaml.YAMLError,RecursionError) as exc:
        out={'ok':False,'errors':[str(exc)],'not_checked':NOT_CHECKED}
    print(json.dumps(out,ensure_ascii=False,indent=2))
    return 0 if out['ok'] else 1

if __name__=='__main__':raise SystemExit(main())
