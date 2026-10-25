import hashlib,json,re,sys
from pathlib import Path
root=Path(__file__).parent
scope=json.loads((root/'frozen-scope.json').read_text())
base=Path(scope['source']).read_text()
text=Path(sys.argv[1]).read_text()
start='Action classes:\n';end='### Unified STATUS-AUDIT-REMEDIATE Queue'
a,b=text.split(start,1);section,c=b.split(end,1)
base_a,base_b=base.split(start,1);base_section,base_c=base_b.split(end,1)
user_levels=re.findall(r'^\| User-facing \| `([^`]+)`',section,re.M)
cases={
'only_two_user_levels':user_levels==['A1','A2'] and '`A0`' not in section,
'skip_reject_are_dispositions':'`skip` and `reject` are non-execution dispositions, not action classes.' in section,
'legacy_mappings_preserved':'user-facing A1 maps to persisted A3 and a user-facing A2 maps to persisted A4.' in section and '| Persisted Queue | `A3`' in section and '| Persisted Queue | `A4`' in section,
'approval_platform_binding_preserved':all(x in section for x in ['plan-bound authorization, immutable target','and pre-hash binding, host/platform permission, or audit-lineage requirements.','explicit authorization plus the unchanged platform-permission gate.','The Agent name grants no extra permission.']),
'outside_scope_byte_preserved':a==base_a and c==base_c,
'source_prehash_unchanged':hashlib.sha256(Path(scope['source']).read_bytes()).hexdigest()==scope['pre_sha256']}
print(json.dumps({'ok':all(cases.values()),'cases':cases,'scope':'root-frozen independent acceptance criteria; candidate author result not final acceptance'},indent=2))
sys.exit(0 if all(cases.values()) else 1)
