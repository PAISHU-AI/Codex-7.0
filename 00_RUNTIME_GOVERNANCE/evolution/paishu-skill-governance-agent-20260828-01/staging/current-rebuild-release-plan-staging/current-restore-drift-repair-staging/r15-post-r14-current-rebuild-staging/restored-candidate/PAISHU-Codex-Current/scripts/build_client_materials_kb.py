#!/usr/bin/env python3
"""Rebuild the SQLite projection for the client materials intake knowledge asset."""
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
KB = ROOT / 'knowledge-retrieval/02_SOP/client-materials-intake'
DB = KB / 'data/client_materials_knowledge.sqlite3'

SECTIONS = [
    ('project', '项目基本信息', 1),
    ('image', '图片素材需求', 2),
    ('video', '短视频素材需求', 3),
    ('brand_compliance', '品牌、产品与合规资料', 4),
    ('rights_security', '版权、授权与信息安全', 5),
    ('delivery', '交付与验收', 6),
]

REQUIREMENTS = [
    ('project','project.brand_name','品牌/公司名称','关联品牌与资料','required'),
    ('project','project.project_name','项目名称/产品名称','生成文件名和检索标签','required'),
    ('project','project.contact','对接人及联系方式','资料补交与反馈','required'),
    ('project','project.goal','本次项目目标','区分上新、转化、种草、品牌或活动','required'),
    ('project','project.channels','目标平台/渠道','决定尺寸、时长和发布要求','required'),
    ('project','project.audience_scene','目标受众与使用场景','决定内容方向和镜头场景','required'),
    ('project','project.timeline','素材截止与上线时间','排期与交付验收','required'),
    ('project','project.budget_boundary','预算或制作边界','判断制作范围','optional'),
    ('image','image.types','图片类型','产品白底图、主图、海报、详情页、场景图、信息图、对比图、参数图、活动图、品牌图、小红书配图等','required'),
    ('image','image.specs','尺寸与比例','按平台分别填写具体像素或比例','required'),
    ('image','image.language','语言版本','中文、英文、双语或其他语言','required'),
    ('image','image.style','风格与色调','风格、色彩、参考品牌/图片和禁用元素','required'),
    ('image','image.outputs','输出格式与源文件','JPG、PNG、透明底、PDF、PSD、AI等','required'),
    ('video','video.types','视频类型','产品展示、种草、带货、科普、剧情、对比、混剪、品牌宣传等','required'),
    ('video','video.specs','时长与画面比例','按平台和版本分别填写','required'),
    ('video','video.audio_subtitle','语言、配音与字幕','配音语言、音色、字幕样式和禁用词','required'),
    ('video','video.quantity','交付数量与批次','首批数量、后续产量和每条版本数','required'),
    ('video','video.source_assets','视频与音频输入素材','实拍、口播、品牌视频、历史投放、BGM和第三方资产','required'),
    ('brand_compliance','brand.product_docs','产品说明书/使用手册','用途、参数、用法、注意事项和适用范围','required'),
    ('brand_compliance','brand.certificates','检测、认证、专利文件','证书编号、有效期、适用产品和可公开范围','required'),
    ('brand_compliance','brand.story_copy','品牌故事与固定话术','品牌理念、历程、卖点、禁用表达和客服口径','required'),
    ('brand_compliance','brand.links_data','店铺、账号、竞品链接与历史数据','链接授权、平台、时间、版本和可公开数据范围','optional'),
    ('brand_compliance','brand.compliance_limits','广告与行业合规限制','敏感词、功效禁区、平台限制和免责声明','required'),
    ('rights_security','rights.copyright','素材版权与商标使用','所有权、授权范围、期限和使用平台','required'),
    ('rights_security','rights.people_audio','人物肖像与声音授权','人物、口播、场地及声音的授权情况','required'),
    ('rights_security','rights.ai_processing','AI处理授权','是否允许AI生成、编辑或上传第三方模型/平台','required'),
    ('rights_security','rights.privacy','隐私与敏感信息脱敏','订单、手机号、地址、身份证和客户资料等','required'),
    ('delivery','delivery.schedule','交付批次','每批日期和上线节点','required'),
    ('delivery','delivery.acceptance','验收标准与修改轮次','尺寸、时长、平台、文案、品牌、合规和修改范围','required'),
    ('delivery','delivery.feedback_owner','统一反馈人与最终确认人','避免多头反馈，锁定发布前责任人','required'),
    ('delivery','delivery.archive','文件命名与归档','文件夹、命名规则、源文件和长期保管','required'),
]

