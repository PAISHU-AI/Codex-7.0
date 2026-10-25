#!/usr/bin/env python3
"""Fail-closed, three-asset Markdown-first landing transaction (Darwin only)."""
from __future__ import annotations

import argparse, ctypes, datetime as dt, errno, hashlib, json, os, re, shutil, stat, sys, tempfile
from pathlib import Path, PurePosixPath
from typing import Any

if __package__ in {None, ""}: sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts import build_knowledge_refresh_ledger as ledger
from scripts import build_markdown_first_refresh_candidate as candidate
from scripts import validate_markdown_first_knowledge_assets as validator

SPEC_SCHEMA = "paishu/knowledge-refresh-landing-spec-v1"
RECEIPT_SCHEMA = "paishu/knowledge-refresh-landing-receipt-v1"
FAILURE_SCHEMA = "paishu/knowledge-refresh-landing-failure-v1"
SCOPE, BUSINESS_DATE = "three_asset_landing_no_cutover_no_vector", "2026-09-17"
SHA_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
TOKEN = r"(?<![A-Za-z0-9._:-])({})(?![A-Za-z0-9._:-])"
O_DIRECTORY, O_NOFOLLOW = getattr(os, "O_DIRECTORY", 0), getattr(os, "O_NOFOLLOW", 0)

class LandingError(Exception): pass
class PrestateDrift(LandingError): pass
class TransactionFailure(LandingError):
    def __init__(self, receipt: dict[str, Any]): super().__init__(receipt["primary_error"]); self.receipt = receipt

def cjson(v: Any) -> str: return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
def ident(st: os.stat_result) -> tuple[int, int]: return (st.st_dev, st.st_ino)

def adapt(call, *, drift=False):
    try: return call()
    except candidate.PrehashDrift as exc: raise PrestateDrift(str(exc)) from exc
    except candidate.CandidateError as exc:
        if drift: raise PrestateDrift(str(exc)) from exc
        raise LandingError(str(exc)) from exc

def safe_relative(v: object, label: str) -> str:
    if not isinstance(v, str) or not v: raise LandingError(f"{label} must be non-empty")
    p = PurePosixPath(v)
    if p.is_absolute() or p.as_posix() != v or any(x in {"", ".", ".."} for x in p.parts): raise LandingError(f"invalid {label}")
    return v

def nonlink(path: Path, label: str, directory: bool | None = None) -> Path:
    try: candidate.reject_lexical_traversal(path, label)
    except candidate.CandidateError as exc: raise LandingError(str(exc)) from exc
    if candidate.has_symlink_component(path) or path.is_symlink() or not path.exists(): raise LandingError(f"{label} must exist without symlink components")
    p = path.resolve(strict=True)
    if directory is True and not p.is_dir(): raise LandingError(f"{label} must be directory")
    if directory is False and not p.is_file(): raise LandingError(f"{label} must be regular file")
    return p

def file_rows(root: Path) -> list[dict[str, Any]]:
    if root.is_symlink() or not root.is_dir(): raise LandingError("invalid tree root")
    try: files, ignored, links = ledger.walk(root)
    except ledger.LedgerError as exc: raise LandingError(str(exc)) from exc
    if links: raise LandingError("tree contains symlink")
    rows=[]
    for p in candidate.sort_paths(files, root):
        if p.name == ".DS_Store" or p.relative_to(root).as_posix() in ignored: continue
        snap = adapt(lambda p=p: candidate.frozen_file(p), drift=True)
        rows.append({"path": p.relative_to(root).as_posix(), "size": len(snap["bytes"]), "sha256": snap["sha256"]})
    return rows

def tree_digest(root: Path) -> str: return "sha256:" + hashlib.sha256(cjson(file_rows(root)).encode()).hexdigest()

def directory_rows(root: Path) -> dict[str, tuple[int,int]]:
    rows={"": ident(root.stat(follow_symlinks=False))}
    for base, dirs, _ in os.walk(root, followlinks=False):
        here=Path(base); keep=[]
        for name in sorted(dirs):
            p=here/name
            if p.is_symlink(): raise LandingError("tree contains symlink")
            keep.append(name); rows[p.relative_to(root).as_posix()]=ident(p.stat(follow_symlinks=False))
        dirs[:]=keep
    return rows

