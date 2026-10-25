#!/usr/bin/env python3
"""Apply exact Live mirror for current-rebuild-20260728-memory-agents.

Generated only as a host/platform-permission action helper. Do not run without
A2 exact-target approval and platform filesystem permission.
"""
from pathlib import Path
import hashlib
import shutil

ACTIONS = [
    {
        "kind": "create_file",
        "source": '/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/knowledge-gated-ecommerce-article-delivery/SKILL.md',
        "target": '/Users/hinchamtsang/.codex/skills/knowledge-gated-ecommerce-article-delivery/SKILL.md',
        "source_sha256": 'sha256:d2e5554d21ba6eb658b388400394133adf1676e5e3cbf6a456b6e33b27e92a50',
        "target_pre_sha256": None,
        "target_must_be_missing": True,
    },
    {
        "kind": "replace_file",
        "source": '/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design/SKILL.md',
        "target": '/Users/hinchamtsang/.codex/skills/paishu-content-file-design/SKILL.md',
        "source_sha256": 'sha256:fb158884c5eecbc5f9044c65be017e5ca891e606bd80977b6fbb8ef00bd79e73',
        "target_pre_sha256": 'sha256:fb158884c5eecbc5f9044c65be017e5ca891e606bd80977b6fbb8ef00bd79e73',
        "target_must_be_missing": False,
    },
    {
        "kind": "replace_file",
        "source": '/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md',
        "target": '/Users/hinchamtsang/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md',
        "source_sha256": 'sha256:72b5856ad08af47b4918b5be8e13ce8ca2ae58b8681d2bb7cea9dc6db6fa4d4f',
        "target_pre_sha256": 'sha256:72b5856ad08af47b4918b5be8e13ce8ca2ae58b8681d2bb7cea9dc6db6fa4d4f',
        "target_must_be_missing": False,
    },
]

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return 'sha256:' + h.hexdigest()

for action in ACTIONS:
    source = Path(action['source'])
    target = Path(action['target'])
    if not source.is_file():
        raise SystemExit(f"missing_source={source}")
    observed_source = sha256(source)
    if observed_source != action['source_sha256']:
        raise SystemExit(f"source_hash_drift={source} expected={action['source_sha256']} observed={observed_source}")
    if action['target_must_be_missing']:
        if target.exists():
            raise SystemExit(f"target_should_be_missing={target}")
    else:
        if not target.is_file():
            raise SystemExit(f"missing_target={target}")
        observed_target = sha256(target)
        if observed_target != action['target_pre_sha256']:
            raise SystemExit(f"target_hash_drift={target} expected={action['target_pre_sha256']} observed={observed_target}")

for action in ACTIONS:
    source = Path(action['source'])
    target = Path(action['target'])
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    observed = sha256(target)
    if observed != action['source_sha256']:
        raise SystemExit(f"post_hash_mismatch={target} expected={action['source_sha256']} observed={observed}")
    print(f"mirrored={target} sha256={observed}")

print('live_mirror_exact_complete=1')
