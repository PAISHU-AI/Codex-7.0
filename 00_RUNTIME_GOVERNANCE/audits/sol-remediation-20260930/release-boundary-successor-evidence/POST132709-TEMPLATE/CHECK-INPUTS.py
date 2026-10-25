"""Preparation-only input checker. Does not render or write formal audit artifacts."""
import argparse, json
from pathlib import Path

def check(directory):
    root = Path(directory)
    required = [root / ("VERIFY-POST-AUDIT-G%02d.json" % i) for i in range(1, 16)]
    missing = [p.name for p in required if not p.is_file()]
    parsed = []
    errors = []
    for p in required:
        if p.is_file():
            try:
                value = json.loads(p.read_text())
                if not isinstance(value, dict):
                    raise ValueError("domain input must be an object")
                parsed.append(p.name)
            except (ValueError, OSError) as exc:
                errors.append({"path": p.name, "error": str(exc)})
    return {"mode": "preparation_only", "formal_output_written": False,
            "parsed_domain_count": len(parsed), "missing": missing, "errors": errors,
            "acceptance": "requires Primary final-production signal and actual proof review; parsing is not audit acceptance"}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", required=True)
    args = parser.parse_args()
    print(json.dumps(check(args.inputs), ensure_ascii=False))
