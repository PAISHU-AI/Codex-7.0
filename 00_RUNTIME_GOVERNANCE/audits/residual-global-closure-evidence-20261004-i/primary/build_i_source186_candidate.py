from pathlib import Path
import json,hashlib,difflib,datetime,stat
P=Path(__file__).resolve().parents[4]
B=P/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary'
O=B/'source186';O.mkdir(exist_ok=False)
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda o:json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def output(rel,bs):
 f=O/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(bs);return str(f.relative_to(P))
legacy=json.loads((B/'license-next/EXACT-CANDIDATE-PLAN.json').read_text())
repair=json.loads((B/'original-install2-repaired/EXACT-ORIGINAL2-REPAIRED-PLAN.json').read_text())
rows={r['target']:dict(r) for r in legacy['targets']}
for r in repair['targets']:
 rows[r['target']]={**r,'pre_sha256':r['actual_current_pre_sha256']}
assert len(rows)==179
for r in rows.values():
 target=P/r['target'];assert (H(target.read_bytes()) if target.exists() else None)==r['pre_sha256']
 data=(P/r['candidate_path']).read_bytes();assert H(data)==r['post_sha256']
 r['expected_mode']=format(stat.S_IMODE(target.stat().st_mode),'04o') if target.exists() else '0644'
names=['cloudflare-deploy','security-best-practices','playwright','playwright-interactive','render-deploy','sentry']
now=datetime.datetime.now(datetime.timezone.utc).isoformat();commit='49f948faa9258a0c61caceaf225e179651397431'
mit=Path('portable-runtime/.codex/skills/netlify-deploy/references/source-attribution.md').read_text().split('```text\n',1)[1].split('\n```',1)[0]
for n in names:
 a=json.loads((B/'license-next/assets'/n/'I-REVIEW-PACKET.json').read_text())
 root='portable-runtime/.codex/skills/'+n
 inventory=[]
 for orig in a['pre_inventory']:
  rel=root+'/'+orig['path'];data=(P/rows[rel]['candidate_path']).read_bytes() if rel in rows else (P/rel).read_bytes()
  inventory.append({'path':orig['path'],'sha256':H(data),'size':len(data)})
 # Add precisely authored contribution sidecar, excluding this new self-referential note.
 if n in ['render-deploy','sentry']:
  rel=root+'/references/paishu-contribution-license.txt';data=(P/rows[rel]['candidate_path']).read_bytes()
  inventory.append({'path':'references/paishu-contribution-license.txt','sha256':H(data),'size':len(data)})
 inventory.sort(key=lambda x:x['path']); digest=H(J(inventory))
 legal='\n'.join(f"- `{x['path']}`：SHA-256 `{x['sha256']}`，完整上游法律文本和原版权声明保留。" for x in a['official_license_notice_bytes'])
 explanation=(f"原有 {a['local_files']} 个本地文件中，修改差异仅为已记录的格式归一化与可见修改声明。" if n in ['cloudflare-deploy','security-best-practices'] else f"原有 {a['local_files']} 个文件在恢复完整官方 LICENSE 后均与固定官方字节对应。" if n in ['playwright','playwright-interactive'] else f"原有 {a['local_files']} 个文件中，仅安装引导段落与可见修改声明为新 PAISHU 贡献，其余对应固定官方字节。旧未知安装文字已被完全替换，不追溯授予其权利。新贡献仅受 `references/paishu-contribution-license.txt` 中按段落 SHA 限定的 MIT 约束。")
 text=f'''# {n} 来源与许可审查记录

{explanation}
本页为新增的 PAISHU 原创证据记录，不属于原上游文件；
新增记录和贡献文件不宣称为官方原始字节，不证明历史安装起点。

- 固定官方来源：https://github.com/openai/skills/tree/{commit}/{a['prefix']}
- 固定提交：`{commit}`。
- 本地子树：`{root}`。
{legal}
- 本记录形成时的适用文件库存摘要 SHA-256：`{digest}`。
- 摘要算法：按相对 path 排序，逐行含 path、sha256、size；UTF-8 JSON，
  ensure_ascii=false、sort_keys=true、separators=(逗号,冒号)，不附换行。
  库存包括已明确的新贡献旁文件，不包括本页自身。

| 适用本地文件 | SHA-256 | 字节数 |
|---|---|---|
'''
 text+='\n'.join(f"| `{x['path']}` | `{x['sha256']}` | {x['size']} |" for x in inventory)
 text+='''

本记录的 reviewed 仅覆盖上述本地文件的来源表达、适用许可与归属审查。
不涵盖外部库实际运行、第三方依赖安装、服务账号、资源权限或部署。
Apache 许可不授予商标；logo/图标独立权利不自动包含在此接受范围。
不把上游版权改为 PAISHU，不授权旧未知 wrapper，也不是整包公开分发批准。

## 本页新增记录的许可

下列 MIT 仅覆盖本页新增的 PAISHU 证据记录文字。
原上游与独立贡献部分仍分别保留其原声明和适用许可。

```text
'''+mit+'\n```\n\n'+f'<!-- PAISHU_META created_at={now} updated_at={now} last_verified_at={now} authority_scope=portable source_hash=sha256:{digest} freshness_status=current supersedes=none superseded_by=none -->\n'
 target=root+'/references/source-attribution.md';assert not (P/target).exists()
 data=text.encode();cp=output(Path('candidate')/target,data)
 rows[target]={'target':target,'pre_sha256':None,'post_sha256':H(data),'candidate_path':cp,'operation':'create','expected_mode':'0644'}
 output(Path('inventories')/(n+'.json'),json.dumps(inventory,ensure_ascii=False,indent=2).encode()+b'\n')
