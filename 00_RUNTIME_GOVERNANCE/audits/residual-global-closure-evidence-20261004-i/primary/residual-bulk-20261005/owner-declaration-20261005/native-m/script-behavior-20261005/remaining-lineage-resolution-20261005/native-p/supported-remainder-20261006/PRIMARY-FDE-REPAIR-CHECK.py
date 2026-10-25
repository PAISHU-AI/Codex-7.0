import pathlib,json,hashlib,datetime
N=pathlib.Path(__file__).parent
H=N/'fde-handoff-cto/CTO-FDE-BOUNDED-REVIEW-HANDOFF.json'
h=json.loads(H.read_text()); data={}; integrity=[]
for r in h['allowlist']:
 b=pathlib.Path(r['path']).read_bytes();actual=hashlib.sha256(b).hexdigest();assert actual==r['sha256'] and len(b)==r['bytes']
 data[r['input_id']]=json.loads(b) if r['path'].endswith('.json') else b.decode()
 integrity.append({'input_id':r['input_id'],'sha256':actual,'bytes':len(b),'pass':True})
fields=[]
for r in h['field_checks']:
 value=data[r['input_id']]
 for key in r['json_field'].split('.'):value=value[key]
 passed=value==r['expected'] and type(value)==type(r['expected']);assert passed
 fields.append({'input_id':r['input_id'],'field':r['json_field'],'expected':r['expected'],'observed':value,'pass':passed})
relations=[]
def record(name,passed,evidence):
 assert passed,name
 relations.append({'name':name,'pass':passed,'evidence':evidence})
record('P200_counts',sum(data[2]['counts'].values())==102,{'counts':data[2]['counts']})
a=data[9]['exact_target_observations'];b=data[10]['fresh_exact_lstat_rows']
record('exact7_absence_receipt_relationship',len(a)==len(b)==7 and {r['path'] for r in a}=={r['path'] for r in b} and all(r['lstat_state']=='absent' for r in a) and all(r['lstat_result']=='ENOENT' for r in b),{'paths':sorted(r['path'] for r in a),'new_lstat_performed':False})
record('historical_digest_relationship',data[9]['plan_digest']==data[10]['historical_plan_digest'] and data[9]['historical_receipt_sha256']==data[10]['historical_event_receipt_sha256'],{'plan_digest':data[9]['plan_digest'],'event_receipt_sha256':data[9]['historical_receipt_sha256']})
states={r['state']:r['status'] for r in data[5]['state_history']}
record('old_FDE_failure_attribution',states['BASELINE_LOCK']=='failed' and data[6]['status']=='partial' and data[8]['original_FDE_canonical_status_comparisons']==0 and data[8]['Primary_repair_canonical_status_checks']==data[8]['Root_independent_Parent_record_checks']==39,{'old_baseline_status':states['BASELINE_LOCK'],'old_FDE_status':data[6]['status'],'old_FDE_comparisons':0,'old_Primary_comparisons':39,'old_Root_parent_comparisons':39})
rows=[r for r in data[1]['rows'] if r['agent']=='paishu-fde-agent'];assert len(rows)==1
flags={k:rows[0][k] for k in ['full_production','backend_attested','unnamed_host_selection']}
record('historical_coverage_boundaries',all(v is False for v in flags.values()),flags)
lines=[r for r in data[3].splitlines() if r.startswith('| 外部临时产物 |')]
record('obsolete_blocker_correction',len(lines)==1 and '六件旧产物的受支持处置入口与精确目标执行证据' in lines[0] and data[10]['historical_disposition_closed'] is True and data[9]['current_environment']['historical_ancestor_device_inode_equal'] is False,{'old_line':lines[0],'correction':'Historical original6 plus empty root closed; current local exact7 absent independently accepted; historical environment continuity unknown; no deletion authority.'})
print(json.dumps({'schema':'primary/fde-first-failure-repair-comparison-v1','executor':'ceo-primary','observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'handoff_sha256':hashlib.sha256(H.read_bytes()).hexdigest(),'integrity':integrity,'fields':fields,'relations':relations,'field_passed':len(fields),'relation_passed':len(relations),'original_FDE_comparisons_upgraded':False,'full_FDE_workflow_accepted':False,'protected_mutations':0},ensure_ascii=False,indent=2))
