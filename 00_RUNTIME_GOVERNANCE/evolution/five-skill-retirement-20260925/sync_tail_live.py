#!/usr/bin/env python3
"""Mirror two exact Skill routing metadata files after the retirement receipt."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import uuid

PROJECT = Path(__file__).resolve().parents[3]
PLAN = Path(__file__).with_name("LIVE-TAIL-PLAN.json")
PORTABLE = PROJECT / "portable-runtime/.codex/skills"
LIVE = Path.home() / ".codex/skills"
EXPECTED = "02debaa26afc18de7a58f2a8625e8328b8d88c0138b762ff6a274192b30d32fe"
RELS = {
    "yonghu-preferences/user-skills/skill-router-style.md",
    "yonghu-preferences/user-skills/installed-professional-skills-index.md",
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    plan = json.loads(PLAN.read_text())
    digest = plan.pop("digest_sha256")
    raw = json.dumps(plan, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    if digest != EXPECTED or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("plan digest drift")
    if len(plan["items"]) != 2:
        raise ValueError("target count drift")
    if {str(Path(item["source"]).relative_to(PORTABLE)) for item in plan["items"]} != RELS:
        raise ValueError("target set drift")
    for item in plan["items"]:
        source = Path(item["source"])
        target = Path(item["target"])
        if target != LIVE / source.relative_to(PORTABLE) or source.is_symlink() or target.is_symlink():
            raise ValueError("target boundary drift")
        if sha(source) != item["source_sha256"] or sha(target) != item["target_pre_sha256"]:
            raise ValueError(f"prestate drift: {target}")
    for item in plan["items"]:
        source = Path(item["source"])
        target = Path(item["target"])
        temporary = target.parent / f".{target.name}.sync-{uuid.uuid4().hex}"
        try:
            temporary.write_bytes(source.read_bytes())
            if sha(temporary) != item["source_sha256"] or sha(target) != item["target_pre_sha256"]:
                raise ValueError(f"copy or target drift: {target}")
            os.replace(temporary, target)
            if sha(target) != item["source_sha256"]:
                raise ValueError(f"poststate mismatch: {target}")
        finally:
            temporary.unlink(missing_ok=True)
    print(json.dumps({"ok": True, "targets": len(plan["items"]), "plan_digest_sha256": digest}))


if __name__ == "__main__":
    main()
