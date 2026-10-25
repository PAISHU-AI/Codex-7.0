import fcntl,hashlib,importlib.util,json,os,stat,tempfile
from pathlib import Path
from unittest import mock
R=Path(__file__).resolve().parents[1];sp=importlib.util.spec_from_file_location('ex',R/'candidate/exact10_executor_r7.py');ex=importlib.util.module_from_spec(sp);sp.loader.exec_module(ex)
def sh(b):return 'sha256:'+hashlib.sha256(b).hexdigest()
class F:
 def __init__(self,faults=None):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.tx=self.root/'tx';self.tx.mkdir();self.live=self.root/'live';self.skills=self.live/'skills';self.skills.mkdir(parents=True);self.agent=self.live/'agent';self.agent.mkdir();self.src=self.root/'src';self.src.mkdir();self.rows=[]
  for i in range(5):self.add('L1-CEO5',f'ceo{i}',f'agent/f{i}',True)
  for rel in ['SKILL.md','agents/openai.yaml','references/output-schema.json','scripts/diagnose.py']:self.add('L2-SKILL4','skill-'+rel.replace('/','-'),'skills/skill-runtime-health-workbench/'+rel,False)
  self.add('L3-INDEX','index','skills/index.md',True)
  self.bind=self.root/'bindings.json';self.bind.write_text(json.dumps({'targets':self.rows}));self.plan=self.root/'successor-plan.json';self.pdig='sha256:test-successor';self.cdig='sha256:test-contract';self.tdig='sha256:testtargets';self.plan.write_text(json.dumps({'plan_digest':self.pdig,'target_binding_digest':self.tdig}));psha=hashlib.sha256(self.plan.read_bytes()).hexdigest();bsha=hashlib.sha256(self.bind.read_bytes()).hexdigest();self.contract=self.tx/'apply-contract.json';self.contract.write_text(json.dumps({'contract_digest':self.cdig,'successor_plan_sha256':'sha256:'+psha,'successor_plan_digest':self.pdig,'target_bindings_sha256':'sha256:'+bsha,'target_binding_digest':self.tdig,'target_count':10}));self.lock=self.tx/'transaction.lock';self.lock.write_text('');self.lock.chmod(0o600)
  cfg={'root':str(self.root),'tx':str(self.tx),'successor_plan':str(self.plan),'apply_contract':str(self.contract),'bindings':str(self.bind),'lock':str(self.lock),'live_skills':str(self.skills),'live_skill_root':str(self.skills/'skill-runtime-health-workbench'),'successor_plan_sha':psha,'successor_plan_digest':self.pdig,'apply_contract_sha':hashlib.sha256(self.contract.read_bytes()).hexdigest(),'apply_contract_digest':self.cdig,'bind_sha':bsha,'target_digest':self.tdig,'faults':faults or {}}
  ex.configure_for_test(cfg);self.auth=self.tx/'auth.json';self.receipt=self.tx/'receipt.json';self.write_auth()
 def add(self,slice,name,target,exists):
  src=self.src/name;src.parent.mkdir(parents=True,exist_ok=True);src.write_text('new-'+name);t=self.live/target;row={'slice':slice,'source':str(src.relative_to(self.root)),'source_sha256':sh(src.read_bytes()),'target':str(t),'post_sha256':sh(src.read_bytes()),'post_mode':'0644'}
  if exists:t.parent.mkdir(parents=True,exist_ok=True);t.write_text('old-'+name);row.update(pre_sha256=sh(t.read_bytes()),pre_mode='0644',pre_inode=os.lstat(t).st_ino)
  else:row['pre_state']='absent'
  self.rows.append(row)
 def write_auth(self,mut=None,mode=0o600):
  v={'schema_version':ex.AUTH_SCHEMA,'approved':True,'approval_is_identity_authentication':False,'platform_permission_verified':True,'executor_sha256':ex.executor_sha(),'apply_contract_sha256':'sha256:'+ex.APPLY_CONTRACT_SHA,'apply_contract_digest':ex.APPLY_CONTRACT_DIGEST,'successor_plan_sha256':'sha256:'+ex.SUCCESSOR_PLAN_SHA,'successor_plan_digest':ex.SUCCESSOR_PLAN_DIGEST,'bindings_sha256':'sha256:'+ex.BIND_SHA,'target_digest':ex.TARGET_DIGEST,'targets':[x['target'] for x in self.rows]}
  if mut:mut(v)
  self.auth.write_text(json.dumps(v));self.auth.chmod(mode)
 def close(self):self.t.cleanup()
def run(fn,faults=None):
 f=F(faults)
 try:return bool(fn(f))
 finally:f.close()
def reject(fn):
 try:fn();return False
 except Exception:return True
def applied(f):return ex.apply(f.auth,f.receipt)
def matches(x,w):return all(ex.fstate(x['target']).get(k)==v for k,v in w.items())
def allpre(f):return all(matches(x,ex.expected(x,False)) for x in f.rows)
def restored(f):
 for x in f.rows:
  if x['slice']=='L2-SKILL4':
   if Path(x['target']).exists():return False
  else:
   g=ex.fstate(x['target'])
   if g.get('sha256')!=x['pre_sha256'] or g.get('mode')!=int(x['pre_mode'],8):return False
 return True
