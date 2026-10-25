#!/usr/bin/env python3
"""One-time exact17 Portable promoter with read-only inspect and gated apply."""

from __future__ import annotations

import argparse, ctypes, hashlib, json, os, stat, sys
from pathlib import Path
from typing import Any, Callable

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
STAGING = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging"
CONTROL = STAGING / "portable-executor-staging"
BINDINGS = STAGING / "TARGET-BINDINGS.json"
MANIFEST = STAGING / "CANDIDATE-MANIFEST.json"
PATCHES = STAGING / "INTEGRATION-PATCH-CANDIDATE.json"
PROPOSAL = STAGING / "PORTABLE-FIRST-PROMOTION-PROPOSAL.json"
PORTABLE = PROJECT / "portable-runtime/.codex/agents"
EXPECTED = {
    "candidate_tree_digest": "sha256:3ddb56f234048ea25f7d66c9f6b715d772034934389a225fdace38e1dbceaa08",
    "candidate_manifest_sha256": "sha256:822b0e83d12a617a9ac0a5425183988604523d1a7cf9c0489fb3098f67a907f1",
    "target_bindings_sha256": "sha256:d5a532851597a51d266d44655d3476561d8fdd265b01d67243c7c8b66b99235c",
    "target_binding_digest": "sha256:c4de3512dfc089519585f27ccdfa6bd31b94c7bf5f3b72fa4a8f3a9a900b465b",
    "integration_patch_sha256": "sha256:1be659a5c79401fd7b8cfdc65b4d9e2cc582f5bbafa0bc76fbea4f769569b8e2",
    "proposal_sha256": "sha256:535d076aacd4558552a68b1d2f38578b0879cfc4a69f031f08042ab789b21882",
    "plan_digest": "sha256:9f494384212c15b20e22c16c7db808a952d0624114ce3c3d838bd6c87efe757b",
    "authorization_schema_sha256": "sha256:5371acbdf1b7be81cb8b56c8590bfc6410b0aa44b40fb7e5ff2bbc8fc8bccd6f",
    "receipt_schema_sha256": "sha256:5c0e95783552fcf3e6388595b58d4426ceac29747e27f4748d6bbb5b129c1884",
}
AUTH_SCHEMA = "paishu-skill-governance-agent/exact17-authorization-v1"
RECEIPT_SCHEMA = "paishu-skill-governance-agent/exact17-receipt-v1"
CONTRACT_SCHEMA = "paishu-skill-governance-agent/exact17-apply-contract-v1"
DIRECTORY_SUFFIXES=("paishu-skill-governance-agent","paishu-skill-governance-agent/contracts","paishu-skill-governance-agent/evals","paishu-skill-governance-agent/schemas","paishu-skill-governance-agent/scripts","paishu-skill-governance-agent/tests")
TEST: dict[str, Any] | None = None

class PromoterError(RuntimeError): pass

def configure_for_test(value: dict[str, Any]) -> None:
    global TEST
    if __name__ == "__main__": raise PromoterError("test_override_forbidden")
    TEST = value

def reset_test() -> None:
    global TEST; TEST = None

def cfg(name: str, default: Any) -> Any: return TEST.get(name, default) if TEST else default
def fault(name: str) -> None:
    fn: Callable[[], None] | None = cfg("faults", {}).get(name)
    if fn: fn()
def canonical(v: Any) -> bytes: return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
def sha_bytes(v: bytes) -> str: return "sha256:" + hashlib.sha256(v).hexdigest()
def sha_file(p: Path) -> str: return sha_bytes(p.read_bytes())
def executor_sha256() -> str: return sha_file(Path(__file__))

def strict_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in pairs:
        if k in out: raise PromoterError("duplicate_json_key")
        out[k] = v
    return out

def load_json(p: Path, mode: int | None = None, root: Path | None = None) -> tuple[dict[str, Any], bytes]:
    raw, _ = read_regular(p, mode, root)
    try: v = json.loads(raw, object_pairs_hook=strict_pairs, parse_constant=lambda _: (_ for _ in ()).throw(PromoterError("nonfinite_json")))
    except Exception as exc: raise PromoterError("invalid_json") from exc
    if not isinstance(v, dict): raise PromoterError("json_not_object")
    return v, raw

