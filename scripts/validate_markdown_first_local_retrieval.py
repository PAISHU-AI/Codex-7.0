#!/usr/bin/env python3
"""Run deterministic title/tag/path retrieval checks against the global catalog."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
import unicodedata


SCHEMA = "paishu/markdown-first-local-retrieval-benchmark-v1"


class RetrievalError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RetrievalError(message)


def load(path: Path) -> dict:
    require(path.is_file() and not path.is_symlink(), "input missing or symlinked: " + str(path))
    value = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(value, dict), "input must be an object")
    return value


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold()
    return re.sub(r"[^0-9a-z\u3400-\u9fff]+", " ", value).strip()


def ngrams(value: str, width: int = 2) -> set[str]:
    compact = normalize(value).replace(" ", "")
    return {compact[index:index + width] for index in range(max(0, len(compact) - width + 1))}


def score(query: str, row: dict) -> float:
    q = normalize(query)
    tokens = [token for token in q.split() if token]
    title = normalize(str(row.get("title", "")))
    tags = normalize(" ".join(str(item) for item in row.get("tags", [])))
    asset = normalize(str(row.get("asset_path", "")))
    if "self media" in asset:
        asset += " 自媒体"
    if "ecommerce" in asset:
        asset += " 电商"
    kid = normalize(str(row.get("knowledge_id", "")))
    value = 0.0
    def contains(field: str, token: str) -> bool:
        if re.fullmatch(r"[0-9a-z]+", token):
            return re.search(rf"(?<![0-9a-z]){re.escape(token)}(?![0-9a-z])", field) is not None
        return token in field
    for token in tokens:
        value += 12 if contains(title, token) else 0
        value += 7 if contains(tags, token) else 0
        value += 5 if contains(asset, token) else 0
        value += 2 if contains(kid, token) else 0
    qgrams = ngrams(q)
    dgrams = ngrams(" ".join((title, tags, asset)))
    if qgrams:
        value += 8 * len(qgrams & dgrams) / len(qgrams)
    return value


def search(query: str, documents: list[dict], top_k: int) -> list[dict]:
    ranked = sorted(((score(query, row), row) for row in documents),
                    key=lambda item: (-item[0], str(item[1]["knowledge_id"]).encode("utf-8")))
    return [{"rank": index, "score": round(value, 4), "knowledge_id": row["knowledge_id"],
             "title": row["title"], "asset_path": row["asset_path"],
             "document_path": row["document_path"], "source_ref": row["source_ref"],
             "status": row["status"], "freshness_status": row["freshness_status"]}
            for index, (value, row) in enumerate(ranked[:top_k], 1)]


def validate(catalog: dict, benchmark: dict, root: Path) -> dict:
    require(catalog.get("schema_version") == "paishu/markdown-first-global-catalog-v1",
            "catalog schema mismatch")
    require(benchmark.get("schema_version") == SCHEMA, "benchmark schema mismatch")
    cases = benchmark.get("cases")
    require(isinstance(cases, list) and cases, "benchmark requires cases")
    documents = catalog.get("documents")
    require(isinstance(documents, list) and documents, "catalog requires documents")
    results = []
    for case in cases:
        require(isinstance(case, dict), "case must be an object")
        query = case.get("query")
        expected = case.get("expected_asset_contains")
        top_k = case.get("top_k", 5)
        require(isinstance(query, str) and query and isinstance(expected, str) and expected,
                "case query/expectation invalid")
        require(type(top_k) is int and 1 <= top_k <= 20, "case top_k invalid")
        hits = search(query, documents, top_k)
        matched = next((hit for hit in hits if expected in hit["asset_path"]), None)
        traceable = True
        for hit in hits:
            document = root / hit["document_path"]
            source = root / hit["asset_path"] / hit["source_ref"]
            if not document.is_file() or not source.is_file():
                traceable = False
        results.append({"id": case.get("id"), "query": query, "expected_asset_contains": expected,
                        "top_k": top_k, "passed": matched is not None and traceable,
                        "matched_rank": matched["rank"] if matched else None,
                        "traceable": traceable, "hits": hits})
    passed = sum(item["passed"] for item in results)
    return {"schema_version": "paishu/markdown-first-local-retrieval-result-v1",
            "ok": passed == len(results), "cases": len(results), "passed": passed,
            "failed": len(results) - passed, "results": results,
            "boundary": "local lexical metadata retrieval only; no vector/provider/current selection"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        root = args.root.resolve()
        result = validate(load(args.catalog), load(args.benchmark), root)
        output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            require(not args.output.exists(), "output already exists")
            args.output.write_text(output, encoding="utf-8")
        print(output, end="")
        return 0 if result["ok"] else 1
    except (RetrievalError, OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print("retrieval validation refused: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
