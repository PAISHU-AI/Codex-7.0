#!/usr/bin/env python3
from __future__ import annotations
import hashlib, json, os, stat, sys
from pathlib import Path

TARGET = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/memories/MEMORY.md')
CANDIDATE = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/remediation/same-session-memory-fusion-review-20260822/MEMORY.candidate.md')
AUTHORIZATION = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/remediation/same-session-memory-fusion-review-20260822/PORTABLE-MEMORY-FUSION-AUTHORIZATION.json')
TARGET_PRE_SHA256 = '0b123af1cfbdf6295a0cc3996af8c74cab71f710b0ec09f44ef33e7f3e62c069'
CANDIDATE_SHA256 = '062196e3beee2b02c63f8dd83965f98b65bbfde13e1c91d5055078e62b9b3f8a'
TARGET_BINDING_DIGEST = 'ca6544453184083ea96d57b5af14efdbcc85d3c2e71ef439645b5990c7b510d8'

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def private_json(path: Path) -> dict:
    if not path.exists() or path.is_symlink():
        raise SystemExit("authorization missing or symlink")
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600:
        raise SystemExit("authorization must be regular mode 0600")
    return json.loads(path.read_text())

if TARGET.is_symlink() or not TARGET.is_file() or sha(TARGET) != TARGET_PRE_SHA256:
    raise SystemExit("Portable target prehash/type drift")
if CANDIDATE.is_symlink() or not CANDIDATE.is_file() or sha(CANDIDATE) != CANDIDATE_SHA256:
    raise SystemExit("candidate hash/type drift")
expected = {
    "schema_version": "paishu/portable-memory-fusion-authorization-v1",
    "approved": True,
    "action_class": "A1",
    "target_realpath": str(TARGET),
    "target_pre_sha256": TARGET_PRE_SHA256,
    "candidate_sha256": CANDIDATE_SHA256,
    "target_binding_digest": TARGET_BINDING_DIGEST,
}
if private_json(AUTHORIZATION) != expected:
    raise SystemExit("authorization binding drift")
preimage = TARGET.read_bytes()
mode = stat.S_IMODE(TARGET.stat().st_mode)
temporary = TARGET.parent / f".{TARGET.name}.paishu-fusion-{os.getpid()}.tmp"
descriptor = os.open(temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY, mode)
try:
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(CANDIDATE.read_bytes())
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, TARGET)
    directory = os.open(TARGET.parent, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)
    if sha(TARGET) != CANDIDATE_SHA256:
        rollback = TARGET.parent / f".{TARGET.name}.paishu-rollback-{os.getpid()}.tmp"
        fd = os.open(rollback, os.O_CREAT | os.O_EXCL | os.O_WRONLY, mode)
        with os.fdopen(fd, "wb") as handle:
            handle.write(preimage); handle.flush(); os.fsync(handle.fileno())
        os.replace(rollback, TARGET)
        raise SystemExit("posthash failure; preimage restored")
finally:
    if temporary.exists():
        temporary.unlink()
print(json.dumps({"ok": True, "target": str(TARGET), "post_sha256": CANDIDATE_SHA256, "mutation_count": 1}, sort_keys=True))
