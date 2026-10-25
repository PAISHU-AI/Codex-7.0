#!/usr/bin/env python3
import copy,unittest
from reference_body_validator import PLACE,sha,validate
class T(unittest.TestCase):
 def setUp(self):
  self.s=b'# H\n\n[a](b)\n\n```txt\nx\n```\n\nkey="alpha111"\nkey="beta2222"\nkey="gamma333"\n';self.sp=[]
  for x in (b'"alpha111"',b'"beta2222"',b'"gamma333"'):
   a=self.s.index(x);self.sp.append({'start':a,'end':a+len(x),'pre_span_sha256':sha(x)})
  self.c={'source_sha256':sha(self.s),'frontmatter_sha256':sha(b''),'spans':self.sp,'transition_counts':{'pre':30,'unchanged':24,'resolved':6,'unresolved':0,'unexpected':0,'missing_unmapped':0}}
  self.p=self.s
  for r in sorted(self.sp,key=lambda x:x['start'],reverse=True):self.p=self.p[:r['start']]+PLACE+self.p[r['end']:]
 def ok(self,b,mode='candidate'):self.assertTrue(validate(self.s,b,self.c,mode)['ok'])
 def bad(self,b):self.assertFalse(validate(self.s,b,self.c,'candidate')['ok'])
 def test_baseline(self):self.ok(self.s,'baseline')
 def test_candidate(self):self.ok(self.p)
 def test_extra_byte(self):self.bad(self.p+b'x')
 def test_wrong_placeholder(self):self.bad(self.p.replace(PLACE,b'REDACTED_EXAMPLE',1))
 def test_missing(self):self.bad(self.s)
 def test_extra_replacement(self):self.bad(self.p.replace(b'# H',PLACE))
 def test_frontmatter(self):self.bad(b'---\na: b\n---\n'+self.p)
 def test_fence(self):self.bad(self.p.replace(b'```txt',b'``txt'))
 def test_link(self):self.bad(self.p.replace(b'[a](b)',b'a'))
 def test_reintroduced(self):self.bad(self.p+b'"alpha111"')
 def test_duplicate_value_target_only(self):
  source=self.s+b'key="alpha111"\n';contract=copy.deepcopy(self.c);contract['source_sha256']=sha(source);post=source
  for r in sorted(self.sp,key=lambda x:x['start'],reverse=True):post=post[:r['start']]+PLACE+post[r['end']:]
  self.assertTrue(validate(source,post,contract,'candidate')['ok'])
 def test_extra_occurrence(self):self.bad(self.p+b'key="alpha111"\nkey="alpha111"\n')
 def test_target_retains_prevalue(self):self.bad(self.s)
if __name__=='__main__':unittest.main()