CARDS = [
    ('RAG-CLIENT-MATERIALS-001','客户第一次需要提交哪些基本信息？','客户素材采集表先填什么？新项目要收集哪些项目资料？做素材前要问客户什么？','先收集品牌/公司名称、项目名称或产品名称、对接人及联系方式、本次项目目标、目标平台/渠道、目标受众与使用场景、素材提交截止时间和计划上线时间。预算或制作边界如果已确定，也应一并记录。','project'),
    ('RAG-CLIENT-MATERIALS-002','客户需要提供哪些视频素材？','做短视频要客户给什么？AI视频的输入素材有哪些？视频素材缺什么？','通常需要产品多角度实拍视频、产品白底图、使用场景实拍视频、口播或讲解原始素材、品牌宣传视频、历史投放表现好的视频、音乐或配音偏好，以及字体、贴纸、音效等第三方资产信息。人物、音乐、字体、场地等素材还要确认授权范围。','video'),
    ('RAG-CLIENT-MATERIALS-003','哪些内容不能直接当成客户已确认信息？','哪些卖点需要客户审核？功效和认证能不能直接写？竞品截图能不能直接用？','价格、参数、卖点数据、功效、认证、专利、对比结论、客户案例、用户评价、人物肖像、音乐、字体、第三方图片和竞品内容都不能默认视为已确认或已授权。缺少依据时标记为“待补充”，存在推断或来源冲突时标记为“待审核”，并由客户最终确认。','brand_compliance'),
    ('RAG-CLIENT-MATERIALS-004','客户素材项目交付前还要确认什么？','怎么避免客户反复改稿？交付验收要写哪些内容？谁负责最终确认？','交付前应确认交付批次、文件类型、尺寸/时长/平台适配、文案准确性、品牌一致性、合规性、包含的修改轮次、统一反馈人、反馈渠道、最终确认人、文件命名和归档位置。客户或品牌方应在发布前审核最终版本。','delivery'),
]

def main():
    DB.parent.mkdir(parents=True, exist_ok=True)
    if DB.exists(): DB.unlink()
    con = sqlite3.connect(DB)
    con.executescript('''
    PRAGMA foreign_keys = ON;
    CREATE TABLE knowledge_items (
      id TEXT PRIMARY KEY, title TEXT NOT NULL, category TEXT NOT NULL,
      type TEXT NOT NULL, owner TEXT NOT NULL, status TEXT NOT NULL,
      source_ref TEXT NOT NULL, version TEXT NOT NULL, last_reviewed TEXT NOT NULL,
      access_tier TEXT NOT NULL, confidence TEXT NOT NULL
    );
    CREATE TABLE sections (
      code TEXT PRIMARY KEY, title TEXT NOT NULL, sort_order INTEGER NOT NULL
    );
    CREATE TABLE requirements (
      id INTEGER PRIMARY KEY AUTOINCREMENT, section_code TEXT NOT NULL,
      code TEXT UNIQUE NOT NULL, label TEXT NOT NULL, purpose TEXT NOT NULL,
      required_level TEXT NOT NULL CHECK(required_level IN ('required','optional')),
      FOREIGN KEY(section_code) REFERENCES sections(code)
    );
    CREATE TABLE retrieval_cards (
      id TEXT PRIMARY KEY, question TEXT NOT NULL, aliases TEXT NOT NULL,
      answer TEXT NOT NULL, section_code TEXT NOT NULL,
      FOREIGN KEY(section_code) REFERENCES sections(code)
    );
    CREATE TABLE client_projects (
      id TEXT PRIMARY KEY, brand_name TEXT NOT NULL, project_name TEXT NOT NULL,
      status TEXT NOT NULL CHECK(status IN ('intake','review','approved','archived')),
      template_id TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
      access_tier TEXT NOT NULL CHECK(access_tier IN ('internal','confidential')),
      FOREIGN KEY(template_id) REFERENCES knowledge_items(id)
    );
    CREATE TABLE project_answers (
      project_id TEXT NOT NULL, requirement_code TEXT NOT NULL, value_text TEXT NOT NULL,
      answer_status TEXT NOT NULL CHECK(answer_status IN ('provided','待补充','待审核','not_applicable')),
      source_ref TEXT, notes TEXT, updated_at TEXT NOT NULL,
      PRIMARY KEY(project_id, requirement_code),
      FOREIGN KEY(project_id) REFERENCES client_projects(id) ON DELETE CASCADE,
      FOREIGN KEY(requirement_code) REFERENCES requirements(code)
    );
    CREATE INDEX idx_requirements_section ON requirements(section_code);
    CREATE INDEX idx_cards_section ON retrieval_cards(section_code);
    CREATE INDEX idx_cards_question ON retrieval_cards(question);
    CREATE INDEX idx_project_answers_status ON project_answers(project_id, answer_status);
    ''')
    con.execute('INSERT INTO knowledge_items VALUES (?,?,?,?,?,?,?,?,?,?,?)', (
        'SOP-CLIENT-MATERIALS-001','客户素材与资料需求清单知识库','02_SOP','checklist-and-intake-schema',
        'PAISHU 项目助手 + 内容生产负责人','active','客户素材需求清单.docx; 客户素材需求清单_修订完善版.docx',
        'v1.0','2026-07-12','internal','high'))
    con.executemany('INSERT INTO sections VALUES (?,?,?)', SECTIONS)
    con.executemany('INSERT INTO requirements(section_code,code,label,purpose,required_level) VALUES (?,?,?,?,?)', REQUIREMENTS)
    con.executemany('INSERT INTO retrieval_cards VALUES (?,?,?,?,?)', CARDS)
    con.commit(); con.close()
    print(f'created {DB}')

if __name__ == '__main__': main()
