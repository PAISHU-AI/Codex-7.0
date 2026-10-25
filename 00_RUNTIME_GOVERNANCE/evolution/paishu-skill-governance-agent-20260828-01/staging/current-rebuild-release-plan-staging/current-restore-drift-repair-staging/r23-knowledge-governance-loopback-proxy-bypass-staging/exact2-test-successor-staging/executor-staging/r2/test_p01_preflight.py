#!/usr/bin/env python3
import hashlib,importlib.util,json,shutil,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("r2_eval",R/"evaluate_r2.py");module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
with tempfile.TemporaryDirectory(prefix="r23-r2-p01-") as raw:
 root,control,sources,targets=module.setup(raw);contract=control/"contract.json";shutil.copy2(module.CONTRACT,contract);approval=control/"approval";auth,_=module.mk_r2(control,contract,approval);receipt=control/"receipt"
 module.E.validate_authorization(auth,contract,receipt)
 evidence={"schema_version":"paishu/r23-r2-p01-preflight-v1","validate_authorization":"PASS","approval_sha256":"sha256:"+hashlib.sha256(approval.read_bytes()).hexdigest(),"authorization_sha256":"sha256:"+hashlib.sha256(auth.read_bytes()).hexdigest(),"approval_mode":approval.stat().st_mode&0o777,"authorization_mode":auth.stat().st_mode&0o777,"normalized_repr_present":repr(module.E.CORE.load_bindings()[2]).encode() in approval.read_bytes(),"apply_executed":False,"mutation_performed":False}
 print(json.dumps(evidence,sort_keys=True,separators=(",", ":")))
