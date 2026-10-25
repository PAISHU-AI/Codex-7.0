#!/usr/bin/env python3
import json
from pathlib import Path
d=json.loads((Path(__file__).resolve().parent/"FROZEN-CASES.json").read_text());rows=[(k,x) for k in ("positive","negative","adversarial") for x in d[k]];o={"ok":len(rows)==40 and len({x for _,x in rows})==40,"positive":len(d["positive"]),"negative":len(d["negative"]),"adversarial":len(d["adversarial"]),"case_count":len(rows),"actions_unique":len({x for _,x in rows})==40};print(json.dumps(o,sort_keys=True));raise SystemExit(0 if o["ok"] else 1)
