from datetime import date
import asyncio
import json
import unittest
from unittest.mock import patch

from pydantic import ValidationError

from paishu_kb import main
from paishu_kb.knowledge_os import build_context_pack, route_query


def compile_pack(query="ZXQ9047的保修多久？", content="通用售后方法。", **kwargs):
    row = {"content": content, "document_metadata": {"knowledge_id": "GENERIC"},
           "verification_issues": kwargs.pop("issues", [])}
    return build_context_pack(query=query, task="有据回答", route=route_query(query, "lexical"),
                              results=kwargs.pop("results", [row]), as_of=date(2026, 9, 30), **kwargs)


class EntityEvidenceTests(unittest.TestCase):
    def test_missing_attached_identifier_retains_general_context(self):
        p = compile_pack(query="烤箱ZXQ9047的保修期限？")
        self.assertEqual(p["entity_evidence"]["missing_entities"], ["zxq9047"])
        self.assertTrue(p["constraints"]["abstain_from_entity_specific_claims"])
        self.assertEqual(len(p["context_items"]), 1)
        self.assertIn("missing_entity_evidence", p["review"]["reason_codes"])

    def test_present_is_not_claim_support(self):
        p = compile_pack(content="ZXQ9047 仅作为举例，未提供保修日期。")
        self.assertEqual(p["entity_evidence"]["status"], "present")
        self.assertEqual(p["entity_evidence"]["claim_support"], "not_assessed")
        self.assertTrue(p["constraints"]["abstain_on_unsupported_claims"])

    def test_case_and_identifier_boundaries(self):
        self.assertEqual(compile_pack(content="zxq9047")['entity_evidence']['status'], 'present')
        for wrong in ("ZXQ90470", "AZXQ9047B", "ZXQ9047-EXTRA"):
            self.assertEqual(compile_pack(content=wrong)['entity_evidence']['status'], 'missing')

    def test_digit_leading_identifiers_adjacent_to_chinese(self):
        for identifier in ('12AB', '2026AB'):
            query = '型号' + identifier + '的保修日期'
            self.assertEqual(compile_pack(query=query)['entity_evidence']['status'], 'missing')
            self.assertEqual(compile_pack(query=query, content=identifier)['entity_evidence']['status'], 'present')
            self.assertEqual(compile_pack(query=query, content=identifier + '9')['entity_evidence']['status'], 'missing')

    def test_explicit_names_multiple_and_deduplicated(self):
        p = compile_pack(query="比较两家门店", content="紫鲸门店资料。",
                         required_entities=["紫鲸门店", "霜环门店", "紫鲸门店"])
        self.assertEqual(p['entity_evidence']['required_entities'], ['紫鲸门店', '霜环门店'])
        self.assertEqual(p['entity_evidence']['missing_entities'], ['霜环门店'])

    def test_truncated_or_hidden_evidence_does_not_count(self):
        p = compile_pack(content="甲" * 1000 + "ZXQ9047", max_context_chars=1000)
        self.assertEqual(p['entity_evidence']['status'], 'missing')
        rows = [{"content": "通用知识", "title": "ZXQ9047", "document_metadata": {"secret": "ZXQ9047"}}]
        self.assertEqual(compile_pack(results=rows)['entity_evidence']['status'], 'missing')

    def test_emitted_citation_id_counts_but_unemitted_does_not(self):
        row = {"content": "退款规则", "document_metadata": {"knowledge_id": "FAQ-0042"}}
        self.assertEqual(compile_pack(query="FAQ-0042", results=[row])['entity_evidence']['status'], 'present')
        row['content'] = ''
        self.assertEqual(compile_pack(query="FAQ-0042", results=[row])['entity_evidence']['status'], 'missing')

    def test_existing_reviews_and_empty_context_preserved(self):
        p = compile_pack(issues=['review_overdue'])
        self.assertEqual(p['review']['reason_codes'], ['missing_entity_evidence', 'review_overdue'])
        self.assertFalse(p['constraints']['execution_authority'])
        p = compile_pack(results=[])
        self.assertEqual(p['review']['reason_codes'], ['missing_entity_evidence', 'no_context'])

    def test_no_entity_is_unassessed_not_verified(self):
        p = compile_pack(query="产品资料怎么整理")
        self.assertEqual(p['entity_evidence']['status'], 'not_requested')
        self.assertEqual(p['entity_evidence']['claim_support'], 'not_assessed')

    def test_explicit_input_validation(self):
        for values in ([" "], ["x"] * 17, ["x" * 201]):
            with self.assertRaises(ValueError):
                compile_pack(required_entities=values)
            with self.assertRaises(ValidationError):
                main.ContextCompileRequest(query="退款问题", task="回答", required_entities=values)

    @patch.object(main, '_execute_search')
    def test_http_contract_forwards_entities_without_service(self, search):
        search.return_value = {"fallback": None, "results": [{"content": "通用方法"}]}
        main.app.dependency_overrides[main.require_api_token] = lambda: "test"
        self.addCleanup(main.app.dependency_overrides.clear)
        # Direct ASGI HTTP exchange, without lifespan, sockets or extra clients.
        body = json.dumps({"query": "保修多久", "task": "回答", "retrieval_mode": "lexical",
                           "required_entities": ["紫鲸产品"]}).encode()
        messages = []

        async def receive():
            return {"type": "http.request", "body": body, "more_body": False}

        async def send(message):
            messages.append(message)

        asyncio.run(main.app({"type": "http", "asgi": {"version": "3.0"},
                    "http_version": "1.1", "method": "POST", "scheme": "http",
                    "path": "/v1/context/compile", "raw_path": b"/v1/context/compile",
                    "query_string": b"", "root_path": "",
                    "headers": [(b"content-type", b"application/json")],
                    "server": ("test", 80), "client": ("test", 1)}, receive, send))
        self.assertEqual(messages[0]['status'], 200)
        response = json.loads(b''.join(m.get('body', b'') for m in messages))
        self.assertEqual(response['entity_evidence']['missing_entities'], ['紫鲸产品'])
        self.assertTrue(response['constraints']['abstain_from_entity_specific_claims'])


if __name__ == '__main__':
    unittest.main()