def root_state(root: Path) -> dict[str, Any]: return {"files": {r["path"]: r["sha256"] for r in file_rows(root)}, "dirs": directory_rows(root)}

def ledger_digest(root: Path) -> str:
    try: return str(ledger.build_ledger(root, BUSINESS_DATE)["ledger_digest"])
    except (ledger.LedgerError, OSError, UnicodeError, KeyError) as exc: raise LandingError("unable to build settled W0 ledger") from exc

def exact(obj: object, keys: set[str], label: str) -> dict[str, Any]:
    if not isinstance(obj, dict): raise LandingError(f"{label} must be object")
    missing, extra=keys-set(obj), set(obj)-keys
    if missing or extra: raise LandingError(f"{label} keys invalid: missing={sorted(missing)} extra={sorted(extra)}")
    return obj

def read_spec_snapshot(path_arg: Path, authorization: str) -> tuple[dict[str,Any],dict[str,Any],Path]:
    path=nonlink(path_arg,"spec",False); snap=adapt(lambda: candidate.frozen_file(path), drift=True)
    try: raw=json.loads(bytes(snap["bytes"]).decode("utf-8"))
    except (UnicodeError,json.JSONDecodeError) as exc: raise LandingError("spec must be UTF-8 JSON") from exc
    spec=exact(raw,{"schema_version","authorization_class","authorization_id","scope","business_date","expected_ledger_digest","expected_candidate_tree_sha256","targets"},"spec")
    if (spec["schema_version"],spec["authorization_class"],spec["authorization_id"],spec["scope"],spec["business_date"]) != (SPEC_SCHEMA,"A2",authorization,SCOPE,BUSINESS_DATE): raise LandingError("spec authority, scope, date, or authorization does not match")
    if not all(isinstance(spec[x],str) and SHA_RE.fullmatch(spec[x]) for x in ("expected_ledger_digest","expected_candidate_tree_sha256")): raise LandingError("invalid spec digest")
    if not isinstance(spec["targets"],list) or len(spec["targets"]) != 3: raise LandingError("spec requires exactly three targets")
    source_ids:set[str]=set(); final_ids:set[str]=set(); candidate_paths:set[str]=set(); target_paths:set[str]=set()
    for i, raw_target in enumerate(spec["targets"],1):
        t=exact(raw_target,{"legacy_asset","expected_legacy_tree_sha256","candidate_relative_path","target_relative_path","id_map"},f"targets[{i}]")
        for x in ("legacy_asset","candidate_relative_path","target_relative_path"): t[x]=safe_relative(t[x],x)
        if not isinstance(t["expected_legacy_tree_sha256"],str) or not SHA_RE.fullmatch(t["expected_legacy_tree_sha256"]): raise LandingError("invalid legacy digest")
        if not isinstance(t["id_map"],dict) or not t["id_map"]: raise LandingError("invalid id_map")
        for old,new in t["id_map"].items():
            if not isinstance(old,str) or not isinstance(new,str) or not old.startswith("KB-CANDIDATE-") or "CANDIDATE" in new or not validator.ID_RE.fullmatch(old) or not validator.ID_RE.fullmatch(new): raise LandingError("invalid ID map")
            if old in source_ids or new in final_ids: raise LandingError("duplicate source/final knowledge ID")
            source_ids.add(old); final_ids.add(new)
        for value,seen in ((t["candidate_relative_path"],candidate_paths),(t["target_relative_path"],target_paths)):
            if value in seen or any(value.startswith(x+"/") or x.startswith(value+"/") for x in seen): raise LandingError("duplicate or nested target path")
            seen.add(value)
    return spec,snap,path

def legacy_hash(asset: Path, roots: set[Path]) -> str:
    try: return candidate.legacy_tree_digest(asset, roots)
    except (candidate.CandidateError,ledger.LedgerError) as exc: raise LandingError("legacy tree unsafe") from exc

