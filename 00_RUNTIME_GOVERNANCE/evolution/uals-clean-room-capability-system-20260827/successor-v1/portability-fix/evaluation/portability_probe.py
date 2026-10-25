from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


CANDIDATE = Path(__file__).resolve().parents[1] / "candidate"


def tree(root: Path) -> tuple[int, str]:
    hasher = hashlib.sha256()
    count = 0
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise RuntimeError("symlink forbidden")
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        relative = path.relative_to(root).as_posix().encode("utf-8")
        content = path.read_bytes()
        hasher.update(len(relative).to_bytes(8, "big"))
        hasher.update(relative)
        hasher.update(len(content).to_bytes(8, "big"))
        hasher.update(content)
        count += 1
    return count, hasher.hexdigest()


def run() -> dict:
    with tempfile.TemporaryDirectory(prefix="uals-portability-") as raw:
        temp_root = Path(raw)
        service = temp_root / "formal-service"
        shutil.copytree(CANDIDATE, service)
        before = tree(service)
        result = subprocess.run(
            [sys.executable, "-B", str(service / "verify.py")],
            cwd=service,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(service)},
            text=True,
            capture_output=True,
            check=False,
        )
        after = tree(service)
        sibling_names = sorted(path.name for path in temp_root.iterdir() if path != service)
        return {
            "schema_version": "uals-successor/formal-layout-portability-probe-v1",
            "status": "pass" if result.returncode == 0 and before == after and not sibling_names else "fail",
            "exit_code": result.returncode,
            "candidate_tree_before": before[1],
            "candidate_tree_after": after[1],
            "candidate_unchanged": before == after,
            "sibling_names": sibling_names,
            "stdout_sha256": hashlib.sha256(result.stdout.encode("utf-8")).hexdigest(),
            "stderr_sha256": hashlib.sha256(result.stderr.encode("utf-8")).hexdigest(),
            "stderr_tail": result.stderr.splitlines()[-4:],
            "network_calls": 0,
            "provider_calls": 0,
        }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2, sort_keys=True))
