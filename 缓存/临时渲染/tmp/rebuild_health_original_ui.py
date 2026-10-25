from __future__ import annotations

import copy
import base64
import re
from pathlib import Path

from lxml import html


SOURCE = Path(
    "/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/内容成品/"
    "2026-08-05_90天陪跑暗场短剧工作台版_v2/"
    "从诊断到资产化_90天陪跑_暗场短剧工作台版_v2.html"
)
OUT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /tmp/rebuilt-health-original-ui")
ASSET_DIR = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /tmp/health-industry-assets")


def class_pred(name: str) -> str:
    return f"contains(concat(' ', normalize-space(@class), ' '), ' {name} ')"


def by_class(root, name: str, tag: str = "*"):
    return root.xpath(f".//{tag}[{class_pred(name)}]")


def one(items, label: str):
    if len(items) != 1:
        raise ValueError(f"{label}: expected 1, got {len(items)}")
    return items[0]


def set_text(el, value: str) -> None:
    for child in list(el):
        el.remove(child)
    el.text = value


def set_markup(el, value: str) -> None:
    for child in list(el):
        el.remove(child)
    el.text = None
    fragments = html.fragments_fromstring(value)
    last = None
    for fragment in fragments:
        if isinstance(fragment, str):
            if last is None:
                el.text = (el.text or "") + fragment
            else:
                last.tail = (last.tail or "") + fragment
        else:
            el.append(fragment)
            last = fragment


def set_many(elements, values, label: str) -> None:
    if len(elements) != len(values):
        raise ValueError(f"{label}: expected {len(values)}, got {len(elements)}")
    for el, value in zip(elements, values):
        set_text(el, value)


def set_after_first_b(p, value: str) -> None:
    b = one(p.xpath("./b"), "result paragraph label")
    b.tail = value
    for child in list(p)[1:]:
        p.remove(child)


def png_data_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def scope_section(cfg: dict) -> object:
    cards = "".join(
        f'<div class="kb"><b>{i:02d} · {title}</b><p>{body}</p></div>'
        for i, (title, body) in enumerate(cfg["scope_cards"], 1)
    )
    source = f"""
<section class="page"><div class="nav"><div class="brand"><span class="brand-mark">SC</span><span>{cfg['scope_brand']}</span></div><div class="nav-tabs"><span>范围</span><span>边界</span><span>责任</span></div></div>
  <div class="layer section-title"><div class="num">界</div><div><h2>{cfg['scope_title']}</h2><p class="lead">{cfg['scope_lead']}</p></div></div>
  <div class="layer knowledge-grid">{cards}</div>
  <div class="layer final-card"><h2>{cfg['scope_rule']}</h2></div>
  <div class="foot"><span>{cfg['scope_foot']}</span><span>PAISHU · 02</span></div>
</section>
"""
    return html.fragment_fromstring(source, create_parent=False)


def boundary_section(cfg: dict) -> object:
    cards = "".join(
        f'<div class="module {tone}"><div class="id">{i:02d}</div><h3>{title}</h3><p class="body">{body}</p></div>'
        for i, ((title, body), tone) in enumerate(
            zip(cfg["boundary_cards"], ["tone-pink", "tone-yellow", "tone-electric", "tone-blue", "tone-red", "tone-electric"]),
            1,
        )
    )
    source = f"""
<section class="page"><div class="nav"><div class="brand"><span class="brand-mark">BD</span><span>{cfg['boundary_brand']}</span></div><div class="nav-tabs"><span>事实</span><span>数据</span><span>审校</span></div></div>
  <div class="layer section-title"><div class="num">责</div><div><h2>{cfg['boundary_title']}</h2><p class="lead">{cfg['boundary_lead']}</p></div></div>
  <div class="layer grid-3">{cards}</div>
  <div class="layer final-card"><h2>{cfg['boundary_rule']}</h2></div>
  <div class="foot"><span>{cfg['boundary_foot']}</span><span>PAISHU · 03</span></div>
</section>
"""
    return html.fragment_fromstring(source, create_parent=False)


COMMON = {
    "knowledge_final": "企业知道的一切，从此随时可查、可写、可复用。",
    "workflow_final": "流程不再是文档，而是按一下就跑的系统。",
}


