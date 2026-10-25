"""Preparation checker only; no collectors or formal artifacts are written."""
from pathlib import Path
import json,argparse

def inspect(root):
    root=Path(root); missing=[]; parsed=[]; errors=[]
    for i in range(1,16):
        p=root/("AUDIT-G%02d.json"%i)
        if not p.is_file(): missing.append(p.name); continue
        try:
            value=json.loads(p.read_text())
            if not isinstance(value,dict):raise ValueError("domain object required")
            parsed.append(p.name)
        except (ValueError,OSError) as exc:errors.append({"path":p.name,"error":str(exc)})
    return {"parsed_count":len(parsed),"missing":missing,"errors":errors,
      "formal_output_written":False,"native_acceptance_inferred":False,
      "next_gate":"Primary actual15 native completion and formal production signal"}

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--inputs",required=True);args=ap.parse_args()
    print(json.dumps(inspect(args.inputs)))
