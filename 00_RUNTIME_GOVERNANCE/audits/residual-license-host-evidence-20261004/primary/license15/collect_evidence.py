"""Bounded source correspondence evidence; no installation or rights mutation."""
from pathlib import Path
import urllib.request, json, hashlib, zipfile, io, difflib, datetime, stat

OUT=Path(__file__).resolve().parent
ROOT=Path.cwd()
STAMP=datetime.datetime.now(datetime.timezone.utc).isoformat()
SOURCE=ROOT/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json'
EXPECTED='503e5fa9cc7dda32ee0b99c6205e2237322b6eb09c87c211e894efed5289f1b5'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(SOURCE.read_bytes())==EXPECTED
names=['cloudflare-deploy','netlify-deploy','playwright','playwright-interactive','render-deploy','screenshot','security-best-practices','security-threat-model','sentry','figma-code-connect-components','figma-create-design-system-rules','figma-implement-design','figma-use','gsap-react','vercel-react-best-practices']
rows={r['name']:r for r in json.loads(SOURCE.read_text())['records']}
network=[]
def write(p,b):
    q=OUT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
def js(p,obj):write(p,(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode())
def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'PAISHU-bounded-source-review'})
    with urllib.request.urlopen(req,timeout=60) as r:
        b=r.read(50_000_001)
        assert len(b)<=50_000_000
        network.append({'url':url,'resolved_url':r.url,'status':r.status,'bytes':len(b),'sha256':sha(b),'observed_at':STAMP})
        return b
def snapshot(repo):
    b=fetch('https://api.github.com/repos/'+repo+'/commits/main');d=json.loads(b);commit=d['sha']
    js('network/'+repo.replace('/','-')+'-commit.json',{'url':'https://api.github.com/repos/'+repo+'/commits/main','sha':commit,'tree':d['commit']['tree'],'date':d['commit']['committer']['date']})
    tree=json.loads(fetch('https://api.github.com/repos/'+repo+'/git/trees/'+commit+'?recursive=1'))
    assert tree.get('truncated') is False
    js('network/'+repo.replace('/','-')+'-tree.json',tree)
    z=zipfile.ZipFile(io.BytesIO(fetch('https://codeload.github.com/'+repo+'/zip/'+commit)))
    blobs={}
    for info in z.infolist():
        if info.is_dir():continue
        p='/'.join(info.filename.split('/')[1:]);assert not p.startswith('/') and '..' not in Path(p).parts
        mode=info.external_attr>>16
        if stat.S_ISLNK(mode):continue
        blobs[p]=z.read(info)
    return {'repo':repo,'commit':commit,'blobs':blobs,'tree':tree}
def inventory(p):
    result=[]
    for f in sorted(p.rglob('*')):
        if f.is_symlink():result.append({'path':str(f.relative_to(p)),'type':'symlink','target':str(f.readlink())});continue
        if f.is_file():
            b=f.read_bytes();result.append({'path':str(f.relative_to(p)),'type':'file','size':len(b),'sha256':sha(b)})
    return result