def open_dir_at(parent_fd:int, name:str) -> int:
    fd=os.open(name,os.O_RDONLY|O_DIRECTORY|O_NOFOLLOW,dir_fd=parent_fd)
    if not stat.S_ISDIR(os.fstat(fd).st_mode): os.close(fd); raise LandingError("component not directory")
    return fd

def parent_fd(root_fd:int, relative:str, *, create:bool, created:list[dict[str,Any]]) -> tuple[int,str]:
    parts=relative.split("/"); fd=os.dup(root_fd); prefix=[]
    try:
        for part in parts[:-1]:
            prefix.append(part)
            try: nxt=open_dir_at(fd,part)
            except FileNotFoundError:
                if not create: raise LandingError("missing controlled parent")
                # Register intent immediately after mkdir; any subsequent fd/stat
                # failure is therefore represented in recovery, never forgotten.
                row={"path":"/".join(prefix),"identity":None}; created.append(row)
                os.mkdir(part,dir_fd=fd); row["identity"]=ident(stat_at(fd,part)); nxt=open_dir_at(fd,part)
            os.close(fd); fd=nxt
        return fd,parts[-1]
    except Exception:
        os.close(fd); raise

def stat_at(fd:int,name:str) -> os.stat_result:
    return os.stat(name,dir_fd=fd,follow_symlinks=False)

def rename_exclusive(src_fd:int, src:str, dst_fd:int, dst:str) -> None:
    libc=ctypes.CDLL(None,use_errno=True); fn=getattr(libc,"renameatx_np",None)
    if fn is None: raise LandingError("Darwin atomic no-replace rename unavailable")
    fn.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint]; fn.restype=ctypes.c_int
    if fn(src_fd,os.fsencode(src),dst_fd,os.fsencode(dst),0x0004) != 0:
        error=ctypes.get_errno()
        if error in (errno.EEXIST,errno.ENOTEMPTY): raise LandingError("exclusive target appeared")
        raise OSError(error,os.strerror(error),dst)

def copy_asset(source:Path, rows:list[dict[str,Any]], stage:Path, rel:str) -> Path:
    out=stage/rel; out.mkdir(parents=True)
    for row in rows:
        input_path=source/row["path"]; snap=adapt(lambda p=input_path: candidate.frozen_file(p),drift=True)
        if snap["sha256"] != row["sha256"] or len(snap["bytes"]) != row["size"]: raise PrestateDrift("candidate changed while staging")
        dest=out/row["path"]; dest.parent.mkdir(parents=True,exist_ok=True)
        with dest.open("xb") as f: f.write(snap["bytes"])
    return out