def reject_lexical(text: str) -> None:
    if "\x00" in text or any(part in {".",".."} for part in text.split("/")): raise PromoterError("unsafe_lexical_path")

def chain(path: Path, root: Path, allow_missing: bool = False) -> None:
    reject_lexical(str(path)); reject_lexical(str(root))
    if not path.is_absolute() or not root.is_absolute(): raise PromoterError("path_not_absolute")
    rr = root.resolve(strict=True)
    try: rel = path.relative_to(rr)
    except ValueError as exc: raise PromoterError("path_outside_root") from exc
    cur = rr
    for i, part in enumerate(rel.parts):
        cur /= part
        if allow_missing and not cur.exists() and not cur.is_symlink(): return
        st = os.lstat(cur)
        if stat.S_ISLNK(st.st_mode): raise PromoterError("symlink_component")
        if i < len(rel.parts)-1 and not stat.S_ISDIR(st.st_mode): raise PromoterError("non_directory_parent")

def read_regular(p: Path, mode: int | None = None, root: Path | None = None) -> tuple[bytes, os.stat_result]:
    if root: chain(p, root)
    st = os.lstat(p)
    if not stat.S_ISREG(st.st_mode) or stat.S_ISLNK(st.st_mode): raise PromoterError("not_regular")
    if st.st_nlink != 1: raise PromoterError("nlink_not_one")
    if mode is not None and stat.S_IMODE(st.st_mode) != mode: raise PromoterError("mode_mismatch")
    fd = os.open(p, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    try:
        opened = os.fstat(fd); raw = b""
        while True:
            part = os.read(fd, 1 << 20)
            if not part: break
            raw += part
        after = os.fstat(fd)
    finally: os.close(fd)
    if (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_nlink)!=(opened.st_dev,opened.st_ino,opened.st_size,opened.st_mtime_ns,opened.st_nlink): raise PromoterError("identity_race")
    if (opened.st_size,opened.st_mtime_ns)!=(after.st_size,after.st_mtime_ns): raise PromoterError("read_race")
    return raw, st

def fsync_dir(p: Path) -> None:
    fault("fsync")
    fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY|getattr(os,"O_NOFOLLOW",0))
    try: os.fsync(fd)
    finally: os.close(fd)

def cleanup_transaction_temp(tmp: Path, parent: Path, expected_name: str) -> None:
    if not tmp.exists() and not tmp.is_symlink(): return
    try:
        st=os.lstat(tmp);prefix="."+expected_name+".exact17-";suffix=tmp.name[len(prefix):] if tmp.name.startswith(prefix) else ""
        if tmp.parent!=parent or not stat.S_ISREG(st.st_mode) or stat.S_ISLNK(st.st_mode) or st.st_nlink!=1 or not suffix.isdigit(): raise PromoterError("temp_cleanup_unsafe")
        fault("temp_unlink");os.unlink(tmp);fsync_dir(parent)
    except Exception as exc: raise PromoterError("temp_cleanup_blocked") from exc

def directory_bindings() -> list[dict[str,Any]]:
    root=Path(cfg("portable",PORTABLE))
    return [{"target":str(root/s),"prestate":"absent","kind":"create_directory","final_mode":0o755} for s in DIRECTORY_SUFFIXES]

def preflight_directories() -> list[dict[str,Any]]:
    rows=directory_bindings();root=Path(cfg("portable",PORTABLE))
    for row in rows:
        p=Path(row["target"]);chain(p,root,allow_missing=True)
        if p.exists() or p.is_symlink(): raise PromoterError("directory_prestate_not_absent")
    return rows

def create_bound_directories(rows: list[dict[str,Any]], made: list[Path]) -> None:
    for index,row in enumerate(rows):
        p=Path(row["target"])
        fault(f"dir_before_mkdir_{index}")
        if p.exists() or p.is_symlink(): raise PromoterError("directory_no_overwrite")
        os.mkdir(p,row["final_mode"]);made.append(p);fault(f"dir_after_mkdir_{index}");fsync_dir(p.parent);fault(f"dir_before_verify_{index}")
        st=os.lstat(p)
        if not stat.S_ISDIR(st.st_mode) or stat.S_ISLNK(st.st_mode) or stat.S_IMODE(st.st_mode)!=row["final_mode"]: raise PromoterError("directory_postverify")
        fault(f"dir_after_verify_{index}")

