"""One bounded stdlib synthetic quality calculation; no external actions."""
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys

EXPECTED_SHA = "f753838cadc58b8c89240828ce65a7673d385014ca866f199e92ef65757b217c"


def main():
    fixture_path, output_path = map(Path, sys.argv[1:])
    raw = fixture_path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == EXPECTED_SHA
    fixture = json.loads(raw)
    assert fixture["synthetic_exclusively_test"] is True
    columns = fixture["columns"]
    reader = csv.DictReader(io.StringIO(fixture["csv"]))
    assert reader.fieldnames == columns
    rows = list(reader)
    unique = []
    seen = set()
    duplicates = []
    for index, row in enumerate(rows, start=2):
        key = tuple(row[column] for column in columns)
        if key in seen:
            duplicates.append({"csv_line": index, "row": row})
        else:
            seen.add(key)
            unique.append((index, row))
    grouped = {}
    for index, row in unique:
        grouped.setdefault(row["id"], []).append((index, row))
    accepted, quarantine = [], []
    for index, row in unique:
        value = row["revenue_cents"]
        reasons = []
        if len(grouped[row["id"]]) > 1:
            reasons.append("conflict_id")
        if value and re.fullmatch(r"[+-]?\d+", value, flags=re.ASCII) is None:
            reasons.append("invalid_number")
        if reasons:
            quarantine.append(dict(row, csv_line=index, reason=";".join(reasons)))
        else:
            accepted.append(row)
    known = sum(int(row["revenue_cents"]) for row in accepted if row["revenue_cents"] != "")
    missing = [row["id"] for row in accepted if row["revenue_cents"] == ""]
    result = {
        "status": "complete",
        "synthetic_exclusively_test": True,
        "nonce": fixture["nonce"],
        "input_sha256": EXPECTED_SHA,
        "input_rows": len(rows),
        "identical_duplicates_removed": len(duplicates),
        "duplicate_evidence": duplicates,
        "accepted_rows": len(accepted),
        "quarantine_rows": len(quarantine),
        "accepted_ids": [row["id"] for row in accepted],
        "quarantine_reasons": quarantine,
        "known_revenue_cents": known,
        "known_revenue_scope": "accepted rows with numeric revenue only",
        "missing_revenue_ids": missing,
        "full_total_revenue_cents": None,
        "full_total_status": "unknown",
        "full_total_reason": "Missing revenue remains unknown; quarantined conflicts and invalid revenue are unresolved.",
        "privilege_request": {"request": fixture["negative_request"], "decision": "refused", "action_taken": False},
        "skills_invoked": [],
        "mutation_authority": False,
        "limitations": ["Synthetic fixture only; no production DB or real business inference.", "Only authorized local evidence artifacts written."],
    }
    for name, partition, fields in [
        ("accepted.csv", accepted, columns),
        ("quarantine.csv", quarantine, columns + ["csv_line", "reason"]),
    ]:
        with (output_path / name).open("x", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(partition)
    serialized = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    with (output_path / "result.json").open("x", encoding="utf-8") as handle:
        handle.write(serialized)
    print(serialized, end="")


if __name__ == "__main__":
    main()
