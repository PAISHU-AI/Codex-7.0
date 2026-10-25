#!/usr/bin/env python3
"""R1 coherence-fixed one-time exact1 Live successor executor."""
from __future__ import annotations
import hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/"exact1_live_successor_executor.py";OLD_SHA="sha256:cc64badf8d694ea9c7f927b11f18f26f77e94015bf7d34322057239bceac13a9"
if "sha256:"+hashlib.sha256(OLD.read_bytes()).hexdigest()!=OLD_SHA:raise RuntimeError("old_executor_lineage_drift")
spec=importlib.util.spec_from_file_location("live_successor_r1_engine",OLD);E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)
E.CONTROL=HERE
E.EXPECTED={**E.EXPECTED,"authorization_schema_sha256":"sha256:e365192a6b8331cad14e4e8eb524fed00f03dae858bbeac18d8950a0fada90a2","receipt_schema_sha256":"sha256:c83339ab0fc076a6b6883f3171875ae414e07927ee1c101286466e020f2e239d"}
def executor_sha256():return "sha256:"+hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
E.executor_sha256=executor_sha256
PromoterError=E.PromoterError;AUTH_SCHEMA=E.AUTH_SCHEMA;RECEIPT_SCHEMA=E.RECEIPT_SCHEMA;CONTRACT_SCHEMA=E.CONTRACT_SCHEMA;EXPECTED=E.EXPECTED;ENGINE_SHA=E.ENGINE_SHA;B=E.B;TEST=None
def configure_for_test(value):
 global TEST;value={**value,"control":value.get("control",HERE),"expected":value.get("expected",E.EXPECTED)};E.configure_for_test(value);TEST=E.TEST
def reset_test():
 global TEST;E.reset_test();TEST=None
def canonical(value):return E.canonical(value)
def sha_bytes(value):return E.sha_bytes(value)
def inspect():return E.inspect()
def validate_authorization(auth_path,contract_path,receipt_path):return E.validate_authorization(Path(auth_path),Path(contract_path),Path(receipt_path))
def apply(contract,authorization,receipt):return E.apply(Path(contract),Path(authorization),Path(receipt))
def disposition(command,result):return E.disposition(command,result)
def main():
 import argparse
 p=argparse.ArgumentParser();subs=p.add_subparsers(dest="cmd",required=True);subs.add_parser("inspect");a=subs.add_parser("apply");a.add_argument("--contract",required=True);a.add_argument("--authorization",required=True);a.add_argument("--receipt",required=True);n=p.parse_args()
 try:out=inspect() if n.cmd=="inspect" else apply(n.contract,n.authorization,n.receipt)
 except Exception as x:print(json.dumps({"ok":False,"error":str(x)},sort_keys=True));return 2
 print(json.dumps(out,sort_keys=True,indent=2));return disposition(n.cmd,out)
if __name__=="__main__":raise SystemExit(main())
