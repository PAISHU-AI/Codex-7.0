from __future__ import annotations

import string
import math
import threading
from copy import deepcopy

from .contracts import stable_hash


COUNTERS = ("request_count", "input_units", "output_units", "estimated_cost", "cache_hit_count", "rejected_budget_count")


class LifecycleMachine:
    TERMINAL = {"complete", "partial", "manual_check", "blocked"}
    ALLOWED = {
        ("intake", "assessed"),
        ("assessed", "planned"),
        ("planned", "waiting_approval"),
        ("planned", "verifying"),
        ("waiting_approval", "authorized"),
        ("authorized", "applying"),
        ("applying", "verifying"),
        ("verifying", "complete"),
        ("verifying", "partial"),
        ("verifying", "manual_check"),
        ("applying", "failed"),
        ("failed", "recovering"),
        ("recovering", "verifying"),
    }

    def transition(self, current: str, target: str) -> str:
        if target == "blocked" and current not in self.TERMINAL:
            return target
        if (current, target) not in self.ALLOWED:
            raise ValueError(f"FORBIDDEN_TRANSITION:{current}->{target}")
        return target


class BudgetLedger:
    def __init__(self, limits: dict[str, dict] | None = None):
        self.limits = deepcopy(limits or {})
        self._usage: dict[str, dict] = {}
        self._reservations: dict[str, dict] = {}
        self._lock = threading.RLock()

    @staticmethod
    def _amount(value, name: str, maximum: float = 1_000_000_000) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0 or value > maximum:
            raise ValueError(f"INVALID_USAGE:{name}")
        return value

    def _keys(self, subject_id: str, tenant_id: str) -> list[str]:
        return [f"user:{subject_id}", f"tenant:{tenant_id}", "global:*"]

    def _counter(self, key: str) -> dict:
        return self._usage.setdefault(key, {name: 0 for name in COUNTERS})

    def reserve(self, subject_id: str, tenant_id: str, estimate: dict) -> str:
        requested = {
            "request_count": 1,
            "input_units": self._amount(estimate.get("input_units", 0), "input_units"),
            "output_units": self._amount(estimate.get("output_units", 0), "output_units"),
            "estimated_cost": self._amount(estimate.get("estimated_cost", 0), "estimated_cost"),
        }
        keys = self._keys(subject_id, tenant_id)
        with self._lock:
            for key in keys:
                usage = self._counter(key)
                for counter, ceiling in self.limits.get(key, {}).items():
                    if usage.get(counter, 0) + requested.get(counter, 0) > ceiling:
                        usage["rejected_budget_count"] += 1
                        raise ValueError("BUDGET_REJECTED")
            reservation_id = stable_hash({"keys": keys, "requested": requested, "sequence": len(self._reservations)})
            for key in keys:
                usage = self._counter(key)
                for counter, amount in requested.items():
                    usage[counter] += amount
            self._reservations[reservation_id] = {"keys": keys, "requested": requested}
        return reservation_id

    def reconcile(self, reservation_id: str, actual: dict) -> None:
        actual_usage = {
            "request_count": 1,
            "input_units": self._amount(actual.get("input_units"), "input_units"),
            "output_units": self._amount(actual.get("output_units"), "output_units"),
            "estimated_cost": self._amount(actual.get("estimated_cost"), "estimated_cost"),
        }
        with self._lock:
            reservation = self._reservations.pop(reservation_id)
            for key in reservation["keys"]:
                usage = self._counter(key)
                for counter, old_amount in reservation["requested"].items():
                    updated = usage[counter] + actual_usage[counter] - old_amount
                    if updated < 0:
                        raise ValueError("NON_MONOTONIC_COUNTER")
                    usage[counter] = updated

    def cancel(self, reservation_id: str) -> None:
        with self._lock:
            reservation = self._reservations.pop(reservation_id, None)
            if reservation:
                for key in reservation["keys"]:
                    usage = self._counter(key)
                    for counter, amount in reservation["requested"].items():
                        usage[counter] = max(0, usage[counter] - amount)

    def record_cache_hit(self, subject_id: str, tenant_id: str) -> None:
        with self._lock:
            for key in self._keys(subject_id, tenant_id):
                self._counter(key)["cache_hit_count"] += 1

    def snapshot(self, subject_id: str, tenant_id: str) -> dict:
        keys = self._keys(subject_id, tenant_id)
        with self._lock:
            return {"user": deepcopy(self._counter(keys[0])), "tenant": deepcopy(self._counter(keys[1])), "global": deepcopy(self._counter(keys[2]))}


