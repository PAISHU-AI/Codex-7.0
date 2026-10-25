#!/usr/bin/env python3
"""Fail closed unless an asset-pack restore surface is read-only and A4-bound."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path


FORBIDDEN_SCRIPT_MARKERS = (
    "rsync ",
    "cp -",
    "rm -",
    "unlink",
    "shutil.",
    "restore_dry_run_ready=1",
)
REQUIRED_MARKERS = (
    "restore_apply_forbidden=1",
    "mutation_authority=false",
    "restore_preview_source=portable-runtime",
    "restore_preview_semantics=exact_portable_to_live_a4_required",
    "restore_dry_run_ready=0",
    "next_step=obtain_exact_plan_prehash_a4_approval_and_platform_permission",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tree_fingerprint(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        digest.update(path.relative_to(root).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(sha256_file(path).encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()


def run(script: Path, argument: str, home: Path) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["HOME"] = str(home)
    return subprocess.run(
        ["bash", str(script), argument],
        cwd=script.parents[1],
        env=env,
        check=False,
        capture_output=True,
        text=True,
        timeout=10,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("personal", "colleague"), required=True)
    parser.add_argument("--delivery-dir", required=True)
    args = parser.parse_args()

    delivery = Path(args.delivery_dir).resolve()
    payloads = [path for path in delivery.iterdir() if path.is_dir()] if delivery.is_dir() else []
    errors: list[str] = []
    checks: dict[str, bool] = {}
    if len(payloads) != 1:
        errors.append("payload-directory")
        payload = None
    else:
        payload = payloads[0]

    if payload is not None:
        script = payload / "scripts/restore_on_new_mac.sh"
        profile_path = payload / "PACKAGE_PROFILE.json"
        try:
            metadata = json.loads(profile_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            metadata = {}
        checks["metadata_contract"] = (
            metadata.get("restore_contract")
            == "read-only-preview-exact-portable-to-live-a4"
        )
        if not checks["metadata_contract"]:
            errors.append("restore-metadata-contract")

        content = script.read_text(encoding="utf-8") if script.is_file() and not script.is_symlink() else ""
        checks["script_contract"] = (
            bool(content)
            and all(marker in content for marker in REQUIRED_MARKERS)
            and not any(marker in content for marker in FORBIDDEN_SCRIPT_MARKERS)
        )
        if not checks["script_contract"]:
            errors.append("restore-script-contract")

        if content:
            before = tree_fingerprint(payload)
            with tempfile.TemporaryDirectory() as directory:
                home = Path(directory)
                dry = run(script, "--dry-run", home)
                apply = run(script, "--apply", home)
                unknown = run(script, "--unknown", home)
            after = tree_fingerprint(payload)
            checks["dry_run_fail_closed"] = (
                dry.returncode == 0
                and "restore_dry_run_ready=0" in dry.stdout
                and "mutation_authority=false" in dry.stdout
                and "restore_dry_run_ready=1" not in dry.stdout
            )
            checks["apply_rejected"] = (
                apply.returncode != 0 and "restore_apply_forbidden=1" in apply.stderr
            )
            checks["unknown_rejected"] = unknown.returncode != 0
            checks["payload_unchanged"] = before == after
            for name in ("dry_run_fail_closed", "apply_rejected", "unknown_rejected", "payload_unchanged"):
                if not checks[name]:
                    errors.append(name.replace("_", "-"))

    result = {
        "ok": not errors,
        "profile": args.profile,
        "delivery": str(delivery),
        "checks": checks,
        "errors": sorted(set(errors)),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
