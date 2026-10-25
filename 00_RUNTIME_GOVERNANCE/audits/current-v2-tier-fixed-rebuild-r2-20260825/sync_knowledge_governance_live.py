#!/usr/bin/env python3
from pathlib import Path
import hashlib, os, secrets, stat

ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PAIRS = [
    (ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py", Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py"), "216e5fef7e198f23f3fa3d0e53c246b164f1b0450cb2631fcce76debaac38dc8", "287a693bfffc79eaecc94857fa288fbf48a446d0579a3029a1c57a8d8bb03d1b"),
    (ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_knowledge_governance.py", Path("/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/tests/test_knowledge_governance.py"), "b2cd6abee7ea76007d3cd9658784d7ddf132d841bfa20f364f357253de5aa5f9", "237a6fb8ed495cef77b122e97fcc3f16ee0c73e05e20a0d2e782364ea9d63feb"),
]

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def replace(path, data, mode):
    tmp = path.with_name(f".{path.name}.paishu-sync-{secrets.token_hex(8)}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data); handle.flush(); os.fsync(handle.fileno())
        os.chmod(tmp, mode); os.replace(tmp, path)
    finally:
        if tmp.exists(): tmp.unlink()

backups = []
try:
    for source, target, pre, post in PAIRS:
        if source.is_symlink() or target.is_symlink() or not source.is_file() or not target.is_file() or sha(source) != post or sha(target) != pre:
            raise RuntimeError("preimage drift")
    for source, target, pre, post in PAIRS:
        backups.append((target, target.read_bytes(), stat.S_IMODE(target.stat().st_mode)))
        replace(target, source.read_bytes(), stat.S_IMODE(source.stat().st_mode))
    if any(sha(target) != post for source, target, pre, post in PAIRS): raise RuntimeError("poststate")
except BaseException:
    for target, data, mode in reversed(backups): replace(target, data, mode)
    raise
print('{"ok":true,"target_count":2,"rollback":false}')
