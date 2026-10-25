#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PORTABLE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent"
LIVE = Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent")
TARGETS = (
    ("scripts/task_queue.py", "d2de2e18312cd1d17032dfac75984d06cad3ca2c7253528689ed4efbf013ff5c", "fa1394056309bd58b738c649c93588adebd0640993030c807acf40fe2901e2d7", 0o600),
    ("scripts/validate_ceo_run.py", "3575b9af6cae28ff23f031d2c8850251746c5c68cea3a72dba798dcde6013b1e", "51ed274a1a142b8dc26ca1299e34cc2d7a2c8d5da10f7dff1700a9e649ae1168", 0o644),
    ("tests/test_queue_e2e.py", "bc6d7b5c95d0d12ac2d53387da016feb53ad13a4cbe381c71f27d78bf9c59a14", "b4bdbac0df0b199016c51f4f9ad1952b146dbab316d86683c043aed8b09a9b49", 0o644),
    ("tests/test_queue_persistence_safety.py", "266f528490736c560c6922fdfb1d731519387f1b581033cbfcedc6cc9d2bb3ca", "fad80461e8d1b04c2bff56fb9422b7e617b02959e4b363d635406b8e4a87878d", 0o644),
    ("tests/test_validate_ceo_run.py", "91a428effc235e22dd47698c241ad10ddc0d7641196d0ffbdc741743ff471b54", "d86f535c10a393373147f8dda53d6bbab765769a10b3b56cff4a9226f322c85f", 0o644),
    ("contracts/control-plane-contract.md", "f71f005df995f4bdeb63bad52228faf081acde1c422013c3c6bb8559b096458b", "ebd63fb3d21a97a903b93bcbedf84514e326ec3e5f2852689cb8109928cd1476", 0o644),
)
AUTH_SCHEMA = "paishu-rule-governor/partial-closeout-successor-live6-authorization-v1"


class ApplyError(RuntimeError):
    pass


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_digest(value) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def tree_digest(root: Path, excluded: set[Path] | None = None) -> str:
    excluded = excluded or set()
    rows = []
    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix()):
        if path in excluded:
            continue
        relative = path.relative_to(root).as_posix()
        if path.is_symlink():
            rows.append([relative, "symlink", os.readlink(path)])
        elif path.is_file():
            rows.append([relative, format(stat.S_IMODE(path.stat().st_mode), "04o"), digest(path)])
        elif path.is_dir():
            rows.append([relative, "dir"])
    return canonical_digest(rows)


def strict_json(path: Path) -> dict:
    if path.is_symlink() or not path.is_file():
        raise ApplyError("bound JSON file is unavailable")

    def no_duplicates(pairs):
        keys = [item[0] for item in pairs]
        if len(keys) != len(set(keys)):
            raise ApplyError("bound JSON contains duplicate keys")
        return dict(pairs)

    value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicates)
    if not isinstance(value, dict):
        raise ApplyError("bound JSON object is invalid")
    return value


def atomic_bytes(path: Path, content: bytes, mode: int) -> None:
    handle, temporary = tempfile.mkstemp(prefix=f".{path.name}.txn-", dir=path.parent)
    temporary_path = Path(temporary)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary_path, mode)
        os.replace(temporary_path, path)
        directory_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()