reviewpath='00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json';pre=(P/reviewpath).read_bytes();review=json.loads(pre);before=json.loads(pre)
for r in review['records']:
 if r['name'] in names:
  assert r['redistribution_status']=='license-recorded-review-before-sharing'
  r.update({'source_review':'canonical portable runtime; adjacent license and source attribution recorded','redistribution_status':'reviewed-license-and-attribution','license_evidence':r['path']+'/LICENSE.txt','attribution_evidence':r['path']+'/references/source-attribution.md'})
assert [r for r in review['records'] if r['name'] not in names]==[r for r in before['records'] if r['name'] not in names]
assert {k:v for k,v in review.items() if k!='records'}=={k:v for k,v in before.items() if k!='records'}
data=(json.dumps(review,ensure_ascii=False,indent=2)+'\n').encode();cp=output(Path('candidate')/reviewpath,data)
rows[reviewpath]={'target':reviewpath,'pre_sha256':H(pre),'post_sha256':H(data),'candidate_path':cp,'operation':'replace_exact_six_rows_only','expected_mode':format(stat.S_IMODE((P/reviewpath).stat().st_mode),'04o')}
assert len(rows)==186
all_diff=[]
for r in sorted(rows.values(),key=lambda x:x['target']):
 target=P/r['target'];old=target.read_bytes() if target.exists() else b'';new=(P/r['candidate_path']).read_bytes()
 assert H(new)==r['post_sha256']
 all_diff.extend(difflib.unified_diff(old.decode().splitlines(True),new.decode().splitlines(True),fromfile='current/'+r['target'],tofile='candidate/'+r['target']))
output('SOURCE186-FULL.diff',''.join(all_diff).encode())
plan={'schema':'paishu-root-source-cas-plan-v1','candidate_only':True,'mutation_authority':False,'target_count':186,'targets':sorted(rows.values(),key=lambda x:x['target']),'counts_current':{'manual':206,'recorded':73,'reviewed':59},'counts_intended_if_independently_accepted_and_physically_applied':{'manual':206,'recorded':67,'reviewed':65},'source_review_rows_changed':names,'unchanged_other_records':332,'dependencies':{'prior_177_plan_sha256':H((B/'license-next/EXACT-CANDIDATE-PLAN.json').read_bytes()),'repaired_original4_plan_sha256':H((B/'original-install2-repaired/EXACT-ORIGINAL2-REPAIRED-PLAN.json').read_bytes()),'astra_177_receipt_sha256':H((B/'astra-license-review/REVIEW-RECEIPT.json').read_bytes()),'astra_repaired_original4':'pending'},'lifecycle_order':['Root historical H193 control','native terminate H193 to194 and same-ID fresh I successor','Root exact Source186 approval and atomic CAS','SourceSnapshot exact1','exact changed Live leaves with platform','fresh STATUS/AUDIT and required exact14','fresh source policy/envelope and zero-write Memory settlement','Current exact6 approval and platform','native required7 and closeout'], 'exclusions':['Source engine changes','original raw Memory writes','accounts/providers','external publication','trademarks/logos rights','old unknown copyright grant'], 'trace_guard':{'B0':'actual current Source186 targets','B1':'frozen intended candidates','B2':'same as B1, no cleanup','scope':'6 source-review rows and licensing corrections only'}}
output('EXACT-SOURCE186-PLAN.json',(json.dumps(plan,ensure_ascii=False,indent=2)+'\n').encode())
print('PLAN',H((O/'EXACT-SOURCE186-PLAN.json').read_bytes()),'DIFF',H((O/'SOURCE186-FULL.diff').read_bytes()),'target_count',len(rows),'Source writes 0')
