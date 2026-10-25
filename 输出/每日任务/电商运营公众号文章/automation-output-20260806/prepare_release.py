from pathlib import Path
from hashlib import sha256
import json

out=Path(__file__).parent
issue=20
title='更新记录越积越多，哪些规则该撤回，哪些需要重新验证？'
html_path=out/f'电商运营公众号文章_第{issue}篇.html'
source=html_path.read_text(encoding='utf-8').replace('</head>','<style>@page { size: A4; margin: 21mm; } body { background: #edf1ee !important; } main { max-width: none !important; padding: 0 !important; } section { margin-top: 31px !important; } section p { font-size: 15px !important; line-height: 1.85 !important; margin-bottom: 14px !important; } section h2 { margin-bottom: 12px !important; } footer { margin-top: 26px !important; }</style></head>')
(out/'_print_source_issue20.html').write_text(source,encoding='utf-8')
contract=json.loads((out/'document_visual_design_contract.json').read_text(encoding='utf-8'))
article=contract['pages'][0].copy(); article.update({'page_id':'article','archetype':'article','title_text':title,'title_line_break_lock':[title]})
contract['pages']=[article]
(out/'document_visual_design_contract.json').write_text(json.dumps(contract,ensure_ascii=False,indent=2),encoding='utf-8')
