"""Bounded Chinese query terms with explicit temporal-frequency aliases."""

from __future__ import annotations

import re


_RUNS = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]+|[a-zA-Z0-9_]+")
_HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
_TEMPORAL_ALIASES = (("每周", "周度"), ("每月", "月度"), ("每季", "季度"))


def chinese_query_terms(query: str) -> list[str]:
    """Return unique Han bigrams and Latin words; keep other queries on trigram.

    Bound input and candidate work independently of chunk size. No terms cross
    punctuation or script boundaries. Single Han characters are not expanded.
    """
    if not _HAN.search(query):
        return []
    terms: dict[str, None] = {}
    for run in _RUNS.findall(query[:512].lower()):
        pieces = (run[i:i + 2] for i in range(len(run) - 1)) if _HAN.match(run) else [run]
        for piece in pieces:
            if len(piece) >= 2:
                terms.setdefault(piece, None)
            if len(terms) >= 128:
                return list(terms)
    expanded = list(terms)
    for group in _TEMPORAL_ALIASES:
        if any(term in terms for term in group):
            for term in group:
                if term not in expanded and len(expanded) < 128:
                    expanded.append(term)
    return expanded
