from __future__ import annotations
import fcntl, hashlib, importlib.util, json, os, tempfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("repair_executor", ROOT / "candidate/frontmatter_route_repair_executor.py")
w = importlib.util.module_from_spec(spec); assert spec.loader; spec.loader.exec_module(w)
ex = w.BASE

class Fixture:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory(); self.root = Path(self.tmp.name).resolve()
        self.control = self.root / "control"; self.control.mkdir()
        self.lock = self.control / "transaction.lock"; self.lock.write_bytes(b"\n"); self.lock.chmod(0o600)
        self.source = self.root / "candidate"; self.source.write_text("new\n")
        self.target = self.root / "target"; self.target.write_text("old\n"); self.target.chmod(0o644)
        self.row = {"schema_version":"paishu-skill-health/frontmatter-route-repair-binding-v1",
                    "finding_id":w.FINDING_ID,"slice":w.SLICE,"source":str(self.source),"target":str(self.target),
                    "pre_sha256":"sha256:"+hashlib.sha256(self.target.read_bytes()).hexdigest(),
                    "post_sha256":"sha256:"+hashlib.sha256(self.source.read_bytes()).hexdigest(),
                    "target_mode":0o644,"mutation_authority":False,"approval_required":True}
        w.TEST_BINDING_OVERRIDE = self.row; w.install_binding()
        ex.CONTROL_ROOT = self.control; ex.LOCK_PATH = self.lock
    def close(self):
        w.TEST_BINDING_OVERRIDE = None; self.tmp.cleanup()
    def plan(self):
        value = ex.make_plan(w.SLICE); path = self.control / "plan.json"
        ex.write_new(path, json.dumps(value).encode(), 0o600); return value, path
    def auth(self, plan, plan_path, mode=0o600, mutate=None):
        path = self.control / "authorization.json"
        value = {"schema_version":ex.AUTH_SCHEMA,"approved":True,"approval_is_identity_authentication":False,
                 "platform_permission_verified":True,"plan_sha256":"sha256:"+ex.sha(plan_path.read_bytes()),
                 "plan_digest":plan["plan_digest"],"executor_sha256":plan["executor_sha256"],"slice":plan["slice"],
                 "source":plan["source"],"target":plan["target"],"pre_sha256":plan["pre_sha256"],"post_sha256":plan["post_sha256"]}
        if mutate: mutate(value)
        ex.write_new(path, json.dumps(value).encode(), mode); return path

def run(fn):
    f = Fixture()
    try: return bool(fn(f))
    finally: f.close()
def rejected(fn):
    try: fn(); return False
    except Exception: return True
def applied(f):
    p, pp = f.plan(); a = f.auth(p, pp); r = f.control / "receipt.json"; ex.apply(pp, a, r); return p, pp, a, r

def p01(f): p, pp = f.plan(); return ex.validate_plan_file(pp)[0]["target"] == str(f.target)
def p02(f): return ex.make_plan(w.SLICE)["approval_required"] is True
def p03(f): return applied(f)[0]["post_sha256"] == "sha256:"+ex.sha(f.target.read_bytes())
def p04(f): p, pp, a, r = applied(f); return ex.verify(pp, a, r)["ok"]
def p05(f):
    p, pp, a, r = applied(f); body=ex.read_receipt(r); body["state"]="APPLYING"
    with ex.locked(): ex.publish_receipt(r, body)
    return ex.recover(pp, a, r)["state"] == "APPLIED"
def p06(f):
    p, pp=f.plan(); a=f.auth(p,pp); r=f.control/"receipt.json"
    try:
        with mock.patch.object(ex,"_after_replace",side_effect=OSError("fault")): ex.apply(pp,a,r)
    except Exception: pass
    return ex.read_receipt(r)["state"] == "COMPENSATED" and f.target.read_text() == "old\n"
