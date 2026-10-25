from __future__ import annotations

import hashlib
import inspect
import math
import threading
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
from copy import deepcopy

from .adapters import AdapterRegistry, RetryableAdapterError
from .audit import AuditJournal
from .contracts import ContractError, safe_error, stable_hash, validate_request, validate_response
from .controls import CircuitBreaker, IdempotencyCoordinator, RateLimiter
from .security import AuthorizationEngine, EgressGate, IdentityError, IdentityVerifier
from .services import BudgetLedger, SafeCache


class NeutralRuntime:
    def __init__(self, now=None, identity_adapter=None, authority_adapter=None, object_store_adapter=None, model_adapter=None, telemetry_adapter=None, relay_adapter=None, budget_limits=None, cache_enabled=False, adapter_timeout_ms=1000, idempotency_wait_ms=5000, rate_limits=None, circuit_failure_threshold=3, circuit_reset_seconds=30, retry_max_attempts=2, retry_backoff_hook=None, retry_backoff_policy=None):
        self.now = now or (lambda: int(time.time()))
        self.adapters = AdapterRegistry(identity=identity_adapter, authority=authority_adapter, object_store=object_store_adapter, model=model_adapter, telemetry=telemetry_adapter, relay=relay_adapter)
        self.identity = IdentityVerifier(self.adapters.get("identity"))
        self.authorization = AuthorizationEngine()
        self.egress = EgressGate()
        self.budgets = BudgetLedger(budget_limits)
        self.cache = SafeCache(enabled=cache_enabled)
        if not isinstance(adapter_timeout_ms, int) or adapter_timeout_ms <= 0 or not isinstance(idempotency_wait_ms, int) or idempotency_wait_ms <= 0:
            raise ValueError("timeouts must be positive integers")
        self.adapter_timeout_ms = adapter_timeout_ms
        self.idempotency_wait_ms = idempotency_wait_ms
        self.audit = AuditJournal(now=self.now)
        self.idempotency = IdempotencyCoordinator()
        self.rate_limiter = RateLimiter(self.now, rate_limits)
        self.circuits = CircuitBreaker(self.now, circuit_failure_threshold, circuit_reset_seconds)
        self._quarantine: list[dict] = []
        self._quarantine_lock = threading.Lock()
        if not isinstance(retry_max_attempts,int) or retry_max_attempts<1 or retry_max_attempts>3: raise ValueError("retry_max_attempts must be 1..3")
        if retry_backoff_policy is not None and not callable(retry_backoff_policy):
            raise ValueError("retry_backoff_policy must be callable")
        self.retry_max_attempts=retry_max_attempts
        self.retry_backoff_hook=retry_backoff_hook or (lambda delay_ms: None)
        self.retry_backoff_policy=retry_backoff_policy or self._default_retry_backoff_policy
        if retry_backoff_policy is not None:
            self._validate_retry_delay(retry_backoff_policy(1, 10, 100), 100)

    def adapter_attempts(self): return self.adapters.attempts()
    def idempotency_snapshot(self, request_id): return self.idempotency.snapshot(request_id)
    def circuit_snapshot(self, adapter, tenant_id): return self.circuits.snapshot(adapter, tenant_id)
    def quarantine_snapshot(self):
        with self._quarantine_lock: return deepcopy(self._quarantine)

    def handle(self, incoming: dict, trusted_context: dict | None = None) -> dict:
        try:
            request = validate_request(deepcopy(incoming))
        except (ContractError, TypeError, ValueError) as exc:
            return self._failure(incoming, "INVALID_REQUEST", "validation", str(exc), "failed")
        input_hash = stable_hash({"request": request, "trusted_context_hash": stable_hash(trusted_context or {})})
        disposition, replay = self.idempotency.begin(request["request_id"], input_hash, self.idempotency_wait_ms / 1000)
        if disposition == "replay": return replay
        if disposition == "conflict": return self._failure(request, "IDEMPOTENCY_CONFLICT", "conflict", "request_id is bound to different inputs", "blocked")
        if disposition == "wait_timeout": return self._failure(request, "IDEMPOTENCY_WAIT_TIMEOUT", "timeout", "in-flight request did not settle", "failed")
        try:
            response = validate_response(self._handle_owned(request, trusted_context))
        except Exception:
            response = validate_response(self._failure(request, "INTERNAL_ERROR", "internal", "request failed safely", "failed"))
        self.idempotency.complete(request["request_id"], response)
        return response

    def _handle_owned(self, request, trusted_context):
        if not self.adapters.enabled("identity"):
            return self._failure(request, "IDENTITY_ADAPTER_DISABLED", "adapter", "trusted identity adapter is disabled", "manual_check")
        try:
            principal = self.identity.verify(request["principal"], request["tenant_id"], int(self.now()))
        except (IdentityError, TypeError, ValueError):
            return self._failure(request, "IDENTITY_REJECTED", "authorization", "principal verification failed", "blocked")
        authority = None
        if request["operation"] in {"apply", "recover"}:
            if not trusted_context or not self.adapters.enabled("authority"):
                return self._failure(request, "TRUSTED_AUTHORITY_REQUIRED", "permission", "trusted host authority is required", "waiting_approval")
            try:
                authority = self.adapters.get("authority").verify_authority(trusted_context, request, int(self.now()))
            except Exception:
                return self._failure(request, "TRUSTED_AUTHORITY_REJECTED", "permission", "trusted host authority verification failed", "blocked")
        if self.authorization.decide(principal, request, authority) != "allow":
            return self._failure(request, "AUTHORIZATION_NOT_GRANTED", "authorization", "authorization denied", "blocked")
        if request["capability_id"] == "CAP-022": response = self._contextual_assistance(request, principal)
        elif request["capability_id"] == "CAP-037": response = self._telemetry(request, principal, authority)
        elif request["capability_id"] in {"CAP-021", "CAP-038"}: response = self._adapter_capability(request)
        else: response = self._workflow_response(request)
        response["receipts"].append(self.audit.record(request_id=request["request_id"], tenant_id=request["tenant_id"], principal_ref=principal["subject_id"], capability_id=request["capability_id"], operation=request["operation"], decision=response["status"], target={"scope":request["scope"],"authorization":request["authorization"]}, result=response, error_code=response["errors"][0]["code"] if response["errors"] else None))
        return response

    def _contextual_assistance(self, request, principal):
        data = request["input"]
        for ref in data.get("grounding_refs", []):
            if not isinstance(ref, dict) or ref.get("tenant_id") != request["tenant_id"]:
                return self._response(request,"blocked","blocked",errors=[safe_error("GROUNDING_ACCESS_DENIED","authorization","grounding reference denied")])
        if not self.adapters.enabled("model"):
            return self._response(request,"manual_check","manual_check",errors=[safe_error("ADAPTER_DISABLED","adapter","model adapter is disabled")])
        question = data.get("question")
        if not isinstance(question, str) or not question:
            return self._response(request,"waiting_input","assessed",errors=[safe_error("QUESTION_REQUIRED","validation","question is required")])
        classes = data.get("classifications")
        if not isinstance(classes, dict):
            return self._response(request,"blocked","blocked",errors=[safe_error("CLASSIFICATION_REQUIRED","policy","egress classification is required")])
        outbound={"question":question}
        if "system_input" in data: outbound["system_input"]=data["system_input"]
        if "model_class" in classes: outbound["model_class"]=data.get("model_class","offline-deterministic")
        if "locale" in classes: outbound["locale"]=data.get("locale","en")
        if set(classes)!=set(outbound): return self._response(request,"blocked","blocked",errors=[safe_error("CLASSIFICATION_REQUIRED","policy","all egress fields require exact classification")])
        egress = self.egress.process(outbound, classes)
        if egress.action in {"block","manual_check"}:
            return self._response(request,"blocked","blocked",errors=[safe_error("EGRESS_NOT_ALLOWED","policy","egress policy blocked request")],receipts=[egress.receipt])
        material={"model_class":data.get("model_class","offline-deterministic"),"system_input":egress.payload.get("system_input","bounded contextual assistance"),"user_input":egress.payload["question"],"locale":data.get("locale","en"),"policy_version":data.get("policy_version","1")}
        eligible=egress.action=="allow" and data.get("cache_policy","bypass")=="eligible"
        cached=self.cache.get(request["tenant_id"],material,eligible)
        if cached is not None:
            self.budgets.record_cache_hit(principal["subject_id"],request["tenant_id"])
            return self._response(request,"complete","complete",outputs=cached["outputs"],receipts=[egress.receipt,{"cache_status":"hit"}])
        if not self.rate_limiter.acquire(principal["subject_id"],request["tenant_id"],request["capability_id"]):
            return self._response(request,"blocked","blocked",errors=[safe_error("RATE_LIMITED","policy","rate limit exceeded before adapter invocation")])
        if not self.circuits.allow("model",request["tenant_id"]):
            return self._response(request,"blocked","blocked",errors=[safe_error("CIRCUIT_OPEN","adapter","model circuit is open")])
        try:
            reservation=self.budgets.reserve(principal["subject_id"],request["tenant_id"],{"input_units":len(str(egress.payload)),"output_units":data.get("max_output_units",256),"estimated_cost":0})
        except ValueError:
            return self._response(request,"blocked","blocked",errors=[safe_error("BUDGET_REJECTED","policy","budget rejected request")])
        model_request={
            "request_id":request["request_id"],
            "tenant_id":request["tenant_id"],
            "pseudonymous_subject_ref":self._pseudonymous_ref(principal["subject_id"]),
            "feature_id":"contextual-assistance",
            "model_class_ref":self._pseudonymous_ref(material["model_class"]),
            "system_input":material["system_input"],
            "user_input":material["user_input"],
            "locale_ref":self._pseudonymous_ref(material["locale"]),
            "data_classification":"redacted" if egress.action=="redact" else "internal",
            "cache_policy":"eligible" if eligible else "bypass",
            "budget_context":{"reservation_ref":stable_hash(reservation)},
        }
        model_request["field_classifications"]={
            "request_id":"internal",
            "tenant_id":"internal",
            "pseudonymous_subject_ref":"pseudonymized_personal",
            "feature_id":"internal",
            "model_class_ref":"pseudonymized_internal",
            "system_input":"redacted" if egress.action=="redact" else "internal",
            "user_input":"redacted" if egress.action=="redact" else "internal",
            "locale_ref":"pseudonymized_internal",
            "data_classification":"internal",
            "cache_policy":"internal",
            "budget_context":"internal",
        }
        outcome,result=self._invoke("model",self.adapters.get("model").generate,model_request,request["request_id"])
        if outcome != "complete":
            self.budgets.cancel(reservation); self.circuits.failure("model",request["tenant_id"])
            return self._response(request,"failed","failed",errors=[safe_error("MODEL_ADAPTER_TIMEOUT" if outcome=="timeout" else "MODEL_ADAPTER_FAILURE","timeout" if outcome=="timeout" else "adapter","model adapter failed safely")])
        try:
            self._validate_model_result(result); self.budgets.reconcile(reservation,result["usage"])
        except (TypeError,ValueError,KeyError):
            self.budgets.cancel(reservation); self.circuits.failure("model",request["tenant_id"])
            return self._response(request,"failed","failed",errors=[safe_error("ADAPTER_OUTPUT_INVALID","adapter","model adapter output rejected")])
        self.circuits.success("model",request["tenant_id"])
        response=self._response(request,"complete","complete",outputs={"content":result["content"],"grounding_refs":data.get("grounding_refs",[]),"locale":data.get("locale","en")},receipts=[egress.receipt,{"policy_receipt":result["policy_receipt"],"usage":result["usage"]}])
        self.cache.put(request["tenant_id"],material,{"outputs":response["outputs"]},eligible)
        return response

    def _telemetry(self, request, principal, authority):
        if authority is None or not self.adapters.get("authority").verify_consent(authority,principal,request["input"].get("purpose","")):
            return self._response(request,"blocked","blocked",errors=[safe_error("CONSENT_RECEIPT_REQUIRED","authorization","verified consent receipt required")])
        if not self.adapters.enabled("telemetry"):
            return self._response(request,"manual_check","manual_check",errors=[safe_error("ADAPTER_DISABLED","adapter","telemetry adapter is disabled")])
        data=request["input"]; attrs=data.get("attributes"); classes=data.get("classifications")
        if not isinstance(attrs,dict) or not isinstance(classes,dict):
            return self._response(request,"blocked","blocked",errors=[safe_error("CLASSIFICATION_REQUIRED","policy","telemetry classification required")])
        outbound={"event_type":data.get("event_type"),"purpose":data.get("purpose"),**attrs}
        if set(classes)!=set(outbound): return self._response(request,"blocked","blocked",errors=[safe_error("CLASSIFICATION_REQUIRED","policy","all telemetry egress fields require exact classification")])
        egress=self.egress.process(outbound,classes)
        if egress.action in {"block","manual_check"}: return self._response(request,"blocked","blocked",errors=[safe_error("EGRESS_NOT_ALLOWED","policy","telemetry egress blocked")])
        if not self.rate_limiter.acquire(principal["subject_id"],request["tenant_id"],request["capability_id"]): return self._response(request,"blocked","blocked",errors=[safe_error("RATE_LIMITED","policy","telemetry rate limited")])
        reservation=self.budgets.reserve(principal["subject_id"],request["tenant_id"],{"input_units":len(str(egress.payload)),"output_units":0,"estimated_cost":0})
        event={"event_id":stable_hash({"request":request["request_id"],"attributes":egress.payload}),"occurred_at":int(self.now()),"tenant_id":request["tenant_id"],"pseudonymous_subject_ref":stable_hash(principal["subject_id"]),"event_type":egress.payload.pop("event_type"),"purpose":egress.payload.pop("purpose"),"attributes":egress.payload,"schema_version":"1","consent_state":"verified_opt_in"}
        if not self.circuits.allow("telemetry",request["tenant_id"]): self.budgets.cancel(reservation); return self._response(request,"blocked","blocked",errors=[safe_error("CIRCUIT_OPEN","adapter","telemetry circuit is open")])
        outcome,result=self._invoke("telemetry",self.adapters.get("telemetry").emit_batch,[event],request["request_id"])
        try:
            if outcome!="complete" or not isinstance(result,dict) or result.get("status")!="complete": raise ValueError()
            self.budgets.reconcile(reservation,{"input_units":len(str(egress.payload)),"output_units":0,"estimated_cost":0})
        except Exception:
            self.budgets.cancel(reservation); self.circuits.failure("telemetry",request["tenant_id"]); return self._response(request,"failed","failed",errors=[safe_error("TELEMETRY_ADAPTER_TIMEOUT" if outcome=="timeout" else "TELEMETRY_ADAPTER_FAILURE","adapter","telemetry adapter failed safely")])
        self.circuits.success("telemetry",request["tenant_id"])
        return self._response(request,"complete","complete",outputs={"accepted":True},receipts=[egress.receipt])

    def emit_telemetry(self,*args,**kwargs): return {"status":"blocked","receipt":{"code":"DIRECT_TELEMETRY_ENTRY_FORBIDDEN","durable":False}}

    def _invoke(self,adapter_name,callable_,payload,request_id):
        total_deadline=time.monotonic()+self.adapter_timeout_ms/1000
        cancel=threading.Event(); context={"deadline_monotonic":total_deadline,"cancellation_event":cancel,"request_id":request_id}
        def call():
            try:
                return callable_(payload,call_context=context) if "call_context" in inspect.signature(callable_).parameters else callable_(payload)
            except Exception as exc: return exc
        for attempt in range(1,self.retry_max_attempts+1):
            remaining_seconds=total_deadline-time.monotonic()
            if remaining_seconds<=0:
                cancel.set(); return "timeout",None
            executor=ThreadPoolExecutor(max_workers=1,thread_name_prefix="neutral-adapter-isolate"); future=executor.submit(call)
            try: result=future.result(timeout=remaining_seconds)
            except FutureTimeoutError:
                cancel.set(); record={"request_id":request_id,"adapter":adapter_name,"status":"timed_out_quarantined"}
                with self._quarantine_lock: self._quarantine.append(record)
                def late_done(_):
                    with self._quarantine_lock: record["status"]="late_result_rejected"
                future.add_done_callback(late_done); executor.shutdown(wait=False,cancel_futures=True); return "timeout",None
            executor.shutdown(wait=True)
            if isinstance(result,RetryableAdapterError) and attempt<self.retry_max_attempts and time.monotonic()<total_deadline:
                base_delay_ms=10*(2**(attempt-1))
                remaining_ms=max(0.0,(total_deadline-time.monotonic())*1000)
                if remaining_ms<=0:
                    cancel.set(); return "timeout",None
                delay_ms=self._validate_retry_delay(self.retry_backoff_policy(attempt,base_delay_ms,remaining_ms),remaining_ms)
                self.retry_backoff_hook(delay_ms)
                time.sleep(delay_ms/1000)
                if time.monotonic()>=total_deadline:
                    cancel.set(); return "timeout",None
                continue
            return ("failed",None) if isinstance(result,Exception) else ("complete",result)
        return "failed",None

    @staticmethod
    def _default_retry_backoff_policy(attempt,base_delay_ms,remaining_ms):
        return min(float(base_delay_ms),float(remaining_ms))

    @staticmethod
    def _pseudonymous_ref(value):
        if not isinstance(value,str) or not value:
            raise ValueError("pseudonymous adapter fields must be nonempty strings")
        return "sha256:"+hashlib.sha256(value.encode("utf-8")).hexdigest()

    @staticmethod
    def _validate_retry_delay(delay_ms,remaining_ms):
        if isinstance(delay_ms,bool) or not isinstance(delay_ms,(int,float)) or not math.isfinite(delay_ms):
            raise ValueError("retry backoff delay must be a finite number")
        if delay_ms<=0 or delay_ms>remaining_ms:
            raise ValueError("retry backoff delay must be positive and within the remaining deadline")
        return float(delay_ms)

    @staticmethod
    def _validate_model_result(result):
        required={"status","content","usage","cached","provider_ref","policy_receipt"}
        if not isinstance(result,dict) or set(result)!=required or result["status"]!="complete" or not isinstance(result["content"],str) or len(result["content"].encode())>1_048_576 or not isinstance(result["cached"],bool) or not isinstance(result["provider_ref"],str) or not isinstance(result["policy_receipt"],str): raise ValueError()
        if not isinstance(result["usage"],dict) or set(result["usage"])!={"input_units","output_units","estimated_cost"}: raise ValueError()
        for value in result["usage"].values():
            if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value<0 or value>1_000_000_000: raise ValueError()

    def _adapter_capability(self,request):
        name={"CAP-021":"object_store","CAP-038":"relay"}[request["capability_id"]]
        if not self.adapters.enabled(name): return self._response(request,"manual_check","manual_check",errors=[safe_error("ADAPTER_DISABLED","adapter",f"{name} adapter is disabled")])
        return self._response(request,"partial","verifying",residual_risk=[{"code":"ADAPTER_OPERATION_REQUIRES_EXACT_SUBCONTRACT"}])

    def _workflow_response(self,request):
        state={"assess":"assessed","plan":"planned","apply":"verifying","verify":"complete","recover":"verifying"}[request["operation"]]
        return self._response(request,"complete" if request["operation"]!="recover" else "partial",state,outputs={"capability_receipt":stable_hash({"capability":request["capability_id"],"operation":request["operation"],"scope":request["scope"]}),"claim_boundary":"shared_core_contract_only"})

    def _failure(self,request,code,error_class,message,status):
        cap=request.get("capability_id") if isinstance(request,dict) and request.get("capability_id") in {f"CAP-{i:03d}" for i in range(1,39)} else "CAP-001"
        return {"request_id":request.get("request_id","invalid-request") if isinstance(request,dict) else "invalid-request","capability_id":cap,"status":status,"state":status,"outputs":{},"findings":[],"receipts":[],"errors":[safe_error(code,error_class,message)],"residual_risk":[],"next_safe_action":None}

    def _response(self,request,status,state,outputs=None,findings=None,receipts=None,errors=None,residual_risk=None,next_safe_action=None):
        return {"request_id":request["request_id"],"capability_id":request["capability_id"],"status":status,"state":state,"outputs":outputs or {},"findings":findings or [],"receipts":receipts or [],"errors":errors or [],"residual_risk":residual_risk or [],"next_safe_action":next_safe_action}
