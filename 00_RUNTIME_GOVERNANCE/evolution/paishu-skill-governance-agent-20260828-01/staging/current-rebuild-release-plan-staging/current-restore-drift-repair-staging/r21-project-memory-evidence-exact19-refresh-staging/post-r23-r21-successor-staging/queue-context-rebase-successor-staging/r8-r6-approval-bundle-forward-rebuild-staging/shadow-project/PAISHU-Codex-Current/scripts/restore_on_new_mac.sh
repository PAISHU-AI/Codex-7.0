#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

PAISHU_CANONICAL_EMPTY_MANIFEST="${PAISHU_CANONICAL_EMPTY_MANIFEST:-$PROJECT_ROOT/00_RUNTIME_GOVERNANCE/manifests/current-canonical-empty-directories.json}"
PAISHU_CANONICAL_EMPTY_SHA256="${PAISHU_CANONICAL_EMPTY_SHA256:-62f076f7dbc0d11bacb714c9817ddb9019fd3b5356ca9cfc7dd2cef0c4b83d03}"
PAISHU_PACKAGE_TRANSFORM_MANIFEST="${PAISHU_PACKAGE_TRANSFORM_MANIFEST:-$PROJECT_ROOT/00_RUNTIME_GOVERNANCE/manifests/current-package-transform-manifest.json}"
PAISHU_PACKAGE_TRANSFORM_SHA256="${PAISHU_PACKAGE_TRANSFORM_SHA256:-b86dd5943cf24cacac187594bed23a48539511ba3bc2def9eb1b59008a3cffa6,bd5bc9beadd059166d0eb44b1e5935d4e9a364095c944f7aa1043061b1a40c8b}"
PAISHU_PACKAGE_SOURCE_MANIFEST="${PAISHU_PACKAGE_SOURCE_MANIFEST:-$PROJECT_ROOT/00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json}"
PAISHU_PACKAGE_SOURCE_SHA256="${PAISHU_PACKAGE_SOURCE_SHA256:-e8f0a1d8cde32bb491acd792c0e5549166cdaf6addb75c6d805325f1c08fb60c}"
export PAISHU_CANONICAL_EMPTY_MANIFEST PAISHU_CANONICAL_EMPTY_SHA256 PAISHU_PACKAGE_TRANSFORM_MANIFEST PAISHU_PACKAGE_TRANSFORM_SHA256 PAISHU_PACKAGE_SOURCE_MANIFEST PAISHU_PACKAGE_SOURCE_SHA256

MODE="dry-run"

usage() {
  cat <<'USAGE'
Usage:
  scripts/restore_on_new_mac.sh --dry-run
  scripts/restore_on_new_mac.sh --apply

Default:
  --dry-run prints the exact restore actions without changing $HOME.

Apply mode:
  Restores portable-runtime/ only after a union-first preflight proves that
  no target-only or same-path conflicting asset would be overwritten.
  Codex-managed .system skills, repository-local memory .git metadata, and
  transient Python __pycache__ directories are excluded from the comparison and
  copy.
USAGE
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run)
      MODE="dry-run"
      shift
      ;;
    --apply)
      MODE="apply"
      shift
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      echo "unknown_arg=$1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

if ! command -v rsync >/dev/null 2>&1; then
  echo "missing_required_command=rsync" >&2
  exit 1
fi

for required in \
  "portable-runtime/.codex/skills" \
  "portable-runtime/.codex/memories" \
  "portable-runtime/.codex/agents" \
  "portable-runtime/.agents/skills"
do
  if [[ ! -d "$required" ]]; then
    echo "missing_required_runtime_dir=$required" >&2
    exit 1
  fi
done

ACTIVE_RUNTIME_PROMPT="$(python3 -c 'import json; print(json.load(open("00_RUNTIME_GOVERNANCE/state/runtime-version.json", encoding="utf-8"))["active_prompt_files"]["runtime"])')"
ACTIVE_RUNTIME_PROMPT_PATH="skill_system/codex-v5/$ACTIVE_RUNTIME_PROMPT"
if [[ ! -f "$ACTIVE_RUNTIME_PROMPT_PATH" ]]; then
  echo "missing_active_runtime_prompt=$ACTIVE_RUNTIME_PROMPT_PATH" >&2
  exit 1
fi

