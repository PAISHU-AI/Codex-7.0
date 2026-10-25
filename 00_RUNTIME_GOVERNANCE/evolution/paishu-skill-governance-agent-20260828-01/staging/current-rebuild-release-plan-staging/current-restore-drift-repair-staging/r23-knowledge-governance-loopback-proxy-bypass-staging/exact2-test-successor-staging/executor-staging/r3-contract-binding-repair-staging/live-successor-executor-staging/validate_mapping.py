#!/usr/bin/env python3
import json
from pathlib import Path
R=Path(__file__).resolve().parent
d=json.loads((R/"FROZEN-CASES.json").read_text())
rows=[x for k in ("positive","negative","adversarial") for x in d[k]]
ids=[x["id"] for x in rows];actions=[x["action"] for x in rows]
out={"ok":len(rows)==40 and len(set(ids))==40 and len(set(actions))==40,"case_count":len(rows),"positive":len(d["positive"]),"negative":len(d["negative"]),"adversarial":len(d["adversarial"]),"ids_unique":len(set(ids))==40,"actions_unique":len(set(actions))==40}
print(json.dumps(out,sort_keys=True))
raise SystemExit(0 if out["ok"] else 1)