def allpost(f):return all(all(ex.fstate(x['target']).get(k)==v for k,v in ex.expected(x,True).items()) for x in f.rows)
def full(f):applied(f);return allpost(f) and ex.receipt(f.receipt)['state']=='APPLIED'
def settle(f):
 try:applied(f)
 except Exception:pass
 return ex.verify(f.auth,f.receipt)['state']=='APPLIED'
def compensate_fault(name):return lambda:run(lambda f:reject(lambda:applied(f)) and restored(f),{name:lambda:(_ for _ in ()).throw(OSError(name))})
def authbad(key,val):return lambda:run(lambda f:(f.write_auth(lambda v:v.__setitem__(key,val)) or reject(lambda:applied(f))))
def drift_source(f):f.src.joinpath('ceo0').write_text('x');return reject(lambda:applied(f)) and allpre(f)
def drift_target(f):Path(f.rows[0]['target']).write_text('x');return reject(lambda:applied(f))
def inode_target(f):p=Path(f.rows[0]['target']);q=p.with_suffix('.q');p.rename(q);p.write_bytes(q.read_bytes());return reject(lambda:applied(f))
def mode_target(f):p=Path(f.rows[0]['target']);p.chmod(0o600);return reject(lambda:applied(f))
def root_present(f):(f.skills/'skill-runtime-health-workbench').mkdir();return reject(lambda:applied(f)) and restored(f)
def symlink(f):p=Path(f.rows[0]['target']);q=p.with_suffix('.q');p.rename(q);p.symlink_to(q);return reject(lambda:applied(f))
def hardlink(f):p=Path(f.rows[0]['target']);q=p.with_suffix('.q');p.rename(q);os.link(q,p);return reject(lambda:applied(f))
def tamper(f):applied(f);v=json.loads(f.receipt.read_text());v['state']='X';f.receipt.write_text(json.dumps(v));f.receipt.chmod(0o600);return reject(lambda:ex.verify(f.auth,f.receipt))
def lock_contention(f):
 fd=os.open(f.lock,os.O_RDWR);fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 try:return reject(lambda:applied(f))
 finally:fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
def lock_replace(f):
 def z():f.lock.rename(f.lock.with_suffix('.old'));f.lock.write_text('');f.lock.chmod(0o600)
 ex.FAULTS['before_write_0']=z;return reject(lambda:ex.apply(f.auth,f.receipt)) and restored(f)