def temp_write(parent: Path, name: str, data: bytes) -> Path:
    fault("temp")
    tmp=parent/("."+name+f".exact17-{os.getpid()}")
    fd=None
    try:
        fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,"O_NOFOLLOW",0),0o600)
        off=0;limit=cfg("temp_partial_write_max",len(data) or 1)
        while off<len(data):
            n=os.write(fd,data[off:off+limit]);
            if n<=0: raise PromoterError("temp_short_write")
            off+=n
        os.fchmod(fd,0o600); fault("temp_file_fsync"); os.fsync(fd)
        os.close(fd);fd=None;fault("temp_parent_fsync");fsync_dir(parent);return tmp
    except Exception:
        if fd is not None: os.close(fd)
        cleanup_transaction_temp(tmp,parent,name)
        raise

def replace_existing(target: Path, data: bytes, mode: int) -> None:
    tmp=temp_write(target.parent,target.name,data)
    try:
        fault("replace"); os.replace(tmp,target)
    except Exception:
        cleanup_transaction_temp(tmp,target.parent,target.name)
        raise
    os.chmod(target,mode,follow_symlinks=False); fsync_dir(target.parent)

def publish_no_overwrite(tmp: Path, target: Path) -> None:
    if target.exists() or target.is_symlink(): raise PromoterError("publish_target_exists")
    libc=ctypes.CDLL(None,use_errno=True);fn=getattr(libc,"renamex_np",None)
    if fn is None: raise PromoterError("exclusive_atomic_publish_unavailable")
    fn.argtypes=[ctypes.c_char_p,ctypes.c_char_p,ctypes.c_uint];fn.restype=ctypes.c_int
    if fn(os.fsencode(tmp),os.fsencode(target),0x00000004)!=0: raise PromoterError("exclusive_atomic_publish_failed")

def create_absent(target: Path, data: bytes, final_mode: int) -> None:
    tmp=temp_write(target.parent,target.name,data)
    try: fault("link"); publish_no_overwrite(tmp,target)
    finally:
        cleanup_transaction_temp(tmp,target.parent,target.name)
    os.chmod(target,final_mode,follow_symlinks=False); fsync_dir(target.parent)

def verify_post(r: dict[str,Any], index: int) -> None:
    fault(f"verify_{index}")
    raw,st=read_regular(r["target_path"],root=Path(cfg("portable",PORTABLE)))
    expected_mode=r["final_mode"]
    if sha_bytes(raw)!=r["post_sha256"]: raise PromoterError("posthash_verify")
    if stat.S_IMODE(st.st_mode)!=expected_mode: raise PromoterError("postmode_verify")

def artifacts() -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any], dict[str, Any]]:
    bp=Path(cfg("bindings",BINDINGS)); mp=Path(cfg("manifest",MANIFEST)); pp=Path(cfg("patches",PATCHES)); pr=Path(cfg("proposal",PROPOSAL)); root=Path(cfg("control_source_root",STAGING))
    b,_=load_json(bp,root=root); m,_=load_json(mp,root=root); patches,_=load_json(pp,root=root); proposal,_=load_json(pr,root=root)
    exp=cfg("expected",EXPECTED)
    if sha_file(bp)!=exp["target_bindings_sha256"] or sha_file(mp)!=exp["candidate_manifest_sha256"] or sha_file(pp)!=exp["integration_patch_sha256"] or sha_file(pr)!=exp["proposal_sha256"]: raise PromoterError("artifact_hash_drift")
    rows=b.get("bindings");
    if not isinstance(rows,list) or len(rows)!=17 or rows!=sorted(rows,key=lambda x:x["target"]): raise PromoterError("binding_set_or_order")
    if sha_bytes(canonical(rows))!=exp["target_binding_digest"] or b.get("target_binding_digest")!=exp["target_binding_digest"]: raise PromoterError("target_binding_drift")
    if m.get("candidate_tree_digest")!=exp["candidate_tree_digest"]: raise PromoterError("candidate_digest_drift")
    if sha_bytes(canonical(proposal.get("plan")))!=exp["plan_digest"] or proposal.get("plan_digest")!=exp["plan_digest"]: raise PromoterError("plan_digest_drift")
    return rows,m,patches,proposal

