from __future__ import annotations

import threading
from copy import deepcopy


class IdempotencyCoordinator:
    def __init__(self):
        self._lock = threading.RLock()
        self._condition = threading.Condition(self._lock)
        self._entries: dict[str, dict] = {}

    def begin(self, request_id: str, input_hash: str, wait_seconds: float) -> tuple[str, dict | None]:
        with self._condition:
            entry = self._entries.get(request_id)
            if entry is None:
                self._entries[request_id] = {"input_hash": input_hash, "state": "in_flight", "response": None, "replay_count": 0}
                return "owner", None
            if entry["input_hash"] != input_hash:
                return "conflict", None
            if entry["state"] == "completed":
                entry["replay_count"] += 1
                return "replay", deepcopy(entry["response"])
            ready = self._condition.wait_for(lambda: entry["state"] == "completed", timeout=wait_seconds)
            if not ready:
                return "wait_timeout", None
            entry["replay_count"] += 1
            return "replay", deepcopy(entry["response"])

    def complete(self, request_id: str, response: dict) -> None:
        with self._condition:
            entry = self._entries[request_id]
            entry["state"] = "completed"
            entry["response"] = deepcopy(response)
            self._condition.notify_all()

    def snapshot(self, request_id: str) -> dict:
        with self._lock:
            entry = deepcopy(self._entries[request_id])
            entry.pop("response", None)
            return entry


class RateLimiter:
    def __init__(self, now, limits: dict | None = None):
        self.now = now
        self.limits = dict(limits or {"user": 20, "tenant": 50, "capability": 30, "global": 100, "window_seconds": 60})
        required = {"user", "tenant", "capability", "global", "window_seconds"}
        if set(self.limits) != required or any(not isinstance(self.limits[key], int) or self.limits[key] <= 0 for key in required):
            raise ValueError("rate limits must be positive integers")
        self._lock = threading.Lock()
        self._windows: dict[str, tuple[int, int]] = {}

    def acquire(self, subject_id: str, tenant_id: str, capability_id: str) -> bool:
        now = self.now()
        if not isinstance(now, (int, float)):
            return False
        window = int(now) // self.limits["window_seconds"]
        keys = [(f"user:{subject_id}", "user"), (f"tenant:{tenant_id}", "tenant"), (f"capability:{tenant_id}:{capability_id}", "capability"), ("global:*", "global")]
        with self._lock:
            for key, dimension in keys:
                current_window, count = self._windows.get(key, (window, 0))
                effective = count if current_window == window else 0
                if effective >= self.limits[dimension]:
                    return False
            for key, _ in keys:
                current_window, count = self._windows.get(key, (window, 0))
                self._windows[key] = (window, count + 1 if current_window == window else 1)
        return True


class CircuitBreaker:
    def __init__(self, now, threshold: int = 3, reset_seconds: int = 30):
        if threshold <= 0 or reset_seconds <= 0:
            raise ValueError("circuit settings must be positive")
        self.now = now
        self.threshold = threshold
        self.reset_seconds = reset_seconds
        self._lock = threading.Lock()
        self._states: dict[tuple[str, str], dict] = {}

    def allow(self, adapter: str, tenant_id: str) -> bool:
        key = (adapter, tenant_id)
        with self._lock:
            state = self._states.setdefault(key, {"state": "closed", "failures": 0, "opened_at": None, "probe_in_flight": False})
            if state["state"] == "closed":
                return True
            if state["state"] == "open" and self.now() - state["opened_at"] >= self.reset_seconds:
                state["state"] = "half_open"
                state["probe_in_flight"] = True
                return True
            return False

    def success(self, adapter: str, tenant_id: str) -> None:
        with self._lock:
            self._states[(adapter, tenant_id)] = {"state": "closed", "failures": 0, "opened_at": None, "probe_in_flight": False}

    def failure(self, adapter: str, tenant_id: str) -> None:
        key = (adapter, tenant_id)
        with self._lock:
            state = self._states.setdefault(key, {"state": "closed", "failures": 0, "opened_at": None, "probe_in_flight": False})
            state["failures"] += 1
            state["probe_in_flight"] = False
            if state["state"] == "half_open" or state["failures"] >= self.threshold:
                state["state"] = "open"
                state["opened_at"] = self.now()

    def snapshot(self, adapter: str, tenant_id: str) -> dict:
        with self._lock:
            return deepcopy(self._states.get((adapter, tenant_id), {"state": "closed", "failures": 0, "opened_at": None, "probe_in_flight": False}))