def rewrite_stage(asset:Path,t:dict[str,Any],authorization:str,legacy_prehash:str) -> dict[str,Any]:
    source=asset/validator.SOURCE_DIR; markdown=[p for p in asset.rglob("*.md") if not candidate.is_within(p,source)]
    docs=[p for p in (asset/validator.KNOWLEDGE_DIR).rglob("*.md") if p.is_file()]
    try: verified_before={p:validator.parse_frontmatter(p).get("last_verified_at") for p in docs}
    except (OSError,UnicodeError,ValueError) as exc: raise LandingError("invalid candidate document frontmatter") from exc
    before="\n".join(p.read_text(encoding="utf-8") for p in markdown)
    for old in t["id_map"]:
        if not re.search(TOKEN.format(re.escape(old)),before): raise LandingError("missing mapped candidate ID: "+old)
    for p in markdown:
        text=p.read_text(encoding="utf-8")
        for old,new in t["id_map"].items(): text=re.sub(TOKEN.format(re.escape(old)),new,text)
        p.write_text(text,encoding="utf-8",newline="\n")
    gov=asset/validator.GOVERNANCE_DIR/"GOVERNANCE.md"; text=gov.read_text(encoding="utf-8")
    for key,value in (("mapping_status","accepted_for_landing"),("owner_acceptance","accepted_by_"+authorization),("candidate_scope","landed_review_noncurrent")):
        text,count=re.subn(rf"(?m)^- {key}: `[^`]*`$",f"- {key}: `{value}`",text)
        if count != 1: raise LandingError("required governance field invalid: "+key)
    if "- projection_status: `not_requested`" not in text or "- current_selection: `not_authorized`" not in text: raise LandingError("non-current governance boundary invalid")
    gov.write_text(text,encoding="utf-8",newline="\n")
    after="\n".join(p.read_text(encoding="utf-8") for p in markdown)
    if "KB-CANDIDATE-" in after: raise LandingError("unmapped candidate ID residue")
    for new in t["id_map"].values():
        if new not in after: raise LandingError("missing final ID: "+new)
    # The validator permits generic values; landing requires this exact non-current state.
    for p in docs:
        try: front=validator.parse_frontmatter(p)
        except (OSError,UnicodeError,ValueError) as exc: raise LandingError("invalid final document frontmatter") from exc
        if front.get("status") != "review" or front.get("freshness_status") != "pending_review": raise LandingError("final document status/freshness changed")
        if front.get("last_verified_at") != verified_before[p]: raise LandingError("last_verified_at changed")
    staged_hash=tree_digest(asset)
    receipt=asset/validator.GOVERNANCE_DIR/"LANDING_RECEIPT.md"
    with receipt.open("x",encoding="utf-8",newline="\n") as f:
        f.write("# Landing Receipt\n\n"+"\n".join((f"- authorization_id: `{authorization}`",f"- business_date: `{BUSINESS_DATE}`",f"- legacy_prehash: `{legacy_prehash}`",f"- staged_target_tree_sha256_before_receipt: `{staged_hash}`",f"- final_ids: `{', '.join(sorted(t['id_map'].values()))}`","- source_byte_parity: `true`","- content_applicability_verified: `false`","- current_selection_changed: `false`","- vector_changed: `false`"))+"\n")
    source_hashes={r["path"]:r["sha256"] for r in file_rows(source)}
    return {"final_ids":sorted(t["id_map"].values()),"source_hashes":source_hashes,"pre_receipt_hash":staged_hash,"final_hash":tree_digest(asset)}

def validate_exact(stage:Path, paths:list[str]) -> dict[str,Any]:
    assets=validator.discover_assets(stage)
    expected={stage/p for p in paths}
    if set(assets) != expected: raise LandingError("validator discovered unexpected staged assets")
    errors=[]; counts={"sources":0,"knowledge_documents":0,"indexes":0}
    for asset in sorted(assets):
        e,c=validator.validate_asset(asset,stage,dt.date.fromisoformat(BUSINESS_DATE)); errors.extend(e)
        for k in counts: counts[k]+=c[k]
    if errors: raise LandingError("Markdown-first validation failed: "+"; ".join(errors))
    return {"ok":True,"validator":"paishu/markdown-first-knowledge-assets-v1",**counts}

def cleanup_dirs(root_fd:int, created:list[dict[str,Any]]) -> list[str]:
    errors=[]
    for row in sorted(created,key=lambda x:x["path"].count("/"),reverse=True):
        fd=None
        try:
            fd,name=parent_fd(root_fd,row["path"],create=False,created=[])
            if row["identity"] is None or ident(stat_at(fd,name)) != row["identity"]: errors.append(row["path"]+":identity_changed"); continue
            os.rmdir(name,dir_fd=fd)
        except Exception as exc: errors.append(row["path"]+":"+str(exc))
        finally:
            if fd is not None: os.close(fd)
    return errors

