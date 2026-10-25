from paihang_kb.overview import extract_overview


def test_extract_overview_uses_real_document_paragraphs_and_skips_frontmatter():
    content = """---
title: Example
owner: <UserName>
---

# 客户素材需求清单

客户需要提供品牌资料、产品说明和目标受众信息。

还需要确认交付渠道、发布时间与合规边界。
"""

    overview = extract_overview(content, max_chars=120)

    assert "客户需要提供品牌资料" in overview
    assert "交付渠道" in overview
    assert "owner: <UserName>" not in overview


def test_extract_overview_is_bounded_without_cutting_to_empty_text():
    overview = extract_overview("这是正文。" * 200, max_chars=80)

    assert 1 <= len(overview) <= 80
    assert overview.endswith("…")
