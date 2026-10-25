import copy
import hashlib
import json
import posixpath
import re
import sys
import zipfile
from pathlib import Path

EXPECTED_BRIEF_SHA = "01662053427bfc369219f13571f26101c16fc733f519c8b6ae8ebb147d3d3174"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def file_sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def resolve(metadata_member, pointer, carriers):
    match = re.fullmatch(r"SEE LICENSE IN (.+)", pointer or "")
    if match is None:
        return {"accepted": False, "reason": "not_explicit_license_pointer"}
    relative = match.group(1)
    carrier = posixpath.normpath(posixpath.join(posixpath.dirname(metadata_member), relative))
    present = carrier in carriers
    return {"pointer": pointer, "carrier": carrier, "accepted": present,
            "reason": "carrier_present" if present else "missing_carrier",
            "carrier_sha256": sha(carriers[carrier]) if present else None}

brief_path = Path(sys.argv[1])
brief_bytes = brief_path.read_bytes()
if sha(brief_bytes) != EXPECTED_BRIEF_SHA:
    raise RuntimeError("brief_sha_mismatch")
brief = json.loads(brief_bytes)
zip_path = Path(brief["zip_path"])
pre_sha = file_sha(zip_path)
if pre_sha != brief["zip_sha256"]:
    raise RuntimeError("pinned_zip_sha_mismatch")
members = brief["members"]
if len(members) != 4 or len(set(members)) != 4:
    raise RuntimeError("invalid_four_member_allowlist")
payload = {}
member_records = []
with zipfile.ZipFile(zip_path, "r") as archive:
    # No testzip or extraction: only these four named members are read to EOF.
    for name in members:
        matches = [info for info in archive.infolist() if info.filename == name]
        if len(matches) != 1:
            raise RuntimeError("member_missing_or_duplicate: " + name)
        info = matches[0]
        data = archive.read(info)
        payload[name] = data
        member_records.append({"member": name, "size": len(data), "sha256": sha(data),
                               "stored_crc32": format(info.CRC, "08x"),
                               "read_to_eof": True,
                               "implicit_member_crc": "zipfile.read completed without BadZipFile"})
license_member, lock_member, package_member, attribution_member = members
package = json.loads(payload[package_member])
lock = json.loads(payload[lock_member])
lock_root = lock.get("packages", {}).get("")
if not isinstance(lock_root, dict):
    raise RuntimeError("lock_root_missing")
positive = {
    "package_json": resolve(package_member, package.get("license"), payload),
    "package_lock_root": resolve(lock_member, lock_root.get("license"), payload)
}
license_sha = sha(payload[license_member])
expected_pointer = "SEE LICENSE IN LICENSE"
positive_ok = all(value["accepted"] and value["pointer"] == expected_pointer
                  and value["carrier"] == license_member for value in positive.values())
positive_ok = positive_ok and license_sha == brief["expected_license_sha256"]
# Copies live in memory only; no ZIP, source, metadata or carrier is written.
negative_package = copy.deepcopy(package)
negative_lock = copy.deepcopy(lock_root)
negative_pointer = "SEE LICENSE IN NONEXISTENT-NEGATIVE-LICENSE-CARRIER"
negative_package["license"] = negative_pointer
negative_lock["license"] = negative_pointer
negative = {
    "package_json": resolve(package_member, negative_package["license"], payload),
    "package_lock_root": resolve(lock_member, negative_lock["license"], payload)
}
negative_ok = all(not value["accepted"] and value["reason"] == "missing_carrier"
                  for value in negative.values())
post_sha = file_sha(zip_path)
zip_unchanged = post_sha == pre_sha
result = {
    "schema": "paishu/packaged-license-pointer-execution-result-v1",
    "brief_sha256": sha(brief_bytes), "zip_path": str(zip_path),
    "zip_pre_sha256": pre_sha, "zip_post_sha256": post_sha,
    "zip_unchanged": zip_unchanged,
    "member_read_count": len(payload), "member_records": member_records,
    "metadata": {"package_name": package.get("name"), "package_version": package.get("version"),
                 "package_license": package.get("license"), "lock_root_license": lock_root.get("license"),
                 "lockfile_version": lock.get("lockfileVersion"),
                 "license_utf8_decodable": bool(payload[license_member].decode("utf-8")),
                 "source_attribution_utf8_decodable": bool(payload[attribution_member].decode("utf-8"))},
    "positive_case": {"passed": positive_ok, "resolutions": positive,
                      "license_expected_sha256": brief["expected_license_sha256"],
                      "license_actual_sha256": license_sha},
    "negative_in_memory_case": {"passed": negative_ok, "resolutions": negative,
                                "metadata_mutation": "deep-copied objects only"},
    "passed": positive_ok and negative_ok and zip_unchanged,
    "scope": {"whole_archive_crc_performed": False, "member_crc_implicit": True,
              "extraction_performed": False, "vendor_code_execution": False,
              "new_license_grant": False, "whole_package_rights_accepted": False,
              "source_home_memory_queue_current_writes": False,
              "network_used": False},
    "limitations": ["Pointer resolution proves a preserved carrier exists for these two fields only.",
                    "No assessment of all package members, all dependency rights, or distribution grant.",
                    "Only four specified member reads implicitly check their CRC; no full-archive CRC check."]
}
print(json.dumps(result, ensure_ascii=False, indent=2))
sys.exit(0 if result["passed"] else 1)
