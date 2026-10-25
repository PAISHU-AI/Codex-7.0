#!/usr/bin/env python3
"""One-time exact1 existing-file Portable validator-fix executor."""

from __future__ import annotations

import argparse, hashlib, json, os, stat, sys
from pathlib import Path
from typing import Any, Callable

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
STAGING = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/portable-validator-cross-boundary-fix-staging"
CONTROL = STAGING / "executor-staging/r2"
BINDINGS = STAGING / "TARGET-BINDING.json"
MANIFEST = STAGING / "CANDIDATE-MANIFEST.json"
DIFF = STAGING / "DIFF-CONTRACT.json"
SHADOW = STAGING / "SHADOW-RESULTS.json"
PROPOSAL = STAGING / "PROMOTION-PLAN.json"
WAITING = STAGING / "WAITING-APPROVAL.json"
PORTABLE = PROJECT / "portable-runtime/.codex/agents"
EXPECTED = {
    "candidate_tree_digest": "sha256:fc8cd86c8856a19f77c647c9ee2d9501af00858ac552a311c70d8bbbc234d9e5",
    "candidate_manifest_sha256": "sha256:aa1ace54466e3214046e9bd3d231ce6160a6608ef663a2f417cd96d81608ffe1",
    "target_bindings_sha256": "sha256:11f9727e64dd52f9bfebc8d4a8ce74bea6229d911ba74577a2f227c0b2ffa58d",
    "target_binding_digest": "sha256:e51367766b6c1c7d89489de8e5b2c97a3166dffee0603f927c76b431103e6cda",
    "diff_sha256": "sha256:cdb7e4e6d96d3df33ad194ea6b93045e8b31210e6b6d9724e647895668064d33",
    "shadow_sha256": "sha256:f5caec377e5d0547f4175f5ebf22c68b20afecf529500e214341550329cd26c2",
    "evaluation_sha256": "sha256:59f76abb6bff73efb1ad36e5cfe3bdf242ade34394cfc7f5a17f55937d011122",
    "proposal_sha256": "sha256:f73fc9862e9d4c1f21e79ca86733ab2854bdb5432d29d0d35123ba377f078943",
    "plan_digest": "sha256:7a383c8814a5e69a026929cc0f3e963e5d966431434758175f0f9be290366c78",
    "waiting_sha256": "sha256:d25a1a326831fe00481d0ff367da82593ba9ce4b105d5c6bc28ba412ecf1c0b2",
    "authorization_schema_sha256": "sha256:1b0c2a15c7c0598190d84df93f68c0e77728daa7cd1326e20a359529036d3be9",
    "receipt_schema_sha256": "sha256:55e7fd36998cb9752e0e3468f3c55087761d110cc09f56642ee33661ccf93a0f",
}
AUTH_SCHEMA = "paishu-skill-governance-agent/exact1-validator-fix-authorization-v1"
RECEIPT_SCHEMA = "paishu-skill-governance-agent/exact1-validator-fix-receipt-v1"
CONTRACT_SCHEMA = "paishu-skill-governance-agent/exact1-validator-fix-contract-v1"
ORDERED_TARGETS=(
 PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_progressive_routing.py",
)
SOURCE_BY_TARGET={
 str(ORDERED_TARGETS[0]):STAGING/"candidate/test_progressive_routing.py",
}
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

def verify_schema_files() -> None:
    control=Path(cfg("control",CONTROL));exp=cfg("expected",EXPECTED)
    for name,key in (("authorization-v1.json","authorization_schema_sha256"),("receipt-v1.json","receipt_schema_sha256")):
        path=control/"schemas"/name;raw,st=read_regular(path,root=control)
        if stat.S_IMODE(st.st_mode) not in {0o600,0o644}:raise PromoterError("schema_mode")
        if sha_bytes(raw)!=exp[key]:raise PromoterError("schema_file_drift:"+key)
        load_json(path,root=control)

def fsync_dir(p: Path) -> None:
    fault("fsync")
    fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY|getattr(os,"O_NOFOLLOW",0))
    try: os.fsync(fd)
    finally: os.close(fd)

def cleanup_transaction_temp(tmp: Path, parent: Path, expected_name: str) -> None:
    if not tmp.exists() and not tmp.is_symlink(): return
    try:
        st=os.lstat(tmp);prefix="."+expected_name+".exact1-";suffix=tmp.name[len(prefix):] if tmp.name.startswith(prefix) else ""
        if tmp.parent!=parent or not stat.S_ISREG(st.st_mode) or stat.S_ISLNK(st.st_mode) or st.st_nlink!=1 or not suffix.isdigit(): raise PromoterError("temp_cleanup_unsafe")
        fault("temp_unlink");os.unlink(tmp);fsync_dir(parent)
    except Exception as exc: raise PromoterError("temp_cleanup_blocked") from exc