CONFIGS = {
    "food": {
        "filename": "健康食品与保健品产业数据资产化专属方案_终版.html",
        "doc_title": "健康食品与保健品产业数据资产化升级方案｜90天陪跑｜PAISHU",
        "cover_h1": "健康食品与保健品产业<br>数据资产化升级方案",
        "cover_lead": "以保健食品、营养补充剂、功能性食品、药食同源产品与有机食材为业务对象，贯通诊断、Agent、知识库、企业AI流程助手、AI视觉资产、企业IP/品牌/产品短剧化、AI 3D、内容分发和数据知识更新，建设一套90天可交付的经营资产系统。",
        "badge_3": "健康食品资产化引擎",
        "scope_brand": "HEALTH FOOD SCOPE",
        "scope_title": "健康食品与保健品：先锁定一条产品线，再进入90天陪跑",
        "scope_lead": "行业全景用于选择方向，项目实施以一条产品线为独立单元；产品资料、标签、渠道、内容与责任边界必须同时冻结。",
        "scope_cards": [
            ("保健食品", "围绕获批产品、标签、食用方式、渠道资料与品牌表达建库。"),
            ("营养补充剂", "围绕配方资料、剂型、包装、食用场景与常见问题形成资产。"),
            ("功能性食品", "覆盖代餐、益生菌等产品的场景表达与内容承接。"),
            ("药食同源产品", "严格区分食品表达与疾病诊疗、用药建议或疗效承诺。"),
            ("有机食材", "沉淀产地、供应、质量、食用方式与渠道内容资料。"),
            ("研发与生产", "仅纳入获授权的原料、工艺、质量与供应链资料。"),
            ("品牌与渠道", "覆盖门店、电商、私域、经销与内容平台的统一口径。"),
            ("用户反馈", "只使用获授权、聚合或去标识的咨询、评价与售后信号。"),
            ("审校责任", "标签、广告、质量、功效与合规事项必须由指定责任人复核。"),
        ],
        "scope_rule": "项目不输出诊断、治疗、用药或未经审校的功效承诺；行业化必须建立在真实资料、明确授权和人工责任之上。",
        "scope_foot": "一条产品线 · 一套资料边界 · 一组责任人",
        "boundary_brand": "FACT & RESPONSIBILITY GATES",
        "boundary_title": "事实与责任边界：先能证明，再进入内容与自动化",
        "boundary_lead": "产品资料可以被检索、编排和复用，但资质、标签、广告、质量和功效表达必须保留来源、版本、授权与人工责任。",
        "boundary_cards": [
            ("范围门", "每次只处理一条产品线；新增品类、品牌或渠道须重新冻结范围。"),
            ("来源门", "原料、配方、标签、包装、质量和供应资料必须来自定版文件。"),
            ("表达门", "不得把视觉、短剧、用户反馈或AI文本当成功效、安全或合规证据。"),
            ("数据门", "只使用最小必要、获授权、聚合或去标识的经营与反馈信号。"),
            ("责任门", "标签、广告、功效、质量和监管事项由指定人工责任人最终审核。"),
            ("验收门", "每项资产按来源、可调用性、审校记录和责任人完成抽样验收。"),
        ],
        "boundary_rule": "系统负责检索、草拟、编排、复盘和提示待审事项；专业判断、监管结论与最终发布责任始终由人工承担。",
        "boundary_foot": "来源可追溯 · 表达可审校 · 责任不外包",
        "why_title": "健康食品与保健品的下一条内容曲线：短剧化",
        "why_lead": "行业不缺产品信息，缺的是能被消费者理解、被渠道复用、被团队持续更新的可信内容资产。",
        "why_h3": ["零散内容在消耗预算", "短剧化内容沉淀消费情境", "产品价值提前亮牌"],
        "why_body": [
            "一次性海报、单条种草和临时直播脚本，很难形成可持续复用的产品资产。",
            "消费者不一定读完参数说明，但会记住一个真实人物、一种生活情境和一次选择转折。",
            "企业 IP / 品牌 / 产品短剧化，让产品表达从标签堆叠变成连续、可信的消费故事。",
        ],
        "why_prompt": "注意力在哪里，产品资产就应该建在哪里。短剧化不是夸大功效，而是让品牌故事、产品资料、食用场景、渠道问题与真实反馈形成连续传播结构。",
        "curtain_sub": "90天是完整项目周期，不是90天驻场。前7天深度面对面完成产品线诊断、资料盘点和方案冻结；后83天通过线上辅导、协作迭代、作业复盘和资产交付，把现场共创变成团队可持续调用的经营系统。",
        "acts": [
            "7天面对面：产品线诊断、研发生产与渠道访谈、资料盘点、短剧化方向共创及90天执行方案冻结。",
            "线上协作建设：围绕Agent、产品知识库、AI流程助手、视觉资产和短剧脚本，辅导团队把资产建出来。",
            "线上训练知识更新：围绕内容分发、咨询/评价/售后反馈、数据复盘和知识更新，完成闭环验收。",
        ],
        "map_foot": "7天现场锁定产品线，83天线上建设与接管",
        "diagnosis_title": "陪跑前置：产品线诊断与数据资产方案设计",
        "diagnosis_lead": "正式陪跑前先完成产品、资料、渠道与责任诊断，确定后续90天建设内容的真实优先级。",
        "diagnosis_prompt": "梳理产品组合、原料与配方资料、标签包装、供应链、渠道内容、品牌表达、视觉素材和反馈链路，形成一套可执行的数据资产化升级方案。",
        "diagnosis_h3": ["产品经营体检", "资料与证据盘点", "90天方案冻结"],
        "diagnosis_body": [
            "识别产品定位、渠道协作、用户问题、内容表达与复购链路的真实断点。",
            "盘清研发生产、原料配方、标签包装、品牌、渠道、FAQ、视觉和历史内容资料。",
            "确定Agent、知识库、AI流程助手、视觉资产和产品短剧化的建设优先级。",
        ],
        "diagnosis_result": "完成产品线诊断、资料盘点、风险边界与90天建设优先级冻结。",
        "agent_title": "创建企业 Agent：让产品线口径进入高频业务动作",
        "agent_lead": "给经营负责人、团队和关键渠道角色搭建可持续调用的产品经营大脑。",
        "agent_h3": ["经营决策 Agent", "产品与渠道协作 Agent", "内容审校 Agent"],
        "agent_body": [
            "沉淀产品定位、组合策略、渠道优先级、品牌边界与经营判断标准。",
            "围绕研发、生产、市场、客服、销售与渠道建立任务上下文和统一口径。",
            "按标签、广告、功效和证据边界配置检索、草拟、转交与待审规则。",
        ],
        "agent_result": "为经营负责人、产品渠道团队与内容审校场景配置行业适配Agent。",
        "knowledge_title": "定制产品知识资产库：把分散资料变成可信经营记忆",
        "knowledge_lead": "把企业散落的产品、品牌、渠道、内容与反馈资料升级为可复用、可检索、可追溯的知识资产。",
        "knowledge_titles": ["企业与品牌故事库", "产品与配方资料库", "原料与供应链库", "标签包装与审校库", "渠道经营知识库", "消费者问题库", "内容与话术库", "SOP与责任制度库", "案例证据与复盘库"],
        "knowledge_bodies": [
            "品牌缘起、关键转折、价值主张与人物表达。",
            "获授权的产品信息、配方资料、剂型、食用方式与版本。",
            "原料来源、质量文件、生产协作与可披露供应资料。",
            "标签、包装、宣称、广告审校记录与责任人。",
            "门店、电商、私域、经销与平台内容口径。",
            "咨询、评论、差评、售后与反对意见的去标识记录。",
            "短视频、图文、直播脚本、FAQ与承接话术。",
            "内部流程、岗位动作、审核门和更新机制。",
            "可用案例、反馈证据、失败原因与知识更新记录。",
        ],
        "knowledge_result": "把诊断确认的产品、品牌、渠道与审校资料结构化为可检索、可核验、可复用资产。",
        "workflow_title": "定制企业AI流程助手：让产品与渠道SOP可调用、可复用",
        "workflow_lead": "把高频产品、内容、渠道与反馈动作拆成可执行、可转交、可验收的技能链。",
        "workflow_h3": ["选题流程助手", "脚本流程助手", "封面物料助手", "咨询承接助手", "渠道复盘助手", "知识更新助手"],
        "workflow_body": [
            "从产品资料、消费场景、渠道问题和反馈中整理可审校选题。",
            "把品牌故事、产品价值、消费情境与证据边界写成短剧脚本。",
            "按视觉资产与标签审校规则生成封面、详情和活动物料结构。",
            "把评论、私信、咨询和售后问题整理为FAQ与人工转接动作。",
            "归集渠道表现、内容反馈、失败原因和待改进问题。",
            "把审校结论与复盘结果写回知识库，驱动下一轮内容生产。",
        ],
        "workflow_result": "把高频产品、渠道与内容SOP转化为可调用、可验收的企业AI流程助手。",
        "visual_title": "定制健康食品AI视觉资产体系",
        "visual_lead": "让品牌人物、产品包装、食用场景、道具与周边进入同一套可复用资产库。",
        "visual_cards": [
            "主理人、营养内容角色、客服与渠道角色的标准形象、动作和表达状态。结果：建立稳定人物资产；目标：2–4个角色，每个3–5个通过视觉QA的角度/状态。",
            "产品包装、剂型、原料意象、食用器具与食用场景的多角度资产。结果：产品讲解可视化；目标：3–5个通过视觉QA的展示/使用场景。",
            "包装盒、量勺、杯具、展示台、直播物件、客服记录与渠道陈列道具。结果：业务动作拥有统一镜头语言；目标：6–12类高频道具完成标准化归档。",
            "新品剪影、原料线索、限定周边和阶段揭晓节点，用于连续内容预热。结果：预热形成连续钩子；目标：1–3个分阶段揭晓节点。",
        ],
        "visual_card_titles": ["品牌真人IP资产", "健康食品产品资产", "产品与渠道道具资产", "新品与原料预告资产"],
        "asset_tabs": [
            ["主理人", "内容角色", "渠道服务"],
            ["产品包装", "剂型原料", "食用场景"],
            ["展示道具", "渠道道具", "服务道具"],
            ["新品预告", "原料线索", "周边延展"],
        ],
        "asset_images": ["food-product-board.png", "food-props-board.png", "food-preview-board.png"],
        "asset_alts": ["健康食品与保健品产品资产板", "健康食品产品与渠道道具资产板", "健康食品新品与原料预告资产板"],
        "ip_title": "品牌真人IP：主理人、专业内容与服务角色资产组",
        "ip_lead": "产品短剧化需要可持续出镜角色。人物资产组让主理人、研发讲解、渠道、客服与消费者情境拥有连续表达能力。",
        "ip_notes": [
            "正面、侧面、半身、全身与统一服装体系，用于品牌人物稳定出场。",
            "自然讲解、产品介绍、渠道沟通、质疑回应与复盘状态均可复用。",
            "同一组人物资产可承担主理人、内容专家、渠道、客服与消费者情境角色。",
            "连续表达具备稳定人物资产。数量：2–4个角色，每个3–5个通过视觉QA的角度/状态；第0–7天完成基线标定。",
        ],
        "product_title": "AI产品资产：产品、包装、剂型与食用场景资产板",
        "product_lead": "以产品包装、剂型、原料意象和食用场景为对象，演示产品如何从资料变成可反复调用的视觉资产。",
        "product_notes": [
            "建立包装正背面、剂型、开合、组合装与陈列角度，重要文字保留在可审校文本层。",
            "原料、材质、器具、灯光和比例按商业产品资产管理，不生成未经证实的效果表现。",
            "资产可进入产品讲解、门店陈列、电商内容、直播、开箱与售后沟通场景。",
            "产品可进入讲解、服务与短剧场景。数量：3–5个通过视觉QA的展示/使用场景；第0–7天完成基线标定。",
        ],
        "props_title": "道具资产版：产品与渠道显性道具库",
        "props_lead": "把产品短剧中会反复出现的包装、食用、展示、服务与渠道物件先做成标准道具资产。",
        "props_notes": [
            "包装盒、量勺、杯具、原料卡、产品展示台，承接讲解、选择与食用场景。",
            "直播设备、客服耳机、渠道陈列表、售后记录，承接服务与沟通场景。",
            "礼盒、模型、展示盒与品牌周边，用来承接品牌识别和活动表达。",
            "高频道具具备统一调用规则。数量：6–12类完成标准化归档；第0–7天完成基线标定。",
        ],
        "mystery_title": "道具资产版：新品与周边预告库",
        "mystery_lead": "在显性产品道具之外，保留可逐步揭晓的新品、原料线索与品牌周边资产位，让后续AI 3D延展形成期待。",
        "mystery_notes": [
            "黑箱、剪影、锁扣和问号覆盖用于阶段预告，不代表缺少产品资料。",
            "可延伸为新品包装、原料意象、虚拟产品、IP道具、展示模型和宣传素材。",
            "预告资产可成为产品短剧连载里的伏笔、彩蛋和下一集钩子。",
            "预热具备可控叙事空间。数量：1–3个分阶段揭晓节点；第0–7天完成基线标定。",
        ],
        "drama_title": "企业IP / 品牌 / 产品短剧化定制",
        "drama_lead": "这是方案的核心表达方向：让企业不只发产品内容，而是把品牌故事、产品价值、消费情境与服务承接连续剧化。",
        "drama_prompt": "把主理人表达、消费者问题、产品资料、食用场景与渠道承接转化成短视频、短剧、直播切片和连续传播脚本；所有功效与标签表达进入人工审校。",
        "drama_notes": [
            "把主理人、专业内容角色、渠道、客服与消费者情境做成可连续出场的人物结构。",
            "把品牌理念、产品标准、消费选择与信任证据转成有冲突、有转折、有记忆点的剧情。",
            "把产品特点、食用场景、消费者问题与渠道承接放进故事，不以夸大功效代替真实价值。",
        ],
        "drama_result": "以角色、情境、产品价值、证据边界与连续叙事形成内容主线。",
        "extension_title": "包装周边与AI 3D资产延展",
        "extension_lead": "当人物、产品和道具资产稳定后，把品牌内容继续延伸为包装周边、虚拟产品、展示模型和宣传素材。",
        "extension_h3": ["品牌与包装周边", "AI 3D产品资产", "渠道宣传物料"],
        "extension_body": [
            "把IP形象、产品符号、包装结构和剧情道具延伸为可展示、可直播、可社群传播的周边资产。",
            "用AI 3D生成产品、包装、器具、展示模型和场景陈列，为视频、直播和展陈预留接口。",
            "把标准资产转成海报、封面、详情页、展架、活动页和社群预告，重要文字保持可审校。",
        ],
        "distribution_lead": "让短剧脚本、视觉资产和产品知识库进入真实平台运营，围绕咨询、评价、售后与渠道反馈训练增长动作。",
        "distribution_prompt": "每一条获授权反馈都是下一条内容、下一段话术和下一轮复盘的入口。训练目标是让曝光、咨询、评论、私信、成交与售后能够被持续追踪。",
        "distribution_body": ["咨询、评论、评价、渠道与售后问题。", "短剧切片、图文、直播脚本、电商与私域素材。", "欢迎语、分层、FAQ、人工转接、成交和跟进SOP。"],
        "distribution_notes": [
            "把问题现场改写成透明解释与服务承接现场，形成冲突、解释、证据和转交话术。",
            "让满意反馈成为内容的下一章，沉淀口碑、案例、证据和可二次传播素材。",
            "把售后与渠道问题变成FAQ、承接话术、复购脚本和产品改进线索。",
        ],
        "distribution_result": "将反馈、内容、渠道与承接动作串联为可追踪的运营训练。",
        "loop_lead": "90天不是做完即结束，而是交付一套会持续更新的健康食品经营资产系统。",
        "loop_result": "围绕有效内容、获授权反馈、渠道结果与失败原因建立数据复盘和知识更新闭环。",
    },
    "care": {
        "filename": "健康养老与康养产业数据资产化专属方案_终版.html",
        "doc_title": "健康养老与康养产业数据资产化升级方案｜90天陪跑｜PAISHU",
        "cover_h1": "健康养老与康养产业<br>数据资产化升级方案",
        "cover_lead": "以机构、社区、居家、医养结合、老年康复、旅居、温泉康养与养老地产为服务全景，贯通诊断、Agent、知识库、企业AI流程助手、AI视觉资产、企业IP/品牌/服务短剧化、AI 3D、内容分发和数据知识更新，建设一套90天可交付的服务经营资产系统。",
        "badge_3": "康养服务资产化引擎",
        "scope_brand": "HEALTH & CARE SCOPE",
        "scope_title": "健康养老与康养：先锁定一种服务形态，再进入90天陪跑",
        "scope_lead": "产业全景用于选择方向，项目实施以一种服务形态或一个具体服务场景为独立单元；空间、服务、协作、资料和责任边界必须同时冻结。",
        "scope_cards": [
            ("机构养老", "围绕入住、照护、活动、家属沟通与运营服务建立资产。"),
            ("社区养老", "围绕社区触点、活动、助餐、转介与居民服务建立资产。"),
            ("居家养老", "围绕上门服务、预约、沟通、安全提示与协作流程建立资产。"),
            ("医养结合", "医疗责任与养老服务责任必须分开表达并由人工复核。"),
            ("老年康复", "只表达获授权服务流程，不生成诊疗、康复结果或个体建议。"),
            ("旅居养老", "围绕目的地、住宿、服务、活动和应急协作建立资料资产。"),
            ("温泉康养", "空间、体验、服务与活动表达不得替代疗效或安全证据。"),
            ("养老地产", "地产、运营、服务、支付和合同责任分别进入人工审校。"),
            ("隐私与安全", "不纳入可识别个人健康信息；敏感事项转交指定责任人。"),
        ],
        "scope_rule": "项目不输出诊断、治疗、康复建议或服务结果承诺；医疗协同、隐私、安全、支付和地产事项必须由人工责任人把关。",
        "scope_foot": "一种服务形态 · 一套场景边界 · 一组责任人",
        "boundary_brand": "SERVICE & RESPONSIBILITY GATES",
        "boundary_title": "服务与责任边界：经营资产不替代医疗、照护与安全判断",
        "boundary_lead": "服务资料可以被检索、编排和复用，但医疗协同、照护责任、隐私、安全、支付和地产事项必须由对应责任人处理。",
        "boundary_cards": [
            ("范围门", "每次只处理一种服务形态或一个具体场景；跨形态须重新冻结范围。"),
            ("服务门", "明确服务对象、入口、流程、空间触点、协作接口和责任归属。"),
            ("医疗门", "不输出诊断、治疗、康复建议或医疗结果承诺，相关事项转人工。"),
            ("隐私门", "不纳入姓名、病历、处方、检测、设备标识等可识别健康信息。"),
            ("责任门", "服务、医疗协同、安全、支付、地产和法律事项由指定责任人复核。"),
            ("验收门", "每项资产按来源、可调用性、审校记录、转交动作和责任人验收。"),
        ],
        "boundary_rule": "系统负责检索、草拟、编排、复盘和转交提醒；医疗、照护、安全与最终服务责任始终由人工承担。",
        "boundary_foot": "服务可说明 · 敏感事项可转交 · 责任不外包",
        "why_title": "健康养老与康养的下一条内容曲线：短剧化",
        "why_lead": "行业不缺服务介绍，缺的是能被长者与家庭理解、被团队复用、被机构持续更新的可信服务资产。",
        "why_h3": ["零散宣传在消耗信任", "短剧化内容沉淀服务情境", "服务价值提前亮牌"],
        "why_body": [
            "一次性活动海报、空间照片和服务口号，很难形成可持续复用的服务资产。",
            "家庭不一定读完服务手册，但会记住一个真实角色、一次沟通和一段服务承接。",
            "机构 IP / 品牌 / 服务短剧化，让服务表达从条目说明变成连续、可理解的生活故事。",
        ],
        "why_prompt": "注意力在哪里，服务资产就应该建在哪里。短剧化不是承诺疗效，而是让空间、服务流程、人物关系、家庭沟通和责任边界形成连续传播结构。",
        "curtain_sub": "90天是完整项目周期，不是90天驻场。前7天深度面对面完成服务形态诊断、场景盘点和方案冻结；后83天通过线上辅导、协作迭代、作业复盘和资产交付，把现场共创变成团队可持续调用的服务经营系统。",
        "acts": [
            "7天面对面：服务形态诊断、现场走访、空间与资料盘点、服务短剧化方向共创及90天执行方案冻结。",
            "线上协作建设：围绕Agent、服务知识库、AI流程助手、视觉资产和短剧脚本，辅导团队把资产建出来。",
            "线上训练知识更新：围绕内容分发、咨询/评价/家属反馈、数据复盘和知识更新，完成闭环验收。",
        ],
        "map_foot": "7天现场锁定服务形态，83天线上建设与接管",
        "diagnosis_title": "陪跑前置：服务形态诊断与数据资产方案设计",
        "diagnosis_lead": "正式陪跑前先完成对象、场景、服务链、资料与责任诊断，确定后续90天建设内容的真实优先级。",
        "diagnosis_prompt": "梳理机构或服务形态、空间触点、服务流程、家庭沟通、协作责任、品牌内容、视觉素材与反馈链路，形成一套可执行的数据资产化升级方案。",
        "diagnosis_h3": ["服务经营体检", "空间与资料盘点", "90天方案冻结"],
        "diagnosis_body": [
            "识别咨询、接待、服务、家属沟通、团队协作和内容表达的真实断点。",
            "盘清服务说明、空间资料、活动、SOP、人物表达、视觉素材和历史内容。",
            "确定Agent、知识库、AI流程助手、视觉资产和服务短剧化的建设优先级。",
        ],
        "diagnosis_result": "完成服务形态诊断、场景盘点、风险边界与90天建设优先级冻结。",
        "agent_title": "创建企业 Agent：让服务口径进入高频业务动作",
        "agent_lead": "给经营负责人、团队和关键服务角色搭建可持续调用的服务经营大脑。",
        "agent_h3": ["服务经营 Agent", "团队协作 Agent", "场景转交 Agent"],
        "agent_body": [
            "沉淀服务定位、场景优先级、边界、品牌表达与经营判断标准。",
            "围绕运营、服务、照护协作、市场与客服建立任务上下文和统一口径。",
            "按服务场景配置资料检索、草拟、转交、留痕与待审提醒。",
        ],
        "agent_result": "为经营负责人、服务团队与场景转交配置行业适配Agent。",
        "knowledge_title": "定制服务知识资产库：把分散资料变成可信运营记忆",
        "knowledge_lead": "把企业散落的服务、空间、协作、品牌、内容与反馈资料升级为可复用、可检索、可追溯的知识资产。",
        "knowledge_titles": ["机构与品牌故事库", "服务形态资料库", "空间与设施资产库", "服务说明与场景库", "咨询与家庭沟通库", "承接与转交话术库", "服务协作与SOP库", "活动与历史内容库", "资料来源与审校库"],
        "knowledge_bodies": [
            "品牌缘起、服务理念、关键转折与人物表达。",
            "机构、社区、居家、旅居等已选服务形态的定版资料。",
            "空间、导视、设施、服务触点与可披露环境资料。",
            "服务范围、流程、对象、入口、边界与责任人。",
            "咨询、预约、评论、家属问题与反对意见的去标识记录。",
            "预约、接待、分层、FAQ、人工升级与转交流程。",
            "内部流程、岗位动作、协作接口、审核门和更新机制。",
            "短视频、图文、活动脚本、直播切片和历史素材。",
            "授权、来源、版本、审校记录与人工责任人。",
        ],
        "knowledge_result": "把诊断确认的服务、空间、协作与审校资料结构化为可检索、可核验、可复用资产。",
        "workflow_title": "定制企业AI流程助手：让服务与协作SOP可调用、可复用",
        "workflow_lead": "把高频咨询、接待、服务、沟通、转交与反馈动作拆成可执行、可验收的技能链。",
        "workflow_h3": ["咨询分流助手", "场景脚本助手", "空间物料助手", "沟通承接助手", "服务复盘助手", "知识更新助手"],
        "workflow_body": [
            "从定版服务信息与常见问题中整理非诊疗的咨询分流和人工转交动作。",
            "把服务场景、品牌故事、常见误解与正确承接写成短剧脚本。",
            "按空间导视与视觉资产规则准备封面、导视、活动和信息物料。",
            "把咨询、评论、预约和家属问题整理为FAQ、话术与人工升级动作。",
            "归集服务反馈、失效原因、待改进问题和人工判断结论。",
            "把复核结果写回知识库，保留版本、来源与责任人。",
        ],
        "workflow_result": "把高频服务、协作和沟通SOP转化为可调用、可验收的企业AI流程助手。",
        "visual_title": "定制健康养老与康养AI视觉资产体系",
        "visual_lead": "让服务人物、空间、设施、场景、道具与周边进入同一套可复用资产库。",
        "visual_cards": [
            "主理人、服务人员、品牌角色与家庭沟通角色的标准形象和表达状态。结果：建立稳定人物资产；目标：2–4个角色，每个3–5个通过视觉QA的角度/状态。",
            "服务空间、导视、设施、活动场景与智能服务终端的多角度资产。结果：服务讲解可视化；目标：3–5个通过视觉QA的展示/使用场景。",
            "接待夹、平板、活动物件、服务记录、展示台等剧情道具。结果：服务动作拥有统一镜头语言；目标：6–12类高频道具完成标准化归档。",
            "空间剪影、活动线索、旅居路线和阶段揭晓节点，用于连续内容预热。结果：预热形成连续钩子；目标：1–3个分阶段揭晓节点。",
        ],
        "visual_card_titles": ["服务真人IP资产", "康养服务与空间资产", "服务与空间道具资产", "活动与旅居预告资产"],
        "asset_tabs": [
            ["主理人", "服务角色", "沟通角色"],
            ["适老空间", "服务设施", "活动场景"],
            ["接待道具", "活动道具", "空间道具"],
            ["活动预告", "旅居路线", "空间延展"],
        ],
        "asset_images": ["care-service-board.png", "care-props-board.png", "care-preview-board.png"],
        "asset_alts": ["健康养老与康养服务空间资产板", "健康养老与康养服务道具资产板", "健康养老与康养活动旅居预告资产板"],
        "ip_title": "服务真人IP：主理人、服务人员与家庭沟通角色资产组",
        "ip_lead": "服务短剧化需要可持续出镜角色。人物资产组让主理人、服务人员、客服与家庭沟通情境拥有连续表达能力。",
        "ip_notes": [
            "正面、侧面、半身、全身与统一服装体系，用于品牌人物稳定出场。",
            "自然讲解、空间介绍、服务沟通、质疑回应与复盘状态均可复用。",
            "同一组人物资产可承担主理人、服务人员、客服、家属沟通与协作角色。",
            "连续表达具备稳定人物资产。数量：2–4个角色，每个3–5个通过视觉QA的角度/状态；第0–7天完成基线标定。",
        ],
        "product_title": "AI服务资产：空间、设施与智能服务终端资产板",
        "product_lead": "以服务空间、设施、导视、活动场景和智能服务终端为对象，演示服务如何从资料变成可反复调用的视觉资产。",
        "product_notes": [
            "建立空间全景、服务触点、设施细节、导视与活动布置的标准角度。",
            "材质、灯光、比例和空间关系按真实服务资产管理，不生成不存在的设施或结果。",
            "资产可进入参观介绍、服务说明、活动预告、家庭沟通和团队培训场景。",
            "服务场景可进入讲解与短剧表达。数量：3–5个通过视觉QA的展示/使用场景；第0–7天完成基线标定。",
        ],
        "props_title": "道具资产版：服务与空间显性道具库",
        "props_lead": "把服务短剧中会反复出现的接待、沟通、活动、协作与空间物件先做成标准道具资产。",
        "props_notes": [
            "接待夹、平板、导视牌、活动卡与空间展示台，承接咨询、参观和服务说明。",
            "客服耳机、服务记录、智能终端与协作清单，承接沟通和转交场景。",
            "活动物件、展示模型、纪念周边与场景组件，用来承接品牌识别和服务体验表达。",
            "高频道具具备统一调用规则。数量：6–12类完成标准化归档；第0–7天完成基线标定。",
        ],
        "mystery_title": "道具资产版：活动与旅居场景预告库",
        "mystery_lead": "在显性服务道具之外，保留可逐步揭晓的活动、旅居路线与空间周边资产位，让后续AI 3D延展形成期待。",
        "mystery_notes": [
            "黑箱、剪影、锁扣和问号覆盖用于阶段预告，不代表缺少服务资料。",
            "可延伸为活动道具、路线模型、空间组件、品牌周边和宣传素材。",
            "预告资产可成为服务短剧连载里的伏笔、彩蛋和下一集钩子。",
            "预热具备可控叙事空间。数量：1–3个分阶段揭晓节点；第0–7天完成基线标定。",
        ],
        "drama_title": "企业IP / 品牌 / 服务短剧化定制",
        "drama_lead": "这是方案的核心表达方向：让机构不只发活动内容，而是把人物、空间、服务价值、家庭沟通与责任边界连续剧化。",
        "drama_prompt": "把主理人表达、服务问题、空间触点、家庭沟通与人工承接转化成短视频、短剧、直播切片和连续传播脚本；不使用疾病焦虑、疗效承诺或个体建议。",
        "drama_notes": [
            "把主理人、服务人员、客服、家庭沟通与协作角色做成可连续出场的人物结构。",
            "把服务理念、空间标准、协作价值与信任证据转成有冲突、有转折、有记忆点的剧情。",
            "把服务流程、空间场景、家庭问题与人工承接放进故事，不以医疗冲突替代真实服务价值。",
        ],
        "drama_result": "以角色、服务情境、责任边界与连续叙事形成内容主线。",
        "extension_title": "空间周边与AI 3D资产延展",
        "extension_lead": "当人物、空间和道具资产稳定后，把品牌内容继续延伸为场景组件、展示模型、活动周边与宣传素材。",
        "extension_h3": ["品牌与活动周边", "AI 3D空间资产", "服务宣传物料"],
        "extension_body": [
            "把IP形象、空间符号、活动主题和剧情道具延伸为可展示、可直播、可社群传播的周边资产。",
            "用AI 3D生成空间、设施、服务终端、活动道具和展示模型，为视频、直播和展陈预留接口。",
            "把标准资产转成海报、导视、封面、展架、活动页和社群预告，重要文字保持可审校。",
        ],
        "distribution_lead": "让短剧脚本、视觉资产和服务知识库进入真实平台运营，围绕咨询、评价、家属反馈与服务问题训练增长动作。",
        "distribution_prompt": "每一条获授权反馈都是下一条内容、下一段话术和下一轮复盘的入口。训练目标是让咨询、评论、预约、人工转交与服务改进能够被持续追踪。",
        "distribution_body": ["咨询、评论、评价、家属与服务反馈。", "短剧切片、图文、活动脚本、直播与私域素材。", "欢迎语、分层、FAQ、预约、人工升级和跟进SOP。"],
        "distribution_notes": [
            "把问题现场改写成透明解释与责任承接现场，形成冲突、说明、转交和服务话术。",
            "让满意反馈成为内容的下一章，沉淀口碑、案例、证据和可二次传播素材。",
            "把服务问题变成FAQ、承接话术、流程改进和知识更新线索。",
        ],
        "distribution_result": "将反馈、内容、人工承接与服务改进串联为可追踪的运营训练。",
        "loop_lead": "90天不是做完即结束，而是交付一套会持续更新的健康养老与康养服务经营资产系统。",
        "loop_result": "围绕有效内容、获授权反馈、服务问题与失败原因建立数据复盘和知识更新闭环。",
    },
    "format": {
        "filename": "大健康业态数据资产化打造方案_终版.html",
        "doc_title": "大健康业态数据资产化打造方案｜PAISHU",
        "cover_h1": "大健康业态<br>数据资产化打造方案",
        "cover_lead": "以九大健康领域为产业全景，以一条选定业务线为独立打造单元，贯通诊断、Agent、知识库、企业AI流程助手、AI视觉资产、企业IP/品牌/产品短剧化、AI 3D、内容分发和数据知识更新，建设可持续运行的业态经营资产系统。",
        "badge_3": "大健康业态资产化引擎",
        "scope_brand": "HEALTH INDUSTRY PANORAMA",
        "scope_title": "九大核心领域：产业全景，而不是一次性实施范围",
        "scope_lead": "九类领域都可进入项目选择，但不同领域的事实、资料、监管、责任和验收边界不得混成同一条业务线。",
        "scope_cards": [
            ("医疗服务与医疗产业", "综合/专科医院、诊所、检验、互联网医院、精准医疗等。"),
            ("医药与医疗器械产业", "药品、中药、器械、影像、体外诊断、康复器械等研发生产流通。"),
            ("健康管理与预防产业", "体检、慢病管理、营养、体重、心理和健康咨询等。"),
            ("健康食品与保健品产业", "保健食品、营养补充剂、功能性食品、药食同源和有机食材。"),
            ("健康养老与康养产业", "机构、社区、居家、医养结合、康复、旅居、温泉和养老地产。"),
            ("健康科技与数字医疗产业", "互联网医疗、远程医疗、AI辅助、健康数据与可穿戴设备。"),
            ("健康旅游与养生产业", "森林康养、中医旅游、疗愈旅行与健康研学。"),
            ("运动健康与休闲产业", "运动健身、运动康复、运动营养、器材与康体旅游。"),
            ("健康保险与金融产业", "商业医疗保险、健康保险、养老金融与相关保障服务。"),
        ],
        "scope_rule": "一次只打造一条业务线；跨领域项目必须分别冻结对象、资料、数据、责任、流程、风险和验收，不处理可识别个人健康信息。",
        "scope_foot": "九大领域是全景，一条业务线才是建设单元",
        "boundary_brand": "CROSS-DOMAIN CONTROL GATES",
        "boundary_title": "跨领域控制边界：九大领域共享方法，不共享未经核验的事实",
        "boundary_lead": "诊断、资产、短剧化和数据更新的方法可以复用；业务对象、资料、数据权限、专业责任和验收结果必须按业务线分别冻结。",
        "boundary_cards": [
            ("业务线门", "一次只选择一条业务线；跨领域组合必须拆分事实、资料和验收。"),
            ("资料门", "只纳入获授权、可追溯、具有版本和责任人的业务资料。"),
            ("专业门", "医疗、药械、保险、法律、地产和监管判断转交专业责任人。"),
            ("数据门", "不处理可识别个人健康数据；跨主体数据不得自动合并。"),
            ("表达门", "不生成未经证实的疗效、安全、合规、盈利或经营结果承诺。"),
            ("验收门", "每项资产按范围、来源、可调用性、审校与更新机制分别验收。"),
        ],
        "boundary_rule": "大健康是产业全景，不是一个可混用的事实池；方法可复用，事实、权限、责任和结论必须分开。",
        "boundary_foot": "方法共享 · 事实分离 · 数据最小化 · 责任到人",
        "why_title": "大健康业态的下一条内容曲线：短剧化",
        "why_lead": "行业不缺专业信息，缺的是能被目标人群理解、被团队复用、被业务持续更新的可信内容资产。",
        "why_h3": ["零散内容在消耗预算", "短剧化内容沉淀业务情境", "业态价值提前亮牌"],
        "why_body": [
            "一次性海报、单条推文和临时视频，很难形成跨场景持续复用的经营资产。",
            "受众不一定读完专业说明，但会记住一个角色、一段情境和一次真实的服务承接。",
            "企业IP / 品牌 / 产品或服务短剧化，让业态表达从信息堆叠变成连续故事。",
        ],
        "why_prompt": "注意力在哪里，业态资产就应该建在哪里。短剧化不是制造医疗焦虑，而是让人物、业务、服务场景、产品价值、责任边界与真实反馈形成连续传播结构。",
        "curtain_sub": "本方案按建设阶段推进，不预设固定周期。先完成业态诊断和业务线冻结，再建设智能资产与表达资产，最后通过团队训练、复盘和知识更新完成接管；每一阶段以输入、责任、交付和验收结果决定是否进入下一阶段。",
        "acts": [
            "第一阶段：业态诊断、业务线选择、资料盘点、责任边界与建设方案冻结。",
            "第二阶段：围绕Agent、知识库、企业AI流程助手、AI视觉资产和短剧脚本，把资产建出来。",
            "第三阶段：围绕内容分发、人工承接、数据复盘和知识更新，完成团队接管与持续运营。",
        ],
        "map_foot": "诊断冻结范围，建设形成资产，验收推动接管",
        "diagnosis_title": "业态打造前置：业务线诊断与数据资产方案设计",
        "diagnosis_lead": "先完成业务、资料、服务链、数据和责任诊断，再确定建设内容的真实优先级。",
        "diagnosis_prompt": "梳理业务模式、产品或服务流程、内容资产、知识沉淀、视觉资产、IP表达、数据反馈和人工责任，形成一套可执行的业态数据资产化打造方案。",
        "diagnosis_h3": ["业态经营体检", "资料与责任盘点", "建设方案冻结"],
        "diagnosis_body": [
            "识别业务定位、团队流程、客户问题、内容表达与承接链路的真实断点。",
            "盘清产品或服务资料、案例、SOP、人物表达、视觉素材、授权与责任人。",
            "确定Agent、知识库、AI流程助手、视觉资产和短剧化的建设优先级与验收门。",
        ],
        "diagnosis_result": "完成业务线诊断、资料盘点、责任边界与建设优先级冻结。",
        "agent_title": "创建企业 Agent：让定版业务口径进入高频动作",
        "agent_lead": "给经营负责人、团队和关键业务角色搭建可持续调用的业态经营大脑。",
        "agent_h3": ["经营判断 Agent", "团队协作 Agent", "场景角色 Agent"],
        "agent_body": [
            "沉淀业务定位、优先级、边界、品牌表达与经营判断标准。",
            "围绕服务、市场、客服、销售和运营建立任务上下文与协作口径。",
            "按业务线配置资料检索、草拟、分流、人工转交和待审提醒。",
        ],
        "agent_result": "为经营负责人、团队与关键业务场景配置业态适配Agent。",
        "knowledge_title": "定制业态知识资产库：把分散资料变成可用经营记忆",
        "knowledge_lead": "把企业散落的业务、品牌、产品或服务、内容、流程与反馈资料升级为可复用、可检索、可追溯的知识资产。",
        "knowledge_titles": ["企业与品牌故事库", "业务线与场景库", "产品/服务知识库", "目标人群问题库", "内容与话术库", "承接与转交库", "SOP与责任制度库", "历史内容与活动库", "案例证据与审校库"],
        "knowledge_bodies": [
            "品牌缘起、关键转折、价值主张与人物表达。",
            "已选业务线、服务场景、入口、边界与责任人。",
            "获授权产品或服务资料、版本、参数与使用场景。",
            "咨询、评论、反对意见与去标识反馈。",
            "短视频、图文、直播、FAQ与承接话术。",
            "预约、分层、人工升级、转交与跟进动作。",
            "内部流程、岗位动作、审核门和更新机制。",
            "历史内容、活动、渠道素材与复盘记录。",
            "授权、来源、证据、人工审校和可用案例。",
        ],
        "knowledge_result": "把诊断确认的业务、内容、流程、责任与审校资料结构化为可检索、可核验、可复用资产。",
        "workflow_title": "定制企业AI流程助手：让业务SOP可调用、可复用",
        "workflow_lead": "把高频资料、内容、服务、承接与反馈动作拆成可执行、可转交、可验收的技能链。",
        "workflow_h3": ["选题流程助手", "脚本流程助手", "封面物料助手", "沟通承接助手", "经营复盘助手", "知识更新助手"],
        "workflow_body": [
            "从业务资料、场景问题和获授权反馈中整理可审校选题。",
            "把品牌故事、业务价值、人物关系与场景冲突写成短剧脚本。",
            "按视觉资产和审校规则准备封面、活动与信息物料结构。",
            "把评论、私信、预约和常见问题整理为FAQ与人工转接动作。",
            "归集内容表现、服务反馈、失败原因与待改进问题。",
            "把审校结论和复盘结果写回知识库，驱动下一轮业务表达。",
        ],
        "workflow_result": "把高频业务与内容SOP转化为可调用、可验收的企业AI流程助手。",
        "visual_title": "定制大健康业态AI视觉资产体系",
        "visual_lead": "让人物、产品或服务、空间、场景、道具和周边进入同一套可复用资产库。",
        "visual_cards": [
            "主理人、专业内容、服务与客服角色的标准形象、动作和表达状态。结果：建立稳定人物资产；目标：2–4个角色，每个3–5个通过视觉QA的角度/状态。",
            "产品、服务空间、设施、场景与智能终端的多角度资产。结果：业务讲解可视化；目标：3–5个通过视觉QA的展示/使用场景。",
            "合同、平板、展示台、活动物件、服务记录等剧情道具。结果：业务动作拥有统一镜头语言；目标：6–12类高频道具完成标准化归档。",
            "黑箱、剪影、路线、产品或服务预告节点，用于连续内容延展。结果：预热形成连续钩子；目标：1–3个分阶段揭晓节点。",
        ],
        "visual_card_titles": ["业态真人IP资产", "产品与服务空间资产", "业务与服务道具资产", "业务预告与延展资产"],
        "asset_tabs": [
            ["主理人", "专业角色", "服务角色"],
            ["产品对象", "服务空间", "数字触点"],
            ["业务道具", "服务道具", "承接道具"],
            ["业务预告", "空间模块", "AI 3D延展"],
        ],
        "asset_images": ["format-service-board.png", "format-props-board.png", "format-preview-board.png"],
        "asset_alts": ["大健康业态产品服务与空间资产板", "大健康业态业务与服务道具资产板", "大健康业态业务预告与延展资产板"],
        "ip_title": "真人IP：主理人、专业内容与业务角色资产组",
        "ip_lead": "业态短剧化需要可持续出镜角色。人物资产组让主理人、专业内容、服务、销售与客服角色具备连续表达能力。",
        "ip_notes": [
            "正面、侧面、半身、全身与统一服装体系，用于品牌人物稳定出场。",
            "自然讲解、业务介绍、服务沟通、质疑回应与复盘状态均可复用。",
            "同一组人物资产可承担主理人、专业内容、服务、销售、客服与客户情境角色。",
            "连续表达具备稳定人物资产。数量：2–4个角色，每个3–5个通过视觉QA的角度/状态；启动阶段完成基线标定。",
        ],
        "product_title": "AI产品与服务资产：场景、空间与智能终端资产板",
        "product_lead": "以已选业务线的产品、服务、空间、设施和智能终端为对象，演示业务如何从资料变成可反复调用的视觉资产。",
        "product_notes": [
            "建立产品或服务对象的标准角度、空间触点、设施细节与使用情境。",
            "材质、灯光、比例和业务关系按真实资产管理，不生成不存在的功能或结果。",
            "资产可进入业务介绍、服务说明、活动预告、内容分发与团队培训场景。",
            "产品或服务可进入讲解与短剧场景。数量：3–5个通过视觉QA的展示/使用场景；启动阶段完成基线标定。",
        ],
        "props_title": "道具资产版：业务与服务显性道具库",
        "props_lead": "把短剧中会反复出现的业务、服务、沟通、活动和承接物件先做成标准道具资产。",
        "props_notes": [
            "合同夹、平板、展示台、空白卡片，承接咨询、诊断和业务说明场景。",
            "麦克风、客服耳机、智能终端和服务记录，承接沟通、服务与转交场景。",
            "活动物件、模型、展示盒与品牌周边，用来承接可信度和业务价值表达。",
            "高频道具具备统一调用规则。数量：6–12类完成标准化归档；启动阶段完成基线标定。",
        ],
        "mystery_title": "道具资产版：业务预告与延展资产库",
        "mystery_lead": "在显性业务道具之外，保留可逐步揭晓的产品、服务、空间和品牌周边资产位，让后续AI 3D延展形成期待。",
        "mystery_notes": [
            "黑箱、剪影、锁扣和问号覆盖用于阶段预告，不代表缺少业务资料。",
            "可延伸为虚拟产品、服务道具、空间组件、展示模型、品牌周边和宣传素材。",
            "预告资产可成为业态短剧连载里的伏笔、彩蛋和下一集钩子。",
            "预热具备可控叙事空间。数量：1–3个分阶段揭晓节点；启动阶段完成基线标定。",
        ],
        "drama_title": "企业IP / 品牌 / 产品与服务短剧化定制",
        "drama_lead": "这是业态打造的核心表达方向：让企业不只发布信息，而是把人物、业务、产品或服务价值、真实场景与人工承接连续剧化。",
        "drama_prompt": "把主理人表达、客户问题、产品或服务资料、业务场景与人工承接转化成短视频、短剧、直播切片和连续传播脚本；医疗、隐私、广告、法律与经营事项进入人工审校。",
        "drama_notes": [
            "把主理人、专业内容、服务、销售、客服与客户情境角色做成可连续出场的人物结构。",
            "把品牌理念、业务标准、服务价值与信任证据转成有冲突、有转折、有记忆点的剧情。",
            "把产品或服务特点、使用场景、客户问题与人工承接放进故事，不以医疗焦虑替代真实价值。",
        ],
        "drama_result": "以角色、业务情境、产品或服务价值、责任边界与连续叙事形成内容主线。",
        "extension_title": "品牌周边与AI 3D资产延展",
        "extension_lead": "当人物、产品或服务、空间和道具资产稳定后，把品牌内容继续延伸为周边、虚拟产品、展示模型和宣传素材。",
        "extension_h3": ["品牌与场景周边", "AI 3D业务资产", "业务宣传物料"],
        "extension_body": [
            "把IP形象、产品或服务符号、空间元素和剧情道具延伸为可展示、可直播、可社群传播的周边资产。",
            "用AI 3D生成产品、服务终端、空间、道具和展示模型，为视频、直播和展陈预留接口。",
            "把标准资产转成海报、封面、详情、导视、展架、活动页和社群预告，重要文字保持可审校。",
        ],
        "distribution_lead": "让短剧脚本、视觉资产和业态知识库进入真实运营，围绕咨询、评价、服务、销售与售后反馈训练增长动作。",
        "distribution_prompt": "每一条获授权反馈都是下一条内容、下一段话术和下一轮复盘的入口。训练目标是让内容、咨询、评论、私信、人工转交和经营改进能够被持续追踪。",
        "distribution_body": ["咨询、评论、评价、服务、销售与售后反馈。", "短剧切片、图文、直播脚本、活动和私域素材。", "欢迎语、分层、FAQ、人工升级、预约和跟进SOP。"],
        "distribution_notes": [
            "把问题现场改写成透明解释与责任承接现场，形成冲突、说明、证据和转交话术。",
            "让满意反馈成为内容的下一章，沉淀口碑、案例、证据和可二次传播素材。",
            "把服务与售后问题变成FAQ、承接话术、流程改进和知识更新线索。",
        ],
        "distribution_result": "将反馈、内容、人工承接与经营改进串联为可追踪的运营训练。",
        "loop_lead": "业态打造不是做完一轮内容，而是交付一套会持续更新的经营资产系统。",
        "loop_result": "围绕有效内容、获授权反馈、业务结果与失败原因建立数据复盘和知识更新闭环。",
    },
}


