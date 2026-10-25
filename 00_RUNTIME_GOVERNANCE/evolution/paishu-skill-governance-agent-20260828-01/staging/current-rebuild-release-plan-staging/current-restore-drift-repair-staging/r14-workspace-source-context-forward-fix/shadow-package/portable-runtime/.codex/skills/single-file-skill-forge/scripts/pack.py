#!/usr/bin/env python3
"""
pack.py — validate + package a single-file skill into a .skill archive.

Output Format Iron Rule: package = ZIP, extension = .skill, contents at archive ROOT
(matches Anthropic single-file skills, e.g. video-generator.skill -> ./SKILL.md).

Quality gate (Stage-C, mirrors skillify-spec §6): frontmatter MUST carry a non-empty
`name` + `description`; local file references (references/... , scripts/...) MUST exist.
Failing items abort packing with a non-zero exit code. Batch mode validates by default.

Usage:
    python pack.py path/to/SKILL.md                 # single file  -> ./out/<name>.skill
    python pack.py path/to/skill_dir/               # folder       -> packs CONTENTS at root
    python pack.py path/to/SKILL.md -o out/x.skill  # explicit output
    python pack.py --batch path/to/parent/ -o out/  # many skills; -o MUST be a directory
    python pack.py --check path/to/SKILL.md         # validate only, do not pack
    python pack.py path/to/SKILL.md --no-check      # skip gate (escape hatch)

Zero external deps (stdlib only).
"""
import argparse
import os
import re
import sys
import zipfile
from pathlib import Path

EXCLUDE = {".DS_Store", "__MACOSX", ".git", "evals", "__pycache__"}
KEBAB = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LOCAL_REF = re.compile(r"(?<![\w./])((?:references|scripts|assets|templates)/[\w\-./]+\.\w+)")


def _frontmatter(skill_md: Path) -> str | None:
    try:
        m = re.search(r"^---\s*\n(.*?)\n---", skill_md.read_text(encoding="utf-8"), re.S | re.M)
        return m.group(1) if m else None
    except Exception:
        return None


def _fm_get(fm: str, key: str) -> str | None:
    # handles both `key: value` and `key: >- \n  folded` blocks
    m = re.search(rf"^{key}:\s*(.*)$", fm, re.M)
    if not m:
        return None
    val = m.group(1).strip()
    if val in (">-", ">", "|", "|-"):  # folded/literal block scalar
        body, started = [], False
        for ln in fm.splitlines():
            if started:
                if ln.startswith("  ") or ln.strip() == "":
                    body.append(ln.strip())
                else:
                    break
            if re.match(rf"^{key}:\s*", ln):
                started = True
        return " ".join(b for b in body if b).strip()
    return val.strip("\"'")


def read_name(skill_md: Path) -> str:
    fm = _frontmatter(skill_md)
    if fm:
        nm = _fm_get(fm, "name")
        if nm:
            return nm
    return skill_md.parent.name if skill_md.name == "SKILL.md" else skill_md.stem


def validate(skill_md: Path, base: Path) -> list[str]:
    """Return a list of error strings (empty = pass)."""
    errs: list[str] = []
    if not skill_md.exists():
        return [f"SKILL.md not found at {skill_md}"]
    fm = _frontmatter(skill_md)
    if fm is None:
        return ["missing YAML frontmatter (--- ... ---) at top of SKILL.md"]

    name = _fm_get(fm, "name")
    if not name:
        errs.append("frontmatter `name` is missing or empty")
    elif not KEBAB.match(name):
        errs.append(f"`name` must be kebab-case (got: {name!r})")

    desc = _fm_get(fm, "description")
    if not desc:
        errs.append("frontmatter `description` is missing or empty (routing-critical)")
    else:
        if len(desc) < 40:
            errs.append(f"`description` too thin ({len(desc)} chars) — state what it does AND when to use it")
        if re.search(r"\b(I am|I'm|I will|my )\b", desc, re.I):
            errs.append("`description` should be third-person, not first-person")

    # dangling local references (best-effort; sibling-skill names by bare word are NOT checked)
    body = skill_md.read_text(encoding="utf-8")
    for ref in sorted(set(LOCAL_REF.findall(body))):
        if not (base / ref).exists():
            errs.append(f"dangling reference: {ref} (not found under {base})")
    return errs