def temp_write(parent: Path, name: str, data: bytes) -> Path:
    fault("temp")
    tmp=parent/("."+name+f".exact1-{os.getpid()}")
    fd=None
    try:
        fault("temp_open")
        fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,"O_NOFOLLOW",0),0o600)
        off=0;limit=cfg("temp_partial_write_max",len(data) or 1)
        while off<len(data):
            n=os.write(fd,data[off:off+limit]);
            if cfg("force_short_write",False): n=0
            if n<=0: raise PromoterError("temp_short_write")
            off+=n
        fault("temp_after_write")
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

def verify_post(r: dict[str,Any], index: int) -> None:
    fault(f"verify_{index}")
    raw,st=read_regular(r["target_path"],root=Path(cfg("portable",PORTABLE)))
    expected_mode=r["final_mode"]
    if sha_bytes(raw)!=r["post_sha256"]: raise PromoterError("posthash_verify")
    if stat.S_IMODE(st.st_mode)!=expected_mode: raise PromoterError("postmode_verify")

def artifacts() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    verify_schema_files()
    bp=Path(cfg("bindings",BINDINGS));mp=Path(cfg("manifest",MANIFEST));dp=Path(cfg("diff",DIFF));sp=Path(cfg("shadow",SHADOW));pr=Path(cfg("proposal",PROPOSAL));wp=Path(cfg("waiting",WAITING));root=Path(cfg("control_source_root",STAGING))
    b,_=load_json(bp,root=root);m,_=load_json(mp,root=root);diff,_=load_json(dp,root=root);shadow,_=load_json(sp,root=root);proposal,_=load_json(pr,root=root);waiting,_=load_json(wp,root=root)
    exp=cfg("expected",EXPECTED)
    checks=((bp,"target_bindings_sha256"),(mp,"candidate_manifest_sha256"),(dp,"diff_sha256"),(sp,"shadow_sha256"),(pr,"proposal_sha256"),(wp,"waiting_sha256"))
    if any(sha_file(p)!=exp[k] for p,k in checks):raise PromoterError("artifact_hash_drift")
    rows=[b.get("binding")] if isinstance(b.get("binding"),dict) else []
    ordered=cfg("ordered_targets",ORDERED_TARGETS);by_target={r["target"]:r for r in rows} if isinstance(rows,list) else {}
    if set(by_target)!=set(map(str,ordered)):raise PromoterError("binding_set")
    if sha_bytes(canonical(rows))!=exp["target_binding_digest"] or b.get("target_binding_digest")!=exp["target_binding_digest"]: raise PromoterError("target_binding_drift")
    if m.get("candidate_tree_digest")!=exp["candidate_tree_digest"]: raise PromoterError("candidate_digest_drift")
    if sha_bytes(canonical(proposal.get("plan")))!=exp["plan_digest"] or proposal.get("plan_digest")!=exp["plan_digest"]: raise PromoterError("plan_digest_drift")
    if shadow.get("full_ceo_round2",{}).get("candidate_errors")!=0 or shadow.get("full_ceo_round2",{}).get("sealed_legacy_errors")!=2 or waiting.get("evaluation_status")!="real_sandbox_evaluation_green":raise PromoterError("partial_lineage")
    return [by_target[str(p)] for p in ordered],m

def prepared_rows() -> list[dict[str, Any]]:
    rows,_=artifacts(); out=[]; portable=Path(cfg("portable",PORTABLE));root=Path(cfg("control_source_root",STAGING))
    for row in rows:
        target=Path(row["target"])
        chain(target,portable);raw,st=read_regular(target,root=portable)
        if sha_bytes(raw)!=row["prestate"] or stat.S_IMODE(st.st_mode)!=0o644:raise PromoterError("stale_prestate")
        source=Path(cfg("sources",SOURCE_BY_TARGET)[str(target)]);post,sst=read_regular(source,root=root)
        if sha_bytes(post)!=row["post_sha256"] or stat.S_IMODE(sst.st_mode)!=0o644:raise PromoterError("source_drift")
        out.append({**row,"kind":"replace","target_path":target,"source_path":source,"post":post,"pre":raw,"mode":0o644,"final_mode":0o644})
    return out

def inspect() -> dict[str, Any]:
    rows=prepared_rows()
    return {"schema_version":"paishu-skill-governance-agent/exact1-inspect-v1","ok":True,"target_count":1,"partial_full_validator_lineage":"sealed_legacy_errors=2,candidate_errors=0","targets":[{"target":r["target"],"kind":"replace","prestate":r["prestate"],"source":str(r["source_path"]),"post_sha256":r["post_sha256"],"final_mode":420} for r in rows],"platform_permission_verified":False,"mutation_performed":False}

