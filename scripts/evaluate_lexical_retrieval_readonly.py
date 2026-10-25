#!/usr/bin/env python3
"""Evaluate frozen cases through local SQL, with no HTTP, provider or audit writes.

Run with the knowledge service Python environment. Evidence paths are relative
to the workspace; the output is created exclusively to prevent silent replay.
This measures document recall, not whether retrieved chunks support an answer.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import date
import hashlib
import json
from pathlib import Path
import sys
import time
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "services/paishu-vector-knowledge-service/app"))

import psycopg
from psycopg.rows import dict_row
from paishu_kb import db
from paishu_kb.knowledge_os import governance_rerank


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def evaluate(case_file: Path, output: Path, dsn: str):
    plan = json.loads(case_file.read_text())
    assert plan["mode"] == "lexical" and plan["access_tiers"] == ["internal"]
    assert plan["top_k"] == 5
    manifest_path = ROOT / plan["manifest_path"]
    assert sha(manifest_path) == plan["manifest_sha256"]
    manifest = json.loads(manifest_path.read_text())
    active_ids = {d["knowledge_id"] for d in manifest["documents"]
                  if d["status"] == "active" and d["access_tier"] == "internal"}
    for case in plan["cases"]:
        assert set(case["acceptable_ids"]) <= active_ids
        for evidence in case.get("evidence", []):
            path = (ROOT / evidence["path"]).resolve()
            assert path.is_relative_to(ROOT / "knowledge-retrieval")
            assert sha(path) == evidence["sha256"].removeprefix("sha256:")
    for source, expected in plan["source_sha256"].items():
        assert sha(ROOT / source) == expected

    report = {"status": "started", "case_file_sha256": sha(case_file), "results": [],
              "mode": "local SQL, read-only; no service endpoint", "api_requests": 0}
    with output.open("x", encoding="utf-8") as f:
        json.dump(report, f)

    def save():
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")

    stats = """SELECT
      (SELECT count(*) FROM kb_audit_events WHERE event_type LIKE 'knowledge.read.%') AS audit,
      (SELECT count(*) FROM kb_documents WHERE enabled) AS enabled,
      (SELECT count(*) FROM kb_chunks) AS chunks,
      (SELECT md5(string_agg(md5(d::text), '' ORDER BY id)) FROM kb_documents d) AS documents_digest,
      (SELECT md5(string_agg(md5(c::text), '' ORDER BY id)) FROM kb_collections c) AS collections_digest"""
    with psycopg.connect(dsn, row_factory=dict_row,
                         options="-c default_transaction_read_only=on -c statement_timeout=30000") as conn:
        report["before"] = conn.execute(stats).fetchone()
        conn.commit()

        @contextmanager
        def connection():
            yield conn

        with patch.object(db, "connection", connection):
            for case in plan["cases"]:
                anchor_matches = None
                if case["kind"] == "negative_probe":
                    anchor_matches = conn.execute(
                        """SELECT count(*) AS n FROM kb_chunks c
                        JOIN kb_documents d ON d.id=c.document_id
                        JOIN kb_collections k ON k.id=d.collection_id
                        WHERE k.slug=%s AND d.enabled AND d.status='active'
                          AND c.active AND d.access_tier='internal'
                          AND strpos(lower(d.title || ' ' || c.content), lower(%s)) > 0""",
                        (plan["collection"], case["synthetic_anchor"]),
                    ).fetchone()["n"]
                    assert anchor_matches == 0, "synthetic negative anchor exists in corpus"
                start = time.monotonic()
                rows = db.search_chunks(
                    collection_slug=plan["collection"], query=case["query"],
                    query_embedding=None, retrieval_channels=["lexical", "exact"],
                    top_k=5, access_tiers=["internal"], metadata_filter=None,
                    knowledge_types=None, as_of=date.fromisoformat(plan["as_of"]),
                    actor="frozen-local-evaluation",
                )
                rows = governance_rerank(rows, as_of=date.fromisoformat(plan["as_of"]))
                hits = [{"knowledge_id": r["external_id"].removesuffix(".md"),
                         "chunk_index": r["chunk_index"], "score": r["score"],
                         "content_sha256": hashlib.sha256(r["content"].encode()).hexdigest(),
                         "access_tier": r["access_tier"]} for r in rows]
                assert all(h["knowledge_id"] in active_ids and h["access_tier"] == "internal" for h in hits)
                rank = next((i for i, h in enumerate(hits, 1)
                             if h["knowledge_id"] in case["acceptable_ids"]), None)
                report["results"].append({"id": case["id"], "kind": case["kind"],
                    "acceptable_rank": rank, "hits": hits,
                    "synthetic_anchor_corpus_matches": anchor_matches,
                    "elapsed_ms": round((time.monotonic() - start) * 1000)})
                save()
        report["after"] = conn.execute(stats).fetchone()
    assert report["before"] == report["after"], "database snapshot drift"
    positive = [r for r in report["results"] if r["kind"] == "positive"]
    negative = [r for r in report["results"] if r["kind"] == "negative_probe"]
    report["summary"] = {"positive_cases": len(positive),
        "positive_document_hit_at_5": sum(r["acceptable_rank"] is not None for r in positive),
        "negative_probes": len(negative), "negative_probes_empty": sum(not r["hits"] for r in negative),
        "database_snapshot_unchanged": True}
    report["status"] = "completed"
    report["limits"] = ["Assistant authored labels; not a blinded human benchmark.",
        "Document hit is not claim coverage; chunk hashes permit later evidence review.",
        "Negative probe nonempty is a review signal, not proof that an answer was generated.",
        "No production deployment, HTTP request, embedding or database audit mutation."]
    save()
    print(json.dumps(report["summary"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--dsn", default="dbname=paishu_knowledge")
    args = parser.parse_args()
    evaluate(args.cases, args.output, args.dsn)