def _report(skill_md: Path, errs: list[str]) -> bool:
    if errs:
        print(f"✗ {skill_md}", file=sys.stderr)
        for e in errs:
            print(f"    - {e}", file=sys.stderr)
        return False
    return True


def pack_single(skill_md: Path, out: Path):
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(skill_md, "SKILL.md")


def pack_dir(skill_dir: Path, out: Path):
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        raise FileNotFoundError(f"no SKILL.md in {skill_dir}")
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(skill_dir):
            dirs[:] = [d for d in dirs if d not in EXCLUDE]
            for f in files:
                if f in EXCLUDE:
                    continue
                full = Path(root) / f
                zf.write(full, str(full.relative_to(skill_dir)))  # contents at archive root


def resolve_out(name: str, out_arg: str | None, batch: bool) -> Path:
    if out_arg and out_arg.endswith(".skill"):
        if batch:
            sys.exit("--batch needs -o to be a DIRECTORY, not a .skill file (would overwrite every output)")
        return Path(out_arg)
    base = Path(out_arg) if out_arg else Path("out")
    return base / f"{name}.skill"


def process(src: Path, out_arg: str | None, do_check: bool, batch: bool) -> bool:
    is_dir = src.is_dir()
    skill_md = (src / "SKILL.md") if is_dir else src
    base = src if is_dir else src.parent
    name = read_name(skill_md)

    if do_check:
        if not _report(skill_md, validate(skill_md, base)):
            print(f"  → skipped (validation failed): {name}", file=sys.stderr)
            return False

    out = resolve_out(name, out_arg, batch)
    if is_dir:
        pack_dir(src, out)
    else:
        pack_single(src, out)
    print(f"✓ {name:<32} → {out}")
    return True


def main():
    ap = argparse.ArgumentParser(description="Validate + package single-file skills into .skill archives.")
    ap.add_argument("src", help="SKILL.md file, skill folder, or (with --batch) a parent folder")
    ap.add_argument("-o", "--out", default=None, help="output .skill path, or output dir")
    ap.add_argument("--batch", action="store_true", help="treat src as a parent of many skills")
    ap.add_argument("--check", action="store_true", help="validate only, do not pack")
    ap.add_argument("--no-check", action="store_true", help="skip the quality gate before packing")
    args = ap.parse_args()

    src = Path(args.src)
    if not src.exists():
        sys.exit(f"not found: {src}")
    do_check = not args.no_check

    # collect targets
    if args.batch:
        if not src.is_dir():
            sys.exit("--batch needs a directory")
        targets = []
        for child in sorted(src.iterdir()):
            if child.is_dir() and (child / "SKILL.md").exists():
                targets.append(child)
            elif child.is_file() and child.suffix == ".md":
                targets.append(child)
        if not targets:
            sys.exit("no skills found under src")
    else:
        targets = [src]

    # check-only mode
    if args.check:
        ok = True
        for t in targets:
            md = (t / "SKILL.md") if t.is_dir() else t
            base = t if t.is_dir() else t.parent
            if _report(md, validate(md, base)):
                print(f"✓ {read_name(md):<32} valid")
            else:
                ok = False
        sys.exit(0 if ok else 1)

    # pack mode
    failures = 0
    for t in targets:
        if not process(t, args.out, do_check, args.batch):
            failures += 1
    if failures:
        sys.exit(f"\n{failures} skill(s) failed validation and were not packed.")


if __name__ == "__main__":
    main()