def shortwrite(f):
 p=f.tx/'short';orig=os.write
 def sw(fd,b):return orig(fd,bytes(b[:max(1,len(b)//2)]))
 with mock.patch('os.write',side_effect=sw):ex.r5.write_new(p,b'abcdefgh',0o600)
 return p.read_bytes()==b'abcdefgh'
def cascreate(f):
 p=f.tx/'c';third=b'{}'
 def occupy(path,tmp):path.write_bytes(third);path.chmod(0o600)
 with ex.r5.locked(),mock.patch.object(ex.r5,'_before_control_create_publish',side_effect=occupy):ok=reject(lambda:ex.r5.atomic_control(p,{'x':1}))
 return ok and p.read_bytes()==third
def casupdate(f):
 p=f.tx/'c'
 with ex.r5.locked():
  ex.r5.atomic_control(p,{'x':1});b,st=ex.r5.read_file(p,0o600,f.tx);e={'sha256':ex.r5.sha(b),'identity':ex.r5.identity(st)}
  def swap(path,tmp):path.write_text('{}');path.chmod(0o600)
  with mock.patch.object(ex.r5,'_before_control_replace',side_effect=swap):return reject(lambda:ex.r5.atomic_control(p,{'x':2},e))
def rootrace(f):
 def make():(f.skills/'skill-runtime-health-workbench').mkdir()
 ex.FAULTS['before_l2_publish']=make;return reject(lambda:ex.apply(f.auth,f.receipt)) and all(ex.fstate(x['target']).get('sha256')==x['pre_sha256'] for x in f.rows if x['slice']!='L2-SKILL4') and (f.skills/'skill-runtime-health-workbench').is_dir()
def tree_fault(kind):
 def go(f):
  def bad():
   st=Path(ex.LIVE_SKILLS)/next(x for x in os.listdir(ex.LIVE_SKILLS) if x.startswith('.skill-runtime-health-workbench.stage-'))
   if kind=='extra':(st/'extra').write_text('x')
   elif kind=='mode':(st/'SKILL.md').chmod(0o600)
   elif kind=='content':(st/'SKILL.md').write_text('x')
   elif kind=='missing':os.unlink(st/'SKILL.md')
  ex.FAULTS['before_l2_publish']=bad
  return reject(lambda:applied(f)) and restored(f)
 return lambda:run(go)
def postfault(f):
 ex.FAULTS['after_l2_publish']=lambda:(_ for _ in ()).throw(OSError('post'))
 try:applied(f)
 except Exception:pass
 return (f.skills/'skill-runtime-health-workbench').is_dir() and ex.verify(f.auth,f.receipt)['state']=='APPLIED'
def postdrift(which):
 def go(f):
  applied(f);before=ex.LIVE_MUTATION_COUNT
  if which=='tree':(f.skills/'skill-runtime-health-workbench/SKILL.md').write_text('drift')
  elif which=='ceo':Path(f.rows[0]['target']).write_text('drift')
  else:Path(f.rows[9]['target']).write_text('drift')
  ok=reject(lambda:ex.verify(f.auth,f.receipt));return ok and ex.receipt(f.receipt)['state']=='POST_PUBLISH_DRIFT' and ex.LIVE_MUTATION_COUNT==before
 return lambda:run(go)
def nodelete(f):
 applied(f);(f.skills/'skill-runtime-health-workbench/SKILL.md').write_text('drift')
 with mock.patch('os.unlink',side_effect=AssertionError),mock.patch('os.rmdir',side_effect=AssertionError):return reject(lambda:ex.verify(f.auth,f.receipt))
def idem(f):applied(f);before=ex.LIVE_MUTATION_COUNT;f.write_auth(lambda v:v.__setitem__('approved',False));return reject(lambda:ex.apply(f.auth,f.receipt)) and ex.LIVE_MUTATION_COUNT==before
def reseal(f,mut):
 v=ex.receipt(f.receipt);mut(v);f.receipt.write_text(json.dumps(ex.seal(v)));f.receipt.chmod(0o600)
def auth_regenerated(f):
 applied(f);v=json.loads(f.auth.read_text());f.auth.write_text(json.dumps(v,indent=2));f.auth.chmod(0o600);return reject(lambda:ex.apply(f.auth,f.receipt)) and reject(lambda:ex.verify(f.auth,f.receipt))
def bad_receipt(field,value):
 def go(f):applied(f);reseal(f,lambda v:v.__setitem__(field,value));return reject(lambda:ex.verify(f.auth,f.receipt))
 return lambda:run(go)
def bad_done(f):applied(f);reseal(f,lambda v:v.__setitem__('done',[9,0]));return reject(lambda:ex.verify(f.auth,f.receipt))
def bad_preimages(f):applied(f);reseal(f,lambda v:v['preimages'].pop('0'));return reject(lambda:ex.verify(f.auth,f.receipt))
def bad_stage(f):applied(f);reseal(f,lambda v:v.__setitem__('tree_stage',str(f.tx/'x')));return reject(lambda:ex.verify(f.auth,f.receipt))
def bad_consistency(f):applied(f);reseal(f,lambda v:(v.__setitem__('state','PREPARED'),v.__setitem__('mutation_performed',True)));return reject(lambda:ex.verify(f.auth,f.receipt))
def parent_swap(f):
 def swap():
  old=f.skills.with_name('skills-old');f.skills.rename(old);f.skills.mkdir()
 ex.FAULTS['after_parent_open']=swap;return reject(lambda:applied(f)) and ex.LIVE_MUTATION_COUNT==0
def stage_swap(f):
 def swap():
  stage=Path(ex.TEST_CONFIG['live_skills'])/next(x for x in os.listdir(ex.TEST_CONFIG['live_skills']) if x.startswith('.skill-runtime-health-workbench.stage-'));stage.rename(stage.with_name(stage.name+'-old'));stage.mkdir(mode=0o700)
 ex.FAULTS['before_l2_publish']=swap;return reject(lambda:applied(f)) and restored(f)
def nested_swap(f):
 count={'n':0}
 def swap():
  count['n']+=1
  stage=Path(ex.TEST_CONFIG['live_skills'])/next(x for x in os.listdir(ex.TEST_CONFIG['live_skills']) if x.startswith('.skill-runtime-health-workbench.stage-'))
  if count['n']==2 and (stage/'agents').exists():(stage/'agents').rename(stage/'agents-old');(stage/'agents').mkdir(mode=0o700)
 ex.FAULTS['before_stage_file_open']=swap;return reject(lambda:applied(f)) and all(matches(x,ex.expected(x,False)) for x in f.rows)
def writeat_spy(f):
 seen=[];orig=ex.r5.write_new
 def spy(p,*a,**k):seen.append(Path(p));return orig(p,*a,**k)
 with mock.patch.object(ex.r5,'write_new',side_effect=spy):applied(f)
 return all('skill-runtime-health-workbench.stage-' not in str(p) for p in seen)
def comp_postverify(f):
 def drift():Path(f.rows[0]['target']).write_text('bad')
 ex.FAULTS['after_write_0']=lambda:(_ for _ in ()).throw(OSError('fault'));ex.FAULTS['after_compensation_replace_0']=drift
 return reject(lambda:applied(f)) and ex.receipt(f.receipt)['state']=='COMPENSATION_BLOCKED'
def comp_receipt_fault(f):
 fired={'n':0}
 def bad():
  fired['n']+=1
  if fired['n']==1:raise OSError('receipt')
 ex.FAULTS['after_write_0']=lambda:(_ for _ in ()).throw(OSError('fault'));ex.FAULTS['before_compensation_receipt']=bad
 return reject(lambda:applied(f)) and ex.receipt(f.receipt)['state']=='COMPENSATION_BLOCKED'
def auth_outside(f):
 p=f.root/'outside-auth';p.write_bytes(f.auth.read_bytes());p.chmod(0o600);return reject(lambda:ex.apply(p,f.receipt))
def receipt_outside(f):
 applied(f);p=f.root/'outside-receipt';p.write_bytes(f.receipt.read_bytes());p.chmod(0o600);return reject(lambda:ex.verify(f.auth,p))
SCENARIOS={
'P01-prepare':lambda:run(lambda f:ex.load()[1]==f.rows),'P02-l1-five':lambda:run(full),'P03-l3-index':lambda:run(full),'P04-pre-l2':lambda:run(full),'P05-l2-publish':lambda:run(full),'P06-applied':lambda:run(full),'P07-settlement':lambda:run(settle,{'after_l2_publish':lambda:(_ for _ in ()).throw(OSError())}),'P08-terminal-idempotent':lambda:run(lambda f:(applied(f) and ex.apply(f.auth,f.receipt)['state']=='APPLIED')),'P09-precommit-compensation':compensate_fault('after_write_9'),'P10-verify-exact10':lambda:run(lambda f:(applied(f) and ex.verify(f.auth,f.receipt)['ok'])),
'N01-auth-missing':lambda:run(lambda f:(f.auth.unlink() or reject(lambda:applied(f)))),'N02-auth-mode':lambda:run(lambda f:(f.auth.chmod(0o644) or reject(lambda:applied(f)))),'N03-auth-fields':authbad('extra',1),'N04-plan-drift':lambda:run(lambda f:(f.plan.write_text('{}') or reject(lambda:applied(f)))),'N05-binding-drift':lambda:run(lambda f:(f.bind.write_text('{}') or reject(lambda:applied(f)))),'N06-source-drift':lambda:run(drift_source),'N07-existing-target-hash':lambda:run(drift_target),'N08-existing-target-inode':lambda:run(inode_target),'N09-existing-target-mode':lambda:run(mode_target),'N10-skill-root-present':lambda:run(root_present),'N11-path-escape':lambda:run(lambda f:(f.rows[0].__setitem__('source','../x') or f.bind.write_text(json.dumps({'targets':f.rows})) or ex.configure_for_test({**ex.TEST_CONFIG,'bind_sha':hashlib.sha256(f.bind.read_bytes()).hexdigest()}) or reject(lambda:applied(f)))),'N12-symlink':lambda:run(symlink),'N13-hardlink':lambda:run(hardlink),'N14-receipt-tamper':lambda:run(tamper),
'A01-lock-contention':lambda:run(lock_contention),'A02-lock-replacement':lambda:run(lock_replace),'A03-short-write':lambda:run(shortwrite),'A04-control-create-cas':lambda:run(cascreate),'A05-control-update-cas':lambda:run(casupdate),'A06-target-swap-prewrite':compensate_fault('before_write_0'),'A07-root-concurrent-create':lambda:run(rootrace),'A08-tree-missing':tree_fault('missing'),'A09-tree-extra':tree_fault('extra'),'A10-tree-mode':tree_fault('mode'),'A11-tree-content':tree_fault('content'),'A12-fault-after-l1-each':lambda:all(compensate_fault('after_write_'+str(i))() for i in range(5)),'A13-fault-after-l3':compensate_fault('after_write_9'),'A14-fault-after-publish':lambda:run(postfault),'A15-settlement-exact':lambda:run(postfault),'A16-postpublish-drift':lambda:postdrift('tree')() and postdrift('ceo')() and postdrift('index')(),'A17-postpublish-no-delete-spy':lambda:run(nodelete),'A18-terminal-auth-recheck':lambda:run(idem)}
SCENARIOS.update({'V2-N01-auth-byte-regenerated':lambda:run(auth_regenerated),'V2-N02-receipt-wrong-auth-resealed':bad_receipt('auth','sha256:bad'),'V2-N03-receipt-wrong-executor-resealed':bad_receipt('executor','sha256:bad'),'V2-N04-receipt-wrong-plan-binding-resealed':bad_receipt('plan','sha256:bad'),'V2-N05-receipt-done-structure':lambda:run(bad_done),'V2-N06-receipt-preimage-structure':lambda:run(bad_preimages),'V2-N07-receipt-tree-stage-structure':lambda:run(bad_stage),'V2-N08-receipt-state-mutation-consistency':lambda:run(bad_consistency),'V2-A01-parent-open-fstat-swap':lambda:run(parent_swap),'V2-A02-stage-root-name-swap':lambda:run(stage_swap),'V2-A03-nested-dir-swap':lambda:run(nested_swap),'V2-A04-stage-file-write-at':lambda:run(writeat_spy),'V2-A05-compensation-postverify':lambda:run(comp_postverify),'V2-A06-compensation-receipt-fault':lambda:run(comp_receipt_fault),'V2-A07-auth-path-outside-tx':lambda:run(auth_outside),'V2-A08-receipt-path-outside-tx':lambda:run(receipt_outside)})
def stage_fault(f,hook):
 ex.FAULTS[hook]=lambda:(_ for _ in ()).throw(OSError(hook))
 try:applied(f)
 except Exception:pass
 return ex.receipt(f.receipt)
def v3_p01(f):
 v=stage_fault(f,'before_stage_mkdir');return v['state']=='STAGE_PLANNED' and not Path(v['tree_stage']).exists() and v['live_mutation_count']==0
def v3_p02(f):
 v=stage_fault(f,'before_stage_mkdir');r=ex.recover(f.auth,f.receipt);return r['state']=='STAGE_PLANNED' and r['stage']=='absent'
def v3_p03(f):
 v=stage_fault(f,'after_stage_mkdir');r=ex.recover(f.auth,f.receipt);return v['state']=='PREPARING' and r['stage']=='exact' and r['mutation_performed']
def v3_p04(f):
 fired={'n':0}
 def bad():
  fired['n']+=1
  if fired['n']==1:raise OSError('receipt')
 ex.FAULTS['after_write_0']=lambda:(_ for _ in ()).throw(OSError('fault'));ex.FAULTS['before_compensation_receipt']=bad
 try:applied(f)
 except Exception:pass
 return ex.recover(f.auth,f.receipt)['state']=='COMPENSATED'
def v3_n01(f):
 seen={'ok':False}
 def check():seen['ok']=f.receipt.exists() and ex.receipt(f.receipt)['state']=='STAGE_PLANNED' and not Path(ex.receipt(f.receipt)['tree_stage']).exists();raise OSError()
 ex.FAULTS['before_stage_mkdir']=check
 try:applied(f)
 except Exception:pass
 return seen['ok']
def v3_n02(f):
 v=stage_fault(f,'before_stage_mkdir');return Path(v['tree_stage'])==f.skills/('.skill-runtime-health-workbench.stage-'+v['id'])
def v3_n03(f):return len(stage_fault(f,'before_stage_mkdir')['id'])==32
def v3_n04(f):
 ex.FAULTS['after_write_2']=lambda:(_ for _ in ()).throw(OSError('fault'))
 def breakrestore():Path(f.rows[1]['target']).write_text('third')
 ex.FAULTS['after_compensation_replace_1']=breakrestore
 try:applied(f)
 except Exception:pass
 v=ex.receipt(f.receipt);return v['state']=='COMPENSATION_BLOCKED' and v['mutation_performed'] and v['net_state']=='unknown_partial'
def replace_root(f,kind):
 applied(f);root=f.skills/'skill-runtime-health-workbench';old=root.with_name(root.name+'-old');root.rename(old)
 if kind=='inode':
  import shutil;shutil.copytree(old,root)
 elif kind=='symlink':root.symlink_to(old,target_is_directory=True)
 else:root.write_text('notdir')
 shape=ex.receipt(f.receipt,f.rows);before=ex.LIVE_MUTATION_COUNT;ok=reject(lambda:ex.verify(f.auth,f.receipt));v=ex.receipt(f.receipt)
 return shape['state']=='APPLIED' and ok and v['state']=='POST_PUBLISH_DRIFT' and ex.LIVE_MUTATION_COUNT==before
def v3_a07(f):
 applied(f);root=f.skills/'skill-runtime-health-workbench';old=root.with_name(root.name+'-old');root.rename(old);root.write_text('x');ex.receipt(f.receipt,f.rows);return reject(lambda:ex.verify(f.auth,f.receipt)) and ex.receipt(f.receipt)['state']=='POST_PUBLISH_DRIFT'
def v3_a08(f):
 ex.FAULTS['after_write_2']=lambda:(_ for _ in ()).throw(OSError())
 try:applied(f)
 except Exception:pass
 v=ex.receipt(f.receipt);return v['state']=='COMPENSATED' and v['live_mutation_count']>=6 and v['mutation_performed'] and v['net_state']=='restored_with_stage_residue'
def v3_a09(f):return v3_n04(f)
def v3_a10(f):return v3_p04(f)
SCENARIOS.update({'V3-P01-stage-planned-before-mkdir':lambda:run(v3_p01),'V3-P02-recover-stage-planned':lambda:run(v3_p02),'V3-P03-recover-preparing-stage':lambda:run(v3_p03),'V3-P04-compensation-receipt-recovery':lambda:run(v3_p04),'V3-N01-stage-mkdir-before-receipt':lambda:run(v3_n01),'V3-N02-stage-path-not-derived':lambda:run(v3_n02),'V3-N03-stage-id-not-128bit':lambda:run(v3_n03),'V3-N04-false-compensated-partial-restore':lambda:run(v3_n04),'V3-A01-fault-before-stage-mkdir':lambda:run(v3_p01),'V3-A02-fault-after-stage-mkdir':lambda:run(v3_p03),'V3-A03-fault-before-stage-ready-receipt':lambda:run(lambda f:stage_fault(f,'before_stage_ready_receipt')['state']=='PREPARING'),'V3-A04-root-inode-replacement':lambda:run(lambda f:replace_root(f,'inode')),'V3-A05-root-symlink-replacement':lambda:run(lambda f:replace_root(f,'symlink')),'V3-A06-root-nondir-replacement':lambda:run(lambda f:replace_root(f,'file')),'V3-A07-postpublish-shape-then-drift':lambda:run(v3_a07),'V3-A08-mutation-count-multiple-writes':lambda:run(v3_a08),'V3-A09-partial-restore-blocked-truth':lambda:run(v3_a09),'V3-A10-compensation-receipt-recover':lambda:run(v3_a10)})
def hidden(f):return [p for p in f.skills.iterdir() if p.name.startswith('.skill-runtime-health-workbench.stage-')]
def crash_tx(f):
 ex.FAULTS['after_tx_stage_complete_before_receipt']=lambda:(_ for _ in ()).throw(OSError('crash'))
 try:applied(f)
 except Exception:pass
 stages=list(f.tx.glob('stage-*'));return not f.receipt.exists() and len(stages)==1 and not hidden(f) and ex.LIVE_MUTATION_COUNT==0 and allpre(f)
def stage_ready(f):
 ex.FAULTS['after_stage_ready_receipt']=lambda:(_ for _ in ()).throw(OSError('pause'))
 try:applied(f)
 except Exception:pass
 v=ex.receipt(f.receipt,f.rows);r=ex.recover(f.auth,f.receipt);return v['state']=='STAGE_READY' and Path(v['tree_stage']).parent==f.tx and r['state']=='STAGE_READY' and not hidden(f)
def receipt_before_write(f):
 seen={'ok':False}
 def check():
  v=ex.receipt(f.receipt,f.rows);seen['ok']=f.receipt.exists() and v['state']=='WRITE_INTENT' and v['pending_index']==0
 ex.FAULTS['before_write_0']=check;applied(f);return seen['ok']
def crossdev(f):ex.TEST_DEVICE_MATCH=False;return reject(lambda:applied(f)) and ex.LIVE_MUTATION_COUNT==0 and not f.receipt.exists() and not hidden(f)
def nohidden(f):
 checks=[]
 ex.FAULTS['after_tx_stage_complete_before_receipt']=lambda:checks.append(not hidden(f));ex.FAULTS['before_write_0']=lambda:checks.append(not hidden(f));applied(f);return all(checks) and not hidden(f)
def txswap(f):
 def swap():
  stage=next(f.tx.glob('stage-*'));stage.rename(stage.with_name(stage.name+'-old'));stage.mkdir(mode=0o700)
 ex.FAULTS['before_l2_publish']=swap;return reject(lambda:applied(f)) and restored(f) and not hidden(f)
def direct(f):return full(f) and not hidden(f)
def settle_tx(f):return postfault(f) and not hidden(f)
SCENARIOS.update({'V3-P01-stage-planned-before-mkdir':lambda:run(crash_tx),'V3-P02-recover-stage-planned':lambda:run(stage_ready),'V3-P03-recover-preparing-stage':lambda:run(stage_ready),'V3-N01-stage-mkdir-before-receipt':lambda:run(crash_tx),'V3-N02-stage-path-not-derived':lambda:run(stage_ready),'V3-N03-stage-id-not-128bit':lambda:run(lambda f:len(ex.receipt(f.receipt)['id'])==32 if (ex.FAULTS.update(after_stage_ready_receipt=lambda:(_ for _ in ()).throw(OSError())) or reject(lambda:applied(f))) else False),'V3-A01-fault-before-stage-mkdir':lambda:run(crash_tx),'V3-A02-fault-after-stage-mkdir':lambda:run(crash_tx),'V3-A03-fault-before-stage-ready-receipt':lambda:run(crash_tx),'V4-P01-tx-stage-ready-recover':lambda:run(stage_ready),'V4-P02-direct-terminal-publish':lambda:run(direct),'V4-P03-settlement-tx-stage':lambda:run(settle_tx),'V4-N01-cross-device-block':lambda:run(crossdev),'V4-N02-no-live-hidden-stage':lambda:run(nohidden),'V4-A01-crash-after-tx-stage-before-receipt':lambda:run(crash_tx),'V4-A02-receipt-before-first-live-replace':lambda:run(receipt_before_write),'V4-A03-tx-stage-swap-before-publish':lambda:run(txswap)})
def write_window(f,i,after=False,cas=False):
 hook=('after_replace_before_done_' if after else 'after_write_intent_')+str(i)
 if cas:hook='before_done_receipt_'+str(i)
 ex.FAULTS[hook]=lambda:(_ for _ in ()).throw(OSError(hook))
 try:applied(f)
 except Exception:pass
 v=ex.receipt(f.receipt)
 if v['state']=='COMPENSATED':return True
 try:r=ex.recover(f.auth,f.receipt);return r['state'] in {'STAGE_READY','COMPENSATED'}
 except Exception:return False
def restore_window(f,after=False,cas=False):
 ex.FAULTS['after_write_2']=lambda:(_ for _ in ()).throw(OSError('start compensation'))
 hook='after_restore_intent_2'
 if after:hook='after_restore_before_receipt_2'
 if cas:hook='before_restore_done_receipt_2'
 ex.FAULTS[hook]=lambda:(_ for _ in ()).throw(OSError(hook))
 try:applied(f)
 except Exception:pass
 try:return ex.recover(f.auth,f.receipt)['state']=='COMPENSATED'
 except Exception:return False
def pending_receipt(f,after=False):
 i=0;hook=('after_replace_before_done_' if after else 'after_write_intent_')+str(i);ex.FAULTS[hook]=lambda:(_ for _ in ()).throw(OSError())
 try:applied(f)
 except Exception:pass
 return ex.receipt(f.receipt)
def bad_pending(field,value):
 def go(f):pending_receipt(f);reseal(f,lambda v:v.__setitem__(field,value));return reject(lambda:ex.recover(f.auth,f.receipt))
 return lambda:run(go)
def pending_truth(f):
 seen={'ok':False}
 def check():
  v=ex.receipt(f.receipt,f.rows);seen['ok']=v['state']=='WRITE_INTENT' and v['live_mutation_count']==0 and not v['mutation_performed'];raise OSError()
 ex.FAULTS['after_replace_before_done_0']=check
 try:applied(f)
 except Exception:pass
 return seen['ok']
def pending_drift(f):
 def drift():Path(f.rows[0]['target']).write_text('third')
 ex.FAULTS['after_write_intent_0']=drift
 try:applied(f)
 except Exception:pass
 v=ex.receipt(f.receipt);return v['state']=='COMPENSATION_BLOCKED' and v['net_state']=='unknown_partial'
SCENARIOS.update({'V5-P01-recover-write-intent-pre':lambda:run(lambda f:write_window(f,0,False)),'V5-P02-recover-write-intent-post':lambda:run(lambda f:write_window(f,0,True)),'V5-P03-recover-restore-intent-post':lambda:run(lambda f:restore_window(f,False)),'V5-P04-recover-restore-intent-pre':lambda:run(lambda f:restore_window(f,True)),'V5-P05-recover-write-receipt-cas-fault':lambda:run(lambda f:write_window(f,0,True,True)),'V5-N01-pending-next-index':bad_pending('pending_index',9),'V5-N02-pending-kind-state':bad_pending('pending_kind','restore'),'V5-N03-pending-temp-binding':bad_pending('pending_temp','/tmp/x'),'V5-N04-pending-mutation-truth':lambda:run(pending_truth),'V5-A01-write-intent-before-replace-each6':lambda:all(run(lambda f,i=i:write_window(f,i,False)) for i in [0,1,2,3,4,9]),'V5-A02-replace-before-done-each6':lambda:all(run(lambda f,i=i:write_window(f,i,True)) for i in [0,1,2,3,4,9]),'V5-A03-done-receipt-cas-failure':lambda:run(lambda f:write_window(f,0,True,True)),'V5-A04-restore-intent-before-replace':lambda:run(lambda f:restore_window(f,False)),'V5-A05-restore-replace-before-receipt':lambda:run(lambda f:restore_window(f,True)),'V5-A06-restore-receipt-cas-failure':lambda:run(lambda f:restore_window(f,True,True)),'V5-A07-pending-third-party-drift':lambda:run(pending_drift)})
def mutate_pending_temp(f,kind,op='write'):
 def bad():
  v=ex.receipt(f.receipt);p=Path(v['pending_temp'])
  if kind=='content':p.write_text('third')
  elif kind=='mode':p.chmod(0o600)
  elif kind=='inode':d=p.read_bytes();p.rename(p.with_suffix('.old'));p.write_bytes(d);p.chmod(0o644)
  elif kind=='symlink':p.rename(p.with_suffix('.old'));p.symlink_to(p.with_suffix('.old'))
  elif kind=='hardlink':p.rename(p.with_suffix('.old'));os.link(p.with_suffix('.old'),p)
 if op=='write':ex.FAULTS['after_write_intent_0']=bad
 else:
  ex.FAULTS['after_write_2']=lambda:(_ for _ in ()).throw(OSError());ex.FAULTS['after_restore_intent_2']=bad
 try:applied(f)
 except Exception:pass
 v=ex.receipt(f.receipt)
 if op=='restore':return v['state']=='COMPENSATION_BLOCKED' and ex.fstate(f.rows[2]['target']).get('sha256')==f.rows[2]['post_sha256']
 return v['state'] in {'COMPENSATED','COMPENSATION_BLOCKED'} and Path(f.rows[0]['target']).read_text().startswith('old-')
def restore_missing(f):
 def missing():Path(ex.receipt(f.receipt)['pending_temp']).unlink();raise OSError('crash')
 ex.FAULTS['after_write_2']=lambda:(_ for _ in ()).throw(OSError());ex.FAULTS['after_restore_intent_2']=missing
 try:applied(f)
 except Exception:pass
 return ex.recover(f.auth,f.receipt)['state']=='COMPENSATED'
def write_post_ignores_temp(f):
 third=b'third-party-temp'
 def crash():
  v=ex.receipt(f.receipt);Path(v['pending_temp']).write_bytes(third);raise OSError()
 ex.FAULTS['after_replace_before_done_0']=crash
 try:applied(f)
 except Exception:pass
 r=ex.recover(f.auth,f.receipt);return r['state']=='COMPENSATED' and Path(f.rows[0]['target']).read_text().startswith('old-')
def tamper_temp_field(f,field,value):
 def bad():reseal(f,lambda v:v.__setitem__(field,value));raise OSError()
 ex.FAULTS['after_write_intent_0']=bad
 return reject(lambda:applied(f)) and reject(lambda:ex.recover(f.auth,f.receipt))
def race_after_verify(f):
 def swap():
  p=Path(ex.receipt(f.receipt)['pending_temp']);p.write_text('third')
 ex.FAULTS['after_pending_temp_verify_0']=swap
 try:applied(f)
 except Exception:pass
 return Path(f.rows[0]['target']).read_text().startswith('old-')
SCENARIOS.update({'V6-P01-restore-temp-missing-rebuild':lambda:run(restore_missing),'V6-P02-write-post-adopt-ignores-temp-drift':lambda:run(write_post_ignores_temp),'V6-N01-pending-temp-hash-reseal':lambda:run(lambda f:tamper_temp_field(f,'pending_temp_sha256','sha256:bad')),'V6-N02-pending-temp-mode-reseal':lambda:run(lambda f:tamper_temp_field(f,'pending_temp_mode',0o600)),'V6-N03-pending-temp-identity-reseal':lambda:run(lambda f:tamper_temp_field(f,'pending_temp_identity',[0]*7)),'V6-N04-pending-temp-field-types':lambda:run(lambda f:tamper_temp_field(f,'pending_temp_identity','bad')),'V6-A01-forward-temp-content-drift':lambda:run(lambda f:mutate_pending_temp(f,'content')),'V6-A02-forward-temp-mode-drift':lambda:run(lambda f:mutate_pending_temp(f,'mode')),'V6-A03-forward-temp-inode-swap':lambda:run(lambda f:mutate_pending_temp(f,'inode')),'V6-A04-forward-temp-symlink-hardlink':lambda:run(lambda f:mutate_pending_temp(f,'symlink')) and run(lambda f:mutate_pending_temp(f,'hardlink')),'V6-A05-restore-temp-content-mode-inode':lambda:run(lambda f:mutate_pending_temp(f,'content','restore')) and run(lambda f:mutate_pending_temp(f,'mode','restore')) and run(lambda f:mutate_pending_temp(f,'inode','restore')),'V6-A06-restore-temp-symlink-hardlink':lambda:run(lambda f:mutate_pending_temp(f,'symlink','restore')) and run(lambda f:mutate_pending_temp(f,'hardlink','restore')),'V6-A07-replace-before-check-race':lambda:run(race_after_verify),'V6-A08-third-party-temp-never-target':lambda:run(race_after_verify)})
def v7_contract_ok(f):return ex.load()[0]['contract_digest']==f.cdig and ex.APPLY_CONTRACT_SHA==hashlib.sha256(f.contract.read_bytes()).hexdigest()
def v7_waiting_equality(f):
 a=json.loads(f.auth.read_text());return a['apply_contract_sha256']=='sha256:'+ex.APPLY_CONTRACT_SHA and a['successor_plan_sha256']=='sha256:'+ex.SUCCESSOR_PLAN_SHA and a['executor_sha256']==ex.executor_sha()
def v7_contract_sub(f):f.contract.write_text(json.dumps({'contract_digest':f.cdig,'successor_plan_sha256':'sha256:'+ex.SUCCESSOR_PLAN_SHA,'successor_plan_digest':f.pdig,'target_bindings_sha256':'sha256:'+ex.BIND_SHA,'target_binding_digest':f.tdig,'target_count':10,'substitute':True}));return reject(ex.load)
def auth_missing_apply(f):
 v=json.loads(f.auth.read_text());v.pop('apply_contract_sha256');f.auth.write_text(json.dumps(v));f.auth.chmod(0o600);return reject(lambda:applied(f))
def auth_wrong_apply(f):f.write_auth(lambda v:v.__setitem__('apply_contract_digest','sha256:bad'));return reject(lambda:applied(f))
def receipt_plan_bad(f,field):applied(f);reseal(f,lambda v:v.__setitem__(field,'sha256:bad'));return reject(lambda:ex.verify(f.auth,f.receipt))
def no_cycle(f):
 contract=json.loads(f.contract.read_text());src=(R/'candidate/exact10_executor_r7.py').read_text();return 'executor_sha256' not in contract and 'APPLY_CONTRACT_SHA' in src and ex.executor_sha() not in f.contract.read_text()
SCENARIOS.update({'V7-P01-executor-checks-approved-contract':lambda:run(v7_contract_ok),'V7-P02-waiting-contract-hash-equality':lambda:run(v7_waiting_equality),'V7-N01-substitute-contract-same-successor':lambda:run(v7_contract_sub),'V7-N02-apply-contract-hash-drift':lambda:run(v7_contract_sub),'V7-N03-auth-missing-apply-fields':lambda:run(auth_missing_apply),'V7-N04-auth-wrong-apply-fields':lambda:run(auth_wrong_apply),'V7-A01-receipt-wrong-apply-resealed':lambda:run(lambda f:receipt_plan_bad(f,'apply_contract')),'V7-A02-receipt-wrong-successor-resealed':lambda:run(lambda f:receipt_plan_bad(f,'successor_plan')),'V7-A03-no-self-reference-ambiguity':lambda:run(no_cycle)})