def prepared_rows() -> list[dict[str, Any]]:
    rows,_,patches,_=artifacts(); out=[]; portable=Path(cfg("portable",PORTABLE))
    for row in rows:
        target=Path(row["target"])
        chain(target,portable,allow_missing=True)
        if row["kind"]=="create":
            if target.exists() or target.is_symlink(): raise PromoterError("absent_target_exists")
            source=Path(row["source"]); raw,_=read_regular(source,root=Path(cfg("control_source_root",STAGING)))
            if sha_bytes(raw)!=row["source_sha256"] or sha_bytes(raw)!=row["post_sha256"]: raise PromoterError("source_hash_drift")
            source_mode=stat.S_IMODE(os.lstat(source).st_mode)
            out.append({**row,"target_path":target,"post":raw,"pre":None,"mode":None,"final_mode":source_mode})
        else:
            raw,st=read_regular(target,root=portable)
            if sha_bytes(raw)!=row["prestate"]: raise PromoterError("stale_prehash")
            patch=patches["patches"][row["patch_index"]]
            if patch["target"]!=row["target"]: raise PromoterError("patch_target_drift")
            old=patch["search_text"].encode(); new=patch["replacement_text"].encode()
            if raw.count(old)!=1: raise PromoterError("search_text_count")
            post=raw.replace(old,new)
            if sha_bytes(post)!=row["post_sha256"]: raise PromoterError("patch_posthash_drift")
            mode=stat.S_IMODE(st.st_mode);out.append({**row,"target_path":target,"post":post,"pre":raw,"mode":mode,"final_mode":mode})
    return out

def inspect() -> dict[str, Any]:
    rows=prepared_rows();dirs=preflight_directories()
    return {"schema_version":"paishu-skill-governance-agent/exact17-inspect-v1","ok":True,"target_count":17,"directory_carrier_count":6,"directory_mode":0o755,"temp_mode":0o600,"directory_bindings":dirs,"targets":[{"target":r["target"],"kind":r["kind"],"prestate":r["prestate"],"source_sha256":r["source_sha256"],"post_sha256":r["post_sha256"],"final_mode":r["final_mode"]} for r in rows],"platform_permission_verified":False,"mutation_performed":False}

def validate_authorization(auth_path: Path, contract_path: Path, receipt_path: Path) -> tuple[dict[str,Any],dict[str,Any]]:
    control=Path(cfg("control",CONTROL)); chain(auth_path,control); chain(contract_path,control); chain(receipt_path.parent,control)
    if not receipt_path.is_absolute(): raise PromoterError("receipt_path_not_absolute")
    auth,araw=load_json(auth_path,0o600,control); contract,craw=load_json(contract_path,root=control)
    allowed={"schema_version","approved","platform_permission_verified","executor_sha256","apply_contract_sha256","apply_contract_digest","plan_sha256","plan_digest","integration_patch_sha256","authorization_schema_sha256","receipt_schema_sha256","candidate_tree_digest","candidate_manifest_sha256","target_bindings_sha256","target_binding_digest","bindings","directory_bindings","approval_text_path","approval_text_sha256"}
    if set(auth)!=allowed: raise PromoterError("authorization_fields")
    if auth.get("schema_version")!=AUTH_SCHEMA or auth.get("approved") is not True or auth.get("platform_permission_verified") is not True: raise PromoterError("authorization_gate")
    if contract.get("schema_version")!=CONTRACT_SCHEMA or contract.get("target_count")!=17: raise PromoterError("contract_shape")
    body={k:v for k,v in contract.items() if k!="contract_digest"}
    if contract.get("contract_digest")!=sha_bytes(canonical(body)): raise PromoterError("contract_digest")
    exp=cfg("expected",EXPECTED)
    required={"executor_sha256":executor_sha256(),"apply_contract_sha256":sha_bytes(craw),"apply_contract_digest":contract.get("contract_digest"),"plan_sha256":exp["proposal_sha256"],"plan_digest":exp["plan_digest"],"integration_patch_sha256":exp["integration_patch_sha256"],"authorization_schema_sha256":exp["authorization_schema_sha256"],"receipt_schema_sha256":exp["receipt_schema_sha256"],"candidate_tree_digest":exp["candidate_tree_digest"],"candidate_manifest_sha256":exp["candidate_manifest_sha256"],"target_bindings_sha256":exp["target_bindings_sha256"],"target_binding_digest":exp["target_binding_digest"]}
    for k,v in required.items():
        if auth.get(k)!=v: raise PromoterError("authorization_binding:"+k)
    rows=prepared_rows(); bindings=[{k:r[k] for k in ("target","prestate","post_sha256","kind","final_mode")} for r in rows]
    if auth.get("bindings")!=bindings: raise PromoterError("authorization_binding_order")
    dirs=preflight_directories()
    if auth.get("directory_bindings")!=dirs: raise PromoterError("authorization_directory_binding_order")
    at=auth.get("approval_text_path")
    if not isinstance(at,str) or not Path(at).is_absolute(): raise PromoterError("approval_text_path")
    reject_lexical(at)
    text,_=read_regular(Path(at),0o600,control)
    if sha_bytes(text)!=auth.get("approval_text_sha256"): raise PromoterError("approval_text_hash")
    required_text=[*required.values(),"platform_permission_verified=true"]
    for r in bindings: required_text.extend([r["target"],r["prestate"],r["post_sha256"],r["kind"],str(r["final_mode"])])
    for r in dirs: required_text.extend([r["target"],r["prestate"],r["kind"],str(r["final_mode"])])
    for value in required_text:
        if str(value).encode() not in text: raise PromoterError("approval_text_missing_binding")
    if receipt_path.exists() or receipt_path.is_symlink(): raise PromoterError("receipt_exists")
    return auth,contract

