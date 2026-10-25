"""Policy-bound online reranking; governed source rows remain authoritative."""
from __future__ import annotations
from functools import lru_cache
import hashlib
import json
import math
import os
from pathlib import Path
import re
from collections import Counter
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen, build_opener, ProxyHandler, HTTPRedirectHandler
import time
import uuid
from .config import default_env_file, get_settings
MAX_CANDIDATE_CHUNKS = 100
ENDPOINT = 'https://api.siliconflow.cn/v1/rerank'
MODEL = 'Qwen/Qwen3-Reranker-0.6B'
INSTRUCTION = 'Given a user query, retrieve relevant passages that answer the query.'

class RerankingUnavailable(RuntimeError):
    """Reranking cannot proceed within the approved data and service boundary."""

def structural_units(original: str, projected: str) -> list[dict]:
    lines = projected.splitlines(keepends=True)
    groups = []
    current = []
    headings = []
    context = []
    fence = None

    def flush():
        nonlocal current, context
        if current:
            text = ''.join(current).strip()
            if text:
                groups.append((text, list(context)))
        current = []
        context = list(headings)
    for line in lines:
        stripped = line.strip()
        fm = re.match('^(`{3,}|~{3,})', stripped)
        if fm:
            if fence is None:
                fence = fm.group(1)[0]
            elif fm.group(1)[0] == fence:
                fence = None
            current.append(line)
            continue
        if fence is not None:
            current.append(line)
            continue
        h = re.match('^(#{1,6})\\s+(.+?)\\s*$', stripped)
        if h:
            flush()
            level = len(h.group(1))
            headings = [x for x in headings if len(x.split(' ', 1)[0]) < level] + [stripped]
            context = list(headings)
            continue
        if not stripped:
            flush()
            continue
        if re.match('^[-*+]\\s+\\S.*[:：]\\s*$', line):
            flush()
        current.append(line)
    flush()
    out = []
    seen = set()
    cursor = 0
    for text, context in groups:
        key = (text, tuple(context))
        if key in seen:
            continue
        seen.add(key)
        start = original.find(text, cursor)
        if start < 0:
            start = original.find(text)
        if start < 0:
            continue
        end = start + len(text)
        cursor = end
        out.append({'body': text, 'heading_context': context, 'model_text': '\n'.join(context + [text]), 'original_start_char': start, 'original_end_char': end, 'body_sha256': hashlib.sha256(text.encode()).hexdigest(), 'kind': 'structural_block'})
    return out