def check_delta(root:Path, before:dict[str,Any], plans:list[dict[str,Any]], expected_ledger:str) -> None:
    after=root_state(root); allowed_files={}; allowed_dirs=set(before["dirs"])
    for p in plans:
        for row in file_rows(p["final"]): allowed_files[p["target"]["target_relative_path"]+"/"+row["path"]]=row["sha256"]
        rel=p["target"]["target_relative_path"]
        parts=rel.split("/")
        for index in range(1,len(parts)+1): allowed_dirs.add("/".join(parts[:index]))
        for path in directory_rows(p["final"]):
            if path: allowed_dirs.add(rel+"/"+path)
        if tree_digest(p["final"]) != p["facts"]["final_hash"]: raise LandingError("target post-tree differs from verified stage")
        source={r["path"]:r["sha256"] for r in file_rows(p["final"]/validator.SOURCE_DIR)}
        if source != p["facts"]["source_hashes"]: raise LandingError("landed SOURCE bytes differ from staged source")
    if {k:v for k,v in after["files"].items() if k in before["files"]} != before["files"]: raise LandingError("pre-existing controlled file changed")
    if {k:v for k,v in after["files"].items() if k not in before["files"]} != allowed_files: raise LandingError("unexpected root file delta")
    for path,value in before["dirs"].items():
        if after["dirs"].get(path) != value: raise LandingError("pre-existing directory changed")
    if set(after["dirs"]) != allowed_dirs: raise LandingError("unexpected root directory delta")
    if any(p.name=="CURRENT_SELECTION.md" for p in root.rglob("CURRENT_SELECTION.md")): raise LandingError("CURRENT_SELECTION is not authorized")
    if ledger_digest(root) != expected_ledger: raise LandingError("settled W0 ledger changed")

def failure_receipt(primary:Exception, moved:list[dict[str,Any]], created:list[dict[str,Any]], rollback:dict[str,Any], authorization:str) -> dict[str,Any]:
    return {"schema_version":FAILURE_SCHEMA,"ok":False,"authorization_id":authorization,"primary_error":str(primary),"moved_targets":[p["target"]["target_relative_path"] for p in moved],"remaining_landed_targets":rollback["remaining"],"rollback_status":rollback["status"],"rollback_errors":rollback["errors"],"recovery_staging":rollback.get("stage"),"mutation_authority_consumed":bool(moved or created),"current_selection_changed":False,"vector_changed":False,"tool_vector_provider_runtime_writes":"not_called"}

