from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .config import get_settings, load_service_environment
from .ingestion import iter_knowledge_documents


def _request(method: str, path: str, payload: dict[str, Any] | None = None) -> Any:
    settings = get_settings()
    body = (
        json.dumps(payload, ensure_ascii=False, default=str).encode("utf-8")
        if payload is not None
        else None
    )
    request = Request(
        f"http://{settings.host}:{settings.port}{path}",
        data=body,
        method=method,
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "X-<UserName>-KB-Token": settings.api_token,
        },
    )
    try:
        with urlopen(request, timeout=120) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {path} failed ({error.code}): {detail}") from error
    except URLError as error:
        raise RuntimeError(f"Knowledge service is unavailable: {error.reason}") from error


def _ingest(args: argparse.Namespace) -> int:
    count = 0
    skipped = 0
    failures: list[str] = []
    collection = args.collection or get_settings().default_collection
    manifest = _request("GET", f"/v1/documents/manifest?collection_slug={collection}")[
        "content_hashes"
    ]
    for document in iter_knowledge_documents(
        args.root,
        owner=args.owner,
        access_tier=args.access_tier,
        status=args.status,
        language=args.language,
    ):
        content_hash = hashlib.sha256(document.content.encode("utf-8")).hexdigest()
        if manifest.get(document.external_id) == content_hash:
            skipped += 1
            continue
        try:
            result = _request(
                "POST",
                "/v1/documents/upsert",
                {
                    "collection_slug": collection,
                    "external_id": document.external_id,
                    "title": document.title,
                    "content": document.content,
                    "source_uri": document.source_uri,
                    "metadata": document.metadata,
                    "owner": document.owner,
                    "status": document.status,
                    "access_tier": document.access_tier,
                    "language": document.language,
                    "last_reviewed_at": document.last_reviewed_at,
                },
            )
            count += 1
            print(
                f"ingested {document.external_id} "
                f"revision={result['revision']} chunks={result['chunk_count']}"
            )
        except Exception as error:  # Continue so a single malformed source cannot block a full rebuild.
            failures.append(f"{document.external_id}: {error}")
    print(json.dumps({"ingested": count, "skipped": skipped, "failed": len(failures)}, ensure_ascii=False))
    for failure in failures:
        print(f"ERROR {failure}", file=sys.stderr)
    return 1 if failures else 0


def main() -> None:
    parser = argparse.ArgumentParser(description="<UserName> global vector knowledge service CLI.")
    parser.add_argument("--env-file", type=Path, help="Path to the service .env file.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    health = subparsers.add_parser("health", help="Check local service health.")

    search = subparsers.add_parser("search", help="Run Knowledge OS 2.0 governed retrieval.")
    search.add_argument("query")
    search.add_argument("--collection")
    search.add_argument("--top-k", type=int, default=5)
    search.add_argument("--tier", action="append", choices=("public", "internal", "confidential"))
    search.add_argument(
        "--mode",
        default="auto",
        choices=("auto", "exact", "lexical", "semantic", "relationship", "hybrid"),
    )
    search.add_argument("--knowledge-type", action="append", choices=("fact", "judgment", "action"))
    search.add_argument("--as-of", help="Effective date in YYYY-MM-DD format.")

    context = subparsers.add_parser("context", help="Compile a source-cited paihang-context-pack/v1.")
    context.add_argument("query")
    context.add_argument("--task", required=True)
    context.add_argument("--consumer", default="qa", choices=("qa", "writing", "research", "digital_employee"))
    context.add_argument("--collection")
    context.add_argument("--top-k", type=int, default=5)
    context.add_argument("--tier", action="append", choices=("public", "internal", "confidential"))
    context.add_argument(
        "--mode",
        default="auto",
        choices=("auto", "exact", "lexical", "semantic", "relationship", "hybrid"),
    )
    context.add_argument("--knowledge-type", action="append", choices=("fact", "judgment", "action"))
    context.add_argument("--as-of", help="Effective date in YYYY-MM-DD format.")
    context.add_argument("--max-context-chars", type=int, default=12000)

    ingest = subparsers.add_parser("ingest", help="Ingest a governed local knowledge directory.")
    ingest.add_argument("root", type=Path)
    ingest.add_argument("--collection")
    ingest.add_argument("--owner", default="<UserName> Knowledge Steward")
    ingest.add_argument("--access-tier", default="internal", choices=("public", "internal", "confidential"))
    ingest.add_argument("--status", default="active", choices=("draft", "review", "active", "deprecated"))
    ingest.add_argument("--language", default="zh-CN")

    stale = subparsers.add_parser("stale", help="List knowledge needing review.")
    stale.add_argument("--collection")
    stale.add_argument("--overdue-days", type=int, default=180)

    args = parser.parse_args()
    if args.env_file:
        os.environ["<UserName>_KB_ENV_FILE"] = str(args.env_file)
    load_service_environment(args.env_file)
    if args.command == "health":
        settings = get_settings()
        request = Request(f"http://{settings.host}:{settings.port}/health", headers={"Accept": "application/json"})
        with urlopen(request, timeout=10) as response:
            print(response.read().decode("utf-8"))
        return
    if args.command == "ingest":
        raise SystemExit(_ingest(args))
    if args.command in {"search", "context"}:
        collection = args.collection or get_settings().default_collection
        payload = {
            "collection_slug": collection,
            "query": args.query,
            "top_k": args.top_k,
            "access_tiers": args.tier or ["public", "internal", "confidential"],
            "retrieval_mode": args.mode,
            "knowledge_types": args.knowledge_type or [],
        }
        if args.as_of:
            payload["as_of"] = args.as_of
        path = "/v1/search"
        if args.command == "context":
            path = "/v1/context/compile"
            payload.update(
                {
                    "task": args.task,
                    "consumer_profile": args.consumer,
                    "max_context_chars": args.max_context_chars,
                }
            )
        print(
            json.dumps(
                _request("POST", path, payload),
                ensure_ascii=False,
                indent=2,
                default=str,
            )
        )
        return
    print(
        json.dumps(
            _request(
                "GET",
                f"/v1/governance/stale?collection_slug={args.collection or get_settings().default_collection}&overdue_days={args.overdue_days}",
            ),
            ensure_ascii=False,
            indent=2,
            default=str,
        )
    )


if __name__ == "__main__":
    main()