snaps={r:snapshot(r) for r in ['openai/skills','greensock/gsap-skills','vercel-labs/agent-skills']}
summary=[]
for n in names:
    row=rows[n];assert row['redistribution_status']=='license-recorded-review-before-sharing'
    repo='greensock/gsap-skills' if n=='gsap-react' else 'vercel-labs/agent-skills' if n=='vercel-react-best-practices' else 'openai/skills'
    snap=snaps[repo];prefix='skills/gsap-react/' if n=='gsap-react' else 'skills/react-best-practices/' if n=='vercel-react-best-practices' else 'skills/.curated/'+n+'/'
    official={p[len(prefix):]:b for p,b in snap['blobs'].items() if p.startswith(prefix)}
    assert official and 'SKILL.md' in official
    local=ROOT/row['path'];before=inventory(local);matrix=[];diff=[];notices=[]
    for rel,b in official.items():write('assets/'+n+'/official/'+rel,b)
    legal={p:b for p,b in snap['blobs'].items() if '/' not in p and (p.lower().startswith(('license','notice','copying','copyright')))}
    for p,b in legal.items():write('assets/'+n+'/official-root/'+p,b)
    for item in before:
        rel=item['path'];entry=dict(item)
        if item['type']!='file':entry['correspondence']='unresolved_symlink';matrix.append(entry);continue
        b=(local/rel).read_bytes();up=official.get(rel)
        if up is None:
            # Root license applies only when exact text matches actual root bytes.
            roots=[p for p,v in legal.items() if b==v]
            entry['correspondence']='exact_root_legal' if roots else 'local_only_unproved'
            entry['official_root_matches']=roots
        else:
            entry.update(official_sha256=sha(up),official_url='https://github.com/'+repo+'/blob/'+snap['commit']+'/'+prefix+rel)
            entry['correspondence']='exact' if up==b else 'adapted_or_different'
        if up!=b:
            try:
                a=(up or b'').decode('utf8');c=b.decode('utf8')
                diff.extend(difflib.unified_diff(a.splitlines(keepends=True),c.splitlines(keepends=True),fromfile='official/'+rel if up is not None else '/dev/null',tofile='local/'+rel))
            except UnicodeDecodeError:diff.append('Binary difference: '+rel+'; use full byte hashes.\n')
        try:
            t=b.decode('utf8');lines=[{'line':i+1,'text':s} for i,s in enumerate(t.splitlines()) if any(w in s.lower() for w in ['copyright','license','attribution','notice'])]
            if lines:notices.append({'path':rel,'lines':lines})
        except UnicodeDecodeError:pass
        matrix.append(entry)
    missing=[{'path':p,'sha256':sha(b),'size':len(b)} for p,b in official.items() if p not in {x['path'] for x in before}]
    after=inventory(local);assert before==after
    js('assets/'+n+'/source-row.json',row);js('assets/'+n+'/before-inventory.json',before);js('assets/'+n+'/after-inventory.json',after)
    write('assets/'+n+'/adaptation.diff',''.join(diff).encode());js('assets/'+n+'/local-notice-readset.json',notices)
    counts={s:sum(x['correspondence']==s for x in matrix) for s in sorted({x['correspondence'] for x in matrix})}
    licensefiles=[{'path':p,'sha256':sha(b),'size':len(b),'url':'https://github.com/'+repo+'/blob/'+snap['commit']+'/'+prefix+p,'scope':'upstream_skill_subtree'} for p,b in official.items() if Path(p).name.lower().startswith(('license','notice','copying','copyright'))]
    licensefiles += [{'path':p,'sha256':sha(b),'size':len(b),'url':'https://github.com/'+repo+'/blob/'+snap['commit']+'/'+p,'scope':'upstream_repository; inspect more specific subtree licenses'} for p,b in legal.items()]
    packet={'schema_version':'cco-source-evidence/v1','name':n,'observed_at':STAMP,'source_review_pre_hash':EXPECTED,'official_repo':repo,'commit':snap['commit'],'prefix':prefix,'source_row':row,'full_local_scope':row['path'],'local_files':len(before),'inventory_sha256':sha(json.dumps(before,sort_keys=True).encode()),'before_after_equal':True,'matrix':matrix,'missing_local_upstream_files':missing,'official_license_notice_bytes':licensefiles,'correspondence_counts':counts,'historical_install_provenance':'not_established','review_status':'partial','recommend_reviewed':False,'residual_risk':['Current fixed-commit correspondence is not historical intake proof.','PAISHU local-only and changed contributions require owner authority or independent rights evidence.','Full license text and notices require substantive applicability review before promotion.'],'mutation_authority':False}
    js('assets/'+n+'/matrix.json',packet)
    summary.append({k:packet[k] for k in ['name','official_repo','commit','local_files','correspondence_counts','official_license_notice_bytes','review_status','recommend_reviewed']})
    print(n,counts,flush=True)
js('NETWORK-READSET.json',network);js('CANDIDATE-MANIFEST.json',{'created_at':STAMP,'authority_scope':'audit-candidate','source_hash':EXPECTED,'mutation_authority':False,'assets':summary})
assert sha(SOURCE.read_bytes())==EXPECTED
print('SOURCE unchanged',EXPECTED)
