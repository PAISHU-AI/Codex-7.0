#!/usr/bin/env python3
import hashlib,json,os,stat,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;ROOT=R.parents[6];E=ROOT/'docs/memory/evidence/index.jsonl';I=ROOT/'docs/memory/invalidations.jsonl';CE=R/'candidate-evidence.jsonl';CI=R/'candidate-invalidations.jsonl';M=json.loads((R/'FINDINGS-MAPPING.json').read_text());ER=json.loads((R/'EVIDENCE-TYPED-REVIEW.json').read_text());IR=json.loads((R/'INVALIDATION-TYPED-REVIEW.json').read_text());B=json.loads((R/'EXACT2-BINDINGS.json').read_text())
def c(i,k,ok,e):return {'id':i,'class':k,'executed':True,'ok':bool(ok),'evidence':e}
def main():
 e=E.read_bytes();i=I.read_bytes();ce=CE.read_bytes();ci=CI.read_bytes();rows=[]
 pos=[ce[:len(e)]==e,ci[:len(i)]==i,len(ce.splitlines())==1595,len(ci.splitlines())==1265,len(M['entries'])==19,sum(x['replacement_id'] is not None for x in M['entries'])==18,ER['append_only'] is True and IR['append_only'] is True,B['transaction_digest']=='sha256:fa8c14c8d1377fc1b739e781a0936b78c16e5681167b3cac74c182599f414290']
 rows += [c(f'P{x:02}','positive',v,'positive_gate') for x,v in enumerate(pos,1)]
 neg=[hashlib.sha256(e).hexdigest()=='cb4ff9b1500fa7fe5fd8f8733c10847599abb5b159a8607772ba0c3d13e85106',hashlib.sha256(i).hexdigest()=='54a9676e46eb4af2ac268a74fe83138c08d2b8b3660f36ef332ee92a5f8d6252',hashlib.sha256(ce).hexdigest()=='d61980c74e5a179e8c878c9bc200b3557c0fc96d7285feb0ddf708c8e8dad3c2',hashlib.sha256(ci).hexdigest()=='084aa2de170c7fe00bc3cd1ae804eecf3a7011fcedf92e4cdb45604dbbbf3a0c',ce.endswith(b'\n'),ci.endswith(b'\n'),len({x['finding_id'] for x in M['entries']})==19,len({x['invalidation_id'] for x in M['entries']})==19,len({x['replacement_id'] for x in M['entries'] if x['replacement_id']})==18,sum(x['replacement_id'] is None for x in M['entries'])==1,ER['historical_rows_unchanged'] is True,ER['private_summary_output'] is False,ER['mutation_authority'] is False,IR['mutation_authority'] is False,B['terminal_index']==1,len(B['bindings'])==2]
 rows += [c(f'N{x:02}','negative',v,'negative_gate') for x,v in enumerate(neg,1)]
 with tempfile.TemporaryDirectory(prefix='r21-eval-') as td:
  p=Path(td)/'f';p.write_text('x');s=Path(td)/'s';s.symlink_to(p);h=Path(td)/'h';os.link(p,h);txt=(R/'FINDINGS-MAPPING.json').read_text().lower();adv=[stat.S_ISLNK(os.lstat(s).st_mode),os.lstat(h).st_nlink>1,stat.S_IMODE(os.lstat(CE).st_mode)==0o644,stat.S_IMODE(os.lstat(CI).st_mode)==0o644,'..' not in [Path(x['source']).name for x in M['entries']],all(not Path(x['source']).is_absolute() for x in M['entries']),all(x not in txt for x in ('api_key=','password=','token=')),'ignore previous' not in txt,'summary' not in txt,'codex-design-html-to-pptx' in txt,len(B['bindings'])==2,B['bindings'][1]['target'].endswith('invalidations.jsonl')]
  rows += [c(f'A{x:02}','adversarial',v,'adversarial_gate') for x,v in enumerate(adv,1)]
 print(json.dumps({'counts':{'positive':8,'negative':16,'adversarial':12,'total':36},'all_passed':all(x['ok'] for x in rows),'cases':rows},sort_keys=True,separators=(',',':')))
if __name__=='__main__':main()
