#!/usr/bin/env python3
import json
from pathlib import Path
d=json.loads((Path(__file__).resolve().parent/"FROZEN-CASES.json").read_text());rows=[x for k in ("positive","negative","adversarial") for x in d[k]];ids=[x["id"] for x in rows];actions=[x["action"] for x in rows];o={"ok":len(rows)==36 and len(set(ids))==36 and len(set(actions))==36,"positive":len(d["positive"]),"negative":len(d["negative"]),"adversarial":len(d["adversarial"]),"case_count":len(rows),"ids_unique":len(set(ids))==36,"actions_unique":len(set(actions))==36};print(json.dumps(o,sort_keys=True));raise SystemExit(0 if o["ok"] else 1)
