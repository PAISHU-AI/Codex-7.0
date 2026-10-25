from __future__ import annotations
from contextlib import contextmanager
from copy import deepcopy
import hashlib
from io import BytesIO
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch, Mock
from urllib.error import HTTPError

from paishu_kb import reranking


class FakeResponse(BytesIO):
    headers = {'x-siliconcloud-trace-id': 'fixture-trace'}


class RerankingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.row = dict(external_id='fixture-a', chunk_id='a', chunk_index=0,
                        title='资料处理', content='来源冲突时并列保留，标记待审核。',
                        source_uri='fixture://source', access_tier='internal', document_content_hash='fixture-document-hash',
                        document_metadata={'id': 'ASSET-A'}, governance_eligible=True,
                        governance_score=.02, retrieval_score=.015, score=.015,
                        retrieval_channels=['lexical'])
        self.path = Path(self.temp.name) / 'policy.json'
        self.write_policy([self.row])

    def write_policy(self, rows):
        self.path.write_text(json.dumps({
            'model': reranking.MODEL, 'endpoint': reranking.ENDPOINT, 'collection_slug': 'fixture',
            'permitted_access_tiers': ['public', 'internal'],
            'approved_documents': [{'external_id': row['external_id'], 'access_tier': row['access_tier'], 'canonical_document_sha256': row['document_content_hash'],
                'canonical_document': 'fixtures/asset/10_知识文档_KB/fixture.md',
                'provenance_sha256': hashlib.sha256(json.dumps({k: row.get(k) for k in ['title','source_uri','owner','last_reviewed_at','document_metadata']},ensure_ascii=False,sort_keys=True,default=str).encode()).hexdigest(),
                'chunks': [{
                'chunk_index': row['chunk_index'],
                'content_sha256': hashlib.sha256(row['content'].encode()).hexdigest(),
                'keep_spans': [[0,len(row['content'])]],
                'projected_body_sha256': hashlib.sha256(row['content'].encode()).hexdigest(),
            }]} for row in rows],
        }))

    def engine(self):
        return reranking.SiliconFlowReranker(self.path)

    def test_confidential_and_content_drift_block_before_credentials_or_network(self):
        for changes in ({'access_tier': 'confidential'}, {'content': '变化后的正文'},
                        {'external_id': 'unapproved'}, {'chunk_index': 7},
                        {'document_content_hash': 'changed'}, {'access_tier': 'public'}):
            with self.subTest(changes=changes):
                row = self.row | changes
                with patch.object(reranking, 'get_settings') as settings, patch.object(reranking, 'build_opener') as network:
                    with self.assertRaises(reranking.RerankingUnavailable):
                        self.engine().rerank('来源冲突怎么办', [row], 5)
                    settings.assert_not_called()
                    network.assert_not_called()

    def test_success_indices_map_to_original_rows_and_metadata_is_not_outbound(self):
        other = self.row | dict(external_id='fixture-b', chunk_id='b', content='每月分析点击率。')
        self.write_policy([self.row, other])
        before = deepcopy([self.row, other])
        response = FakeResponse(json.dumps({'id': 'response-fixture', 'results': [
            {'index': 1, 'relevance_score': .1}, {'index': 0, 'relevance_score': .9},
        ], 'meta': {'tokens': {'input_tokens': 12}}}).encode())
        with patch.object(reranking, 'get_settings', return_value=SimpleNamespace(embedding_api_key='fixture-key')), patch.object(reranking, 'build_opener', return_value=SimpleNamespace(open=Mock(return_value=response))) as network:
            rows, receipt = self.engine().rerank('来源冲突怎么办', [self.row, other], 5)
        self.assertEqual([r['external_id'] for r in rows], ['fixture-a', 'fixture-b'])
        self.assertEqual(rows[0]['source_uri'], self.row['source_uri'])
        self.assertEqual(rows[0]['content'], self.row['content'])
        self.assertEqual([self.row, other], before)
        payload = json.loads(network.return_value.open.call_args.args[0].data)
        self.assertFalse(payload['return_documents'])
        self.assertEqual(set(payload), {'model', 'query', 'documents', 'instruction', 'top_n', 'return_documents'})
        self.assertNotIn('fixture://', json.dumps(payload))
        self.assertNotIn('fixture-a', json.dumps(payload))
        self.assertEqual(receipt['requests'], 1)
        self.assertFalse(receipt['confidential_sent'])

    def test_invalid_provider_scores_fail_without_retry(self):
        responses = [
            {'results': [{'index': 0, 'relevance_score': .9}, {'index': 0, 'relevance_score': .2}]},
            {'results': [{'index': 9, 'relevance_score': .9}]},
            {'results': [{'index': 0, 'relevance_score': float('nan')}]},
            {'results': []},
        ]
        for value in responses:
            with self.subTest(value=value):
                response = FakeResponse(json.dumps(value).encode())
                with patch.object(reranking, 'get_settings', return_value=SimpleNamespace(embedding_api_key='fixture-key')), patch.object(reranking, 'build_opener', return_value=SimpleNamespace(open=Mock(return_value=response))) as network:
                    with self.assertRaises(reranking.RerankingUnavailable):
                        self.engine().rerank('来源冲突怎么办', [self.row], 5)
                    self.assertEqual(network.return_value.open.call_count, 1)

    def test_provider_errors_are_sanitized_and_not_retried(self):
        error = HTTPError(reranking.ENDPOINT, 429, 'fixture', {}, BytesIO(b'private-body-and-token'))
        with patch.object(reranking, 'get_settings', return_value=SimpleNamespace(embedding_api_key='fixture-key')), patch.object(reranking, 'build_opener', return_value=SimpleNamespace(open=Mock(side_effect=error))) as network:
            with self.assertRaisesRegex(reranking.RerankingUnavailable, '^siliconflow_http_429$'):
                self.engine().rerank('来源冲突怎么办', [self.row], 5)
            self.assertEqual(network.return_value.open.call_count, 1)

    def test_literal_identity_and_document_dedup_do_not_override_governance(self):
        rows = [self.row,
                self.row | dict(chunk_index=1, chunk_id='a1'),
                self.row | dict(external_id='fixture-b', chunk_id='b', governance_eligible=False)]
        hits = reranking.select_ranked_documents('ASSET-A', rows, [.1, .8, .99], 5)
        self.assertEqual([r['external_id'] for r in hits], ['fixture-a', 'fixture-b'])
        self.assertEqual(hits[0]['chunk_index'], 1)
        hits = reranking.select_ranked_documents('fixture-a', [self.row, self.row | dict(external_id='fixture-c')], [.1, .99], 1)
        self.assertEqual(hits[0]['external_id'], 'fixture-a')

    def test_structural_units_preserve_business_schema_and_original_spans(self):
        text = '# 记录规范\n\n- source_ref: 保留真实来源\n- status: 待审核\n\n来源冲突时并列保留。\n'
        units = reranking.structural_units(text, text)
        self.assertIn('source_ref', units[0]['body'])
        self.assertIn('status', units[0]['body'])
        self.assertEqual(len(units), 2)
        for unit in units:
            self.assertEqual(text[unit['original_start_char']:unit['original_end_char']], unit['body'])

    def test_source_diversity_does_not_demote_low_score_supported_context(self):
        rows = [self.row | dict(external_id=str(i), chunk_id=str(i), _source_asset=('a' if i<4 else str(i))) for i in range(8)]
        high = reranking.select_ranked_documents('自然问句',rows,[.99,.98,.97,.96,.92,.9,.89,.88],5)
        self.assertEqual([r['external_id'] for r in high],['0','1','4','5','6'])
        low = reranking.select_ranked_documents('自然问句',rows,[.9,.24,.21,.14,.02,.01,.005,.001],5)
        self.assertEqual([r['external_id'] for r in low],['0','1','2','3','4'])

    def test_empty_and_overbudget_input_do_not_call_provider(self):
        with patch.object(reranking, 'get_settings') as settings, patch.object(reranking, 'build_opener') as network:
            self.assertEqual(self.engine().rerank('来源冲突', [], 5)[0], [])
            with self.assertRaises(reranking.RerankingUnavailable):
                self.engine().rerank('来源冲突', [self.row] * 101, 5)
            settings.assert_not_called()
            network.assert_not_called()

