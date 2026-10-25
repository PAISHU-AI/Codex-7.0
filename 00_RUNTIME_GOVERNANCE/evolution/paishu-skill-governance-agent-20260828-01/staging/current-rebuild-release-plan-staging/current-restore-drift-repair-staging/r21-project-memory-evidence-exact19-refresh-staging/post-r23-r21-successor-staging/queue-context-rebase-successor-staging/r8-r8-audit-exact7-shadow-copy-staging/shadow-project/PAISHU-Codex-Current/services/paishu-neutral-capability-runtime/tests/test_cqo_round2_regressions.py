from __future__ import annotations

import time
import unittest

from common import FIXED_NOW, request, trusted_context
from neutral_runtime.adapters import InMemoryAuthorityAdapter, InMemoryIdentityAdapter, InMemoryTelemetrySink, RetryableAdapterError
from neutral_runtime.contracts import ContractError, validate_response
from neutral_runtime.engine import NeutralRuntime


def identity(): return InMemoryIdentityAdapter({"local-trust-anchor":"r2"})


class CQORound2Tests(unittest.TestCase):
    def test_system_input_requires_classification_before_model(self):
        class Capture:
            enabled=True; attempt_count=0
            def generate(self,payload,call_context=None): self.attempt_count+=1; return {}
        model=Capture(); runtime=NeutralRuntime(now=lambda:FIXED_NOW,identity_adapter=identity(),model_adapter=model)
        payload=request(capability_id="CAP-022",operation="verify",input_data={"question":"q","system_input":"raw","classifications":{"question":"internal"}})
        self.assertEqual(runtime.handle(payload)["status"],"blocked"); self.assertEqual(model.attempt_count,0)

    def test_telemetry_metadata_requires_classification_and_timeout_quarantines(self):
        class Slow(InMemoryTelemetrySink):
            def emit_batch(self,events): time.sleep(.05); return super().emit_batch(events)
        sink=Slow(); authority=InMemoryAuthorityAdapter({"authority-local-1"},{"consent-1"})
        runtime=NeutralRuntime(now=lambda:FIXED_NOW,identity_adapter=identity(),authority_adapter=authority,telemetry_adapter=sink,adapter_timeout_ms=2)
        payload=request(capability_id="CAP-037",operation="apply",input_data={"event_type":"interaction","purpose":"quality","attributes":{"note":"x"},"classifications":{"note":"internal"}})
        blocked=runtime.handle(payload,trusted_context=trusted_context(payload,"consent-1")); self.assertEqual(blocked["status"],"blocked"); self.assertEqual(sink.attempt_count,0)
        payload["request_id"]="telemetry-timeout"; payload["input"]["classifications"].update({"event_type":"internal","purpose":"internal"})
        started=time.perf_counter(); response=runtime.handle(payload,trusted_context=trusted_context(payload,"consent-1"))
        self.assertLess(time.perf_counter()-started,.03); self.assertEqual(response["status"],"failed")
        time.sleep(.08); self.assertEqual(runtime.quarantine_snapshot()[0]["status"],"late_result_rejected")

    def test_response_state_and_next_action_are_closed(self):
        base={"request_id":"r","capability_id":"CAP-001","status":"complete","state":"complete","outputs":{},"findings":[],"receipts":[],"errors":[],"residual_risk":[],"next_safe_action":None}
        self.assertEqual(validate_response(base),base)
        for field,value in (("state","bogus"),("next_safe_action",7)):
            bad=dict(base); bad[field]=value
            with self.assertRaises(ContractError): validate_response(bad)

    def test_retryable_error_retries_bounded_with_same_id_and_single_accounting(self):
        attempts=[]; backoffs=[]
        class Flaky:
            enabled=True; attempt_count=0
            def generate(self,payload,call_context=None):
                self.attempt_count+=1; attempts.append(payload["request_id"])
                if self.attempt_count==1: raise RetryableAdapterError("transient")
                return {"status":"complete","content":"ok","usage":{"input_units":1,"output_units":1,"estimated_cost":0},"cached":False,"provider_ref":"offline","policy_receipt":"sha256:ok"}
        model=Flaky(); runtime=NeutralRuntime(now=lambda:FIXED_NOW,identity_adapter=identity(),model_adapter=model,retry_max_attempts=2,retry_backoff_hook=backoffs.append)
        payload=request(capability_id="CAP-022",operation="verify",input_data={"question":"q","classifications":{"question":"internal"}})
        response=runtime.handle(payload)
        self.assertEqual(response["status"],"complete"); self.assertEqual(attempts,[payload["request_id"]]*2); self.assertEqual(backoffs,[10]); self.assertEqual(runtime.budgets.snapshot("subject-a","tenant-a")["global"]["request_count"],1)

    def test_nonretryable_runtime_error_and_timeout_are_not_retried(self):
        class Crash:
            enabled=True; attempt_count=0
            def generate(self,payload,call_context=None): self.attempt_count+=1; raise RuntimeError("no")
        model=Crash(); runtime=NeutralRuntime(now=lambda:FIXED_NOW,identity_adapter=identity(),model_adapter=model,retry_max_attempts=3)
        payload=request(capability_id="CAP-022",operation="verify",input_data={"question":"q","classifications":{"question":"internal"}})
        self.assertEqual(runtime.handle(payload)["status"],"failed"); self.assertEqual(model.attempt_count,1)

if __name__=="__main__": unittest.main()
