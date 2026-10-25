#!/usr/bin/env python3
from __future__ import annotations
import argparse,hashlib,json,re,stat
from pathlib import Path
PLACE=b'<REDACTED_EXAMPLE>'
def sha(b):return hashlib.sha256(b).hexdigest()
def frontmatter(b):
 if not b.startswith(b'---'):return b''
 i=b.find(b'\n---',3);return b[:i+4] if i>=0 else b'__INVALID__'
def structure(b):
 t=b.decode('utf-8');return {'headings':[x for x in t.splitlines() if x.startswith('#')],'fences':[x for x in t.splitlines() if x.strip().startswith('```')],'links':re.findall(r'\[[^\]]+\]\([^\)]+\)',t),'references':re.findall(r'(?m)^\[[^\]]+\]:\s*\S+',t),'final_newline':b.endswith(b'\n')}
def validate(source,candidate,contract,mode):
 errors=[]
 for b in (source,candidate):
  try:b.decode('utf-8')
  except UnicodeDecodeError:errors.append('UTF8')
  if any(x<32 and x not in (9,10,13) for x in b):errors.append('CONTROL_OR_BINARY')
 if sha(source)!=contract['source_sha256']:errors.append('SOURCE_SHA')
 if frontmatter(source)!=frontmatter(candidate) or sha(frontmatter(source))!=contract['frontmatter_sha256']:errors.append('FRONTMATTER')
 if structure(source)!=structure(candidate):errors.append('STRUCTURE')
 spans=contract['spans'];expected=source
 for row in sorted(spans,key=lambda x:x['start'],reverse=True):
  pre=source[row['start']:row['end']]
  if sha(pre)!=row['pre_span_sha256']:errors.append('SPAN_PREHASH')
  expected=expected[:row['start']]+PLACE+expected[row['end']:]
 if mode=='baseline':
  if source!=candidate:errors.append('BASELINE_BYTES')
 else:
  if candidate!=expected:errors.append('POSTSTATE')
  if candidate.count(PLACE)!=source.count(PLACE)+3:errors.append('PLACEHOLDER_COUNT')
  grouped={}
  for row in spans:
   pre=source[row['start']:row['end']]
   grouped.setdefault(row['pre_span_sha256'],{'value':pre,'targeted':0})['targeted']+=1
  for item in grouped.values():
   source_count=source.count(item['value'])
   candidate_count=candidate.count(item['value'])
   if candidate_count!=source_count-item['targeted']:errors.append('FROZEN_VALUE_OCCURRENCE_DRIFT')
 if contract['transition_counts']!={'pre':30,'unchanged':24,'resolved':6,'unresolved':0,'unexpected':0,'missing_unmapped':0}:errors.append('TRANSITION_COUNTS')
 return {'ok':not errors,'error_class':errors[0] if errors else 'PASS','error_count':len(errors)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--contract',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--mode',choices=['baseline','candidate'],required=True);a=p.parse_args();c=json.loads(a.contract.read_text());result=validate(a.source.read_bytes(),a.candidate.read_bytes(),c,a.mode);print(json.dumps(result,sort_keys=True));raise SystemExit(0 if result['ok'] else 1)
if __name__=='__main__':main()
