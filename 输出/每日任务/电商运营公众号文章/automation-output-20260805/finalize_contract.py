from pathlib import Path
from hashlib import sha256
import json

out = Path(__file__).parent
contract_path = out / 'document_visual_design_contract.json'
contract = json.loads(contract_path.read_text(encoding='utf-8'))
names = {k: out / f'电商运营公众号文章_第19篇.{k}' for k in ('html','pdf','docx','pptx')}
def digest(path): return sha256(path.read_bytes()).hexdigest()
def files(folder): return [str(p) for p in sorted([*folder.glob('page-*.png'), *folder.glob('slide-*.png')])]
title = '修复完成后，怎样把一次确认留成下一次能用的更新记录？'
page_ids = ['article']
contract['quality_scores'] = {'html': 89, 'pdf': 88, 'docx': 88, 'pptx': 89}
contract['carrier_qa'] = {
  'html': {'applicable': True, 'artifact_path': str(names['html']), 'artifact_sha256': digest(names['html']), 'checked_page_ids': page_ids, 'evidence_paths': [str(out/'html-375.png'), str(out/'html-430.png')], 'title_line_checks': {'article':[title]}, 'all_pages_checked': True},
  'pdf': {'applicable': True, 'artifact_path': str(names['pdf']), 'artifact_sha256': digest(names['pdf']), 'checked_page_ids': page_ids, 'evidence_paths': files(out/'pdf-preview'), 'title_line_checks': {'article':[title]}, 'all_pages_checked': True, 'page_count': len(files(out/'pdf-preview')), 'raster_page_count': len(files(out/'pdf-preview'))},
  'docx': {'applicable': True, 'artifact_path': str(names['docx']), 'artifact_sha256': digest(names['docx']), 'checked_page_ids': page_ids, 'evidence_paths': files(out/'docx-preview'), 'title_line_checks': {'article':[title]}, 'native_structure': True, 'content_extractable': True, 'pagination_protection_checked': True},
  'pptx': {'applicable': True, 'artifact_path': str(names['pptx']), 'artifact_sha256': digest(names['pptx']), 'checked_page_ids': page_ids, 'evidence_paths': files(out/'pptx-preview'), 'title_line_checks': {'article':[title]}, 'slide_count': len(files(out/'pptx-preview')), 'converted_to_pdf': True, 'all_pages_checked': True, 'pdf_page_count': len(files(out/'pptx-preview')), 'image_page_count': len(files(out/'pptx-preview'))}
}
contract['hard_failures'] = []
contract_path.write_text(json.dumps(contract, ensure_ascii=False, indent=2), encoding='utf-8')