class SafeCache:
    def __init__(self, enabled: bool = False):
        self.enabled = enabled
        self._items: dict[str, dict] = {}
        self._lock = threading.RLock()

    def _key(self, tenant_id: str, material: dict) -> str:
        required = {"model_class", "system_input", "user_input", "locale", "policy_version"}
        if set(material) != required:
            raise ValueError("cache key material is incomplete")
        return stable_hash({"tenant_partition": tenant_id, **material})

    def get(self, tenant_id: str, material: dict, eligible: bool) -> dict | None:
        if not self.enabled or not eligible:
            return None
        with self._lock:
            value = self._items.get(self._key(tenant_id, material))
        return deepcopy(value) if value is not None else None

    def put(self, tenant_id: str, material: dict, value: dict, eligible: bool) -> bool:
        if not self.enabled or not eligible:
            return False
        with self._lock:
            self._items[self._key(tenant_id, material)] = deepcopy(value)
        return True


class InProcessRegistryStore:
    def __init__(self):
        self._values: dict[str, dict] = {}

    def get(self, key: str) -> dict | None:
        value = self._values.get(key)
        return deepcopy(value) if value is not None else None

    def put(self, key: str, value: dict) -> None:
        self._values[key] = deepcopy(value)

    def items(self, prefix: str) -> list[tuple[str, dict]]:
        return [(key, deepcopy(value)) for key, value in self._values.items() if key.startswith(prefix)]


class LocalizationRegistry:
    def __init__(self, fallback_locale: str, store: InProcessRegistryStore | None = None):
        self.fallback_locale = fallback_locale
        self._store = store or InProcessRegistryStore()

    def register_canonical(self, text: str, version: str) -> str:
        key = stable_hash(text)
        self._store.put(f"canonical:{key}", {"text": text, "version": version})
        return key

    def register_locale(self, key: str, locale: str, text: str, version: str) -> None:
        canonical = self._store.get(f"canonical:{key}")
        if canonical is None:
            raise KeyError("canonical key is unknown")
        self._validate_markup(canonical["text"], text)
        self._store.put(f"locale:{key}:{locale}", {"text": text, "version": version})

    def render(self, key: str, locale: str, parameters: dict) -> dict:
        localized = self._store.get(f"locale:{key}:{locale}")
        entry = localized or self._store.get(f"canonical:{key}")
        if entry is None:
            raise KeyError("canonical key is unknown")
        fields = {field for _, field, _, _ in string.Formatter().parse(entry["text"]) if field}
        if set(parameters) != fields:
            raise ValueError("substitution parameters do not match")
        return {"text": entry["text"].format(**parameters), "locale": locale if localized else self.fallback_locale}

    def parity(self, key: str) -> dict:
        canonical = self._store.get(f"canonical:{key}")
        if canonical is None:
            raise KeyError("canonical key is unknown")
        canonical_version = canonical["version"]
        return {
            storage_key.rsplit(":", 1)[1]: "current" if value["version"] == canonical_version else "stale"
            for storage_key, value in self._store.items(f"locale:{key}:")
        }

    @staticmethod
    def _validate_markup(canonical: str, localized: str) -> None:
        formatter = string.Formatter()
        source_fields = {field for _, field, _, _ in formatter.parse(canonical) if field}
        target_fields = {field for _, field, _, _ in formatter.parse(localized) if field}
        if source_fields != target_fields:
            raise ValueError("localization parameter parity failed")


class FeatureFlags:
    def __init__(self):
        self._flags: dict[str, dict] = {}

    def define(self, name: str, owner: str, default: bool, expires_at: int) -> None:
        self._flags[name] = {"owner": owner, "default": bool(default), "value": bool(default), "expires_at": expires_at}

    def set(self, name: str, value: bool) -> None:
        self._flags[name]["value"] = bool(value)

    def enabled(self, name: str, now: int) -> bool:
        flag = self._flags[name]
        if now >= flag["expires_at"]:
            return flag["default"]
        return flag["value"]


class EvaluationHarness:
    def design(self, case_ids: list[str], scorer_ids: list[str], calibration_case_ids: list[str]) -> dict:
        if not case_ids or len(case_ids) != len(set(case_ids)):
            raise ValueError("case set must be nonempty and unique")
        if not scorer_ids or not calibration_case_ids:
            raise ValueError("scorers and calibration cases are required")
        return {
            "status": "specified",
            "case_set_hash": stable_hash(case_ids),
            "scorer_set_hash": stable_hash(scorer_ids),
            "calibration_set_hash": stable_hash(calibration_case_ids),
            "requires_human_calibration": True,
            "model_results": [],
            "gate_decision": "not_run",
        }