def emit_receipt(path: Path, value: dict[str,Any]) -> dict[str,Any]:
    control=Path(cfg("control",CONTROL)); chain(path.parent,control)
    if path.exists() or path.is_symlink(): raise PromoterError("receipt_exists")
    payload={**value,"schema_version":RECEIPT_SCHEMA,"durable_receipt_written":True,"further_target_mutation_allowed":False}
    payload["seal"]=sha_bytes(canonical(payload))
    data=json.dumps(payload,sort_keys=True,indent=2).encode()+b"\n"
    tmp=temp_write(path.parent,path.name,data)
    try:
        raw,st=read_regular(tmp,0o600,control);parsed=json.loads(raw);seal=parsed.pop("seal",None)
        if seal!=sha_bytes(canonical(parsed)) or st.st_nlink!=1: raise PromoterError("receipt_temp_readback")
        fault("receipt_publish");publish_no_overwrite(tmp,path)
    finally:
        cleanup_transaction_temp(tmp,path.parent,path.name)
    fault("receipt_finalization");fsync_dir(path.parent)
    raw,st=read_regular(path,0o600,control); parsed=json.loads(raw)
    seal=parsed.pop("seal",None)
    if seal!=sha_bytes(canonical(parsed)) or st.st_nlink!=1: raise PromoterError("receipt_readback")
    fsync_dir(path.parent); return payload

def compensate(done: list[dict[str,Any]], created_dirs: list[Path]) -> bool:
    ok=True
    for r in reversed(done):
        p=r["target_path"]
        try:
            if r["kind"]=="create":
                if not p.exists() and not p.is_symlink(): continue
                raw,st=read_regular(p,root=Path(cfg("portable",PORTABLE)))
                if sha_bytes(raw)!=r["post_sha256"] or st.st_nlink!=1: ok=False; continue
                os.unlink(p); fsync_dir(p.parent)
            else:
                raw,_=read_regular(p,root=Path(cfg("portable",PORTABLE)))
                if sha_bytes(raw)==r["prestate"] and stat.S_IMODE(os.lstat(p).st_mode)==r["mode"]: continue
                if sha_bytes(raw)!=r["post_sha256"]: ok=False; continue
                replace_existing(p,r["pre"],r["mode"])
        except Exception: ok=False
    for d in reversed(created_dirs):
        try:
            st=os.lstat(d)
            if not stat.S_ISDIR(st.st_mode) or stat.S_ISLNK(st.st_mode) or stat.S_IMODE(st.st_mode)!=0o755 or any(d.iterdir()): ok=False;continue
            os.rmdir(d); fsync_dir(d.parent)
        except FileNotFoundError: pass
        except OSError: ok=False
    return ok

