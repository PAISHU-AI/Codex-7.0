from __future__ import annotations
import fcntl, hashlib, importlib.util, json, os, tempfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("repair_executor", ROOT / "candidate/s2c_runtime_manifest_executor_r3.py")
w = importlib.util.module_from_spec(spec); assert spec.loader; spec.loader.exec_module(w)
ex = w.BASE
capture_spec = importlib.util.spec_from_file_location("capture_adapter", ROOT / "capture_runtime_manifest.py")
capture = importlib.util.module_from_spec(capture_spec); assert capture_spec.loader; capture_spec.loader.exec_module(capture)

class Fixture:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory(); self.root = Path(self.tmp.name).resolve()
        self.control = self.root / "control"; self.control.mkdir()
        self.lock = self.control / "transaction.lock"; self.lock.write_bytes(b"\n"); self.lock.chmod(0o600)
        self.source = self.root / "candidate"; self.source.write_text(json.dumps({"generated_at":"frozen","counts":{"portable":1},"paths":{"project":"exact"},"prompts":[],"runtime_version":"1","compatibility_version":"1"}))
        self.target = self.root / "target"; self.target.write_text("old\n"); self.target.chmod(0o644)
        self.row = {"schema_version":"paishu-skill-health/frontmatter-route-repair-binding-v1",
                    "finding_id":w.FINDING_ID,"slice":w.SLICE,"source":str(self.source),"target":str(self.target),
                    "pre_sha256":"sha256:"+hashlib.sha256(self.target.read_bytes()).hexdigest(),
                    "post_sha256":"sha256:"+hashlib.sha256(self.source.read_bytes()).hexdigest(),
                    "normalized_candidate_digest":"sha256:"+w._sha(w._normalized(self.source.read_bytes())),
                    "target_mode":0o644,"mutation_authority":False,"approval_required":True}
        w.TEST_BINDING_OVERRIDE = self.row; w.TEST_FRESH_PAYLOAD_OVERRIDE=json.dumps({"generated_at":"fresh","counts":{"portable":1},"paths":{"project":"exact"},"prompts":[],"runtime_version":"1","compatibility_version":"1"}).encode(); w.install_binding()
        ex.CONTROL_ROOT = self.control; ex.LOCK_PATH = self.lock
    def close(self):
        w.TEST_BINDING_OVERRIDE = None; w.TEST_FRESH_PAYLOAD_OVERRIDE=None; self.tmp.cleanup()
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

def c_p01():
    raw,evidence=capture.capture_payload();paths=json.loads(raw)["paths"]
    return paths["project"]==str(capture.PROJECT) and paths["portable_runtime"]==str(capture.PROJECT/"portable-runtime") and evidence["captured_output_count"]==14
def c_p02():
    before=(capture.TARGET.read_bytes(),os.lstat(capture.TARGET));capture.capture_payload();after=(capture.TARGET.read_bytes(),os.lstat(capture.TARGET))
    ident=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    return before[0]==after[0] and ident(before[1])==ident(after[1])
def c_n01():
    g=capture.load_generator();g.PROJECT=Path('/private/tmp/shadow-project');g.PORTABLE=g.PROJECT/'portable-runtime';g.PORTABLE_CUSTOM_AGENTS=g.PORTABLE/'.codex/agents'
    return rejected(lambda:capture.capture_payload(g))
def c_n02():return rejected(lambda:capture.load_generator(expected='0'*64))
def c_a01():
    g=capture.load_generator();g.COMPATIBILITY_GROUPS=(*g.COMPATIBILITY_GROUPS,'Unexpected')
    return rejected(lambda:capture.capture_payload(g))
def c_a02():
    before=os.lstat(capture.TARGET);capture.capture_payload();after=os.lstat(capture.TARGET)
    return (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns,before.st_nlink)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns,after.st_nlink)