def build(mode: str, cfg: dict) -> Path:
    parser = html.HTMLParser(encoding="utf-8", huge_tree=True)
    doc = html.document_fromstring(SOURCE.read_bytes(), parser=parser)
    sections = doc.xpath(f"//section[{class_pred('page')}]")
    if len(sections) != 16:
        raise ValueError(f"mother template changed: expected 16 sections, got {len(sections)}")

    title = one(doc.xpath("//head/title"), "document title")
    set_text(title, cfg["doc_title"])

    meta = html.Element("meta")
    meta.set("name", "paishu-method-lineage")
    meta.set("content", "source-template-v2; ui-inheritance=locked; content-chain=locked")
    one(doc.xpath("//head"), "head").append(meta)

    cover = sections[0]
    set_markup(one(cover.xpath(".//h1"), "cover h1"), cfg["cover_h1"])
    set_text(one(by_class(cover, "lead", "p"), "cover lead"), cfg["cover_lead"])
    badges = by_class(cover, "badge", "span")
    if len(badges) != 3:
        raise ValueError(f"cover badges: expected 3, got {len(badges)}")
    if mode == "format":
        set_text(badges[0], "分阶段验收交付")
        set_text(badges[1], "一条业务线一套验收")
        set_text(one(by_class(cover, "value-chip", "div"), "cover value chip"), "业态")
    set_text(badges[2], cfg["badge_3"])

    why = sections[1]
    set_text(one(why.xpath(".//h2"), "why h2"), cfg["why_title"])
    set_text(one(by_class(why, "lead", "p"), "why lead"), cfg["why_lead"])
    set_many(why.xpath(".//h3"), cfg["why_h3"], "why h3")
    set_many(by_class(why, "body", "p"), cfg["why_body"], "why body")
    set_text(one(by_class(why, "prompt", "p"), "why prompt"), cfg["why_prompt"])

    system_map = sections[2]
    set_text(one(by_class(system_map, "curtain-sub", "p"), "curtain sub"), cfg["curtain_sub"])
    set_many(system_map.xpath(f".//div[{class_pred('act')}]/span"), cfg["acts"], "acts")
    foot_left = one(system_map.xpath(f".//div[{class_pred('foot')}]/span[1]"), "map foot")
    set_text(foot_left, cfg["map_foot"])
    if mode == "format":
        curtain_kicker = one(by_class(system_map, "curtain-kicker", "div"), "curtain kicker")
        set_text(one(curtain_kicker.xpath("./span[3]"), "curtain kicker timing"), "STAGED BUILD + OPERATING LOOP")
        set_text(one(by_class(system_map, "curtain-title", "div"), "curtain title"), "总览 · 三幕业态打造路径")

    diagnosis = sections[3]
    set_text(one(diagnosis.xpath(".//h2"), "diagnosis h2"), cfg["diagnosis_title"])
    set_text(one(by_class(diagnosis, "lead", "p"), "diagnosis lead"), cfg["diagnosis_lead"])
    set_text(one(by_class(diagnosis, "prompt", "p"), "diagnosis prompt"), cfg["diagnosis_prompt"])
    set_many(diagnosis.xpath(".//h3"), cfg["diagnosis_h3"], "diagnosis h3")
    set_many(by_class(diagnosis, "body", "p"), cfg["diagnosis_body"], "diagnosis body")
    set_after_first_b(one(by_class(diagnosis, "result-function", "p"), "diagnosis result"), cfg["diagnosis_result"])

    agent = sections[4]
    set_text(one(agent.xpath(".//h2"), "agent h2"), cfg["agent_title"])
    set_text(one(by_class(agent, "lead", "p"), "agent lead"), cfg["agent_lead"])
    set_many(agent.xpath(".//h3"), cfg["agent_h3"], "agent h3")
    set_many(by_class(agent, "body", "p"), cfg["agent_body"], "agent body")
    set_after_first_b(one(by_class(agent, "result-function", "p"), "agent result"), cfg["agent_result"])

    knowledge = sections[5]
    h2s = knowledge.xpath(".//h2")
    if len(h2s) != 2:
        raise ValueError("knowledge h2 contract changed")
    set_text(h2s[0], cfg["knowledge_title"])
    set_text(h2s[1], COMMON["knowledge_final"])
    set_text(one(by_class(knowledge, "lead", "p"), "knowledge lead"), cfg["knowledge_lead"])
    set_many(knowledge.xpath(f".//div[{class_pred('kb')}]/b"), cfg["knowledge_titles"], "knowledge titles")
    set_many(knowledge.xpath(f".//div[{class_pred('kb')}]/p"), cfg["knowledge_bodies"], "knowledge bodies")
    set_after_first_b(one(by_class(knowledge, "result-function", "p"), "knowledge result"), cfg["knowledge_result"])

    workflow = sections[6]
    h2s = workflow.xpath(".//h2")
    if len(h2s) != 2:
        raise ValueError("workflow h2 contract changed")
    set_text(h2s[0], cfg["workflow_title"])
    set_text(h2s[1], COMMON["workflow_final"])
    set_text(one(by_class(workflow, "lead", "p"), "workflow lead"), cfg["workflow_lead"])
    set_many(workflow.xpath(".//h3"), cfg["workflow_h3"], "workflow h3")
    set_many(by_class(workflow, "body", "p"), cfg["workflow_body"], "workflow body")
    set_after_first_b(one(by_class(workflow, "result-function", "p"), "workflow result"), cfg["workflow_result"])

    visual = sections[7]
    set_text(one(visual.xpath(".//h2"), "visual h2"), cfg["visual_title"])
    set_text(one(by_class(visual, "lead", "p"), "visual lead"), cfg["visual_lead"])
    set_many(visual.xpath(f".//div[{class_pred('txt')}]/b"), cfg["visual_card_titles"], "visual card titles")
    set_many(visual.xpath(f".//div[{class_pred('txt')}]/p"), cfg["visual_cards"], "visual cards")

    visual_images = visual.xpath(".//img")
    if len(visual_images) != 4:
        raise ValueError(f"visual overview images: expected 4, got {len(visual_images)}")
    for img, filename, alt in zip(visual_images[1:], cfg["asset_images"], cfg["asset_alts"]):
        img.set("src", png_data_uri(ASSET_DIR / filename))
        img.set("alt", alt)

    page_specs = [
        (sections[8], "ip_title", "ip_lead", "ip_notes"),
        (sections[9], "product_title", "product_lead", "product_notes"),
        (sections[10], "props_title", "props_lead", "props_notes"),
        (sections[11], "mystery_title", "mystery_lead", "mystery_notes"),
    ]
    for page_index, (sec, title_key, lead_key, notes_key) in enumerate(page_specs):
        set_text(one(sec.xpath(".//h2"), f"{title_key} h2"), cfg[title_key])
        set_text(one(by_class(sec, "lead", "p"), f"{lead_key} lead"), cfg[lead_key])
        nav_tabs = one(by_class(sec, "nav-tabs", "div"), f"{title_key} nav tabs").xpath("./span")
        set_many(nav_tabs, cfg["asset_tabs"][page_index], f"{title_key} nav tab labels")
        note_ps = sec.xpath(f".//div[{class_pred('note')}]/p")
        set_many(note_ps, cfg[notes_key], notes_key)
        for img in sec.xpath(".//img"):
            img.set("alt", cfg[title_key] + "视觉结构示意")
        for kicker in by_class(sec, "asset-kicker", "div"):
            set_text(kicker, "ASSET STRUCTURE DEMO · 视觉结构示意 / 非业绩证明")

    for sec, filename, alt in zip(sections[9:12], cfg["asset_images"], cfg["asset_alts"]):
        img = one(sec.xpath(".//img"), f"dedicated asset image {filename}")
        img.set("src", png_data_uri(ASSET_DIR / filename))
        img.set("alt", alt)

    drama = sections[12]
    set_text(one(drama.xpath(".//h2"), "drama h2"), cfg["drama_title"])
    set_text(one(by_class(drama, "lead", "p"), "drama lead"), cfg["drama_lead"])
    set_text(one(by_class(drama, "prompt", "p"), "drama prompt"), cfg["drama_prompt"])
    set_many(drama.xpath(f".//div[{class_pred('note')}]/p"), cfg["drama_notes"], "drama notes")
    set_after_first_b(one(by_class(drama, "result-function", "p"), "drama result"), cfg["drama_result"])

    extension = sections[13]
    set_text(one(extension.xpath(".//h2"), "extension h2"), cfg["extension_title"])
    set_text(one(by_class(extension, "lead", "p"), "extension lead"), cfg["extension_lead"])
    set_many(extension.xpath(".//h3"), cfg["extension_h3"], "extension h3")
    set_many(by_class(extension, "body", "p"), cfg["extension_body"], "extension body")

    distribution = sections[14]
    distribution_workbench = one(by_class(distribution, "split-workbench", "div"), "distribution workbench")
    distribution_workbench.set("style", "margin-top:10mm")
    set_text(one(by_class(distribution, "lead", "p"), "distribution lead"), cfg["distribution_lead"])
    set_text(one(by_class(distribution, "prompt", "p"), "distribution prompt"), cfg["distribution_prompt"])
    set_many(by_class(distribution, "body", "p"), cfg["distribution_body"], "distribution body")
    set_many(distribution.xpath(f".//div[{class_pred('note')}]/p"), cfg["distribution_notes"], "distribution notes")
    distribution_result_card = one(by_class(distribution, "compact-result-card", "div"), "distribution result card")
    distribution_result_card.set("style", "margin-top:2mm;padding:1.8mm 4mm 1.9mm")
    set_after_first_b(one(by_class(distribution, "result-function", "p"), "distribution result"), cfg["distribution_result"])

    loop = sections[15]
    set_text(one(by_class(loop, "lead", "p"), "loop lead"), cfg["loop_lead"])
    set_after_first_b(one(by_class(loop, "result-function", "p"), "loop result"), cfg["loop_result"])

    parent = cover.getparent()
    parent.insert(parent.index(cover) + 1, scope_section(cfg))
    parent.insert(parent.index(cover) + 2, boundary_section(cfg))

    all_sections = doc.xpath(f"//section[{class_pred('page')}]")
    if len(all_sections) != 18:
        raise ValueError(f"expected 18 output pages, got {len(all_sections)}")
    for i, sec in enumerate(all_sections, 1):
        spans = sec.xpath(f".//div[{class_pred('foot')}]/span[last()]")
        if spans:
            set_text(spans[-1], f"PAISHU · {i:02d}")

    raw = html.tostring(doc, encoding="unicode", method="html", doctype="<!DOCTYPE html>")
    raw = raw.replace("未提供；第 0–7 日与企业共同标定。", "第0–7天标定，按同口径复核。")
    raw = raw.replace("未提供，第 0–7 日共同标定。", "第0–7天标定，按同口径复核。")
    raw = raw.replace("未提供，第 0–7 日标定。", "第0–7天标定，按同口径复核。")
    if mode == "format":
        raw = raw.replace("第0–7天标定，按同口径复核。", "启动阶段标定，按同口径复核。")
        raw = raw.replace("90 天建设优先级", "建设优先级")
        raw = raw.replace("90天建设优先级", "建设优先级")
        raw = raw.replace("90 天执行方案", "建设执行方案")
        raw = raw.replace("90天执行方案", "建设执行方案")
        raw = raw.replace("90 天结束的不是项目，是系统自我生长的起点", "阶段验收完成不是终点，而是系统持续生长的起点")
        forbidden_format_terms = re.compile(r"(?<!source-template-v2)90\s*天|83\s*天|陪跑|30\s*万|万元|方案金额|报价")
        if forbidden_format_terms.search(raw):
            hits = sorted(set(re.findall(r".{0,25}(?:90\s*天|83\s*天|陪跑|30\s*万|万元|方案金额|报价).{0,35}", raw)))
            raise ValueError(f"format variant still contains forbidden duration or price wording: {hits[:8]}")

    banned = [
        "以用户确认的", "根据用户", "用户确认", "原方案", "保留原方案",
        "待客户确认", "完整保留", "不预设陪跑", "建设不是陪跑",
    ]
    found = [term for term in banned if term in raw]
    if found:
        raise ValueError(f"banned process wording found: {found}")

    old_product_terms = [term for term in ["咪咕", "咕咕", "语音键盘"] if term in raw]
    if old_product_terms:
        raise ValueError(f"old unrelated product wording found: {old_product_terms}")

    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / cfg["filename"]
    target.write_text(raw, encoding="utf-8")
    return target


def main() -> None:
    for mode, cfg in CONFIGS.items():
        target = build(mode, copy.deepcopy(cfg))
        print(target)


if __name__ == "__main__":
    main()
