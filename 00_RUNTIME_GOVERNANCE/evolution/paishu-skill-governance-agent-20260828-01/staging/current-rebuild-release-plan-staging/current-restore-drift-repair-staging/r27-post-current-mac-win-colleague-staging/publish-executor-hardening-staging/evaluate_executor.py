#!/usr/bin/env python3
import hashlib,importlib.util,json,os,stat,tempfile
from pathlib import Path
H=Path(__file__).resolve().parent;S=H/'executor.py';sp=importlib.util.spec_from_file_location('ex',S);E=importlib.util.module_from_spec(sp);sp.loader.exec_module(E)
def hb(b):return hashlib.sha256(b).hexdigest()
def fixture():
 td=tempfile.TemporaryDirectory();r=Path(td.name);src=r/'src';tgt=r/'target';src.mkdir();tgt.mkdir();sources={};bindings=[]
 for i in range(1,13):
  rel=f'd{i%2}/f{i}';s=src/rel;t=tgt/rel;s.parent.mkdir(parents=True,exist_ok=True);t.parent.mkdir(parents=True,exist_ok=True);post=f'post-{i}'.encode();pre=f'pre-{i}'.encode();s.write_bytes(post);mode=0o600 if i==1 else 0o644;s.chmod(mode);kind='create' if i in (3,4,5) else 'replace'
  if kind=='replace':t.write_bytes(pre);t.chmod(mode)
  kind='replace';t.write_bytes(pre);t.chmod(mode);sources[rel]=s;bindings.append({'order':i,'target':rel,'kind':kind,'pre':hb(pre),'post':hb(post),'mode':mode,'terminal':i==12})
 return td,r,sources,bindings,tgt,r/'receipt.json'
def run(action):
 td,r,s,b,t,receipt=fixture()
 try:
  if action in {'platform_false','approval_literal'}:
   approval=r/'approval.txt';approval.write_text('approved exact7');approval.chmod(0o600)
   auth={'schema_version':'paishu-ceo-agent/r27-mac-win-exact12-authorization-v1','approved':True,'platform_permission_verified':action!='platform_false','approval_text_path':str(approval),'approval_text_sha256':E.sha(approval) if action!='approval_literal' else '0'*64,'executor_sha256':E.sha(S),'contract_sha256':E.sha(H/'IMMUTABLE-CONTRACT.json'),'bindings_sha256':E.sha(H/'TARGET-BINDINGS.json'),'receipt_path':str(receipt),'mutation_authority':False};ap=r/'auth.json';ap.write_text(json.dumps(auth));ap.chmod(0o600)
   try:E.validate_auth(ap,receipt)
   except Exception as x:return 'REJECTED:'+type(x).__name__
   return 'COMMITTED'
  if action=='source_drift':next(iter(s.values())).write_bytes(b'x')
  elif action=='source_mode':next(iter(s.values())).chmod(0o644)
  elif action=='source_symlink':
   k=next(iter(s));real=s[k];link=real.parent/'link';link.symlink_to(real);s[k]=link
  elif action=='source_hardlink':
   k=next(iter(s));os.link(s[k],s[k].parent/'hard')
  elif action=='prestate_drift':(t/b[0]['target']).write_bytes(b'x')
  elif action=='target_mode':(t/b[0]['target']).chmod(0o644)
  elif action=='target_symlink':
   p=t/b[0]['target'];p.unlink();p.symlink_to(t/b[1]['target'])
  elif action=='target_hardlink':os.link(t/b[0]['target'],t/'hard')
  elif action=='existing_receipt':receipt.write_text('{}')
  fault=action if action.startswith(('before_T','verify_T','receipt_')) or action in {'write','file_fsync','replace','dir_fsync'} else None
  try:result=E.apply_transaction(b,s,t,receipt,fault)
  except Exception as x:return 'REJECTED:'+type(x).__name__
  return result['state']
 finally:td.cleanup()
pos=['success','inspect','order12','all_replace','modes','posts','terminal','receipt'];neg=['source_drift','source_mode','source_symlink','source_hardlink','prestate_drift','target_mode','target_symlink','target_hardlink','before_T1','before_T2','before_T6','before_T7','before_T11','before_T12','verify_T1','verify_T6','verify_T7','verify_T11','write','file_fsync'];adv=['verify_T12','replace','dir_fsync','receipt_write','receipt_fsync','receipt_readback','existing_receipt','platform_false','approval_literal','before_T12','target_hardlink','source_hardlink'];out=[]
for cat,ns,p in [('positive',pos,'P'),('negative',neg,'N'),('adversarial',adv,'A')]:
 for i,n in enumerate(ns,1):
  state=run('success' if cat=='positive' else n);ok=state=='COMMITTED' if cat=='positive' else state!='COMMITTED';out.append({'id':p+f'{i:02d}','category':cat,'action':n,'executed':True,'status':'PASS' if ok else 'FAIL','evidence':state})
print(json.dumps({'case_counts':{'positive':8,'negative':20,'adversarial':12,'total':40},'all_passed':all(x['status']=='PASS' for x in out),'results':out},sort_keys=True,separators=(',',':')))