def n01(f): p,pp=f.plan(); f.target.write_text("drift"); return rejected(lambda:ex.validate_plan_file(pp))
def n02(f): p,pp=f.plan(); f.source.write_text("drift"); return rejected(lambda:ex.validate_plan_file(pp))
def n03(f): p,pp=f.plan(); return rejected(lambda:ex.apply(pp,f.control/"missing",f.control/"r"))
def n04(f): p,pp=f.plan(); a=f.auth(p,pp,mutate=lambda d:d.update(plan_digest="sha256:"+"0"*64)); return rejected(lambda:ex.apply(pp,a,f.control/"r"))
def n05(f): p,pp=f.plan(); a=f.auth(p,pp,0o644); return rejected(lambda:ex.apply(pp,a,f.control/"r"))
def n06(f): p,pp=f.plan(); a=f.auth(p,pp,mutate=lambda d:d.update(extra=True)); return rejected(lambda:ex.apply(pp,a,f.control/"r"))
def n07(f): p,pp=f.plan(); pp.write_text("{}"); pp.chmod(0o600); return rejected(lambda:ex.validate_plan_file(pp))
def n08(f): p,pp,a,r=applied(f); d=json.loads(r.read_text()); d["failure"]="tamper"; r.write_text(json.dumps(d)); r.chmod(0o600); return rejected(lambda:ex.verify(pp,a,r))
def a01(f):
    p,pp=f.plan(); a=f.auth(p,pp); r=f.control/"r"
    with mock.patch.object(ex,"_before_replace",side_effect=lambda:f.target.write_text("third")):
        return rejected(lambda:ex.apply(pp,a,r)) and f.target.read_text()=="third"
def a02(f): p,pp=f.plan(); real=f.target.with_name("real"); f.target.rename(real); f.target.symlink_to(real); return rejected(lambda:ex.validate_plan_file(pp))
def a03(f): p,pp=f.plan(); real=f.target.with_name("real"); f.target.rename(real); os.link(real,f.target); return rejected(lambda:ex.validate_plan_file(pp))
def a04(f):
    fd=os.open(f.lock,os.O_RDWR); fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
    try: return rejected(lambda:ex.locked().__enter__())
    finally: fcntl.flock(fd,fcntl.LOCK_UN); os.close(fd)
def a05(f):
    with ex.locked():
        f.lock.rename(f.lock.with_name("old-lock")); f.lock.write_bytes(b""); f.lock.chmod(0o600)
        return rejected(ex.assert_lock_identity)
def a06(f):
    path=f.control/"cas"
    with ex.locked():
        ex.atomic_control(path,{"a":1}); old,st=ex.read_file(path,0o600,f.control); expected={"sha256":ex.sha(old),"identity":ex.identity(st)}
        def swap(p,t): p.write_bytes(b'{"third":true}'); p.chmod(0o600)
        with mock.patch.object(ex,"_before_control_replace",side_effect=swap): blocked=rejected(lambda:ex.atomic_control(path,{"a":2},expected))
    return blocked and path.read_bytes()==b'{"third":true}'
def a07(f):
    path=f.control/"new"; third=b'{"third":true}'
    def occupy(p,t): p.write_bytes(third); p.chmod(0o600)
    with ex.locked(),mock.patch.object(ex,"_before_control_create_publish",side_effect=occupy): blocked=rejected(lambda:ex.atomic_control(path,{"ours":1}))
    return blocked and path.read_bytes()==third
def a08(f): p,pp,a,r=applied(f); a.write_text("{}"); a.chmod(0o600); return rejected(lambda:ex.apply(pp,a,r))
def a09(f): p,pp,a,r=applied(f); f.target.write_text("third"); return rejected(lambda:ex.recover(pp,a,r)) and rejected(lambda:ex.verify(pp,a,r))
def a10(f):
    p,pp=f.plan(); a=f.auth(p,pp); r=f.control/"r"
    try:
        with mock.patch.object(ex,"_after_replace",side_effect=OSError("fault")),mock.patch.object(ex,"verify_hash_mode",side_effect=OSError("verify")): ex.apply(pp,a,r)
    except Exception: pass
    return ex.read_receipt(r)["state"] == "COMPENSATION_BLOCKED"

SCENARIOS={"P01-fixed-binding-inspect":lambda:run(p01),"P02-plan-prepare":lambda:run(p02),"P03-fixture-apply":lambda:run(p03),"P04-fixture-verify":lambda:run(p04),"P05-recover-post":lambda:run(p05),"P06-compensation":lambda:run(p06),
"N01-prehash-drift":lambda:run(n01),"N02-candidate-drift":lambda:run(n02),"N03-auth-missing":lambda:run(n03),"N04-auth-binding":lambda:run(n04),"N05-auth-mode":lambda:run(n05),"N06-auth-extra-field":lambda:run(n06),"N07-plan-drift":lambda:run(n07),"N08-receipt-tamper":lambda:run(n08),
"A01-target-race":lambda:run(a01),"A02-symlink-target":lambda:run(a02),"A03-hardlink-target":lambda:run(a03),"A04-concurrent-lock":lambda:run(a04),"A05-lock-name-replacement":lambda:run(a05),"A06-control-cas-update":lambda:run(a06),"A07-control-cas-create":lambda:run(a07),"A08-idempotent-auth-recheck":lambda:run(a08),"A09-blocked-recover-drift":lambda:run(a09),"A10-compensation-postverify":lambda:run(a10)}
