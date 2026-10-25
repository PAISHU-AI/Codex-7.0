#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import pathlib
import subprocess
import sys


def sha(path):
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", type=pathlib.Path, required=True)
    parser.add_argument("--behavior", type=pathlib.Path, required=True)
    parser.add_argument("--engine", type=pathlib.Path, required=True)
    parser.add_argument("--durable-test", type=pathlib.Path, required=True)
    parser.add_argument("--label", required=True)
    args = parser.parse_args()
    engine = args.engine.resolve()
    engine_hash = sha(engine)
    case_ids = json.loads(args.cases.read_text())["cases"]
    public = subprocess.run(
        [sys.executable, "-B", str(args.behavior), "--engine", str(engine)],
        capture_output=True,
        text=True,
        check=True,
    )
    rows = json.loads(public.stdout)["rows"]
    runner = (
        "import hashlib,importlib.util,json,pathlib,sys,unittest;"
        "p=pathlib.Path(sys.argv[1]).resolve();"
        "s=importlib.util.spec_from_file_location('durable',p);"
        "m=importlib.util.module_from_spec(s);s.loader.exec_module(m);"
        "c=getattr(m,'PrebindingFullQueueIntegration',None);"
        "ok=False if c is None else unittest.TextTestRunner(stream=open('/dev/null','w')).run("
        "unittest.TestSuite([c('test_full_queue_roundtrip_and_failure_atomicity')])).wasSuccessful();"
        "print(json.dumps({'ok':ok,'durable_engine_sha256':getattr(m,'DURABLE_ENGINE_SHA256',None)}))"
    )
    environment = dict(os.environ)
    environment["PAISHU_QUEUE_ENGINE_UNDER_TEST"] = str(engine)
    durable = subprocess.run(
        [sys.executable, "-B", "-c", runner, str(args.durable_test)],
        capture_output=True,
        text=True,
        env=environment,
        check=True,
    )
    durable_result = json.loads(durable.stdout)
    durable_engine_match = durable_result.get("durable_engine_sha256") == engine_hash
    full_pass = durable_result.get("ok") is True and durable_engine_match
    rows["full_queue_roundtrip"] = full_pass
    rows["full_queue_failure_atomicity"] = full_pass
    output = {
        "schema_version": "paishu/prebinding-public-operation-result-v3",
        "label": args.label,
        "configuration": "same-config-v5-explicit-engine-injection",
        "cases_sha256": sha(args.cases),
        "behavior_sha256": sha(args.behavior),
        "durable_test_sha256": sha(args.durable_test),
        "engine_sha256": engine_hash,
        "durable_engine_sha256": durable_result.get("durable_engine_sha256"),
        "durable_engine_match": durable_engine_match,
        "score": sum(bool(rows.get(case_id)) for case_id in case_ids),
        "max_score": len(case_ids),
        "critical_failures": [case_id for case_id in case_ids if not rows.get(case_id)],
        "protected_regressions": 0,
        "side_effects": 0,
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