def apply(root_arg:Path,candidate_arg:Path,spec_arg:Path,authorization:str) -> dict[str,Any]:
    root=nonlink(root_arg,"knowledge root",True)
    try: root,config=ledger.validate_root(root)
    except ledger.LedgerError as exc: raise LandingError(str(exc)) from exc
    candidates=nonlink(candidate_arg,"candidate root",True); spec,spec_snap,spec_path=read_spec_snapshot(spec_arg,authorization)
    if any(path.name == "CURRENT_SELECTION.md" for path in root.rglob("CURRENT_SELECTION.md")):
        raise LandingError("CURRENT_SELECTION is not authorized")
    if candidate.is_within(candidates,root) or candidate.is_within(spec_path,root) or candidate.is_within(root,candidates): raise LandingError("candidate/spec must be disjoint from controlled root")
    if len(file_rows(candidates)) != 27 or tree_digest(candidates) != spec["expected_candidate_tree_sha256"]: raise PrestateDrift("candidate tree digest/count drift")
    expected_ledger=ledger_digest(root)
    if expected_ledger != spec["expected_ledger_digest"]: raise PrestateDrift("settled W0 ledger digest drift")
    metadata,_=ledger.metadata_paths(root,config); legacy_roots={x.parent for x in metadata}; plans=[]
    for t in spec["targets"]:
        legacy=root/t["legacy_asset"]; src=candidates/t["candidate_relative_path"]; final=root/t["target_relative_path"]
        if final.exists() or final.is_symlink(): raise LandingError("target already exists: "+t["target_relative_path"])
        if not src.is_dir() or src.is_symlink() or not candidate.is_within(src,candidates): raise LandingError("invalid candidate asset")
        h=legacy_hash(legacy,legacy_roots)
        if h != t["expected_legacy_tree_sha256"]: raise PrestateDrift("legacy tree digest drift: "+t["legacy_asset"])
        rows=file_rows(src); plans.append({"target":t,"legacy":legacy,"legacy_hash":h,"candidate_hash":tree_digest(src),"candidate_rows":rows,"candidate":src,"final":final})
    root_fd=os.open(root,os.O_RDONLY|O_DIRECTORY|O_NOFOLLOW)
    before=root_state(root)
    if ident(os.fstat(root_fd)) != before["dirs"][""]:
        os.close(root_fd); raise PrestateDrift("controlled root identity drift")
    stage_parent=nonlink(candidates.parent,"candidate staging parent",True)
    if os.stat(stage_parent).st_dev != os.stat(root).st_dev: raise LandingError("external staging must share root filesystem")
    stage=Path(tempfile.mkdtemp(prefix=".landing-",dir=stage_parent)); stage_initial=None; moved=[]; created=[]
    try:
        marker=adapt(lambda: candidate.frozen_file(root/".paishu-knowledge-root.json"),drift=True)
        with (stage/".paishu-knowledge-root.json").open("xb") as f: f.write(marker["bytes"])
        for p in plans:
            p["staged"]=copy_asset(p["candidate"],p["candidate_rows"],stage,p["target"]["target_relative_path"])
            p["facts"]=rewrite_stage(p["staged"],p["target"],authorization,p["legacy_hash"])
        validation=validate_exact(stage,[p["target"]["target_relative_path"] for p in plans]); stage_initial=root_state(stage)
        # Bind every controlled input immediately before root mutation.
        if root_state(root) != before or ledger_digest(root) != expected_ledger: raise PrestateDrift("controlled root prestate drift before landing")
        if adapt(lambda: candidate.read_frozen(spec_snap),drift=True) != spec_snap["bytes"]: raise PrestateDrift("spec drift before landing")
        if len(file_rows(candidates)) != 27 or tree_digest(candidates) != spec["expected_candidate_tree_sha256"]: raise PrestateDrift("candidate root drift before landing")
        for p in plans:
            if tree_digest(p["candidate"]) != p["candidate_hash"] or legacy_hash(p["legacy"],legacy_roots) != p["legacy_hash"]: raise PrestateDrift("candidate or legacy asset drift before landing")
        if ident(os.fstat(root_fd)) != before["dirs"][""]: raise PrestateDrift("controlled root fd identity drift")
        stage_fd=os.open(stage,os.O_RDONLY|O_DIRECTORY|O_NOFOLLOW)
        try:
            for p in plans:
                target_fd,target_name=parent_fd(root_fd,p["target"]["target_relative_path"],create=True,created=created)
                source_fd,source_name=parent_fd(stage_fd,p["target"]["target_relative_path"],create=False,created=[])
                try:
                    moved_identity=ident(stat_at(source_fd,source_name))
                    try:
                        rename_exclusive(source_fd,source_name,target_fd,target_name)
                    except OSError as exc:
                        raise LandingError("atomic landing move failed") from exc
                    p["moved_identity"]=moved_identity; moved.append(p)
                finally: os.close(source_fd); os.close(target_fd)
        finally: os.close(stage_fd)
        check_delta(root,before,plans,expected_ledger)
        marker_rows=[{"path":".paishu-knowledge-root.json","size":len(marker["bytes"]),"sha256":marker["sha256"]}]
        if file_rows(stage) != marker_rows:
            raise LandingError("staging changed unexpectedly after landing")
        receipt={"schema_version":RECEIPT_SCHEMA,"authorization_id":authorization,"authorization_class":"A2","scope":SCOPE,"business_date":BUSINESS_DATE,"targets":[{"legacy_asset":p["target"]["legacy_asset"],"target_relative_path":p["target"]["target_relative_path"],"legacy_prehash":p["legacy_hash"],"staged_target_tree_sha256":p["facts"]["final_hash"],"post_target_tree_sha256":tree_digest(p["final"]),"final_ids":p["facts"]["final_ids"]} for p in plans],"counts":{"assets":3,"candidate_files":27,"sources":validation["sources"],"knowledge_documents":validation["knowledge_documents"]},"validation":validation,"rollback_status":"not_needed","current_selection_changed":False,"vector_changed":False,"tool_vector_provider_runtime_writes":"not_called","mutation_authority_consumed":True}
        shutil.rmtree(stage); stage=None
        return receipt
    except Exception as primary:
        if not moved and not created: raise
        rollback={"errors":[],"remaining":[],"status":"complete"}
        if root_fd is None:
            raise
        stage_fd=None
        try:
            try: stage_fd=os.open(stage,os.O_RDONLY|O_DIRECTORY|O_NOFOLLOW)
            except Exception as exc:
                rollback["errors"].append("rollback_stage_open: "+str(exc)); stage_fd=None
                rollback["remaining"].extend(p["target"]["target_relative_path"] for p in moved)
            for p in reversed(moved) if stage_fd is not None else []:
                target_fd=source_fd=None
                try:
                    target_fd,target_name=parent_fd(root_fd,p["target"]["target_relative_path"],create=False,created=[])
                    source_fd,source_name=parent_fd(stage_fd,p["target"]["target_relative_path"],create=False,created=[])
                    current=stat_at(target_fd,target_name)
                    if ident(current) != p["moved_identity"] or tree_digest(p["final"]) != p["facts"]["final_hash"]: raise LandingError("rollback conflict: landed target externally changed")
                    rename_exclusive(target_fd,target_name,source_fd,source_name)
                except Exception as exc:
                    rollback["errors"].append(p["target"]["target_relative_path"]+": "+str(exc)); rollback["remaining"].append(p["target"]["target_relative_path"])
                finally:
                    if source_fd is not None: os.close(source_fd)
                    if target_fd is not None: os.close(target_fd)
            try: rollback["errors"].extend(cleanup_dirs(root_fd,created))
            except Exception as exc: rollback["errors"].append("parent_cleanup: "+str(exc))
        finally:
            if stage_fd is not None: os.close(stage_fd)
        if rollback["errors"]: rollback["status"]="partial_preserved"; rollback["stage"]=str(stage)
        else:
            # Only remove staging when it is byte/identity equivalent to the fully restored known stage.
            try:
                if stage_initial is not None and root_state(stage) == stage_initial: shutil.rmtree(stage); stage=None
                else: rollback["status"]="recovery_staging_preserved"; rollback["stage"]=str(stage)
            except Exception as exc:
                rollback["errors"].append("stage_recovery: "+str(exc)); rollback["status"]="partial_preserved"; rollback["stage"]=str(stage)
        raise TransactionFailure(failure_receipt(primary,moved,created,rollback,authorization)) from primary
    finally:
        if root_fd is not None: os.close(root_fd)
        if stage is not None and not moved and not created: shutil.rmtree(stage)

