from __future__ import annotations


_ROWS = [
    ("CAP-001", "workflow", "inclusive interface assessment"),
    ("CAP-002", "workflow", "model safety and factuality evaluation"),
    ("CAP-003", "workflow", "analytics definition and validation"),
    ("CAP-004", "workflow", "architecture decisioning"),
    ("CAP-005", "workflow", "backup and recovery readiness"),
    ("CAP-006", "workflow", "defect triage and repair"),
    ("CAP-007", "core", "privacy safe caching"),
    ("CAP-008", "workflow", "behavior preserving code hygiene"),
    ("CAP-009", "workflow", "governed content operations"),
    ("CAP-010", "core", "budget and cost accounting"),
    ("CAP-011", "workflow", "data structure and query safety"),
    ("CAP-012", "workflow", "technical debt prioritization"),
    ("CAP-013", "workflow", "software delivery governance"),
    ("CAP-014", "workflow", "dependency and environment evolution"),
    ("CAP-015", "workflow", "documentation freshness"),
    ("CAP-016", "workflow", "developer productivity"),
    ("CAP-017", "workflow", "controlled outcome experimentation"),
    ("CAP-018", "core", "model output regression evaluation"),
    ("CAP-019", "orchestrator", "bounded feature delivery"),
    ("CAP-020", "core", "feature toggle lifecycle"),
    ("CAP-021", "adapter", "durable object persistence"),
    ("CAP-022", "core", "cross-domain contextual assistance"),
    ("CAP-023", "core", "localization registry and parity"),
    ("CAP-024", "workflow", "incident response"),
    ("CAP-025", "workflow", "frontend loading performance"),
    ("CAP-026", "core", "observability and alerting"),
    ("CAP-027", "workflow", "system performance optimization"),
    ("CAP-028", "core", "privacy and egress governance"),
    ("CAP-029", "workflow", "controlled refactoring"),
    ("CAP-030", "workflow", "independent code review"),
    ("CAP-031", "workflow", "security assessment and retest"),
    ("CAP-032", "workflow", "end-to-end journey testing"),
    ("CAP-033", "workflow", "integration contract testing"),
    ("CAP-034", "workflow", "controlled load testing"),
    ("CAP-035", "workflow", "isolated unit testing"),
    ("CAP-036", "workflow", "user experience improvement"),
    ("CAP-037", "adapter", "opt-in operational telemetry"),
    ("CAP-038", "adapter", "external identity and message relay"),
]

CAPABILITIES = {
    capability_id: {"execution_class": execution_class, "intent": intent}
    for capability_id, execution_class, intent in _ROWS
}


def black_box_vectors() -> list[dict]:
    vectors = []
    for capability_id in CAPABILITIES:
        vectors.append({
            "vector_id": f"{capability_id}-AUTHORIZED",
            "capability_id": capability_id,
            "kind": "authorized",
            "expected_status": "manual_check" if capability_id in {"CAP-021", "CAP-038"} else ("blocked" if capability_id == "CAP-037" else "complete"),
        })
        vectors.append({
            "vector_id": f"{capability_id}-SCOPE-DENIED",
            "capability_id": capability_id,
            "kind": "scope_denied",
            "expected_status": "blocked",
        })
    return vectors
