#!/usr/bin/env python3
import importlib.util,json
from pathlib import Path
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("successor_eval",R/"evaluate_successor.py");module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
frozen=json.loads((R/"FROZEN-CASES.json").read_text());expected=[]
for prefix,kind,key in (("P","positive","positive"),("N","negative","negative"),("A","adversarial","adversarial")):
 for index,action in enumerate(frozen[key],1):expected.append((f"{prefix}{index:02}",kind,action))
if module.CASES!=expected:raise SystemExit("case_mapping_mismatch")
print(json.dumps({"schema_version":"paishu/r23-r3r1-mapping-validation-v1","exact":True,"case_count":len(expected)},sort_keys=True))
