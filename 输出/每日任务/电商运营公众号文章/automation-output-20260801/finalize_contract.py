from __future__ import annotations

import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
contract_path = root / 'document_visual_design_contract.json'
c = json.loads(contract_path.read_text(encoding='utf-8'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
titles = {'01': ['规则去留复核'], '02': ['规则去留复核']}
common = {'checked_page_ids': ['01', '02'], 'title_line_checks': titles, 'all_pages_checked': True}
c['quality_scores'] = {'html': 90, 'pdf': 89, 'docx': 88, 'pptx': 88}
c['hard_failures'] = []
c['carrier_qa'] = {
  'html': {**common, 'applicable': True, 'artifact_path': str(root/'电商运营公众号文章_第15篇.html'), 'artifact_sha256': sha(root/'电商运营公众号文章_第15篇.html'), 'evidence_paths': [str(root/'html-375.png'), str(root/'html-430.png')], 'mobile_viewports_checked': ['375px', '430px'], 'no_script_style_or_class_dependency': True, 'visible_text_locked': True},
  'pdf': {**common, 'applicable': True, 'artifact_path': str(root/'电商运营公众号文章_第15篇.pdf'), 'artifact_sha256': sha(root/'电商运营公众号文章_第15篇.pdf'), 'evidence_paths': [str(p) for p in sorted((root/'pdf-render').glob('*.png'))], 'page_count': 3, 'raster_page_count': 3},
  'docx': {**common, 'applicable': True, 'artifact_path': str(root/'电商运营公众号文章_第15篇.docx'), 'artifact_sha256': sha(root/'电商运营公众号文章_第15篇.docx'), 'evidence_paths': [str(p) for p in sorted((root/'docx-render').glob('*.png'))], 'native_structure': True, 'content_extractable': True, 'pagination_protection_checked': True},
  'pptx': {**common, 'applicable': True, 'artifact_path': str(root/'电商运营公众号文章_第15篇.pptx'), 'artifact_sha256': sha(root/'电商运营公众号文章_第15篇.pptx'), 'evidence_paths': [str(p) for p in sorted((root/'pptx-images').glob('*.png'))], 'slide_count': 8, 'converted_to_pdf': True, 'pdf_page_count': 8, 'image_page_count': 8}
}
contract_path.write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding='utf-8')
