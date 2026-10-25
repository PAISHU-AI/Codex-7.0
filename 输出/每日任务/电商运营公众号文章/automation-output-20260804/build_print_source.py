from pathlib import Path

out = Path(__file__).parent
source = (out / '电商运营公众号文章_第18篇.html').read_text(encoding='utf-8')
source = source.replace('</head>', '<style>@page { size: A4; margin: 21mm; } body { background: #e8f0f2 !important; } main { max-width: none !important; padding: 0 !important; }</style></head>')
(out / '_print_source_issue18.html').write_text(source, encoding='utf-8')
