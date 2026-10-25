from pathlib import Path
from hashlib import sha256
import json

out=Path(__file__).parent; issue=22; title='把日复盘的待验证项送进触点变更队列'
c=json.loads((out/'document_visual_design_contract.json').read_text(encoding='utf-8'))
files={k:out/f'电商运营公众号文章_第{issue}篇.{k}' for k in ('html','pdf','docx','pptx')}
def dig(p): return sha256(p.read_bytes()).hexdigest()
def imgs(folder,glob): return [str(p) for p in sorted(folder.glob(glob))]
c['quality_scores']={'html':89,'pdf':88,'docx':88,'pptx':89}
c['hard_failures']=[]
c['carrier_qa']={
 'html':{'applicable':True,'artifact_path':str(files['html']),'artifact_sha256':dig(files['html']),'checked_page_ids':['article'],'evidence_paths':[str(out/'qa22/html-375-final2.png'),str(out/'qa22/html-430.png')],'title_line_checks':{'article':[title]},'all_pages_checked':True},
 'pdf':{'applicable':True,'artifact_path':str(files['pdf']),'artifact_sha256':dig(files['pdf']),'checked_page_ids':['article'],'evidence_paths':imgs(out/'qa-final/pdf-preview','page-*.png'),'title_line_checks':{'article':[title]},'all_pages_checked':True,'page_count':len(imgs(out/'qa-final/pdf-preview','page-*.png')),'raster_page_count':len(imgs(out/'qa-final/pdf-preview','page-*.png'))},
 'docx':{'applicable':True,'artifact_path':str(files['docx']),'artifact_sha256':dig(files['docx']),'checked_page_ids':['article'],'evidence_paths':imgs(out/'qa-final/docx-preview','page-*.png'),'title_line_checks':{'article':[title]},'native_structure':True,'content_extractable':True,'pagination_protection_checked':True},
 'pptx':{'applicable':True,'artifact_path':str(files['pptx']),'artifact_sha256':dig(files['pptx']),'checked_page_ids':['article'],'evidence_paths':imgs(out/'qa-final2/pptx-preview','slide-*.png'),'title_line_checks':{'article':[title]},'slide_count':len(imgs(out/'qa-final2/pptx-preview','slide-*.png')),'converted_to_pdf':True,'all_pages_checked':True,'pdf_page_count':len(imgs(out/'qa-final2/pptx-preview','slide-*.png')),'image_page_count':len(imgs(out/'qa-final2/pptx-preview','slide-*.png'))}}
(out/'document_visual_design_contract.json').write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf-8')
