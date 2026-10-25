from __future__ import annotations


FIXED_NOW = 1_800_000_000


def principal(tenant: str = "tenant-a", subject: str = "subject-a") -> dict:
    return {
        "subject_id": subject,
        "tenant_id": tenant,
        "entitlements": [
            {
                "capability_id": "*",
                "operations": ["assess", "plan", "apply", "verify", "recover"],
                "scopes": ["workspace/item-1", "workspace/read-only"],
            }
        ],
        "auth_strength": "host-verified",
        "issued_at": FIXED_NOW - 60,
        "expires_at": FIXED_NOW + 3600,
        "issuer_ref": "local-trust-anchor",
    }


def request(
    capability_id: str = "CAP-001",
    operation: str = "assess",
    tenant: str = "tenant-a",
    scope: str = "workspace/item-1",
    input_data: dict | None = None,
) -> dict:
    return {
        "request_id": f"req-{capability_id.lower()}-{operation}",
        "capability_id": capability_id,
        "operation": operation,
        "tenant_id": tenant,
        "principal": principal(tenant=tenant),
        "scope": scope,
        "input": input_data or {},
        "evidence_refs": [],
        "authorization": {
            "reference": "auth-local-1",
            "target_hash": "sha256:target-v1",
            "precondition_hash": "sha256:pre-v1",
        },
    }


def trusted_context(payload: dict, consent_ref: str | None = None) -> dict:
    context = {
        "authority_ref": "authority-local-1",
        "request_id": payload["request_id"],
        "tenant_id": payload["tenant_id"],
        "operation": payload["operation"],
        "scope": payload["scope"],
        "target_hash": payload["authorization"]["target_hash"],
        "precondition_hash": payload["authorization"]["precondition_hash"],
        "platform_permission": "granted",
        "expires_at": FIXED_NOW + 300,
    }
    if consent_ref:
        context["consent_ref"] = consent_ref
    return context
