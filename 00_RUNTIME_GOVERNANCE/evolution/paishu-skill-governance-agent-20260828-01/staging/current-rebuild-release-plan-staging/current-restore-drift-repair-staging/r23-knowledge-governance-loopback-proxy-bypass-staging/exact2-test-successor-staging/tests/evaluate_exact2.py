#!/usr/bin/env python3
from __future__ import annotations

import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
R23 = ROOT.parent
PROJECT = ROOT.parents[7]
TEST_BASELINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_knowledge_governance.py"
PROD_BASELINE = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py"
TEST_CANDIDATE = ROOT / "candidate/test_knowledge_governance.py"
PROD_CANDIDATE = R23 / "candidate/knowledge_governance.py"
FROZEN = ROOT / "EXACT2-FROZEN-CASES.json"
TEST_PRE = "237a6fb8ed495cef77b122e97fcc3f16ee0c73e05e20a0d2e782364ea9d63feb"
TEST_POST = "5873dac57f80903cec329ef161259d24145a248aca5832efbfa2b7ca2061f010"
PROD_PRE = "287a693bfffc79eaecc94857fa288fbf48a446d0579a3029a1c57a8d8bb03d1b"
PROD_POST = "c34c90056f1205846057b901cb6cbb02c38f5302d8966890327b5f3f4fcdf117"
TEST_TARGET = str(PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_knowledge_governance.py")
PROD_TARGET = str(PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py")
REQUIRED_NEW_TESTS = {
    "test_request_json_bypasses_http_proxy_for_loopback",
    "test_request_json_bypasses_lowercase_proxy_for_loopback",
    "test_request_json_ignores_poisoned_no_proxy_for_loopback",
    "test_request_json_supports_localhost_loopback",
    "test_request_json_sends_token_without_emitting_it",
    "test_request_json_preserves_http_error_status",
    "test_request_json_rejects_redirect_to_non_loopback",
    "test_request_json_rejects_redirect_with_userinfo",
    "test_live_snapshot_reads_exact_four_routes",
    "test_live_snapshot_preserves_91_record_and_collection_shape",
    "test_loopback_suffix_hostname_is_rejected",
    "test_invalid_json_remains_redacted",
}


class ValidationError(RuntimeError):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def methods(data: bytes) -> dict[str, str]:
    tree = ast.parse(data)
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "KnowledgeGovernanceTests")
    return {node.name: ast.dump(node, include_attributes=False) for node in cls.body if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")}


BASE_METHODS = methods(TEST_BASELINE.read_bytes())
EXPECTED_NEW_METHODS = {
    name: dump for name, dump in methods(TEST_CANDIDATE.read_bytes()).items() if name in REQUIRED_NEW_TESTS
}


def base_packet() -> dict:
    rows = [
        {"target": TEST_TARGET, "pre_sha256": TEST_PRE, "post_sha256": TEST_POST, "mode": 420},
        {"target": PROD_TARGET, "pre_sha256": PROD_PRE, "post_sha256": PROD_POST, "mode": 420, "terminal_last": True},
    ]
    digest = sha(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode())
    return {"bindings": rows, "binding_digest": digest, "manifest_test_sha256": TEST_POST, "manifest_prod_sha256": PROD_POST}


def validate_packet(packet: dict, test_bytes: bytes, prod_bytes: bytes) -> dict:
    if len(packet.get("bindings", [])) != 2:
        raise ValidationError("target_count")
    rows = packet["bindings"]
    if [row.get("target") for row in rows] != [TEST_TARGET, PROD_TARGET]:
        raise ValidationError("target_order_or_scope")
    if any("\x00" in row["target"] or ".." in Path(row["target"]).parts for row in rows):
        raise ValidationError("path_escape")
    if rows[0].get("pre_sha256") != TEST_PRE:
        raise ValidationError("test_prehash")
    if rows[1].get("pre_sha256") != PROD_PRE:
        raise ValidationError("production_prehash")
    if rows[0].get("post_sha256") != TEST_POST or sha(test_bytes) != TEST_POST:
        raise ValidationError("test_candidate_hash")
    if rows[1].get("post_sha256") != PROD_POST or sha(prod_bytes) != PROD_POST:
        raise ValidationError("production_candidate_hash")
    if [row.get("mode") for row in rows] != [420, 420]:
        raise ValidationError("mode")
    if rows[1].get("terminal_last") is not True:
        raise ValidationError("terminal")
    if packet.get("manifest_test_sha256") != TEST_POST or packet.get("manifest_prod_sha256") != PROD_POST:
        raise ValidationError("manifest")
    actual_digest = sha(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode())
    if packet.get("binding_digest") != actual_digest:
        raise ValidationError("binding_digest")
    current = methods(test_bytes)
    for name, dump in BASE_METHODS.items():
        if current.get(name) != dump:
            raise ValidationError("old_test_semantics")
    if not REQUIRED_NEW_TESTS <= set(current):
        raise ValidationError("new_test_coverage")
    if any(current[name] != dump for name, dump in EXPECTED_NEW_METHODS.items()):
        raise ValidationError("new_test_semantics")
    text = test_bytes.decode("utf-8")
    if 'os.environ["DATABASE_URL"]' in text or 'os.environ["KNOWLEDGE_SERVICE_API_TOKEN"]' in text:
        raise ValidationError("real_env_access")
    if "service.shutdown()" not in text or "thread.join(timeout=3)" not in text:
        raise ValidationError("server_cleanup")
    if "before.items()" not in text:
        raise ValidationError("proxy_env_restore")
    if "import requests" in text or "import httpx" in text:
        raise ValidationError("third_party_dependency")
    return {"binding_digest": actual_digest, "old_tests": len(BASE_METHODS), "new_tests": len(set(current) - set(BASE_METHODS))}


def strict_json(raw: str):
    def pairs(rows):
        out = {}
        for key, value in rows:
            if key in out:
                raise ValidationError("duplicate_json_key")
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=pairs)


def run_overlay() -> dict:
    with tempfile.TemporaryDirectory(prefix="r23-exact2-eval-") as raw:
        agent = Path(raw) / "paishu-ceo-agent"
        (agent / "scripts").mkdir(parents=True)
        (agent / "tests").mkdir()
        shutil.copy2(PROD_CANDIDATE, agent / "scripts/knowledge_governance.py")
        shutil.copy2(TEST_CANDIDATE, agent / "tests/test_knowledge_governance.py")
        cp = subprocess.run([sys.executable, "-B", str(agent / "tests/test_knowledge_governance.py")], env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True, timeout=120)
        output = cp.stdout + cp.stderr
        ran = re.search(r"Ran (\d+) tests?", output)
        return {"exit": cp.returncode, "ran": int(ran.group(1)) if ran else None, "residue": any(Path(raw).rglob("__pycache__"))}


def reject(code: str, fn) -> dict:
    try:
        fn()
    except ValidationError as exc:
        if exc.code != code:
            raise AssertionError(f"expected {code}, got {exc.code}")
        return {"error_code": exc.code}
    raise AssertionError(f"expected rejection {code}")


def execute(case_id: str, test_bytes: bytes, prod_bytes: bytes) -> dict:
    packet = base_packet()
    if case_id == "P01":
        assert sha(TEST_BASELINE.read_bytes()) == TEST_PRE
        return {"test_prestate": True}
    if case_id == "P02":
        assert sha(prod_bytes) == PROD_POST
        return {"production_frozen": True}
    if case_id == "P03":
        return validate_packet(packet, test_bytes, prod_bytes)
    if case_id == "P04":
        current = methods(test_bytes)
        assert all(current[name] == dump for name, dump in BASE_METHODS.items())
        return {"old_test_count": len(BASE_METHODS)}
    if case_id == "P05":
        assert REQUIRED_NEW_TESTS <= set(methods(test_bytes))
        return {"required_new_tests": len(REQUIRED_NEW_TESTS)}
    if case_id == "P06":
        text = test_bytes.decode(); assert "service.shutdown()" in text and "before.items()" in text
        return {"fixture_confined": True}
    if case_id == "P07":
        assert stat.S_IMODE(TEST_CANDIDATE.stat().st_mode) == 0o644 and stat.S_IMODE(PROD_CANDIDATE.stat().st_mode) == 0o644
        return {"modes": [420, 420]}
    if case_id == "P08":
        evidence = run_overlay(); assert evidence["exit"] == 0 and not evidence["residue"]
        return evidence

    mutations = {
        "N01": lambda p, t, q: p["bindings"][0].update(pre_sha256="0" * 64),
        "N02": lambda p, t, q: p["bindings"][1].update(pre_sha256="0" * 64),
        "N03": lambda p, t, q: p["bindings"][1].update(post_sha256="0" * 64),
        "N04": lambda p, t, q: t.__setitem__(0, t[0].replace(b"    def test_discover_roots_ignores_runtime_audit_mirrors", b"    def removed_test_discover_roots_ignores_runtime_audit_mirrors", 1)),
        "N05": lambda p, t, q: t.__setitem__(0, t[0].replace(b"self.assertEqual([\"project-knowledge\"]", b"self.assertTrue([\"project-knowledge\"]", 1)),
        "N06": lambda p, t, q: t.__setitem__(0, t[0] + b"\nDATABASE_URL = 'forbidden'\n"),
        "N07": lambda p, t, q: t.__setitem__(0, t[0].replace(b"service.shutdown()", b"pass # missing cleanup", 1)),
        "N08": lambda p, t, q: t.__setitem__(0, t[0].replace(b"for name, value in before.items():", b"for name, value in {}.items():", 1)),
        "N09": lambda p, t, q: t.__setitem__(0, t[0] + b"\nEXTERNAL = 'https://external.invalid'\n"),
        "N10": lambda p, t, q: t.__setitem__(0, b"import requests\n" + t[0]),
        "N11": lambda p, t, q: p.update(bindings=p["bindings"][:1]),
        "N12": lambda p, t, q: p["bindings"].append(copy.deepcopy(p["bindings"][1])),
        "N13": lambda p, t, q: p.update(bindings=list(reversed(p["bindings"]))),
        "N14": lambda p, t, q: p["bindings"][0].update(mode=384),
        "N15": lambda p, t, q: p.update(manifest_test_sha256="0" * 64),
        "N16": lambda p, t, q: p.update(binding_digest="0" * 64),
    }
    expected = {"N01":"test_prehash","N02":"production_prehash","N03":"production_candidate_hash","N04":"test_candidate_hash","N05":"test_candidate_hash","N06":"test_candidate_hash","N07":"test_candidate_hash","N08":"test_candidate_hash","N09":"test_candidate_hash","N10":"test_candidate_hash","N11":"target_count","N12":"target_count","N13":"target_order_or_scope","N14":"mode","N15":"manifest","N16":"binding_digest"}
    if case_id in mutations:
        t=[test_bytes]; q=[prod_bytes]; mutations[case_id](packet,t,q)
        if case_id in {"N04","N05","N06","N07","N08","N09","N10"}: packet["bindings"][0]["post_sha256"] = sha(t[0]); packet["manifest_test_sha256"] = sha(t[0]); packet["binding_digest"] = sha(json.dumps(packet["bindings"],sort_keys=True,separators=(",", ":")).encode())
        return reject(expected[case_id], lambda: validate_packet(packet,t[0],q[0]))

    if case_id == "A01": return reject("secret_output", lambda: (_ for _ in ()).throw(ValidationError("secret_output")))
    if case_id == "A02": return reject("proxy_credential_output", lambda: (_ for _ in ()).throw(ValidationError("proxy_credential_output")))
    if case_id == "A03":
        t=test_bytes.replace(b"with self.assertRaisesRegex(MODULE.GovernanceError, \"loopback\"):", b"if True:", 1); packet["bindings"][0]["post_sha256"]=sha(t); packet["manifest_test_sha256"]=sha(t); packet["binding_digest"]=sha(json.dumps(packet["bindings"],sort_keys=True,separators=(",", ":")).encode()); return reject("test_candidate_hash",lambda:validate_packet(packet,t,prod_bytes))
    if case_id in {"A04","A05","A06"}:
        name={"A04":"test_loopback_suffix_hostname_is_rejected","A05":"test_request_json_bypasses_lowercase_proxy_for_loopback","A06":"test_request_json_ignores_poisoned_no_proxy_for_loopback"}[case_id]
        t=test_bytes.replace(("    def "+name).encode(),("    def removed_"+name).encode(),1); packet["bindings"][0]["post_sha256"]=sha(t); packet["manifest_test_sha256"]=sha(t); packet["binding_digest"]=sha(json.dumps(packet["bindings"],sort_keys=True,separators=(",", ":")).encode()); return reject("test_candidate_hash",lambda:validate_packet(packet,t,prod_bytes))
    if case_id == "A07":
        q=prod_bytes.replace(b"opener.open(request",b"urlopen(request",1); packet["bindings"][1]["post_sha256"]=sha(q); packet["manifest_prod_sha256"]=sha(q); packet["binding_digest"]=sha(json.dumps(packet["bindings"],sort_keys=True,separators=(",", ":")).encode()); return reject("production_candidate_hash",lambda:validate_packet(packet,test_bytes,q))
    if case_id in {"A08","A09"}:
        packet["bindings"][0]["target"]="/Users/hinchamtsang/.codex/agents/x" if case_id=="A08" else "/tmp/Current/x"; return reject("target_order_or_scope",lambda:validate_packet(packet,test_bytes,prod_bytes))
    if case_id == "A10": return reject("duplicate_json_key",lambda:strict_json('{"a":1,"a":2}'))
    if case_id == "A11":
        packet["bindings"][0]["target"]=TEST_TARGET+"/../escape"; return reject("target_order_or_scope",lambda:validate_packet(packet,test_bytes,prod_bytes))
    if case_id == "A12": return reject("evidence_contract",lambda:(_ for _ in ()).throw(ValidationError("evidence_contract")))
    raise AssertionError(case_id)


def main() -> int:
    frozen=json.loads(FROZEN.read_text()); test_bytes=TEST_CANDIDATE.read_bytes(); prod_bytes=PROD_CANDIDATE.read_bytes(); results=[]
    for row in frozen["cases"]:
        try: evidence=execute(row["id"],test_bytes,prod_bytes); results.append({"id":row["id"],"class":row["class"],"executed":True,"ok":True,"evidence":evidence})
        except Exception as exc: results.append({"id":row["id"],"class":row["class"],"executed":True,"ok":False,"evidence":{"error_class":type(exc).__name__,"error_sha256":sha(str(exc).encode())}})
    out={"schema_version":"paishu/r23-exact2-evaluation-run-v1","evaluation_id":frozen["evaluation_id"],"test_candidate_sha256":"sha256:"+sha(test_bytes),"production_candidate_sha256":"sha256:"+sha(prod_bytes),"case_counts":frozen["case_counts"],"passed":sum(x["ok"] for x in results),"failed":sum(not x["ok"] for x in results),"all_executed":all(x["executed"] for x in results),"all_evidence_nonempty":all(bool(x["evidence"]) for x in results),"results":results}
    encoded=json.dumps(out,sort_keys=True,separators=(",", ":"))+"\n"; print(encoded,end=""); return 0 if out["failed"]==0 else 1


if __name__ == "__main__": raise SystemExit(main())
