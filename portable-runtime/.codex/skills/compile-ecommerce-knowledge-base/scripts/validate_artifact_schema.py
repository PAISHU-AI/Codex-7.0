#!/usr/bin/env python3
"""Schema constants for commerce master knowledge-base validation."""

import re

SCHEMA = "commerce-content-pipeline/v1"
ARTIFACT_TYPE = "commerce-master-kb"
STATUSES = {"ready", "needs-input", "needs-review"}
ENVELOPE_FIELDS = {
    "schema_version",
    "artifact_type",
    "artifact_id",
    "source_refs",
    "assumptions",
    "unknowns",
    "warnings",
    "status",
    "payload",
}
PAYLOAD_FIELDS = {
    "product_or_service_name",
    "source_registry",
    "facts",
    "modules",
    "audience_terms",
    "pain_terms",
    "category_terms",
    "verified_numbers",
    "claims",
    "diagnosis",
    "downstream_readiness",
    "upstream_evidence_projection",
}
MODULES = {
    "basic_info",
    "customer_profile",
    "competitor_comparison",
    "transaction_cases",
    "sales_faq",
    "content_materials",
}
MODULE_STATUSES = {"complete", "partial", "missing"}
PRIORITIES = {"high", "medium", "low"}
HOOK_INPUT_BUCKETS = {
    "audience_terms",
    "pain_terms",
    "category_terms",
    "verified_numbers",
    "claims",
}
HOOK_BLOCKERS = HOOK_INPUT_BUCKETS | {"source_conflict", "compliance_review"}
PROJECTION_BUCKETS = {
    "review_themes",
    "niche_entries",
    "whitespace_candidates",
    "priority_directions",
}
UPSTREAM_SKILLS = {
    "review-pain-map": "extract-ecommerce-review-pains",
    "niche-entry-map": "identify-ecommerce-niche-angles",
    "content-whitespace-map": "map-ecommerce-content-whitespace",
}
UPSTREAM_ORDER = (
    "review-pain-map",
    "niche-entry-map",
    "content-whitespace-map",
)
KEBAB_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
UUID_ID = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"
)
NUMBER_TOKEN = re.compile(
    r"(?<![\d.])[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?![\d.])"
)
SHA256_HEX = re.compile(r"^[0-9a-f]{64}$")
UNIT_ALIASES = {
    "cny": {"cny", "rmb", "人民币", "元", "¥"},
    "rmb": {"cny", "rmb", "人民币", "元", "¥"},
    "%": {"%", "百分之", "percent", "percentage"},
    "percent": {"%", "百分之", "percent", "percentage"},
    "day": {"day", "days", "天", "日"},
    "days": {"day", "days", "天", "日"},
    "hour": {"hour", "hours", "hr", "hrs", "小时"},
    "hours": {"hour", "hours", "hr", "hrs", "小时"},
    "minute": {"minute", "minutes", "min", "mins", "分钟"},
    "minutes": {"minute", "minutes", "min", "mins", "分钟"},
    "second": {"second", "seconds", "sec", "secs", "秒"},
    "seconds": {"second", "seconds", "sec", "secs", "秒"},
    "kg": {"kg", "公斤", "千克"},
    "g": {"g", "克"},
    "ml": {"ml", "毫升"},
    "l": {"l", "升"},
    "year": {"year", "years", "年"},
    "month": {"month", "months", "月"},
}