python3 -B - "$PROJECT_ROOT" "$PAISHU_PACKAGE_SOURCE_MANIFEST" "$PAISHU_PACKAGE_SOURCE_SHA256" <<'PY'
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
project=Path(sys.argv[1]);root=project/"portable-runtime/.codex/memories";manifest=Path(sys.argv[2]);expected=sys.argv[3]
def strict(raw):
 def hook(pairs):
  out={}
  for k,v in pairs:
   if k in out:raise ValueError("duplicate_json_key")
   out[k]=v
  return out
 return json.loads(raw,object_pairs_hook=hook)
def fh(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()
def dig(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
if not manifest.is_absolute():raise SystemExit("source_manifest_path")
s=os.lstat(manifest)
if stat.S_ISLNK(s.st_mode) or not stat.S_ISREG(s.st_mode) or s.st_nlink!=1 or stat.S_IMODE(s.st_mode) not in {0o600,0o644} or fh(manifest)!=expected:raise SystemExit("source_manifest_drift")
md=strict(manifest.read_text(encoding="utf-8"));rows=md.get("rows")
if set(md)!={"schema_version","profile","authority_scope","inventory_digest","rows","supersedes","mutation_authority"} or md.get("schema_version")!="paishu/current-package-source-v1" or md.get("profile")!="current" or md.get("authority_scope")!="package-derived condensed runtime memory source" or md.get("mutation_authority") is not False or md.get("inventory_digest")!="464dc7406e4669f1c85fcc595128ff1ad72de6b7b29448283c6e2067eeb15037" or not isinstance(rows,list) or len(rows)!=1:raise SystemExit("source_manifest_schema")
row=rows[0];want={"path":"CURRENT_PACKAGE_RUNTIME.md","type":"file","mode":420,"size":695,"sha256":"a5e30dc608b3fd8355a2641365f86a3b928c272bcb08fe12097e988ae52a336a"}
if row!=want or dig(rows)!=md["inventory_digest"]:raise SystemExit("source_row_drift")
p=root/row["path"]
package_marker=project/"Current.system-prompt-runtime.md"
workspace_markers=[project/".ai_project.md",project/"scripts/current_package_contract.py",project/"00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"]
if package_marker.is_file():
 if not p.exists():raise SystemExit("package_source_row_missing")
 ps=os.lstat(p)
 if stat.S_ISLNK(ps.st_mode) or not stat.S_ISREG(ps.st_mode) or ps.st_nlink!=1 or stat.S_IMODE(ps.st_mode)!=row["mode"] or ps.st_size!=row["size"] or fh(p)!=row["sha256"]:raise SystemExit("source_row_drift")
 print("source_context=package")
elif all(x.is_file() for x in workspace_markers):
 contract=workspace_markers[1];cs=os.lstat(contract)
 if stat.S_ISLNK(cs.st_mode) or not stat.S_ISREG(cs.st_mode) or cs.st_nlink!=1 or stat.S_IMODE(cs.st_mode)!=0o644 or fh(contract)!="ab2be0a0232a65ec0f5da754afd068ce5bbcc1d8268d9989bd1526a82482a5cb":raise SystemExit("workspace_contract_drift")
 runtime_path=workspace_markers[2];rs=os.lstat(runtime_path)
 if stat.S_ISLNK(rs.st_mode) or not stat.S_ISREG(rs.st_mode) or rs.st_nlink!=1:raise SystemExit("workspace_runtime_drift")
 spec=importlib.util.spec_from_file_location("current_package_contract",contract);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 rendered=mod.render_condensed_runtime_memory(strict(runtime_path.read_text(encoding="utf-8"))).encode()
 if len(rendered)!=row["size"] or hashlib.sha256(rendered).hexdigest()!=row["sha256"]:raise SystemExit("workspace_rendered_drift")
 print("source_context=workspace")
else:raise SystemExit("unknown_source_context")
PY

DYNAMIC_CAPTURE_DIR=""
cleanup_dynamic_capture() {
  if [[ -n "$DYNAMIC_CAPTURE_DIR" && -d "$DYNAMIC_CAPTURE_DIR" ]]; then
    rm -f "$DYNAMIC_CAPTURE_DIR/manifest.json"
    rmdir "$DYNAMIC_CAPTURE_DIR"
  fi
}
trap cleanup_dynamic_capture EXIT
if [[ -d "$HOME/.codex/memories" && -z "${PAISHU_MEMORY_PRESERVATION_MANIFEST:-}" ]]; then
  DYNAMIC_CAPTURE_DIR="$(mktemp -d "${TMPDIR:-/tmp}/paishu-memory-capture.XXXXXX")"
  python3 -B - "$PROJECT_ROOT" "$HOME/.codex/memories" "$DYNAMIC_CAPTURE_DIR/manifest.json" "$PAISHU_PACKAGE_SOURCE_MANIFEST" "$PAISHU_PACKAGE_SOURCE_SHA256" <<'PY'
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
project=Path(sys.argv[1]);source_root=project/"portable-runtime/.codex/memories";root=Path(sys.argv[2]);out=Path(sys.argv[3]);source_manifest=Path(sys.argv[4]);source_manifest_sha=sys.argv[5];ex={".git","__pycache__"}
def dig(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def fh(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()
ms=os.lstat(source_manifest)
if source_manifest.is_symlink() or not stat.S_ISREG(ms.st_mode) or ms.st_nlink!=1 or fh(source_manifest)!=source_manifest_sha:raise SystemExit("source_manifest_drift")
md=json.loads(source_manifest.read_text());src=md.get("rows")
if set(md)!={"schema_version","profile","authority_scope","inventory_digest","rows","supersedes","mutation_authority"} or md.get("schema_version")!="paishu/current-package-source-v1" or md.get("profile")!="current" or md.get("inventory_digest")!="464dc7406e4669f1c85fcc595128ff1ad72de6b7b29448283c6e2067eeb15037" or len(src)!=1:raise SystemExit("source_manifest_schema")
row=src[0];source_file=source_root/row["path"]
if row!={"path":"CURRENT_PACKAGE_RUNTIME.md","type":"file","mode":420,"size":695,"sha256":"a5e30dc608b3fd8355a2641365f86a3b928c272bcb08fe12097e988ae52a336a"} or dig(src)!=md["inventory_digest"]:raise SystemExit("source_row_drift")
if (project/"Current.system-prompt-runtime.md").is_file():
 workspace=False
 if source_file.is_symlink() or not source_file.is_file() or os.lstat(source_file).st_nlink!=1 or stat.S_IMODE(os.lstat(source_file).st_mode)!=420 or source_file.stat().st_size!=695 or fh(source_file)!=row["sha256"]:raise SystemExit("source_row_drift")
elif all((project/x).is_file() for x in (".ai_project.md","scripts/current_package_contract.py","00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json")):
 workspace=True
 contract=project/"scripts/current_package_contract.py"
 if contract.is_symlink() or os.lstat(contract).st_nlink!=1 or fh(contract)!="ab2be0a0232a65ec0f5da754afd068ce5bbcc1d8268d9989bd1526a82482a5cb":raise SystemExit("workspace_contract_drift")
 spec=importlib.util.spec_from_file_location("current_package_contract",contract);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);rendered=mod.render_condensed_runtime_memory(json.loads((project/"00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json").read_text())).encode()
 if len(rendered)!=row["size"] or hashlib.sha256(rendered).hexdigest()!=row["sha256"]:raise SystemExit("workspace_rendered_drift")
else:raise SystemExit("unknown_source_context")
def live():
 rows=[]
 for p in sorted(root.rglob("*")):
  rel=p.relative_to(root).as_posix()
  if any(x in ex for x in Path(rel).parts):continue
  s=os.lstat(p)
  if stat.S_ISLNK(s.st_mode) or stat.S_ISREG(s.st_mode) and s.st_nlink!=1:raise SystemExit("unsafe_memory")
  kind="directory" if stat.S_ISDIR(s.st_mode) else "file" if stat.S_ISREG(s.st_mode) else "other"
  if kind=="other":raise SystemExit("special_memory")
  rows.append({"path":rel,"type":kind,"mode":stat.S_IMODE(s.st_mode),"size":s.st_size if kind=="file" else 0,"sha256":fh(p) if kind=="file" else None})
 return rows
a=live();b=live()
if a!=b:raise SystemExit("snapshot_race")
source_rows=None
if workspace:
 saved=root;root=source_root;source_rows=live();root=saved
else:source_rows=src
sm={x["path"]:x for x in source_rows};preserve=[x for x in b if x["path"] not in sm or x!=sm[x["path"]]];payload={"schema_version":"paishu/restore-dynamic-memory-preservation-v1","entries":preserve,"source_inventory_digest":dig(source_rows),"target_only_digest":dig(preserve),"mutation_authority":False};fd=os.open(out,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,"O_NOFOLLOW",0),0o600);os.write(fd,json.dumps(payload,sort_keys=True).encode()+b"\n");os.fsync(fd);os.close(fd)
print(f"dynamic_memory_count={len(preserve)} source_digest={dig(source_rows)} target_only_digest={dig(preserve)}")
PY
  PAISHU_MEMORY_PRESERVATION_MANIFEST="$DYNAMIC_CAPTURE_DIR/manifest.json"
  PAISHU_MEMORY_PRESERVATION_SHA256="$(shasum -a 256 "$PAISHU_MEMORY_PRESERVATION_MANIFEST" | awk '{print $1}')"
  export PAISHU_MEMORY_PRESERVATION_MANIFEST PAISHU_MEMORY_PRESERVATION_SHA256
fi

run_cmd() {
  if [[ "$MODE" == "dry-run" ]]; then
    printf 'DRY-RUN:'
    printf ' %q' "$@"
    printf '\n'
  else
    "$@"
  fi
}

union_preflight_dir() {
  local source="$1"
  local target="$2"
  local excluded_root_names="$3"
  local preservation_contract="${4:-}"
  local preservation_sha256="${5:-}"
  local canonical_empty_manifest="${6:-}"
  local canonical_empty_sha256="${7:-}"
  local transform_manifest="${8:-}"
  local transform_sha256="${9:-}"

  python3 -B - "$source" "$target" "$excluded_root_names" "$preservation_contract" "$preservation_sha256" "$canonical_empty_manifest" "$canonical_empty_sha256" "$transform_manifest" "$transform_sha256" <<'PY'
from __future__ import annotations

import filecmp
import hashlib
import json
import os
import stat
import sys
from pathlib import Path, PurePosixPath


source = Path(sys.argv[1])
target = Path(sys.argv[2])
excluded = {name for name in sys.argv[3].split(",") if name}
contract_arg = sys.argv[4]
contract_sha256 = sys.argv[5]
canonical_empty_arg = sys.argv[6]
canonical_empty_sha256 = sys.argv[7]
transform_arg = sys.argv[8]
transform_sha256 = sys.argv[9]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_safe_relative(raw: str, *, min_parts: int = 1) -> bool:
    posix = PurePosixPath(raw)
    return (
        not posix.is_absolute()
        and ".." not in posix.parts
        and "." not in posix.parts
        and len(posix.parts) >= min_parts
    )


def load_preserved_live_only_files() -> dict[str, dict[str, int | str]]:
    if not contract_arg:
        return {}
    contract_path = Path(contract_arg)
    try:
        payload = json.loads(contract_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    expected = {
        "authority": "portable-runtime",
        "surface": "custom_agents",
        "source_root": "portable-runtime/.codex/agents",
        "target_root": "$HOME/.codex/agents",
        "delete_authority": False,
        "conflicts_allowed": False,
        "symlink_allowed": False,
    }
    if any(payload.get(key) != value for key, value in expected.items()):
        return {}
    if payload.get("schema_version") != "paishu-runtime-preservation-contract-v2":
        return {}
    rows = payload.get("preserved_live_only_files")
    if not isinstance(rows, list):
        return {}
    allowed: dict[str, dict[str, int | str]] = {}
    for row in rows:
        if not isinstance(row, dict):
            return {}
        relative = row.get("relative_path")
        source_path = row.get("source_path")
        expected_sha256 = row.get("expected_sha256")
        max_bytes = row.get("max_bytes")
        target_canonical_path = row.get("target_canonical_path")
        if not (
            isinstance(relative, str)
            and isinstance(source_path, str)
            and isinstance(expected_sha256, str)
            and isinstance(max_bytes, int)
            and isinstance(target_canonical_path, str)
        ):
            return {}
        if not (
            is_safe_relative(relative, min_parts=2)
            and is_safe_relative(source_path)
            and is_safe_relative(target_canonical_path, min_parts=2)
            and len(expected_sha256) == 64
            and all(ch in "0123456789abcdef" for ch in expected_sha256)
            and 0 < max_bytes <= 2048
        ):
            return {}
        source_file = Path(source_path)
        if (
            not source_file.is_file()
            or source_file.is_symlink()
            or source_file.stat().st_size > max_bytes
            or sha256_file(source_file) != expected_sha256
        ):
            return {}
        allowed[PurePosixPath(relative).as_posix()] = {
            "expected_sha256": expected_sha256,
            "max_bytes": max_bytes,
            "source_path": source_path,
            "target_canonical_path": target_canonical_path,
        }
    return allowed


def inventory(root: Path) -> dict[str, tuple[str, Path]]:
    items: dict[str, tuple[str, Path]] = {}
    if not root.exists():
        return items
    if not root.is_dir() or root.is_symlink():
        items["."] = ("invalid-root", root)
        return items

    def walk(directory: Path, prefix: PurePosixPath) -> None:
        with os.scandir(directory) as entries:
            for entry in entries:
                relative = prefix / entry.name
                if relative.parts and any(part in excluded for part in relative.parts):
                    continue
                path = Path(entry.path)
                key = relative.as_posix()
                if entry.is_symlink():
                    items[key] = ("symlink", path)
                elif entry.is_dir(follow_symlinks=False):
                    items[key] = ("directory", path)
                    walk(path, relative)
                elif entry.is_file(follow_symlinks=False):
                    items[key] = ("file", path)
                else:
                    items[key] = ("other", path)

    walk(root, PurePosixPath())
    return items


source_items = inventory(source)
target_items = inventory(target)
allowed_live_only = load_preserved_live_only_files()
if contract_arg and contract_sha256 and not allowed_live_only:
    manifest_path = Path(contract_arg)
    if not manifest_path.is_absolute() or not contract_sha256:
        raise SystemExit(1)
    manifest_stat = os.lstat(manifest_path)
    if (
        stat.S_ISLNK(manifest_stat.st_mode)
        or not stat.S_ISREG(manifest_stat.st_mode)
        or manifest_stat.st_nlink != 1
        or stat.S_IMODE(manifest_stat.st_mode) not in {0o600, 0o644}
        or sha256_file(manifest_path) != contract_sha256
    ):
        raise SystemExit(1)
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = payload.get("entries")
    if not isinstance(entries, list):
        raise SystemExit(1)
    for row in entries:
        if not isinstance(row, dict) or set(row) not in ({"path", "type", "mode", "sha256"}, {"path", "type", "mode", "size", "sha256"}):
            raise SystemExit(1)
        relative = row["path"]
        if not isinstance(relative, str) or not is_safe_relative(relative):
            raise SystemExit(1)
        allowed_live_only[PurePosixPath(relative).as_posix()] = {
            "expected_sha256": row["sha256"],
            "expected_type": row["type"],
            "expected_mode": row["mode"],
            "expected_size": row.get("size"),
        }
if canonical_empty_arg:
    manifest_path = Path(canonical_empty_arg)
    if not manifest_path.is_absolute() or not canonical_empty_sha256:
        raise SystemExit(1)
    ms = os.lstat(manifest_path)
    if stat.S_ISLNK(ms.st_mode) or not stat.S_ISREG(ms.st_mode) or ms.st_nlink != 1 or stat.S_IMODE(ms.st_mode) not in {0o600, 0o644} or sha256_file(manifest_path) != canonical_empty_sha256:
        raise SystemExit(1)
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    if payload.get("schema_version") != "paishu/restore-canonical-empty-directory-manifest-v1" or len(payload.get("entries", [])) != 3:
        raise SystemExit(1)
    expected_pairs = {
        "ai-training-courseware-expert/{engines,shared,references,scripts,examples}": "1b8d75cddd44f89fe2b58cfd87fe3bcb0e28066683687b2403ba740138a303cc",
        "structured-text-pipeline/references": "6faf56d861f787e0e937eddb0a34642ca93e082a4e089f9d457e25c5ac60eb1d",
        "tender-writing-expert/{engines,shared,references}": "6cc6a6b0290ba783e91c9bb018146b29b8c51c0d1731c746d6bd18f06d8309e5",
    }
    for row in payload["entries"]:
        relative = row.get("path")
        portable = Path(row.get("portable_realpath", ""))
        live_path = target / relative
        ps = os.lstat(portable) if portable.exists() else None
        if set(row) != {"path", "portable_realpath", "portable", "live", "pair_fingerprint_sha256"} or expected_pairs.get(relative) != row.get("pair_fingerprint_sha256"):
            raise SystemExit(1)
        if not is_safe_relative(relative) or not portable.is_absolute() or portable.resolve(strict=True) != portable or portable.is_symlink() or not portable.is_dir() or any(portable.iterdir()) or stat.S_IMODE(ps.st_mode) != 0o755:
            raise SystemExit(1)
        if row["portable"] != {"inode": ps.st_ino, "mtime_ns": ps.st_mtime_ns, "mode": 493, "type": "directory", "empty": True, "symlink": False}:
            raise SystemExit(1)
        if live_path.exists() and (live_path.is_symlink() or not live_path.is_dir() or any(live_path.iterdir()) or stat.S_IMODE(os.lstat(live_path).st_mode) != 0o755):
            raise SystemExit(1)
        if live_path.exists():
            ls = os.lstat(live_path)
            if row["live"] != {"inode": ls.st_ino, "mtime_ns": ls.st_mtime_ns, "mode": 493, "type": "directory", "empty": True, "symlink": False}:
                raise SystemExit(1)
        allowed_live_only[PurePosixPath(relative).as_posix()] = {"expected_sha256": None, "expected_type": "directory", "expected_mode": 0o755}
raw_target_only = sorted(set(target_items) - set(source_items))
accepted_target_only = []
target_only = []
for key in raw_target_only:
    target_kind, target_path = target_items[key]
    allowed = allowed_live_only.get(key)
    if (
        allowed
        and not target_path.is_symlink()
        and (
            ("expected_type" in allowed and target_kind == allowed["expected_type"] and stat.S_IMODE(os.lstat(target_path).st_mode) == allowed["expected_mode"] and (target_kind != "file" or allowed.get("expected_size") is None or os.lstat(target_path).st_size == allowed["expected_size"]) and (target_kind != "file" or sha256_file(target_path) == allowed["expected_sha256"]))
            or ("max_bytes" in allowed and target_kind == "file" and target_path.stat().st_size <= allowed["max_bytes"] and sha256_file(target_path) == allowed["expected_sha256"])
        )
    ):
        accepted_target_only.append(key)
    else:
        target_only.append(key)
conflicts: list[str] = []
accepted_conflicts: list[str] = []
transforms = {}
if transform_arg:
    tp = Path(transform_arg); ts = os.lstat(tp)
    if not tp.is_absolute() or stat.S_ISLNK(ts.st_mode) or not stat.S_ISREG(ts.st_mode) or ts.st_nlink != 1 or stat.S_IMODE(ts.st_mode) not in {0o600,0o644} or sha256_file(tp) not in transform_sha256.split(","):
        raise SystemExit(1)
    td = json.loads(tp.read_text(encoding="utf-8"))
    expected_paths = ["prototype-distiller/LICENSE", "user-insight-commander/CHANGELOG.md"]
    expected_replacements = {"prototype-distiller/LICENSE": {"from": "PAIHANG", "to": "PAIHANG"}, "user-insight-commander/CHANGELOG.md": {"from": "PAIHANG", "to": "PAIHANG"}}
    if set(td) != {"schema_version","builder_sha256","contract_sha256","package_zip_sha256","authority_scope","rows","mutation_authority"} or td.get("schema_version") != "paishu/restore-package-transform-exact2-v1" or td.get("builder_sha256") != "a1d078392663db06d104e93b5294404b358c5ef724c3fbb259ea034611c3c7fa" or td.get("contract_sha256") != "ab2be0a0232a65ec0f5da754afd068ce5bbcc1d8268d9989bd1526a82482a5cb" or td.get("package_zip_sha256") != "610699eb433599899257e2e02e17d24fee8103db82c1398cdc3a5debfe23b066" or td.get("authority_scope") != "package-derived text transformation; Canonical Portable remains source authority" or td.get("mutation_authority") is not False or [x.get("path") for x in td.get("rows",[])] != expected_paths or len(td.get("rows",[])) != 2:
        raise SystemExit(1)
    for row in td["rows"]:
        if set(row) != {"path","type","mode","canonical_sha256","derived_sha256","replacement"} or row["type"] != "file" or row["mode"] != 0o644 or row["replacement"] != expected_replacements[row["path"]]:
            raise SystemExit(1)
    transforms = {x["path"]:x for x in td["rows"]}

for key in sorted(set(source_items) & set(target_items)):
    source_kind, source_path = source_items[key]
    target_kind, target_path = target_items[key]
    if source_kind != target_kind:
        conflicts.append(key)
    elif source_kind == "file" and not filecmp.cmp(source_path, target_path, shallow=False):
        row = transforms.get(key)
        if row and stat.S_IMODE(os.lstat(source_path).st_mode) == row["mode"] and stat.S_IMODE(os.lstat(target_path).st_mode) == row["mode"] and sha256_file(source_path) == row["derived_sha256"] and sha256_file(target_path) == row["canonical_sha256"]:
            print(f"accepted_package_transform_preserve_canonical={key}")
        elif (allowed := allowed_live_only.get(key)) and allowed.get("expected_type")=="file" and stat.S_IMODE(os.lstat(target_path).st_mode)==allowed["expected_mode"] and os.lstat(target_path).st_size==allowed.get("expected_size") and sha256_file(target_path)==allowed["expected_sha256"]:
            accepted_conflicts.append(key)
        else:
            conflicts.append(key)
    elif source_kind == "symlink" and os.readlink(source_path) != os.readlink(target_path):
        conflicts.append(key)
    elif source_kind in {"invalid-root", "other"}:
        conflicts.append(key)

label = source.as_posix()
if accepted_target_only:
    print(
        f"union_preflight_accepted_target_only={label} "
        f"count={len(accepted_target_only)}"
    )
if accepted_conflicts:
    print(f"union_preflight_accepted_conflicts={label} count={len(accepted_conflicts)}")
if target_only or conflicts:
    print(
        f"union_preflight_failed={label} "
        f"target_only={len(target_only)} conflicting={len(conflicts)}"
    )
    raise SystemExit(1)

print(f"union_preflight_ok={label}")
PY
}

union_conflicts=0
if ! union_preflight_dir "portable-runtime/.codex/skills" "$HOME/.codex/skills" ".system,__pycache__" "${PAISHU_SKILLS_PRESERVATION_MANIFEST:-}" "${PAISHU_SKILLS_PRESERVATION_SHA256:-}" "${PAISHU_CANONICAL_EMPTY_MANIFEST:-}" "${PAISHU_CANONICAL_EMPTY_SHA256:-}" "${PAISHU_PACKAGE_TRANSFORM_MANIFEST:-}" "${PAISHU_PACKAGE_TRANSFORM_SHA256:-}"; then
  union_conflicts=$((union_conflicts + 1))
fi
if ! union_preflight_dir "portable-runtime/.codex/memories" "$HOME/.codex/memories" ".git,__pycache__" "${PAISHU_MEMORY_PRESERVATION_MANIFEST:-}" "${PAISHU_MEMORY_PRESERVATION_SHA256:-}"; then
  union_conflicts=$((union_conflicts + 1))
fi
if ! union_preflight_dir "portable-runtime/.codex/agents" "$HOME/.codex/agents" "__pycache__" "00_RUNTIME_GOVERNANCE/state/runtime-preservation-contract.json"; then
  union_conflicts=$((union_conflicts + 1))
fi
if ! union_preflight_dir "portable-runtime/.agents/skills" "$HOME/.agents/skills" "__pycache__"; then
  union_conflicts=$((union_conflicts + 1))
fi

if [[ -e "$HOME/.codex/AGENTS.md" ]]; then
  if [[ ! -f "$HOME/.codex/AGENTS.md" ]] || ! cmp -s "$ACTIVE_RUNTIME_PROMPT_PATH" "$HOME/.codex/AGENTS.md"; then
    echo "union_preflight_failed=active-runtime-prompt target_only=0 conflicting=1"
    union_conflicts=$((union_conflicts + 1))
  else
    echo "union_preflight_ok=active-runtime-prompt"
  fi
else
  echo "union_preflight_ok=active-runtime-prompt"
fi

if [[ "$union_conflicts" -ne 0 ]]; then
  echo "restore_union_review_required=1 conflict_groups=$union_conflicts"
  echo "restore_dry_run_ready=0"
  if [[ "$MODE" == "apply" ]]; then
    echo "restore_aborted_before_mutation=1" >&2
    exit 1
  fi
  echo "Apply is blocked until target-only and conflicting assets are reviewed and reconciled."
  exit 1
fi

restore_dir() {
  local source="$1"
  local target="$2"
  local excluded_root_names="$3"
  local exact_excludes="${4:-}"

  run_cmd mkdir -p "$(dirname "$target")"
  run_cmd mkdir -p "$target"

  # Codex provisions `.system` itself, and Python cache directories are
  # execution residue. Preserve/ignore excluded roots instead of restoring them.
  if [[ -n "$excluded_root_names" ]]; then
    local rsync_args=(-a)
    local excluded_root_name
    IFS=',' read -ra excluded_root_name_list <<< "$excluded_root_names"
    for excluded_root_name in "${excluded_root_name_list[@]}"; do
      if [[ -n "$excluded_root_name" ]]; then
        rsync_args+=(--exclude "$excluded_root_name")
      fi
    done
    if [[ -n "$exact_excludes" ]]; then
      local -a exact_exclude_list=()
      IFS=',' read -ra exact_exclude_list <<< "$exact_excludes"
      for excluded_root_name in "${exact_exclude_list[@]}"; do
        [[ -n "$excluded_root_name" ]] && rsync_args+=(--exclude "$excluded_root_name")
      done
    fi
    run_cmd rsync "${rsync_args[@]}" "$source/" "$target/"
    return
  fi

  run_cmd rsync -a "$source/" "$target/"
}

echo "== PAISHU Codex new Mac restore =="
echo "mode=$MODE"
echo "project_root=$PROJECT_ROOT"

PACKAGE_TRANSFORM_EXCLUDES=""
if [[ -n "${PAISHU_PACKAGE_TRANSFORM_MANIFEST:-}" ]]; then
  PACKAGE_TRANSFORM_EXCLUDES="$(python3 -B -c 'import hashlib,json,os; from pathlib import Path; d=json.load(open(os.environ["PAISHU_PACKAGE_TRANSFORM_MANIFEST"],encoding="utf-8")); root=Path(os.environ["HOME"])/".codex/skills"; print(",".join(x["path"] for x in d["rows"] if (root/x["path"]).is_file() and hashlib.sha256((root/x["path"]).read_bytes()).hexdigest()==x["canonical_sha256"]))')"
fi
restore_dir "portable-runtime/.codex/skills" "$HOME/.codex/skills" ".system,__pycache__" "$PACKAGE_TRANSFORM_EXCLUDES"
if [[ -n "${PAISHU_CANONICAL_EMPTY_MANIFEST:-}" ]]; then
  while IFS= read -r relative; do
    run_cmd mkdir -p "$HOME/.codex/skills/$relative"
    run_cmd chmod 0755 "$HOME/.codex/skills/$relative"
  done < <(python3 -B -c 'import json,os; [print(x["path"]) for x in json.load(open(os.environ["PAISHU_CANONICAL_EMPTY_MANIFEST"], encoding="utf-8"))["entries"]]')
fi
MEMORY_EXCLUDES=""
if [[ -n "${PAISHU_MEMORY_PRESERVATION_MANIFEST:-}" ]]; then
  MEMORY_EXCLUDES="$(python3 -B -c 'import json,os; from pathlib import Path; root=Path(os.environ["HOME"])/".codex/memories"; d=json.load(open(os.environ["PAISHU_MEMORY_PRESERVATION_MANIFEST"],encoding="utf-8")); print(",".join(x["path"] for x in d["entries"] if (root/x["path"]).exists()))')"
fi
restore_dir "portable-runtime/.codex/memories" "$HOME/.codex/memories" ".git,__pycache__" "$MEMORY_EXCLUDES"
restore_dir "portable-runtime/.codex/agents" "$HOME/.codex/agents" "__pycache__"
restore_dir "portable-runtime/.agents/skills" "$HOME/.agents/skills" "__pycache__"
run_cmd mkdir -p "$HOME/.codex"
run_cmd cp "$ACTIVE_RUNTIME_PROMPT_PATH" "$HOME/.codex/AGENTS.md"

if [[ "$MODE" == "apply" ]]; then
  bash scripts/verify_restored_runtime.sh
  echo "restore_complete=1"
else
  echo "restore_dry_run_ready=1"
  echo "restore_dry_run_complete=1"
  echo "To apply on the target Mac, run: scripts/restore_on_new_mac.sh --apply"
fi
