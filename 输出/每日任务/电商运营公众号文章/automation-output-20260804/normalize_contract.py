from pathlib import Path
import json

path = Path(__file__).parent / 'document_visual_design_contract.json'
payload = json.loads(path.read_text(encoding='utf-8'))
page = payload['pages'][0]
page['page_id'] = 'article'
page['archetype'] = 'article'
payload['pages'] = [page]
path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
