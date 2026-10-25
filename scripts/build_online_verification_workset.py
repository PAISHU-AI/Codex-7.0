#!/usr/bin/env python3
"""Build a non-authoritative URL workset for pending Markdown-first knowledge."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from urllib.parse import urlparse


SCHEMA = "paishu/online-verification-workset-v1"
URL_RE = re.compile(r"https?://[^\s)\]>\"']+")
TRAILING = ".,;:!?，。；：！？）】》>"


def load_catalog(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if value.get("schema_version") != "paishu/markdown-first-global-catalog-v1":
        raise ValueError("catalog schema mismatch")
    return value


def extract_urls(path: Path) -> set[str]:
    if not path.is_file() or path.is_symlink():
        return set()
    text = path.read_text(encoding="utf-8", errors="ignore")
    return {match.rstrip(TRAILING) for match in URL_RE.findall(text)}


def valid_web_url(value: str) -> bool:
    parsed = urlparse(value)
    hostname = parsed.hostname or ""
    return parsed.scheme in {"http", "https"} and "." in hostname and " " not in hostname


def build(root: Path, catalog_path: Path) -> dict:
    catalog = load_catalog(catalog_path)
    sources = defaultdict(list)
    for row in catalog["sources"]:
        sources[(row["asset_path"], row["source_id"])].append(row)

    documents = []
    domain_documents: dict[str, set[str]] = defaultdict(set)
    source_status_counts: Counter[str] = Counter()
    access_tier_counts: Counter[str] = Counter()

    for document in catalog["documents"]:
        if document.get("status") == "active":
            continue
        paths = [root / document["document_path"]]
        source_rows = []
        for source_id in document.get("source_ids", []):
            bound = sources.get((document["asset_path"], source_id), [])
            source_rows.extend(bound)
            paths.extend(root / document["asset_path"] / row["relative_path"] for row in bound)

        discovered_urls = {url for path in paths for url in extract_urls(path)}
        urls = sorted(url for url in discovered_urls if valid_web_url(url))
        invalid_urls = sorted(discovered_urls - set(urls))
        domains = sorted({urlparse(url).netloc.casefold() for url in urls
                          if urlparse(url).netloc})
        for domain in domains:
            domain_documents[domain].add(document["knowledge_id"])
        for status in sorted({row["status"] for row in source_rows}):
            source_status_counts[status] += 1
        access_tier_counts[document["access_tier"]] += 1
        documents.append({
            "knowledge_id": document["knowledge_id"],
            "title": document["title"],
            "document_path": document["document_path"],
            "asset_path": document["asset_path"],
            "access_tier": document["access_tier"],
            "source_ids": document.get("source_ids", []),
            "source_statuses": sorted({row["status"] for row in source_rows}),
            "urls": urls,
            "invalid_urls": invalid_urls,
            "domains": domains,
            "online_leads_present": bool(urls),
            "activation_authority": False,
        })

    return {
        "schema_version": SCHEMA,
        "ok": True,
        "root": str(root),
        "catalog": str(catalog_path),
        "pending_documents": len(documents),
        "documents_with_online_leads": sum(row["online_leads_present"] for row in documents),
        "documents_without_online_leads": sum(not row["online_leads_present"] for row in documents),
        "invalid_url_leads": sum(len(row["invalid_urls"]) for row in documents),
        "access_tier_counts": dict(sorted(access_tier_counts.items())),
        "source_status_document_memberships": dict(sorted(source_status_counts.items())),
        "domains": [
            {"domain": domain, "document_count": len(ids)}
            for domain, ids in sorted(domain_documents.items(), key=lambda item: (-len(item[1]), item[0]))
        ],
        "documents": documents,
        "mutation_authority": False,
        "boundary": "URL discovery only; links are leads, not proof or activation authority",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = build(args.root.resolve(), args.catalog.resolve())
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        if args.output.exists():
            raise SystemExit("output already exists")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "ok", "pending_documents", "documents_with_online_leads",
        "documents_without_online_leads", "access_tier_counts",
        "mutation_authority")}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
