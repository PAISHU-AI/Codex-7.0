"""Two task-owned link contracts; no real npm, network or user environment."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

OUT = Path(__file__).resolve().parent
HELPER = OUT.parent / "candidate-final/superpowers-systematic-debugging/find-polluter.sh"
EXPECTED = "f341a76bfaaebdd05de46e03d1d2ae7579039ac0258e5369436a98ee96a4c0f1"
assert not HELPER.is_symlink()
assert hashlib.sha256(HELPER.read_bytes()).hexdigest() == EXPECTED
for name in ("PARENT-LINK-ACTUAL-RESULTS.json", "parent-existing.stdout", "parent-existing.stderr", "parent-created.stdout", "parent-created.stderr"):
    assert not (OUT / name).exists()

stub = """import json,os,sys
from pathlib import Path
with open(os.environ['TRACE_FILE'],'a',encoding='utf-8') as f:
    f.write(json.dumps(sys.argv[1:])+'\\n')
os.symlink(os.environ['LINK_TARGET'], 'linked')
"""
fixture = Path(tempfile.mkdtemp(prefix="paishu-root-parent-link-", dir="/private/tmp"))
os.chmod(fixture, 0o700)
results = []
try:
    for case in ("existing", "created"):
        zone = fixture / case
        cwd = zone / "work"
        outside = zone / "task-owned-outside-cwd"
        bin_dir = zone / "bin"
        for folder in (cwd, outside, bin_dir):
            folder.mkdir(parents=True, mode=0o700)
        (cwd / "example.test.ts").write_text("synthetic fixture, not executed\n")
        npm = bin_dir / "npm"
        npm.write_text("#!" + sys.executable + " -IB\n" + stub)
        npm.chmod(0o700)
        trace = zone / "trace.jsonl"
        if case == "existing":
            (cwd / "linked").symlink_to(outside, target_is_directory=True)
        env = {"PATH": str(bin_dir) + ":/usr/bin:/bin", "LC_ALL": "C", "TMPDIR": str(zone), "TRACE_FILE": str(trace), "LINK_TARGET": str(outside)}
        proc = subprocess.run(["/bin/bash", str(HELPER), "linked/marker", "*.test.ts"], cwd=cwd, env=env, capture_output=True, timeout=15)
        calls = [json.loads(line) for line in trace.read_text().splitlines()] if trace.exists() else []
        streams = {}
        for suffix, data in (("stdout", proc.stdout), ("stderr", proc.stderr)):
            path = OUT / ("parent-" + case + "." + suffix)
            with path.open("xb") as f:
                f.write(data)
            streams[suffix] = {"path": str(path), "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
        passed = proc.returncode == 3 and len(calls) == (0 if case == "existing" else 1) and (cwd / "linked").is_symlink() and list(outside.iterdir()) == [] and b"COMMANDS_OK" not in proc.stdout and b"symlink target or parent component" in proc.stderr
        results.append({"case": "parent-" + case, "returncode": proc.returncode, "stub_calls": calls, "task_owned_outside_unchanged": list(outside.iterdir()) == [], "link_preserved": (cwd / "linked").is_symlink(), "contract_pass": passed, "streams": streams})
finally:
    assert fixture.parent == Path("/private/tmp") and fixture.name.startswith("paishu-root-parent-link-")
    shutil.rmtree(fixture)
receipt = {"schema": "paishu/root-parent-link-contract-actual-v1", "helper_sha256": EXPECTED, "harness_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "cases": results, "fixture_path": str(fixture), "fixture_absent": not fixture.exists(), "real_npm_calls": 0, "user_environment_inherited": False, "timeout_per_case_seconds": 15, "prior_tests_rerun": 0, "global_or_production_acceptance": False}
with (OUT / "PARENT-LINK-ACTUAL-RESULTS.json").open("x") as f:
    json.dump(receipt, f, ensure_ascii=False, indent=2)
    f.write("\n")
assert len(results) == 2 and all(r["contract_pass"] for r in results)
print("2/2 parent-link contracts passed; task fixture removed")
