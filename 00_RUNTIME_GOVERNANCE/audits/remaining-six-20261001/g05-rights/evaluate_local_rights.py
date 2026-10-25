"""Local-only evidence evaluator; produces audit reports, grants no rights."""
from pathlib import Path
import json,hashlib,re,collections,datetime,urllib.parse
P=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ');OUT=Path(__file__).resolve().parent
POLICY=P/'00_RUNTIME_GOVERNANCE/audits/sol-remediation-20260930/source-env-successor-evidence/CTO-FINAL-SELECTION-POLICY.json'
REVIEW=P/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json';SOURCES=P/'00_RUNTIME_GOVERNANCE/manifests/skill-sources.json';ROOT=P/'portable-runtime/.codex/skills'
def read(f):
    assert f.is_absolute() and P in f.parents and '..' not in f.parts
    assert all(not x.is_symlink() for x in [f,*f.parents]) and f.is_file()
    return f.read_bytes()
def sha(f):return hashlib.sha256(read(f)).hexdigest()
def packed(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
assert sha(POLICY)=='4e82c049e74af838f23831ba06d7e2ace1657f604f07d26a71b0ef9d2b234ecb'
policy=json.loads(read(POLICY));review=json.loads(read(REVIEW));sources=json.loads(read(SOURCES));pre={str(f.relative_to(P)):sha(f) for f in [POLICY,REVIEW,SOURCES]}
assert policy['scope']=='current-internal-only' and policy['selected_skill_count']==338
manual=sorted([x for x in review['records'] if x['redistribution_status']=='manual-review-required'],key=lambda x:x['name']);assert len(manual)==213 and len({x['name'] for x in manual})==213
source_map={x['path']:x for x in sources['portable_canonical_skills']};proofs={};assess=[]
for row in manual:
    root=P/row['path'];assert ROOT in root.parents and row['path'] in source_map and source_map[row['path']]['name']==row['name']
    skill=root/'SKILL.md';skilltext=read(skill).decode('utf-8-sig');fm=skilltext.split('---',2)[1] if skilltext.startswith('---') else '';name=re.search(r'^name:\s*(.+)$',fm,re.M);assert name and name.group(1).strip().strip('\"\'')==row['name']
    filenames=[];candidates={skill};licensefiles=[]
    for f in root.rglob('*'):
        assert not f.is_symlink()
        if not f.is_file():continue
        rel=f.relative_to(root).as_posix();filenames.append(rel);lower=f.name.lower()
        if any(t in lower for t in ['license','copying','notice']):licensefiles.append(f);candidates.add(f)
        if lower.startswith('readme') or any(t in lower for t in ['attribution','provenance','source']):
            if f.suffix.lower() in {'.md','.txt','.json','.yaml','.yml'}:candidates.add(f)
    evidence=[];urls=[];clauses=[];texts={}
    for f in sorted(candidates):
        raw=read(f);hash_=hashlib.sha256(raw).hexdigest();rel=f.relative_to(P).as_posix();proofs[rel]=hash_;text=raw.decode('utf-8',errors='replace');texts[rel]=text
        evidence.append({'path':rel,'sha256':hash_,'bytes':len(raw),'kind':'entrypoint' if f==skill else 'license_text' if f in licensefiles else 'source_or_readme_metadata'})
        for number,line in enumerate(text.splitlines(),1):
            for u in re.findall(r'https?://[^\s<>`\"\)\]]+',line):
                split=urllib.parse.urlsplit(u.rstrip('.,;'));clean=urllib.parse.urlunsplit((split.scheme,split.hostname or '',split.path,'',''))
                urls.append({'url':clean,'path':rel,'line':number,'meaning':'local cited URL only; not fetched and not itself a license grant','query_userinfo_redacted':bool(split.query or split.username)})
            if f in licensefiles and any(phrase in line for phrase in ['own systems and private packages','No license is granted','Third-party works','not an independent verification','Permission is hereby granted','above copyright notice','dual licensed']):
                clauses.append({'path':rel,'line':number,'text':line[:230]})
    full_private=[f for f in licensefiles if 'PAISHU Proprietary License' in texts[f.relative_to(P).as_posix()] and 'No license is granted to any other person' in texts[f.relative_to(P).as_posix()] and 'own systems and private packages' in texts[f.relative_to(P).as_posix()]]
    grants=[f for f in licensefiles if 'Permission is hereby granted' in texts[f.relative_to(P).as_posix()] and 'copyright notice' in texts[f.relative_to(P).as_posix()]]
    if full_private:
        classification='documented_private_only_proprietary_boundary';disambiguated=True;conclusion='Local LICENSE explicitly allows PAISHU-owned/authorized covered material inside own systems/private packages; forbids others distributing without written permission; provenance of every component is expressly not independently verified.';need='For public/colleague distribution obtain rights-holder written permission for exact package/components and resolve any separate third-party rights; no Source reclassification to public grant.'
    elif grants:
        classification='partial_component_license_evidence_whole_skill_unresolved';disambiguated=True;conclusion='Concrete permissive component license texts exist. They bind only identified upstream/dependency components, not the whole Skill. MIT notice-retention conditions remain; JSZip records explicit MIT-or-GPLv3 choice.';need='Verify covered component artifact/version/hash matches local attribution and retain notices; obtain explicit rights/ownership basis for remaining original Skill implementation before whole-Skill redistribution.'
    elif row['license']=='PAISHU-Proprietary':
        classification='proprietary_declaration_without_license_text';disambiguated=True;conclusion='Entry/source-attribution asserts PAISHU-owned original adapter/asset and owner-controlled sharing, but no full license text or independent ownership verification is present.';need='Owner may document exact covered material, provenance and private/public sharing terms; current declaration alone does not grant redistribution.'
    elif row['license']=='Unspecified':
        classification='identified_vendor_archive_without_license_grant';disambiguated=True;conclusion='Source-attribution identifies vendor download/version/archive hash and explicitly records no separate license file. A downloadable archive is not a redistribution grant.';need='Obtain authoritative vendor license or written rights-holder permission covering exact archive/version and bundled scripts.'
    else:
        classification='missing_applicable_license_and_ownership_proof';disambiguated=False;conclusion='No applicable license text or complete ownership/redistribution grant found in scoped local entrypoint and source/README/license metadata. Canonical location and local-use registry are not proof of rights.';need='Supply exact upstream/author identity and authority-backed license text for this Skill/version, or an ownership/commission chain plus explicit distribution terms.'
    assess.append({'name':row['name'],'canonical_path':row['path'],'registered_source_match':True,'skill_sha256':sha(skill),'registry_status':row['redistribution_status'],'registry_license':row['license'],'local_use_ok_registered':row['local_use_ok'],'classification':classification,'local_evidence_disambiguates_boundary':disambiguated,'public_redistribution_rights_granted':False,'new_rights_granted_by_this_audit':False,'license_files':[f.relative_to(P).as_posix() for f in licensefiles],'component_grant_files':[f.relative_to(P).as_posix() for f in grants],'file_name_inventory_sha256':hashlib.sha256(packed(sorted(filenames))).hexdigest(),'proof_files':evidence,'local_source_url_metadata':urls,'license_clauses':clauses,'conclusion':conclusion,'remaining_required_evidence':need,'source_changes_applied':False})
assert {x['name'] for x in assess}=={x['name'] for x in manual}
for rel,hash_ in proofs.items():assert sha(P/rel)==hash_
for rel,hash_ in pre.items():assert sha(P/rel)==hash_
rows=OUT/'G05-213-ITEMS.jsonl';rows.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in assess))
counts=dict(collections.Counter(x['classification'] for x in assess));summary={'schema_version':'paishu/g05-local-rights-evidence/1','created_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'local_evidence_assessment_complete_pending_Primary_acceptance','mutation_authority':False,'scope':'213 exact manual-review-required entries in current338 Source registry; local evidence only','frozen_inputs':pre,'manual_names_sha256':hashlib.sha256(packed([x['name'] for x in assess])).hexdigest(),'manual_count':213,'classification_counts':counts,'locally_disambiguated_boundaries':[x['name'] for x in assess if x['local_evidence_disambiguates_boundary']],'remaining_missing_whole_skill_license_proof':[x['name'] for x in assess if not x['local_evidence_disambiguates_boundary']],'all_213_public_distribution_remain_ungranted':True,'public_rights_granted_count':0,'local_use_registry_preserved':True,'proof_file_count':len(proofs),'proof_recheck':'all regular non-symlink confined files exist with exact SHA; no input/evidence drift','items_path':str(rows.relative_to(P)),'items_sha256':sha(rows),'license_text_scope':'private grants only for owned/authorized covered material; permissive grant files limited to identified components; no whole-skill inference','source_plan_only':['If rights owner supplies missing exact evidence, stage narrow source-attribution/license metadata candidate bound to pre/post hashes for Primary/Root review; do not blanket stamp MIT or alter Source status to green.','No Source/Current rebuild needed for this evidence-only report; any future approved Source license metadata edit must re-freeze affected Source selection separately.'],'not_performed':['network access','upstream verification','external messaging','installation','Source/Live/Current/Queue/Host mutation','new rights approval','G07/G08/G11/G12/G13/UI work'],'limitations':['Local provenance declarations/ZIP hashes were recorded, not independently authenticated against original archives or remote rights owners.','Scoped absence searches covered SKILL.md, all named license/copying/notice files recursively, README and source/attribution/provenance documents; no claim that every executable dependency is globally cleared.']}
(OUT/'G05-SUMMARY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n');(OUT/'G05-PROOF-INDEX.json').write_text(json.dumps(proofs,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'counts':counts,'items_sha':sha(rows),'summary_sha':sha(OUT/'G05-SUMMARY.json'),'proof_count':len(proofs)},indent=2))
