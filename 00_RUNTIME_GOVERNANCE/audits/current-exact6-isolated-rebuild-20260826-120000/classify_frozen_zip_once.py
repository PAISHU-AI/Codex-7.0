#!/usr/bin/env python3
"""One-pass, hash-only final-secret classification for the frozen Current ZIP."""

from __future__ import annotations

import hashlib
import importlib.util
import inspect
import json
import os
import re
import stat
import zipfile
from pathlib import Path


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
ROOT = Path(__file__).resolve().parent
ZIP = ROOT / "exact6-candidates/PAISHU-Codex-Current.zip"
BLOCKER = ROOT / "CURRENT-EXACT6-SECRET-GATE-BLOCKER.json"
SCANNER = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-v2-simplified-recovery-v2-20260825/build_package20.py"
ROTATION = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-v2-final-apply-20260825/CREDENTIAL-RECLASSIFICATION-SUPERSESSION.json"
ROTATION_REQUEST = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-v2-credential-field-rebase-v23-20260824/CREDENTIAL-ROTATION-REQUEST.json"
EXPECTED = {
    "zip": "05d48e18309e06553c1f5ab25a455218d1e343ae27d1fa23107a8ac79ef051bf",
    "zip_size": 262124923,
    "blocker": "80bbab9dd76dbb0bc131db3461982ba7762dd22b71cd81d80624bb8bbdd73466",
}


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def write_private(path: Path, value: object) -> None:
    payload = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).encode() + b"\n"
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(payload); handle.flush(); os.fsync(handle.fileno())


def source_for(member: str) -> Path | None:
    prefix = "PAISHU-Codex-Current/"
    if not member.startswith(prefix):
        return None
    relative = member[len(prefix):]
    generated = {
        "Current.system-prompt-runtime.md": PROJECT / "skill_system/codex-v5/codex-prompt-v6.0-runtime.md",
        "Current.system-prompt-full.md": PROJECT / "skill_system/codex-v5/codex-prompt-v6.0-full.md",
    }
    if relative in generated:
        return generated[relative]
    candidate = PROJECT / relative
    return candidate if candidate.is_file() and not candidate.is_symlink() else None


def context_class(scanner, member: str, text: str, kind: str, value: str, match, source_text: str | None, rotation_value_hash: str, rotation_member_hash: str) -> tuple[str, str]:
    path_lower = member.lower()
    context = text[max(0, match.start() - 180): min(len(text), match.end() + 180)]
    value_hash = sha_bytes(value.encode()) if value else sha_bytes(b"")
    path_hash = sha_bytes(member.encode())
    if kind == "private_key":
        return "real_or_unresolved_secret", "private_key_marker"
    if value_hash == rotation_value_hash and path_hash == rotation_member_hash:
        return "safe_test_fixture", "approved_hash_bound_fixture_reclassification"
    if scanner.PLACE.search(value):
        return "safe_placeholder", "explicit_placeholder_pattern"
    if scanner.ENV.search(value) or scanner.ENV.search(context):
        return "safe_environment_or_config_reference", "environment_or_config_reference"
    if scanner.CODE.fullmatch(value.strip('"\'` ,;')):
        return "safe_nonliteral_expression", "nonliteral_expression"
    explicit_fixture = bool(re.search(r"(?i)(fixture|mock|monkeypatch|dummy|fake|not[-_ ]?a[-_ ]?real|assert|test)", context))
    if ("/test" in path_lower or "tests/" in path_lower or path_lower.endswith("_test.py")) and explicit_fixture:
        return "safe_test_fixture", "test_path_and_explicit_fixture_semantics"
    explicit_example = bool(re.search(r"(?i)(example|sample|placeholder|replace|dummy|fake)", context))
    if ("/docs/" in path_lower or "/references/" in path_lower or path_lower.endswith("/skill.md")) and (explicit_example or "```" in context):
        return "safe_documentation_example", "documentation_example_or_fenced_context"
    if ".example" in path_lower or "/examples/" in path_lower:
        if explicit_example or not value.strip('"\'` ,;'):
            return "safe_template_without_value", "template_or_example_context"
    if scanner.safe_match(member, text, match, kind, value):
        return "safe_placeholder", "accepted_scanner_safe_rule"
    if source_text is None:
        return "real_or_unresolved_secret", "canonical_source_unavailable"
    source_matches = [(k, v, m) for k, v, m in scanner.matches(source_text) if k == kind and sha_bytes(v.encode()) == value_hash]
    if len(source_matches) != 1:
        return "real_or_unresolved_secret", "source_match_not_unique"
    _, _, source_match = source_matches[0]
    source_context = source_text[max(0, source_match.start() - 180): min(len(source_text), source_match.end() + 180)]
    if ("/test" in path_lower or "tests/" in path_lower) and re.search(r"(?i)(fixture|mock|monkeypatch|dummy|fake|assert|test)", source_context):
        return "safe_test_fixture", "canonical_source_explicit_test_fixture"
    return "real_or_unresolved_secret", "insufficient_nonsecret_evidence"