def select_ranked_documents(query: str, rows: list[dict[str, Any]], scores: list[float], top_k: int) -> list[dict[str, Any]]:
    """Semantic order, literal identity protection, stable ties, one chunk/document."""
    if len(rows) != len(scores) or any((not math.isfinite(s) for s in scores)):
        raise RerankingUnavailable('invalid local ranking scores')
    candidates = []
    for row, score in zip(rows, scores):
        item = dict(row)
        metadata = item.get('document_metadata') or {}
        nested = metadata.get('asset_metadata') or {}
        asset_id = item.get('asset_id') or metadata.get('id') or nested.get('id')
        identities = {str(value).casefold() for value in (item.get('external_id'), asset_id, item.get('title')) if value is not None}
        item['exact_literal_match'] = query.casefold() in identities
        item['rerank_score'] = score
        item['retrieval_channels'] = sorted(set(item.get('retrieval_channels') or []) | {'rerank_siliconflow'})
        candidates.append(item)
    candidates.sort(key=lambda item: (-int(bool(item.get('governance_eligible'))), -int(item['exact_literal_match']), -item['rerank_score'], -float(item.get('governance_score') or 0.0), -float(item.get('retrieval_score') or item.get('score') or 0.0), str(item.get('external_id')), item['chunk_index'], str(item.get('chunk_id', ''))))
    selected, seen = ([], set())
    for row in candidates:
        identity = row['external_id']
        if identity not in seen:
            seen.add(identity)
            selected.append(row)
    high = [row for row in selected if row['rerank_score'] >= 0.5]
    if len(high) < top_k:
        return selected[:top_k]
    literal = [row for row in selected if row.get('exact_literal_match')]
    if len(literal) >= top_k:
        return literal[:top_k]
    diverse = list(literal)
    counts = Counter((row.get('_source_asset', row['external_id']) for row in literal))
    seen = {row['external_id'] for row in literal}
    for row in high:
        family = row.get('_source_asset', row['external_id'])
        if row['external_id'] in seen or counts[family] >= max(1, top_k // 2):
            continue
        diverse.append(row)
        seen.add(row['external_id'])
        counts[family] += 1
        if len(diverse) == top_k:
            return diverse
    return selected[:top_k]

class NoRedirect(HTTPRedirectHandler):

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise RerankingUnavailable('reranker_redirect_rejected')

def payload_for(query: str, documents: list[str]) -> dict:
    if not isinstance(query, str) or not query.strip() or len(query) > 512:
        raise ValueError('query outside frozen512 character bound')
    if not 1 <= len(documents) <= 1024 or any((not isinstance(d, str) or not d.strip() for d in documents)):
        raise ValueError('documents outside frozen1..1024 candidate bound')
    payload = {'model': MODEL, 'query': query, 'instruction': INSTRUCTION, 'documents': documents, 'top_n': len(documents), 'return_documents': False}
    if len(json.dumps(payload, ensure_ascii=False).encode()) > 1048576:
        raise ValueError('rerank payload exceeds frozen1MiB bound')
    return payload

def remote_score(payload: dict, api_key: str, *, timeout_seconds: int=100) -> tuple[list[float], dict]:
    if payload != payload_for(payload['query'], payload['documents']):
        raise ValueError('unexpected rerank payload fields')
    if not api_key:
        raise RerankingUnavailable('existing_siliconflow_key_unavailable')
    request = Request(ENDPOINT, data=json.dumps(payload, ensure_ascii=False).encode(), method='POST', headers={'Authorization': 'Bearer ' + api_key, 'Content-Type': 'application/json', 'Accept': 'application/json', 'X-Trace-Id': str(uuid.uuid4())})
    started = time.monotonic()
    opener = build_opener(ProxyHandler({}), NoRedirect())
    try:
        with opener.open(request, timeout=timeout_seconds) as response:
            raw = response.read(2 * 1024 * 1024 + 1)
            trace = response.headers.get('x-siliconcloud-trace-id')
    except HTTPError as e:
        raise RerankingUnavailable('siliconflow_http_' + str(e.code)) from None
    except (URLError, TimeoutError, OSError) as e:
        raise RerankingUnavailable('siliconflow_transport_' + type(e).__name__) from None
    if time.monotonic() - started > 110:
        raise RerankingUnavailable('rerank_request_wall_time_budget_exceeded')
    if len(raw) > 2 * 1024 * 1024:
        raise RerankingUnavailable('rerank_response_size_exceeded')
    try:
        value = json.loads(raw)
    except (ValueError, UnicodeError):
        raise RerankingUnavailable('rerank_response_invalid_json') from None
    if not isinstance(value, dict):
        raise RerankingUnavailable('rerank_response_invalid_shape')
    results = value.get('results')
    n = len(payload['documents'])
    if not isinstance(results, list) or len(results) != n:
        raise RerankingUnavailable('rerank_response_result_count_mismatch')
    scores = [None] * n
    indices = set()
    for result in results:
        if not isinstance(result, dict):
            raise RerankingUnavailable('rerank_response_invalid_result')
        index = result.get('index')
        s = result.get('relevance_score')
        if isinstance(index, bool) or not isinstance(index, int) or (not 0 <= index < n) or (index in indices):
            raise RerankingUnavailable('rerank_response_invalid_index')
        if isinstance(s, bool) or not isinstance(s, (int, float)) or (not math.isfinite(s)) or (not 0 <= s <= 1):
            raise RerankingUnavailable('rerank_response_invalid_score')
        indices.add(index)
        scores[index] = float(s)
    usage = value.get('meta', {})
    tokens = value.get('tokens')
    if not isinstance(usage, dict):
        usage = {}
    sanitized = {k: usage[k] for k in ['tokens', 'billed_units'] if isinstance(usage.get(k), dict)}
    if isinstance(tokens, dict):
        sanitized['tokens'] = tokens
    return (scores, {'trace_id': trace, 'response_id': value.get('id') if isinstance(value.get('id'), str) else None, 'usage': sanitized, 'elapsed_seconds': round(time.monotonic() - started, 3), 'returned_document_text_retained': False})

class SiliconFlowReranker:

    def __init__(self, policy_path: Path):
        try:
            if policy_path.is_symlink():
                raise ValueError('symbolic policy file')
            self.policy = json.loads(policy_path.read_text())
            if self.policy['model'] != MODEL or self.policy['endpoint'] != ENDPOINT:
                raise ValueError('unapproved reranker target')
            if self.policy['permitted_access_tiers'] != ['public', 'internal']:
                raise ValueError('invalid external processing tiers')
            if not isinstance(self.policy.get('collection_slug'), str) or not self.policy['collection_slug'].strip():
                raise ValueError('missing approved collection')
            for row in self.policy['approved_documents']:
                if not isinstance(row.get('canonical_document'), str) or not row['canonical_document'].strip():
                    raise ValueError('missing canonical source address')
            self.document_fingerprints = {row['external_id']: (row['canonical_document_sha256'].removeprefix('sha256:'), row['access_tier']) for row in self.policy['approved_documents']}
            self.document_policies = {row['external_id']: row for row in self.policy['approved_documents']}
            self.approved = {(row['external_id'], chunk['chunk_index']): chunk for row in self.policy['approved_documents'] for chunk in row['chunks']}
            if not self.approved:
                raise ValueError('empty source approval')
        except (KeyError, ValueError, OSError, TypeError) as error:
            raise RerankingUnavailable(type(error).__name__) from error

    def rerank(self, query: str, rows: list[dict[str, Any]], top_k: int) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        if not rows:
            return ([], self.receipt(0, requests=0))
        if len(rows) > MAX_CANDIDATE_CHUNKS:
            raise RerankingUnavailable('candidate limit exceeded')
        for row in rows:
            if row['access_tier'] not in ('public', 'internal'):
                raise RerankingUnavailable('confidential content stays local')
            if self.document_fingerprints.get(row['external_id']) != (row.get('document_content_hash'), row['access_tier']):
                raise RerankingUnavailable('document outside approved version or access tier')
            actual = hashlib.sha256(row['content'].encode()).hexdigest()
            if self.approved.get((row['external_id'], row['chunk_index']), {}).get('content_sha256') != actual:
                raise RerankingUnavailable('candidate outside approved source fingerprint')
            expected = self.document_policies[row['external_id']].get('provenance_sha256')
            actual_provenance = hashlib.sha256(json.dumps({name: row.get(name) for name in ['title', 'source_uri', 'owner', 'last_reviewed_at', 'document_metadata']}, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()
            if expected != actual_provenance:
                raise RerankingUnavailable('source provenance drift')
        key = get_settings().embedding_api_key
        if not key:
            raise RerankingUnavailable('missing SiliconFlow credential')
        documents, unit_owners, identities, nonempty = ([], [], {}, set())
        for parent, row in enumerate(rows):
            rule = self.approved[row['external_id'], row['chunk_index']]
            body = ''.join((row['content'][a:b] for a, b in rule['keep_spans'])).strip()
            if hashlib.sha256(body.encode()).hexdigest() != rule['projected_body_sha256']:
                raise RerankingUnavailable('source projection fingerprint mismatch')
            units = structural_units(row['content'], body)
            if not units:
                continue
            nonempty.add(parent)
            for text in [body, *(unit['model_text'] for unit in units)]:
                document = row['title'] + '\n' + text
                digest = hashlib.sha256(document.encode()).hexdigest()
                if digest not in identities:
                    identities[digest] = len(documents)
                    documents.append(document)
                    unit_owners.append([])
                if parent not in unit_owners[identities[digest]]:
                    unit_owners[identities[digest]].append(parent)
        if not documents or len(documents) > 1024:
            raise RerankingUnavailable('complete evidence outside unit bound')
        payload = {'model': MODEL, 'query': query, 'documents': documents, 'instruction': INSTRUCTION, 'top_n': len(documents), 'return_documents': False}
        encoded = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        if len(query) > 512 or len(encoded) > 1048576:
            raise RerankingUnavailable('external input bound exceeded; no truncation')
        scores, provider_receipt = remote_score(payload, key)
        receipt = self.receipt(len(rows), requests=1)
        receipt.update(provider_receipt)
        receipt['request_sha256'] = hashlib.sha256(encoded).hexdigest()
        parent_scores = [0.0] * len(rows)
        for value, parents in zip(scores, unit_owners):
            for parent in parents:
                parent_scores[parent] = max(parent_scores[parent], value)
        candidates, selected_scores = ([], [])
        for i, row in enumerate(rows):
            if i not in nonempty:
                continue
            item = dict(row)
            canonical = self.document_policies[row['external_id']]['canonical_document']
            item['_source_asset'] = canonical.split('/10_知识文档_KB/', 1)[0]
            item['scope_evidence'] = self.document_policies[row['external_id']].get('scope_evidence') or []
            candidates.append(item)
            selected_scores.append(parent_scores[i])
        receipt['evidence_units_sent'] = len(documents)
        return (select_ranked_documents(query, candidates, selected_scores, top_k), receipt)

    @staticmethod
    def receipt(candidate_count: int, *, requests: int) -> dict[str, Any]:
        return {'status': 'applied', 'provider': 'siliconflow', 'model': MODEL, 'provider_weight_revision': 'not_exposed', 'candidate_count': candidate_count, 'requests': requests, 'retry': False, 'confidential_sent': False, 'original_content_preserved': True, 'score_is_factual_confidence': False}

@lru_cache(maxsize=1)
def get_reranker() -> SiliconFlowReranker | None:
    configured = os.environ.get('PAISHU_KB_RERANK_POLICY')
    path = Path(configured) if configured else default_env_file().parent / 'rerank-policy.json'
    if not path.is_absolute():
        raise RerankingUnavailable('policy path must be absolute')
    if not path.exists():
        if configured:
            raise RerankingUnavailable('configured rerank policy missing')
        return None
    return SiliconFlowReranker(path)