class ScopeContextTests(unittest.TestCase):
    def test_same_document_explicit_scope_is_retained_before_large_body(self):
        from datetime import date
        from paishu_kb.knowledge_os import build_context_pack, route_query
        quote = '<Scope_Boundary>提示词不能改变宿主模型训练或架构。</Scope_Boundary>'
        row = {'title': '架构判断提示词', 'content': '技术规则。' * 400,
               'source_uri': 'fixture://same-document', 'owner': 'test',
               'document_metadata': {'knowledge_type': 'action'},
               'scope_evidence': [{'text': quote, 'source_start_char': 1, 'source_end_char': 56}]}
        pack = build_context_pack(query='提示词能改变训练吗', task='仅根据源证据回答',
                                  route=route_query('提示词能改变训练吗', 'lexical'),
                                  results=[row], max_context_chars=1000, as_of=date(2026,9,30))
        self.assertTrue(pack['context_items'][0]['content'].startswith(quote))
        self.assertEqual(pack['citations'][0]['source_uri'], row['source_uri'])
        self.assertFalse(pack['constraints']['execution_authority'])
        self.assertEqual(row['content'], '技术规则。' * 400)


class PolicySchemaTests(unittest.TestCase):
    setUp = RerankingTests.setUp
    write_policy = RerankingTests.write_policy
    engine = RerankingTests.engine
    def test_missing_required_addresses_fail_before_network(self):
        value = json.loads(self.path.read_text())
        for field in ('collection_slug', 'canonical_document'):
            broken = deepcopy(value)
            if field == 'collection_slug':
                broken.pop(field)
            else:
                broken['approved_documents'][0].pop(field)
            self.path.write_text(json.dumps(broken))
            with patch.object(reranking, 'build_opener') as network:
                with self.assertRaises(reranking.RerankingUnavailable):
                    self.engine()
                network.assert_not_called()


if __name__ == '__main__':
    unittest.main()