def main() -> None:
    if sha_file(BLOCKER) != EXPECTED["blocker"] or sha_file(ZIP) != EXPECTED["zip"] or ZIP.stat().st_size != EXPECTED["zip_size"]:
        raise SystemExit("frozen binding drift")
    if any((ROOT / name).exists() for name in ("FINAL-SECRET-SCOPE-RECEIPT.json", "FINAL-SECRET-SOURCE-REVIEW.json", "FINAL-SECRET-REVIEW-RECEIPT.json", "FINAL-SECRET-COMBINED-BLOCKER.json")):
        raise SystemExit("one-pass review already consumed")
    spec = importlib.util.spec_from_file_location("accepted_package20_scanner", SCANNER)
    scanner = importlib.util.module_from_spec(spec); assert spec and spec.loader; spec.loader.exec_module(scanner)
    pattern_contract = {
        "scanner_sha256": sha_file(SCANNER),
        "assignment_pattern": scanner.ASSIGN.pattern,
        "assignment_flags": scanner.ASSIGN.flags,
        "private_pattern": scanner.PRIVATE.pattern,
        "private_flags": scanner.PRIVATE.flags,
        "place_pattern": scanner.PLACE.pattern,
        "env_pattern": scanner.ENV.pattern,
        "code_pattern": scanner.CODE.pattern,
        "context_window": 180,
        "entropy_threshold": 3.5,
        "safe_rule_sha256": sha_bytes(inspect.getsource(scanner.safe_match).encode()),
        "order": "member_order_then_match_start",
    }
    pattern_digest = sha_bytes(canonical(pattern_contract))
    records = []
    member_shas = {}
    matching_members = set()
    # This is the only ZIP scan.  Raw values remain process-local.
    with zipfile.ZipFile(ZIP) as bundle:
        for info in bundle.infolist():
            if info.is_dir():
                continue
            data = bundle.read(info.filename)
            member_sha = sha_bytes(data); member_shas[info.filename] = member_sha
            if b"\0" in data:
                continue
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                continue
            for ordinal, (kind, value, match) in enumerate(scanner.matches(text)):
                matching_members.add(info.filename)
                context_hash = sha_bytes(text[max(0, match.start() - 180): min(len(text), match.end() + 180)].encode())
                record_id = sha_bytes(canonical({"member_path_hash": sha_bytes(info.filename.encode()), "member_sha": member_sha, "pattern_class": kind, "ordinal": ordinal, "value_hash": sha_bytes(value.encode()), "context_hash": context_hash}))
                records.append({"record_id": record_id, "member": info.filename, "member_sha": member_sha, "pattern_class": kind, "ordinal": ordinal, "value": value, "value_hash": sha_bytes(value.encode()), "context_hash": context_hash, "text": text, "match": match})
    initial_unresolved = sum(not scanner.safe_match(row["member"], row["text"], row["match"], row["pattern_class"], row["value"]) for row in records)
    scope = {
        "schema_version": "paishu-current/final-secret-scope-receipt-v1",
        "mutation_authority": False,
        "raw_values_emitted": False,
        "zip_sha256": EXPECTED["zip"],
        "zip_bytes": EXPECTED["zip_size"],
        "matching_member_count": len(matching_members),
        "match_count": len(records),
        "initial_unresolved_count": initial_unresolved,
        "member_path_set_digest": sha_bytes(canonical(sorted(sha_bytes(item.encode()) for item in matching_members))),
        "record_set_digest": sha_bytes(canonical(sorted(row["record_id"] for row in records))),
        "pattern_set_digest": pattern_digest,
        "member_sha_set_digest": sha_bytes(canonical(sorted(member_shas.values()))),
    }
    write_private(ROOT / "FINAL-SECRET-SCOPE-RECEIPT.json", scope)

    rotation = json.loads(ROTATION.read_text(encoding="utf-8"))
    request = json.loads(ROTATION_REQUEST.read_text(encoding="utf-8"))
    if rotation.get("classification") != "safe_test_fixture" or rotation.get("release_blocked_by_this_record") is not False:
        raise SystemExit("fixture reclassification drift")
    rotation_value_hash = request["value_sha256"]
    rotation_member_hash = sha_bytes(request["member_path"].encode())
    review_rows = []
    unresolved = []
    for row in records:
        source = source_for(row["member"])
        source_bytes = source.read_bytes() if source else None
        source_text = None
        if source_bytes is not None and b"\0" not in source_bytes:
            try:
                source_text = source_bytes.decode("utf-8")
            except UnicodeDecodeError:
                pass
        classification, reason = context_class(scanner, row["member"], row["text"], row["pattern_class"], row["value"], row["match"], source_text, rotation_value_hash, rotation_member_hash)
        evidence = {
            "record_id_hash": row["record_id"],
            "member_path_hash": sha_bytes(row["member"].encode()),
            "member_sha256": row["member_sha"],
            "source_path_hash": sha_bytes(str(source).encode()) if source else None,
            "source_sha256": sha_bytes(source_bytes) if source_bytes is not None else None,
            "pattern_class": row["pattern_class"],
            "source_context_class": classification,
            "source_package_byte_parity": source_bytes == row["text"].encode() if source_bytes is not None else False,
            "profile_transform": "current_package_profile_or_none",
            "context_hash": row["context_hash"],
            "redacted_reason": reason,
            "final_classification": classification,
        }
        review_rows.append(evidence)
        if classification == "real_or_unresolved_secret":
            unresolved.append(evidence)
    review = {
        "schema_version": "paishu-current/final-secret-source-review-v1",
        "mutation_authority": False,
        "raw_values_emitted": False,
        "zip_sha256": EXPECTED["zip"],
        "scope_receipt_sha256": sha_file(ROOT / "FINAL-SECRET-SCOPE-RECEIPT.json"),
        "record_count": len(review_rows),
        "unresolved_count": len(unresolved),
        "records": review_rows,
    }
    write_private(ROOT / "FINAL-SECRET-SOURCE-REVIEW.json", review)
    if unresolved:
        blocker = {
            "schema_version": "paishu-current/final-secret-combined-blocker-v1",
            "status": "blocked_unresolved_secret",
            "mutation_authority": False,
            "raw_values_emitted": False,
            "zip_sha256": EXPECTED["zip"],
            "scope_receipt_sha256": sha_file(ROOT / "FINAL-SECRET-SCOPE-RECEIPT.json"),
            "review_sha256": sha_file(ROOT / "FINAL-SECRET-SOURCE-REVIEW.json"),
            "unresolved_count": len(unresolved),
            "unresolved_record_ids": [row["record_id_hash"] for row in unresolved],
            "current_write": 0,
        }
        write_private(ROOT / "FINAL-SECRET-COMBINED-BLOCKER.json", blocker)
        print(json.dumps({"ok": False, "unresolved_count": len(unresolved), "scope_receipt_sha256": sha_file(ROOT / "FINAL-SECRET-SCOPE-RECEIPT.json"), "review_sha256": sha_file(ROOT / "FINAL-SECRET-SOURCE-REVIEW.json")}, sort_keys=True))
        return 2
    receipt = {
        "schema_version": "paishu-current/final-secret-review-receipt-v1",
        "status": "PASS",
        "mutation_authority": False,
        "raw_values_emitted": False,
        "zip_sha256": EXPECTED["zip"],
        "scope_receipt_sha256": sha_file(ROOT / "FINAL-SECRET-SCOPE-RECEIPT.json"),
        "review_sha256": sha_file(ROOT / "FINAL-SECRET-SOURCE-REVIEW.json"),
        "record_count": len(review_rows),
        "secret_unresolved_count": 0,
    }
    write_private(ROOT / "FINAL-SECRET-REVIEW-RECEIPT.json", receipt)
    print(json.dumps({"ok": True, "record_count": len(review_rows), "unresolved_count": 0, "scope_receipt_sha256": sha_file(ROOT / "FINAL-SECRET-SCOPE-RECEIPT.json"), "review_sha256": sha_file(ROOT / "FINAL-SECRET-SOURCE-REVIEW.json"), "receipt_sha256": sha_file(ROOT / "FINAL-SECRET-REVIEW-RECEIPT.json")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