def apply(contract: Path, authorization: Path, receipt: Path) -> dict[str,Any]:
    auth,ct=validate_authorization(authorization,contract,receipt); rows=prepared_rows();dir_rows=preflight_directories();fault("after_full_preflight");touched=[];completed=[];dirs=[];terminal=False
    try:
        create_bound_directories(dir_rows,dirs)
        fault("after_directories")
        for i,r in enumerate(rows):
            touched.append(r)
            if r["kind"]=="create":
                if r["target_path"].parent not in dirs and r["target_path"].parent!=Path(cfg("portable",PORTABLE)): raise PromoterError("unbound_target_parent")
                create_absent(r["target_path"],r["post"],r["final_mode"])
            else: replace_existing(r["target_path"],r["post"],r["mode"])
            fault(f"after_{i}"); verify_post(r,i); completed.append(r)
            if i==len(rows)-1: terminal=True; fault("after_terminal")
        state="COMMITTED"
    except Exception as exc:
        if terminal: state="SETTLEMENT_REQUIRED"
        else:
            compensated=compensate(touched,dirs)
            state="COMPENSATION_BLOCKED" if str(exc)=="temp_cleanup_blocked" or not compensated else "COMPENSATED"
        body={"transaction_id":auth["approval_text_sha256"][7:23],"state":state,"executor_sha256":executor_sha256(),"contract_digest":ct["contract_digest"],"authorization_sha256":sha_file(authorization),"target_binding_digest":cfg("expected",EXPECTED)["target_binding_digest"],"terminal_commit_reached":terminal,"mutation_performed":bool(touched),"mutation_count":len(completed),"error_class":type(exc).__name__}
        try: return emit_receipt(receipt,body)
        except Exception as receipt_exc:
            return {**body,"schema_version":RECEIPT_SCHEMA,"state":"SETTLEMENT_REQUIRED" if terminal else state,"durable_receipt_written":False,"further_target_mutation_allowed":False,"seal":"unavailable","receipt_error_class":type(receipt_exc).__name__}
    body={"transaction_id":auth["approval_text_sha256"][7:23],"state":state,"executor_sha256":executor_sha256(),"contract_digest":ct["contract_digest"],"authorization_sha256":sha_file(authorization),"target_binding_digest":cfg("expected",EXPECTED)["target_binding_digest"],"terminal_commit_reached":True,"mutation_performed":True,"mutation_count":17}
    try: return emit_receipt(receipt,body)
    except Exception as receipt_exc:
        return {**body,"schema_version":RECEIPT_SCHEMA,"state":"SETTLEMENT_REQUIRED","durable_receipt_written":False,"further_target_mutation_allowed":False,"seal":"unavailable","receipt_error_class":type(receipt_exc).__name__}

def disposition(command: str, out: dict[str,Any]) -> int:
    if command=="inspect": return 0 if out.get("ok") and out.get("mutation_performed") is False else 2
    if out.get("state")=="COMMITTED" and out.get("durable_receipt_written") is True: return 0
    return {"COMPENSATED":3,"COMPENSATION_BLOCKED":4,"SETTLEMENT_REQUIRED":5}.get(str(out.get("state")),2)

def main() -> int:
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="cmd",required=True); sub.add_parser("inspect"); a=sub.add_parser("apply"); a.add_argument("--contract",required=True); a.add_argument("--authorization",required=True); a.add_argument("--receipt",required=True); ns=p.parse_args()
    try:
        for raw in ([ns.contract,ns.authorization,ns.receipt] if ns.cmd=="apply" else []): reject_lexical(raw)
        out=inspect() if ns.cmd=="inspect" else apply(Path(ns.contract),Path(ns.authorization),Path(ns.receipt))
    except Exception as exc: print(json.dumps({"ok":False,"error":str(exc)},sort_keys=True)); return 2
    print(json.dumps(out,indent=2,sort_keys=True)); return disposition(ns.cmd,out)
if __name__=="__main__": raise SystemExit(main())
