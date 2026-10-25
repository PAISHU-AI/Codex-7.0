#!/usr/bin/env python3
"""
audit_next_read.py · Optional Self-Nav chain auditor

Validates the chained self-navigation spine of an architectural Skill:
  • every non-archive .md ends with a 📍 Next-Read footer            → AP-59 (P0)
  • each footer carries a 🧭 breadcrumb + 契约回执 line               → AP-62 (P1)
  • no dead links inside footers                                     → AP-60 (P0)
  • no orphan files (reachable-knowledge gaps)                       → AP-60 (reported)
  • no chain loops (A→B→A direct)                                    → AP-61 (P0)
  • no forward chain deeper than 5 hops without a 回主控 re-anchor    → AP-61 (P0)

This PAISHU-owned auditor is retained by professional-skill-factory for Skills
that actually adopt the older chained-navigation convention. It is stdlib-only
(Python 3.10+). Ordinary Skills do not need this convention or this auditor.

Exit code: 1 if input/coverage/read/boundary validation or any P0 fails — else 0.
Breadcrumb-missing (AP-62) and orphans are reported as warnings, not blockers,
so legacy files mid-retrofit warn without breaking the gate.

Usage:  python scripts/audit_next_read.py [SKILL_ROOT]   (default ".")
"""

import re
import sys
from pathlib import Path
from collections import defaultdict

RAW_ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").expanduser()
try:
    if RAW_ROOT.is_symlink():
        raise ValueError("root must not be a symlink")
    ROOT = RAW_ROOT.resolve(strict=True)
except (OSError, ValueError) as exc:
    print(f"❌ invalid Skill root: {RAW_ROOT} ({exc})")
    sys.exit(1)
if not ROOT.is_dir():
    print(f"❌ invalid Skill root: not a directory: {ROOT}")
    sys.exit(1)
if not (ROOT / "SKILL.md").is_file() or (ROOT / "SKILL.md").is_symlink():
    print(f"❌ invalid Skill root: regular SKILL.md is required: {ROOT}")
    sys.exit(1)

LINK_RE = re.compile(r'\[([^\]]*)\]\(([^)]+)\)')          # [text](path)
BARE_RE = re.compile(r'`([^`]+\.md)`')                    # `path/to/file.md`
HEADING_RE = re.compile(r'^#{1,6}\s*📍\s*Next-Read Recommendations', re.MULTILINE)
CRUMB_RE = re.compile(r'🧭')
# template placeholders / globs are not real link targets
PLACEHOLDER_RE = re.compile(r'[*<>{}]|XX|X\+1|YYYY')   # only true template markers
MASTER_HINTS = ("SKILL.md", "回主控", "master control", "重新校准", "回到主控")

# Files exempt from footer + breadcrumb requirements (terminal / release artifacts).
EXEMPT_NAMES = {"changelog.md", "quality-audit.md", "license", "license.md"}

def is_archive(path: Path) -> bool:
    low = path.name.lower()
    return low.endswith("-archive.md") or low in EXEMPT_NAMES


def inside_root(path: Path) -> bool:
    return path == ROOT or ROOT in path.parents


def relative_hidden(path: Path) -> bool:
    """Ignore hidden descendants without treating a canonical .codex ancestor as hidden."""
    try:
        relative = path.relative_to(ROOT)
    except ValueError:
        return True
    return any(part.startswith(".") for part in relative.parts)


def next_read_section(text: str) -> str:
    matches = list(HEADING_RE.finditer(text))
    if not matches:
        return ""
    return text[matches[-1].start():]


def targets_in(section: str):
    """Yield (target, is_master_escape) for each trail row (lines with the → arrow)."""
    seen = set()
    for line in section.splitlines():
        if "→" not in line:                       # only trail rows carry targets
            continue
        cands = []
        for m in LINK_RE.finditer(line):
            cands.append((m.group(1), m.group(2).strip()))
        for m in BARE_RE.finditer(line):
            cands.append(("", m.group(1).strip()))
        for text, tgt in cands:
            if tgt.startswith(("http://", "https://", "mailto:", "#")):
                continue
            tgt = tgt.split("#", 1)[0].strip()
            if not tgt or PLACEHOLDER_RE.search(tgt):   # skip template placeholders/globs
                continue
            escape = any(h in (text + line) for h in MASTER_HINTS)
            key = (tgt, escape)
            if key not in seen:
                seen.add(key)
                yield tgt, escape


