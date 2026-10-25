#!/usr/bin/env python3
from pathlib import Path
S=Path(__file__).resolve().parent;src=(S/"apply_payload_v4_transaction.py").read_text(encoding="utf-8")
repls={"V7-ATOMIC-EXACT-PREPOST-MANIFEST-v4.json":"V7-ATOMIC-EXACT-PREPOST-MANIFEST-v5.json","queue-20260914-v7-prompt-migration-v4-successor.json":"queue-20260914-v7-prompt-migration-v5-successor.json","REMEDIATE-SLICE-b0e46fb4cd2987296590aba28141c30e":"REMEDIATE-SLICE-b19b019e622788607ea1e3596f752443","V7-V4-ATOMIC-APPLY-RECEIPT.json":"V7-V5-ATOMIC-APPLY-RECEIPT.json","v4-slice-success-result.json":"v5-slice-success-result.json","53143e86739070e954e1529e06ff0d3a188a26e11f20dab6b15abead5d0e57e7":"5d0ec541ad63cca2e7f4f1b51f2984b4e2d37cef6f5246a2aabf8b8be638dd57","paishu-v4":"paishu-v5","v4-atomic":"v5-atomic","V4 sixteen-file":"V5 sixteen-file","V4 source":"V5 source","V4-ATOMIC":"V5-ATOMIC"}
for old,new in repls.items():src=src.replace(old,new)
out=S/"apply_payload_v5_transaction.py"
if out.exists():raise SystemExit("V5 apply script exists")
out.write_text(src,encoding="utf-8")
