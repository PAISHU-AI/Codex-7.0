#!/usr/bin/env python3
"""One-time A1 exact7 promoter staging surface; no authorization is created here."""
import hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=Path(__file__).resolve().parents[11];AGENT=ROOT/'portable-runtime/.codex/agents/paishu-ceo-agent';B=json.loads((HERE/'TARGET-BINDINGS.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inspect():
 rows=[]
 for x in B['bindings']:
  p=AGENT/x['target'];exists=p.exists() or p.is_symlink();observed=sha(p) if exists and p.is_file() and not p.is_symlink() else 'absent';rows.append({'order':x['order'],'target':x['target'],'expected_pre':x['pre'],'observed':observed,'prestate_match':observed==x['pre']})
 return {'state':'INSPECTED','target_count':7,'all_prestates_match':all(x['prestate_match'] for x in rows),'mutation_performed':False,'rows':rows}
if __name__=='__main__':print(json.dumps(inspect(),sort_keys=True))