def resolve(src: Path, tgt: str):
    """Return (path, exists). A link is valid if it resolves from ROOT or file-relative
    (skill-forge footers use root-relative bare paths; markdown links use ../ file-relative)."""
    cands = []
    if tgt.startswith("/"):
        cands.append((ROOT / tgt.lstrip("/")).resolve())
    else:
        cands.append((ROOT / tgt).resolve())          # root-relative (skill-forge convention)
        cands.append((src.parent / tgt).resolve())     # file-relative (./ ../ links)
    for c in cands:
        try:
            resolved = c.resolve(strict=True)
        except OSError:
            continue
        if inside_root(resolved):
            return resolved, True
    return cands[0], False


def main():
    try:
        discovered = sorted(ROOT.rglob("*.md"))
    except OSError as exc:
        print(f"❌ cannot enumerate {ROOT}: {exc}")
        sys.exit(1)

    excluded = defaultdict(list)
    boundary_errors = []
    md = []
    for path in discovered:
        relative = path.relative_to(ROOT)
        if relative_hidden(path):
            excluded["hidden-relative"].append(relative)
            continue
        if path.is_symlink():
            boundary_errors.append((relative, "symlink Markdown is not allowed"))
            continue
        try:
            resolved = path.resolve(strict=True)
        except OSError as exc:
            boundary_errors.append((relative, f"cannot resolve: {exc}"))
            continue
        if not inside_root(resolved):
            boundary_errors.append((relative, "resolved outside Skill root"))
            continue
        md.append(path)

    coverage_errors = []
    if not discovered:
        coverage_errors.append("no Markdown files discovered")
    if not md:
        coverage_errors.append("zero Markdown files scanned after exclusions")

    no_footer, no_crumb, dead, orphan_warn = [], [], [], []
    read_errors = []
    edges = defaultdict(list)         # forward graph (escape edges excluded)
    has_inbound = set()
    reanchored = set()                # files whose footer offers a 回主控 escape row
    total_links = 0

    for f in md:
        try:
            txt = f.read_text(encoding="utf-8")
        except Exception as e:
            print(f"❌ cannot read {f}: {e}")
            read_errors.append((f, str(e)))
            continue
        sec = next_read_section(txt)
        if not sec:
            if not is_archive(f):
                no_footer.append(f)
            continue
        if not CRUMB_RE.search(sec) and not is_archive(f):
            no_crumb.append(f)
        seen_escape = False
        for tgt, escape in targets_in(sec):
            if escape:
                seen_escape = True
            total_links += 1
            r, ok = resolve(f, tgt)
            if not ok:
                dead.append((f, tgt))
                continue
            if not escape:
                edges[f.resolve()].append(r)
                has_inbound.add(r)

        if seen_escape:
            reanchored.add(f.resolve())

    # index/matrix reachability: files linked from any INDEX.md or the 应急 loading-router
    index_reachable = set()
    for f in md:
        nl = f.name.lower()
        is_hub = ("index" in nl) or nl in ("skill.md","readme.md","loading-router.md")
        if is_hub:
            try:
                body = f.read_text(encoding="utf-8")
            except Exception:
                continue
            for m in LINK_RE.finditer(body):
                tgt = m.group(2).split("#",1)[0].strip()
                if not tgt or tgt.startswith(("http","mailto","#")) or PLACEHOLDER_RE.search(tgt):
                    continue
                if tgt.endswith("/"):                       # directory link → all .md children reachable
                    d,ok = resolve(f, tgt.rstrip("/"))
                    if ok and d.is_dir():
                        for child in d.rglob("*.md"):
                            index_reachable.add(child.resolve())
                    continue
                r,ok = resolve(f, tgt)
                if ok: index_reachable.add(r)
            for m in BARE_RE.finditer(body):
                tgt = m.group(1).strip()
                if not PLACEHOLDER_RE.search(tgt):
                    r,ok = resolve(f, tgt)
                    if ok: index_reachable.add(r)

    # orphans: never a forward target, not index-reachable, not an entry artifact
    entry_ok = ("skill.md", "readme.md", "index.md")
    for f in md:
        rp = f.resolve()
        if rp in has_inbound or rp in index_reachable:
            continue
        if f.name.lower() in entry_ok or is_archive(f):
            continue
        orphan_warn.append(f)

    # cycles + depth — SAFETY semantics:
    #   a 回主控 escape row at a node = a re-anchor. The danger is an ESCAPE-LESS run:
    #   AP-61 fires only on (a) a loop whose members are ALL non-re-anchored, or
    #   (b) a forward run > 5 hops with NO re-anchor on the path.
    # Benign bidirectional cross-links (both ends re-anchored) are reported as INFO, not P0.
    cycles, deep, benign_links = [], [], 0
    WHITE, GREY, BLACK = 0, 1, 2
    color = defaultdict(int)

    def dfs(node, stack, hops_since_anchor):
        color[node] = GREY
        anchored = node in reanchored
        hsa = 0 if anchored else hops_since_anchor + 1
        if hsa > 5:
            deep.append(" → ".join(pp.name for pp in stack))
        for nxt in edges.get(node, []):
            if color[nxt] == GREY:                      # back-edge → cycle
                # escape-less only if neither endpoint can bail to master
                if node not in reanchored and nxt not in reanchored:
                    cycles.append(f"{node.name} ⇄ {nxt.name} (escape-less)")
                else:
                    nonlocal_benign[0] += 1
            elif color[nxt] == WHITE:
                dfs(nxt, stack + [nxt], hsa)
        color[node] = BLACK

    nonlocal_benign = [0]
    for f in md:
        rp = f.resolve()
        if color[rp] == WHITE:
            dfs(rp, [rp], 0)
    benign_links = nonlocal_benign[0]

    # ---- report ----
    print("=" * 64)
    print("  📊 SELF-NAV CHAIN AUDIT  (v1.3)")
    print("=" * 64)
    print(f"  Expected root              : {RAW_ROOT}")
    print(f"  Resolved root              : {ROOT}")
    print(f"  .md files discovered       : {len(discovered)}")
    print(f"  .md files scanned          : {len(md)}")
    print(f"  .md files excluded         : {sum(len(items) for items in excluded.values())}")
    print(f"  Boundary errors            : {len(boundary_errors)}")
    print(f"  Read errors                : {len(read_errors)}")
    print(f"  Coverage errors            : {len(coverage_errors)}")
    print(f"  Next-Read links checked    : {total_links}")
    print(f"  Missing footer (AP-59 P0)  : {len(no_footer)}")
    print(f"  Dead links   (AP-60 P0)    : {len(dead)}")
    print(f"  Escape-less loops (AP-61 P0): {len(cycles)}")
    print(f"  Escape-less depth>5 (AP-61): {len(deep)}")
    print(f"  Benign cross-links (info)  : {benign_links}  [ok — both ends re-anchored]")
    print(f"  No breadcrumb (AP-62 P1)   : {len(no_crumb)}  [warn]")
    print(f"  Orphans      (AP-60 rpt)   : {len(orphan_warn)}  [warn]")
    print()

    def dump(title, items, fmt=lambda x: f"   - {x}"):
        if items:
            print(title)
            for it in items:
                print(fmt(it))
            print()

    dump("⛔ AP-59 missing footer:", [p.relative_to(ROOT) for p in no_footer])
    dump("⛔ AP-60 dead links:", dead, lambda d: f"   - {d[0].relative_to(ROOT)} → {d[1]}")
    dump("⛔ AP-61 cycles:", cycles)
    dump("⛔ AP-61 over-deep chains:", deep)
    dump("⛔ input/coverage errors:", coverage_errors)
    dump("⛔ boundary errors:", boundary_errors, lambda item: f"   - {item[0]}: {item[1]}")
    dump("⛔ read errors:", read_errors, lambda item: f"   - {item[0].relative_to(ROOT)}: {item[1]}")
    for reason, paths in sorted(excluded.items()):
        print(f"ℹ️  excluded [{reason}]: {len(paths)}")
    dump("⚠️  AP-62 no breadcrumb:", [p.relative_to(ROOT) for p in no_crumb])
    dump("⚠️  orphans (no inbound chain):", [p.relative_to(ROOT) for p in orphan_warn])

    p0 = bool(coverage_errors or boundary_errors or read_errors or no_footer or dead or cycles or deep)
    print("RESULT:", "❌ P0 FOUND — fix before delivery" if p0 else "✅ no P0 chain defects")
    sys.exit(1 if p0 else 0)


if __name__ == "__main__":
    main()