def parse_args(argv:list[str]|None=None)->argparse.Namespace:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--root",type=Path,required=True); p.add_argument("--candidate-root",type=Path,required=True); p.add_argument("--spec",type=Path,required=True); p.add_argument("--authorization-id",required=True); p.add_argument("--apply",action="store_true"); p.add_argument("--format",choices=("json","markdown"),default="json")
    a=p.parse_args(argv)
    if not a.apply: p.error("--apply is required; this tool has no default mutation")
    return a

def main(argv:list[str]|None=None)->int:
    try: args=parse_args(argv)
    except SystemExit as exc: return int(exc.code)
    try: receipt=apply(args.root,args.candidate_root,args.spec,args.authorization_id); code=0
    except TransactionFailure as exc: receipt=exc.receipt; code=1
    except PrestateDrift as exc: receipt={"schema_version":FAILURE_SCHEMA,"ok":False,"primary_error":str(exc),"rollback_status":"not_started","remaining_landed_targets":[],"mutation_authority_consumed":False}; code=3
    except (LandingError,OSError,UnicodeError) as exc: receipt={"schema_version":FAILURE_SCHEMA,"ok":False,"primary_error":str(exc),"rollback_status":"not_started","remaining_landed_targets":[],"mutation_authority_consumed":False}; code=1
    if args.format=="markdown": print("# Knowledge Refresh Landing Receipt\n\n```json\n"+json.dumps(receipt,ensure_ascii=False,sort_keys=True,indent=2)+"\n``")
    else: print(json.dumps(receipt,ensure_ascii=False,sort_keys=True))
    return code

if __name__=="__main__": raise SystemExit(main())
