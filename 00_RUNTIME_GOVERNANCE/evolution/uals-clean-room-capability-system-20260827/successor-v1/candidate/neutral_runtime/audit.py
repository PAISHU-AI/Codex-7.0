from __future__ import annotations

from .contracts import stable_hash
import threading


class AuditJournal:
    def __init__(self, now):
        self.now = now
        self.events: list[dict] = []
        self._lock = threading.Lock()

    def record(
        self,
        request_id: str,
        tenant_id: str,
        principal_ref: str,
        capability_id: str,
        operation: str,
        decision: str,
        target: dict,
        result: dict,
        error_code: str | None = None,
    ) -> dict:
        with self._lock:
            event = {
            "event_id": stable_hash({"request_id": request_id, "sequence": len(self.events)}),
            "request_id": request_id,
            "tenant_id": tenant_id,
            "principal_ref": stable_hash(principal_ref),
            "capability_id": capability_id,
            "operation": operation,
            "decision": decision,
            "target_hashes": [stable_hash(target)],
            "result_hashes": [stable_hash(result)],
            "error_code": error_code,
            "occurred_at": int(self.now()),
            }
            self.events.append(event)
        return event


class RecoveryCoordinator:
    def check(self, original_receipt: dict, current_scope: str, current_precondition_hash: str) -> str:
        if original_receipt.get("scope") != current_scope:
            return "blocked"
        if original_receipt.get("precondition_hash") != current_precondition_hash:
            return "blocked"
        return "ready"