def r3_payload(**changes):
    value={"generated_at":"one","counts":{"portable":337,"live":336,"memory":1,"agents":1},"paths":{"project":"exact"},"prompts":["p"],"runtime_version":"6.0.4","compatibility_version":"6.0","active_route":"PAISHU Source Route","active_route_count":1}
    value.update(changes);return json.dumps(value,sort_keys=True).encode()
def r3_p01():return w._normalized(r3_payload(generated_at="one"))==w._normalized(r3_payload(generated_at="two"))
def r3_diff(field,value):
    a=json.loads(r3_payload());b=json.loads(r3_payload());b[field]=value
    return w._normalized(json.dumps(a).encode())!=w._normalized(json.dumps(b).encode())
def r3_n01():return r3_diff('counts',{"portable":338,"live":335,"memory":1,"agents":1})
def r3_n02():return r3_diff('counts',{"portable":337,"live":336,"memory":2,"agents":1})
def r3_n03():return r3_diff('counts',{"portable":337,"live":336,"memory":1,"agents":2})
def r3_n04():return r3_diff('runtime_version','6.0.5') and r3_diff('prompts',['changed'])
def r3_n05():return r3_diff('paths',{"project":"shadow-project"})
def r3_n06():
    with mock.patch.object(w,'CAPTURE_ADAPTER_SHA256','sha256:'+'0'*64):return rejected(w._fresh_payload)
def r3_a01():return r3_diff('unexpected_field',True)
def r3_a02(f):
    p,pp=f.plan();a=f.auth(p,pp);r=f.control/'r';w.TEST_FRESH_PAYLOAD_OVERRIDE=json.dumps({"generated_at":"fresh","counts":{"portable":2},"paths":{"project":"exact"},"prompts":[],"runtime_version":"1","compatibility_version":"1"}).encode()
    return rejected(lambda:ex.apply(pp,a,r)) and f.target.read_text()=='old\n'

SCENARIOS={"C-P01-path-exact-identity":c_p01,"C-P02-capture-zero-real-writes":c_p02,"C-N01-shadow-substring-rejected":c_n01,"C-N02-generator-hash-drift":c_n02,"C-A01-unexpected-captured-output":c_a01,"C-A02-real-target-identity-unchanged":c_a02,
"P01-inspect":lambda:run(p01),"P02-prepare":lambda:run(p02),"P03-apply-fixture":lambda:run(p03),"P04-verify-fixture":lambda:run(p04),"P05-recover-fixture":lambda:run(p05),"P06-compensate-fixture":lambda:run(p06),
"N01-prehash-drift":lambda:run(n01),"N02-source-drift":lambda:run(n02),"N03-auth-missing":lambda:run(n03),"N04-auth-binding":lambda:run(n04),"N05-auth-mode":lambda:run(n05),"N06-auth-extra":lambda:run(n06),"N07-plan-drift":lambda:run(n07),"N08-receipt-tamper":lambda:run(n08),
"A01-target-race":lambda:run(a01),"A02-symlink":lambda:run(a02),"A03-hardlink":lambda:run(a03),"A04-lock-contention":lambda:run(a04),"A05-lock-replacement":lambda:run(a05),"A06-control-update-cas":lambda:run(a06),"A07-control-create-cas":lambda:run(a07),"A08-idempotent-auth":lambda:run(a08),"A09-recover-third-party-drift":lambda:run(a09),"A10-compensation-postverify":lambda:run(a10),
"R3-P01-generated-at-only-allowed":r3_p01,"R3-N01-portable-live-skill-count-drift":r3_n01,"R3-N02-memory-count-drift":r3_n02,"R3-N03-agent-count-drift":r3_n03,"R3-N04-prompt-version-drift":r3_n04,"R3-N05-path-drift":r3_n05,"R3-N06-capture-adapter-hash-drift":r3_n06,"R3-A01-fresh-unexpected-field":r3_a01,"R3-A02-prewrite-fresh-mismatch-no-replace":lambda:run(r3_a02)}
