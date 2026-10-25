#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SAFE_FILE_NAMES = {".DS_Store"}
SAFE_DIR_NAMES = {"__pycache__", ".pytest_cache"}
SAFE_SUFFIXES = {".pyc", ".pyo"}
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Report legacy post-delivery residue candidates without mutation; "
            "any cleanup continuation belongs to a fresh bounded Cleaner workflow."
        )
    )
    parser.add_argument("--include-output-junk", action="store_true", help="Also scan output/outputs/tmp for safe junk names.")
    parser.add_argument("--include-runtime-junk", action="store_true", help="Also scan portable-runtime for safe junk names.")
    return parser.parse_args()


def is_under(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def should_skip_dir(path: Path, include_output_junk: bool, include_runtime_junk: bool) -> bool:
    rel = path.relative_to(PROJECT)
    if not rel.parts:
        return False
    top = rel.parts[0]
    if top == ".git":
        return True
    if top == "portable-runtime" and not include_runtime_junk:
        return True
    if top in {"output", "outputs", "tmp"} and not include_output_junk:
        return True
    return False


def collect_targets(include_output_junk: bool, include_runtime_junk: bool) -> list[Path]:
    targets: list[Path] = []
    for path in PROJECT.rglob("*"):
        rel = path.relative_to(PROJECT)
        if rel.parts and rel.parts[0] in {"output", "outputs", "tmp"} and not include_output_junk:
            continue
        if any(part == ".git" for part in rel.parts[:-1]):
            continue
        if any(part == "portable-runtime" for part in rel.parts[:-1]) and not include_runtime_junk:
            continue
        if path.is_dir():
            if should_skip_dir(path, include_output_junk, include_runtime_junk):
                continue
            if path.name in SAFE_DIR_NAMES:
                targets.append(path)
        elif path.is_file():
            if path.name in SAFE_FILE_NAMES or path.suffix in SAFE_SUFFIXES:
                targets.append(path)
    return sorted(set(targets), key=lambda p: (len(p.parts), str(p)), reverse=True)


def main() -> None:
    args = parse_args()
    targets = collect_targets(args.include_output_junk, args.include_runtime_junk)

    if not targets:
        print("cleanup_targets=0")
        return

    for target in targets:
        print("cleanup_candidate=" + str(target.relative_to(PROJECT)))
    print("mutation_authority=false")
    print("cleanup_owner=paishu-cleaner-agent")
    print(f"cleanup_targets={len(targets)}")


if __name__ == "__main__":
    main()