def validate_authorization(auth_path: Path, contract_path: Path, receipt_path: Path) -> tuple[dict[str,Any],dict[str,Any]]:
    control=Path(cfg("control",CONTROL)); chain(auth_path,control); chain(contract_path,control); chain(receipt_path.parent,control)
    if not receipt_path.is_absolute(): raise PromoterError("receipt_path_not_absolute")
    auth,araw=load_json(auth_path,0o600,control); contract,craw=load_json(contract_path,root=control)
    allowed={"schema_version","approved","platform_permission_verified","executor_sha256","apply_contract_sha256","apply_contract_digest","candidate_tree_digest","candidate_manifest_sha256","target_bindings_sha256","target_binding_digest","diff_sha256","shadow_sha256","plan_sha256","plan_digest","waiting_sha256","authorization_schema_sha256","receipt_schema_sha256","bindings","partial_full_validator_lineage","approval_text_path","approval_text_sha256"}
    if set(auth)!=allowed: raise PromoterError("authorization_fields")
    if auth.get("schema_version")!=AUTH_SCHEMA or auth.get("approved") is not True or auth.get("platform_permission_verified") is not True: raise PromoterError("authorization_gate")
    if contract.get("schema_version")!=CONTRACT_SCHEMA or contract.get("target_count")!=1: raise PromoterError("contract_shape")
    body={k:v for k,v in contract.items() if k!="contract_digest"}
    if contract.get("contract_digest")!=sha_bytes(canonical(body)): raise PromoterError("contract_digest")
    exp=cfg("expected",EXPECTED)
    required={"executor_sha256":executor_sha256(),"apply_contract_sha256":sha_bytes(craw),"apply_contract_digest":contract.get("contract_digest"),"candidate_tree_digest":exp["candidate_tree_digest"],"candidate_manifest_sha256":exp["candidate_manifest_sha256"],"target_bindings_sha256":exp["target_bindings_sha256"],"target_binding_digest":exp["target_binding_digest"],"diff_sha256":exp["diff_sha256"],"shadow_sha256":exp["shadow_sha256"],"plan_sha256":exp["proposal_sha256"],"plan_digest":exp["plan_digest"],"waiting_sha256":exp["waiting_sha256"],"authorization_schema_sha256":exp["authorization_schema_sha256"],"receipt_schema_sha256":exp["receipt_schema_sha256"]}
    for k,v in required.items():
        if auth.get(k)!=v: raise PromoterError("authorization_binding:"+k)
    rows=prepared_rows(); bindings=[{k:r[k] for k in ("target","prestate","post_sha256","kind","final_mode")} for r in rows]
    if auth.get("bindings")!=bindings: raise PromoterError("authorization_binding_order")
    if auth.get("partial_full_validator_lineage")!="sealed_legacy_errors=2,candidate_errors=0":raise PromoterError("partial_lineage_binding")
    at=auth.get("approval_text_path")
    if not isinstance(at,str) or not Path(at).is_absolute(): raise PromoterError("approval_text_path")
    reject_lexical(at)
    if not Path(at).exists() and not Path(at).is_symlink():raise PromoterError("approval_text_missing")
    text,_=read_regular(Path(at),0o600,control)
    if sha_bytes(text)!=auth.get("approval_text_sha256"): raise PromoterError("approval_text_hash")
    required_text=[*required.values(),"platform_permission_verified=true"]
    for r in bindings: required_text.extend([r["target"],r["prestate"],r["post_sha256"],r["kind"],str(r["final_mode"])])
    required_text.extend(["sealed_legacy_errors=2","candidate_errors=0"])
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
        fault("receipt_publish");os.link(tmp,path,follow_symlinks=False);os.unlink(tmp);fsync_dir(path.parent)
    finally:
        cleanup_transaction_temp(tmp,path.parent,path.name)
    fault("receipt_finalization");fsync_dir(path.parent)
    fault("receipt_before_readback");raw,st=read_regular(path,0o600,control); parsed=json.loads(raw)
    seal=parsed.pop("seal",None)
    if seal!=sha_bytes(canonical(parsed)) or st.st_nlink!=1: raise PromoterError("receipt_readback")
    fsync_dir(path.parent); return payload

def compensate(done: list[dict[str,Any]], created_dirs: list[Path]) -> bool:
    ok=True
    for r in reversed(done):
        p=r["target_path"]
        try:
            raw,_=read_regular(p,root=Path(cfg("portable",PORTABLE)))
            if sha_bytes(raw)==r["prestate"] and stat.S_IMODE(os.lstat(p).st_mode)==r["mode"]: continue
            if sha_bytes(raw)!=r["post_sha256"] or stat.S_IMODE(os.lstat(p).st_mode)!=r["final_mode"]: ok=False; continue
            replace_existing(p,r["pre"],r["mode"])
        except Exception: ok=False
    return ok

def apply(contract: Path, authorization: Path, receipt: Path) -> dict[str,Any]:
    auth,ct=validate_authorization(authorization,contract,receipt); rows=prepared_rows();fault("after_full_preflight");touched=[];completed=[];dirs=[];terminal=False
    try:
        for i,r in enumerate(rows):
            touched.append(r)
            replace_existing(r["target_path"],r["post"],r["mode"])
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
    body={"transaction_id":auth["approval_text_sha256"][7:23],"state":state,"executor_sha256":executor_sha256(),"contract_digest":ct["contract_digest"],"authorization_sha256":sha_file(authorization),"target_binding_digest":cfg("expected",EXPECTED)["target_binding_digest"],"terminal_commit_reached":True,"mutation_performed":True,"mutation_count":1}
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
