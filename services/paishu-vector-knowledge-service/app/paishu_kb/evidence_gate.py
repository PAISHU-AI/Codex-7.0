"""Literal entity evidence checks, not semantic entailment or answer generation."""
from __future__ import annotations

import re


_CODE = re.compile(r"(?<![A-Za-z0-9_-])[A-Za-z0-9][A-Za-z0-9_-]{2,}(?![A-Za-z0-9_-])")


def assess_entity_evidence(query, context_items, citations, required_entities=()):
    explicit = list(required_entities)
    if len(explicit) > 16 or any(not isinstance(x, str) or not x.strip() or len(x) > 200 for x in explicit):
        raise ValueError("required_entities must contain at most 16 nonempty strings of at most 200 characters")
    inferred = [m.group() for m in _CODE.finditer(query)
                if sum(c.isalpha() for c in m.group()) >= 2
                and sum(c.isdigit() for c in m.group()) >= 2]
    entities = list(dict.fromkeys(x.strip().casefold() for x in [*explicit, *inferred]))
    by_id = {c["citation_id"]: c for c in citations}
    evidence = []
    for entity in entities:
        # ASCII boundaries prevent model IDs such as AB123 matching AB1234.
        pattern = re.compile(r"(?<![A-Za-z0-9_-])" + re.escape(entity) + r"(?![A-Za-z0-9_-])", re.I)
        matching = []
        locations = []
        for item in context_items:
            citation = by_id.get(item["citation_id"], {})
            body = item["content"].casefold()
            identifier = str(citation.get("knowledge_id") or "").casefold()
            match = pattern.search(body)
            if match or entity == identifier:
                matching.append(item["citation_id"])
                locations.append({"citation_id": item["citation_id"],
                                  "field": "content" if match else "knowledge_id"})
        evidence.append({"entity": entity, "citation_ids": matching, "locations": locations})
    missing = [e["entity"] for e in evidence if not e["citation_ids"]]
    return {
        "status": "missing" if missing else ("present" if entities else "not_requested"),
        "method": "literal_retained_excerpt_or_citation_id",
        "required_entities": entities,
        "missing_entities": missing,
        "evidence": evidence,
        "claim_support": "not_assessed",
        "limitations": ["Automatic detection covers mixed identifiers with at least two letters and two digits only.",
                        "Explicit entities are needed for other names; absence of detected IDs is not evidence sufficiency.",
                        "Mention or document identity does not establish any entity-specific fact or claim."],
    }