def preflight(authorization_path: Path, receipt_path: Path) -> tuple[dict, list[tuple[Path, Path, bytes, int]]]:
    if stat.S_IMODE(authorization_path.stat().st_mode) != 0o600:
        raise ApplyError("authorization mode is not 0600")
    authorization = strict_json(authorization_path)
    required = {
        "schema_version", "decision", "proposal_path", "proposal_sha256", "entry_sha256",
        "target_set_sha256", "apply_sha256", "closure_sha256", "plan_sha256",
        "target_bindings", "other_live_tree_sha256", "protected_bindings", "receipt_path",
        "sensitive_data_included", "raw_session_content_included",
    }
    if set(authorization) != required:
        raise ApplyError("authorization fields mismatch")
    if authorization["schema_version"] != AUTH_SCHEMA or authorization["decision"] != "approved":
        raise ApplyError("authorization decision mismatch")
    if authorization["entry_sha256"] != digest(Path(__file__).resolve()):
        raise ApplyError("entry hash drift")
    proposal_path = Path(authorization["proposal_path"])
    proposal = strict_json(proposal_path)
    if digest(proposal_path) != authorization["proposal_sha256"]:
        raise ApplyError("proposal hash drift")
    digests = proposal.get("digests") or {}
    if (
        proposal.get("entry", {}).get("sha256") != authorization["entry_sha256"]
        or digests.get("target_set_sha256") != authorization["target_set_sha256"]
        or digests.get("apply_sha256") != authorization["apply_sha256"]
        or digests.get("closure_sha256") != authorization["closure_sha256"]
        or digests.get("plan_sha256") != authorization["plan_sha256"]
    ):
        raise ApplyError("proposal binding drift")
    if authorization["receipt_path"] != str(receipt_path):
        raise ApplyError("receipt path drift")
    if authorization["sensitive_data_included"] is not False or authorization["raw_session_content_included"] is not False:
        raise ApplyError("authorization privacy boundary mismatch")
    expected_bindings = []
    prepared = []
    for relative, prehash, posthash, mode in TARGETS:
        source = PORTABLE / relative
        target = LIVE / relative
        if (
            source.is_symlink() or target.is_symlink()
            or not source.is_file() or not target.is_file()
            or source.resolve() != source or target.resolve() != target
            or target.parent.is_symlink() or not target.parent.is_dir()
            or stat.S_IMODE(source.stat().st_mode) != mode
            or stat.S_IMODE(target.stat().st_mode) != mode
            or digest(source) != posthash or digest(target) != prehash
        ):
            raise ApplyError("source or target preflight drift")
        expected_bindings.append({
            "source": str(source), "target": str(target),
            "pre_sha256": prehash, "post_sha256": posthash,
            "mode": format(mode, "04o"),
        })
        prepared.append((source, target, target.read_bytes(), mode))
    if authorization["target_bindings"] != expected_bindings:
        raise ApplyError("authorization target bindings drift")
    excluded = {LIVE / relative for relative, _, _, _ in TARGETS}
    if tree_digest(LIVE, excluded) != authorization["other_live_tree_sha256"]:
        raise ApplyError("other Live tree drift")
    if proposal.get("current_live_evidence", {}).get("other_live_tree_sha256") != authorization["other_live_tree_sha256"]:
        raise ApplyError("proposal other Live binding drift")
    for binding in authorization["protected_bindings"]:
        if not isinstance(binding, dict) or set(binding) != {"kind", "path", "sha256"}:
            raise ApplyError("protected binding fields mismatch")
        path = Path(binding["path"])
        observed = digest(path) if binding["kind"] == "file" else tree_digest(path) if binding["kind"] == "tree" else None
        if observed != binding["sha256"]:
            raise ApplyError("protected binding drift")
    return authorization, prepared


def apply(authorization_path: Path, receipt_path: Path) -> dict:
    authorization, prepared = preflight(authorization_path, receipt_path)
    changed: list[tuple[Path, bytes, int]] = []
    try:
        for source, target, preimage, mode in prepared:
            atomic_bytes(target, source.read_bytes(), mode)
            changed.append((target, preimage, mode))
        for source, target, _, _ in prepared:
            if digest(target) != digest(source):
                raise ApplyError("posthash parity failed")
    except Exception:
        for target, preimage, mode in reversed(changed):
            atomic_bytes(target, preimage, mode)
        raise
    receipt = {
        "schema_version": "paishu-rule-governor/partial-closeout-successor-live6-receipt-v1",
        "status": "APPLIED",
        "proposal_sha256": authorization["proposal_sha256"],
        "entry_sha256": authorization["entry_sha256"],
        "target_count": 6,
        "posthash_parity": True,
        "rollback_used": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    atomic_bytes(
        receipt_path,
        (json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8"),
        0o600,
    )
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--authorization", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if args.preflight == args.apply:
        raise ApplyError("select exactly one operation")
    if args.preflight:
        authorization, _ = preflight(args.authorization.resolve(), args.receipt.resolve())
        print(json.dumps({"ok": True, "runtime_mutation": False, "proposal_sha256": authorization["proposal_sha256"]}, sort_keys=True))
    else:
        print(json.dumps(apply(args.authorization.resolve(), args.receipt.resolve()), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
