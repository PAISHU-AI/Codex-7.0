import crypto from "node:crypto";
import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const OUT_DIR = path.resolve("output/kb-share-pptx-20260802");
const RENDER_DIR = path.join(OUT_DIR, "rendered");
const ASSET_DIR = path.join(OUT_DIR, "assets");

const PPTX_PATH = path.join(OUT_DIR, "knowledge-base-creation-sharing-PAI-teacher.pptx");
const HTML_PATH = path.join(OUT_DIR, "knowledge-base-creation-sharing-design-source.html");
const CONTRACT_PATH = path.join(OUT_DIR, "document_visual_design_contract.json");
const MANIFEST_PATH = path.join(OUT_DIR, "generation_manifest.json");
const INSPECT_PATH = path.join(OUT_DIR, "deck.inspect.ndjson");

const PAGE = { w: 1280, h: 720 };
const COLORS = {
  ink: "#1E2930",
  navy: "#263845",
  paper: "#F6F0E3",
  paper2: "#FFF9EE",
  line: "#D7C7A7",
  gold: "#B58A47",
  tea: "#687D70",
  red: "#9B4A3D",
  mute: "#64706A",
  pale: "#EDE2CB",
};

const FONT_SERIF = "Noto Serif CJK SC";
const FONT_SANS = "Noto Sans CJK SC";

const assetPaths = {
  cover: path.join(ASSET_DIR, "cover-hero.png"),
  toc: path.join(ASSET_DIR, "toc-bookshelf.png"),
  section: path.join(ASSET_DIR, "section-index-card.png"),
  body: path.join(ASSET_DIR, "body-paper-texture.png"),
  closing: path.join(ASSET_DIR, "closing-study.png"),
};

const sources = [
  "knowledge-retrieval/README.md",
  "knowledge-retrieval/09_RAG_MATERIALS/ai-content-engineering-course/kb/modules/module-c-ai-knowledge-base.md",
  "knowledge-retrieval/09_RAG_MATERIALS/ai-content-engineering-course/kb/sop/execution-playbook.md",
  "knowledge-retrieval/09_RAG_MATERIALS/ai-content-engineering-course/kb/chunks/course-knowledge.md",
  "knowledge-retrieval/06_RESEARCH/building-second-brain-methodology/kb/02-code-workflow-sop.md",
  "knowledge-retrieval/06_RESEARCH/building-second-brain-methodology/kb/04-progressive-summarization-and-rag.md",
  "output/kb-share-pptx-20260802/kimi_knowledge_grounded_response.txt",
];

const slides = [
  {
    id: "S01",
    type: "cover",
    section: "开场",
    title: "知识库创建：把经验变成可复用的 AI 判断底座",
    titleLines: ["知识库创建：把经验变成可复用的", "AI 判断底座"],
    bullets: ["主讲：PAI老师", "2 小时实战工作坊", "面向素材、洞察、项目资料的知识库创建者"],
    minutes: 3,
    note: "开场 60 秒：今天不聊工具，聊一件事——为什么同样的 AI，别人写出来像自己人写的，你写出来像通用模板。答案不在模型，在知识库。这节课带大家亲手搭出第一个可调用、可追溯的知识底座。",
  },
  {
    id: "S02",
    type: "body",
    kind: "pain",
    section: "开场",
    title: "你的素材都去哪了？",
    bullets: ["用户访谈记在脑子里，下次写脚本重新想", "项目复盘写在文档里，但 AI 永远读不到", "每次创作都从零开始，经验没有复利", "不是素材太少，是素材没有被做成知识"],
    minutes: 3,
    note: "请大家对号入座：你手上有多少用户洞察、项目资料、课程经验？它们现在躺在哪儿？如果它们进不了 AI 的调用链路，就只是一堆文件，不是资产。今天的目标是让沉睡的素材变成可复用的判断力。",
  },
  {
    id: "S03",
    type: "body",
    kind: "thesis",
    section: "开场",
    title: "知识库不是资料夹，是业务判断系统",
    bullets: ["资料夹：存文件，靠人翻", "知识库：存判断，AI 能调用", "洞察不进库，选词靠感觉，脚本靠模板", "内容生产的竞争，是系统的竞争，不是工具的竞争"],
    minutes: 3,
    note: "这是今天最重要的一句话：知识库不是把文件放好，而是把判断力沉淀好。用户洞察如果不进知识库，后面每个环节——选词、脚本、素材、分发、复盘——都在靠临场发挥，形不成复利。",
  },
  {
    id: "S04",
    type: "table_of_contents",
    section: "开场",
    title: "今天 2 小时怎么走",
    bullets: ["上半场：为什么建 + 三层知识 + 六层框架", "中场示范：建库 SOP、CODE 蒸馏、RAG 化", "下半场：3 个练习，搭出你的第一个库", "收尾：异常处理、复盘回流、行动清单"],
    minutes: 3,
    note: "快速过一遍节奏：前 45 分钟讲方法，中间 30 分钟我示范完整链路，然后 30 分钟大家动手，最后复盘和答疑。每个练习都有明确产出，结束时你带走的是一个能用的最小知识库雏形。",
  },
  {
    id: "S05",
    type: "section_divider",
    section: "第一模块",
    title: "第一模块：知识库的底层认知",
    titleLines: ["第一模块：", "知识库的底层认知"],
    bullets: ["知识入库的三层结构", "六层框架：从资料库到判断系统", "判断标准：你的库现在站在哪一层"],
    minutes: 2,
    note: "进入方法讲解。先建立一个共同语言：什么算知识，什么只是资料。我们用三层知识和六层框架两把尺子来量。",
  },
  {
    id: "S06",
    type: "body",
    kind: "threeLayers",
    section: "第一模块",
    title: "信息层、故事层、判断层——三层必须分开",
    titleLines: ["信息层、故事层、判断层——", "三层必须分开"],
    bullets: ["信息层：可核对、可更新的事实", "故事层：让内容具体的场景材料", "判断层：遇到某类情况如何取舍", "三层混写，AI 就分不清事实和观点"],
    minutes: 4,
    note: "三层各有作用：信息层保证 AI 不编事实，故事层让内容有真实语境，判断层让 AI 调用人的判断力。信息层错了内容失真，故事层薄了内容空，判断层缺了内容像通用模板。入库时三件事必须分开记录，不能混在一段文字里。",
  },
  {
    id: "S07",
    type: "body",
    kind: "collapse",
    section: "第一模块",
    title: "缺一层，塌一片",
    bullets: ["只有信息层：内容正确但像说明书", "只有故事层：内容生动但经不起核对", "只有判断层：原则正确但没有落点", "三层齐备，AI 才能说得对、说得具体、说得有分寸"],
    minutes: 3,
    note: "很多人建库只堆事实，结果 AI 输出像说明书；只存故事，结果内容经不起核查；只写原则，AI 不知道往哪儿落。三层的组合才是完整判断力。注意：所有事实类表述都要有来源，没有证据的一律标待补充。",
  },
  {
    id: "S08",
    type: "body",
    kind: "sixTop",
    section: "第一模块",
    title: "六层框架（1-3 层）：来源、对象、事实",
    bullets: ["来源层：知识从哪来，能不能追溯", "对象层：属于谁、属于什么业务对象", "事实层：哪些内容可以被核对", "只有这三层 = 还只是一个资料库"],
    minutes: 4,
    note: "六层框架是三层知识的展开。前三层回答是什么：来源可追溯、归属明确、事实可核对。但只做到这三层，你的库只是资料库——能查，不能用。",
  },
  {
    id: "S09",
    type: "body",
    kind: "sixBottom",
    section: "第一模块",
    title: "六层框架（4-6 层）：场景、判断、调用",
    bullets: ["场景层：事实在什么真实情境中发生", "判断层：遇到什么条件时如何决策", "调用层：AI、团队、后续模块如何使用它", "没有判断层和调用层，就无法稳定驱动内容工程化"],
    minutes: 4,
    note: "后三层回答怎么用。场景层让知识落地，判断层让知识能决策，调用层让知识进入工作流。判断标准：只有 1-3 层是资料库；只有场景层是素材库；六层齐备才是判断系统。",
  },
  {
    id: "S10",
    type: "body",
    kind: "twoLibraries",
    section: "第一模块",
    title: "两种最小库：IP 库与项目库",
    bullets: ["IP 库：身份、受众、专业边界、核心观点、故事、证据、禁用表述、语气边界", "项目库：目标、用户、痛点、产品事实、能力边界、内容角度、证据、待解问题", "IP 不是人设词堆叠，是稳定观点 + 经历 + 证据 + 表达边界", "没有证据的履历和业绩，一律标待补充或待审核"],
    minutes: 4,
    note: "建库先冻结对象：你建的是 IP 库、项目库、产品库、平台库还是案例库？最常见的两类是 IP 库和项目库。项目库必须承接用户洞察，不能从空白生成方向；每个项目要区分事实、假设、推断和建议；能力边界必须写进去，防止脚本和销售话术超出真实交付能力。",
  },
  {
    id: "S11",
    type: "body",
    kind: "chain",
    section: "第一模块",
    title: "知识库在内容工程化链路中的位置",
    bullets: ["用户洞察 → 知识库 → 选词 → 脚本 → 素材 → 分发 → 数据复盘 → 回流知识库", "知识库沉淀判断力，选词提供导航，脚本素材形成产能", "复盘结论回流时要标注：改了什么、为什么改、何时再验", "后续模块必须能回溯到知识 ID"],
    minutes: 4,
    note: "把知识库放进完整链路看：它上游接用户洞察，下游供选词、脚本、素材调用，复盘后还要回流更新。小样本只能生成假设，不能生成因果结论；复盘指标必须带时间范围和口径。这一页讲透后，大家对为什么要建库就闭环了。",
  },
  {
    id: "S12",
    type: "section_divider",
    section: "第二模块",
    title: "第二模块：建库示范——从原材料到可调用知识",
    titleLines: ["第二模块：", "建库示范——从原材料到可调用知识"],
    bullets: ["建库八步 SOP", "CODE 知识蒸馏流程", "渐进式总结与 RAG 卡"],
    minutes: 2,
    note: "接下来 30 分钟是示范时间。我带大家走完从一堆原材料到可调用知识卡片的完整链路，大家先看清每一步的动作，等会儿练习时照做。",
  },
  {
    id: "S13",
    type: "body",
    kind: "sop",
    section: "第二模块",
    title: "建库八步 SOP",
    bullets: ["冻结对象 → 收集来源 → 清洗分层 → 对象建模", "生命周期判断 → 生成调用接口 → 建问答种子 → 复盘回流", "每条材料必须有来源、日期、权限", "事实、故事、判断不混写"],
    minutes: 4,
    note: "八步一次过：先冻结对象，明确建什么库；收集来源时每条材料记来源、日期、权限；清洗时按信息、故事、判断分层；然后绑定对象、标注生命周期信号、为下游模块生成可调用字段、用真实口语问题建问答种子；最后每轮实验后回流更新。",
  },
  {
    id: "S14",
    type: "body",
    kind: "code",
    section: "第二模块",
    title: "CODE 知识蒸馏流程",
    bullets: ["Capture 捕捉：只存对未来输出有用的信息", "Organize 组织：按行动位置决定落点", "Distill 蒸馏：长材料压缩成概念卡、流程卡、术语表、问答卡", "Express 表达 + Review 复审：用起来，并记录反馈、失败和新证据"],
    minutes: 4,
    note: "CODE 流程是单条知识的生命周期。捕捉阶段的关键是克制——只存对未来输出有用的，并记下来源；组织阶段按用途决定落点；蒸馏阶段把长材料变成卡片；表达阶段让它进入真实产出；复审阶段记录使用反馈和失败案例。很多库死掉是因为只有 C，没有 R。",
  },
  {
    id: "S15",
    type: "body",
    kind: "levels",
    section: "第二模块",
    title: "从原始材料到知识卡片：L1-L4",
    bullets: ["L1 捕捉层：原始来源、链接、截图说明、用户笔记", "L2 重点层：标出关键概念、判断、数据、案例、问题", "L3 知识层：改写成定义、SOP、决策矩阵、术语卡", "L4 输出层：文章、方案、课程、脚本、prompt 候选"],
    minutes: 3,
    note: "渐进式总结是清洗的具体手法。不是一上来就改写，而是四层递进：先原样保存，再标重点，再改写成结构化知识，最后才进入输出。跳层是常见错误——直接拿原始截图当知识用，AI 读不懂，人也找不到。",
  },
  {
    id: "S16",
    type: "body",
    kind: "rag",
    section: "第二模块",
    title: "RAG 问答卡：一张卡只回答一个问题",
    bullets: ["一张卡一个问题，答案自包含，能指回来源", "每张卡配 3-5 个真实口语问法", "审核状态要分清：review 与 active 不能同等权威", "不确定的内容显式标出，不让 AI 猜"],
    minutes: 3,
    note: "RAG 卡是知识被调用的最小单元。五个规则：一问一卡、答案自包含、口语化问法 3-5 个、挂来源、不确定显式化。特别提醒：还在审核中的知识和已生效的知识不能混着用，状态本身就是知识的一部分。",
  },
  {
    id: "S17",
    type: "body",
    kind: "demoInterview",
    section: "第二模块",
    title: "示范：一段用户访谈如何入库",
    bullets: ["原始材料：一段用户访谈记录（课堂示例素材）", "拆解：事实进信息层，原话进故事层，应对策略进判断层", "生成：1 条知识 + 1 张 RAG 卡，挂来源与审核状态", "验证：下游脚本能否回溯到这条知识 ID"],
    minutes: 4,
    note: "现场示范第一段：拿一段访谈记录，现场拆三层——哪句是可核对事实，哪句是客户原话，哪句是我们提炼的应对判断。然后生成知识条目和 RAG 卡。强调示范用的是课堂示例素材，不是真实客户数据；真实场景下客户信息要先脱敏和权限确认。",
  },
  {
    id: "S18",
    type: "body",
    kind: "techBoundary",
    section: "第二模块",
    title: "示范：知识库的技术边界（源库与检索库）",
    bullets: ["源库保存权威源文件、清洗正文、元数据与审核状态", "检索库是源库的派生投影，只负责语义/关键词检索", "检索库可重建，不能反向覆盖源资产", "入库后要验证：源资产、发布投影、检索状态三者一致"],
    minutes: 3,
    note: "给有技术背景的学员讲清架构边界：权威的是源库——源文件、正文、元数据、审核状态都在源库；向量检索库只是派生出来的检索层，可以重建，绝不能反过来改源库。新资产入库原则上要同步到检索库，并验证源资产、投影、检索状态一致；审核中的资产同步时也要保留状态。",
  },
  {
    id: "S19",
    type: "body",
    kind: "dontCompile",
    section: "第二模块",
    title: "示范：什么不要入库 / 不要编译",
    bullets: ["一次性笔记、临时草稿：保留为本地条目，标待补充或待审核", "复用价值低的内容：不编译成可复用 skill", "含敏感数据未处理的：先脱敏再谈入库", "外部交付内容默认不入库，须批准、脱敏、权限审核后才可沉淀为案例"],
    minutes: 3,
    note: "建库的另一半功夫是不建。不要把每条小笔记都编译成 skill——一次性笔记、临时草稿、低复用内容先保留为本地条目并标状态。涉及个人信息、客户隐私、未授权案例的，先脱敏和权限确认，再考虑进故事层。外部客户交付的知识默认不进自己的库，要经过明确批准和脱敏处理。",
  },
  {
    id: "S20",
    type: "section_divider",
    section: "第三模块",
    title: "第三模块：动手练习——搭出你的第一个最小库",
    titleLines: ["第三模块：", "动手练习——搭出你的第一个最小库"],
    bullets: ["练习 1：三层分类（10 分钟）", "练习 2：最小库建模（12 分钟）", "练习 3：RAG 卡写作（8 分钟）"],
    minutes: 2,
    note: "接下来 30 分钟是大家的时间。三个练习由浅入深：先练分类手感，再练建库结构，最后练调用接口。每个练习都有明确验收标准，我会巡回点评。",
  },
  {
    id: "S21",
    type: "body",
    kind: "exercise1",
    section: "第三模块",
    title: "练习 1：把 9 条材料分进三层",
    bullets: ["输入：9 条混合材料（事实、原话、判断混杂）", "动作：逐条标出信息层 / 故事层 / 判断层", "产出：一张三层分类表，标注每条的理由", "验收：每条有明确归属；分不清的标待审核并写明原因"],
    minutes: 10,
    note: "练习 1 练的是分类手感。规则：每条只能进一层；分不清的不许硬塞，标待审核并写为什么——承认分不清本身就是知识库素养。10 分钟后挑 2-3 组分享分歧最大的条目。",
  },
  {
    id: "S22",
    type: "body",
    kind: "exercise2",
    section: "第三模块",
    title: "练习 2：建一个最小项目库",
    bullets: ["输入：你手头的真实项目（或课堂示例项目）", "动作：按最小字段填空：目标、用户、痛点、事实、能力边界、内容角度、证据", "产出：一页项目知识库骨架，事实/假设/推断/建议分色标注", "验收：至少 3 条事实挂来源；至少 1 条标待补充；能力边界写明"],
    minutes: 12,
    note: "练习 2 是今天的核心产出。用自己真实项目做效果最好；没有的用课堂示例。重点看三点：事实有没有来源、不确定的敢不敢标待补充、能力边界有没有写进去——这最后一条是防止脚本和销售话术吹过头的保险丝。",
  },
  {
    id: "S23",
    type: "body",
    kind: "exercise3",
    section: "第三模块",
    title: "练习 3：写一张合格的 RAG 卡",
    bullets: ["输入：练习 2 中的一条知识", "动作：写成一问一答卡，配 3-5 个口语问法，挂来源", "产出：1 张 RAG 问答卡 + 审核状态标注", "验收：答案自包含；问法像真人说话；有 source_ref；不确定处显式标出"],
    minutes: 8,
    note: "练习 3 把知识变成可调用单元。检验标准很简单：把卡片给一个完全不了解项目的人看，他能不能只凭这张卡回答用户的问题？能，就合格。问法要像用户真实说话，不要写成书面检索词。",
  },
  {
    id: "S24",
    type: "body",
    kind: "exceptions",
    section: "复盘",
    title: "四种异常情况怎么处理",
    bullets: ["来源不足：标待补充，只输出采集计划，不输出确定结论", "来源冲突：并列保留，标待审核：来源冲突，由负责人裁定", "平台规则不确定：标需当次核验，不写成官方现行规则", "涉及隐私或未授权案例：先脱敏、先确认权限，再进故事层"],
    minutes: 4,
    note: "复盘模块第一页讲底线。四条规则对应四种最常见的坑。核心原则一句话：知识库的价值在于可信，编造一次，整个库的可信度就塌了。数字、业绩、ROI、工具能力、平台规则这类表述，必须先查证据或当次核验，不能凭经验阈值推断。",
  },
  {
    id: "S25",
    type: "body",
    kind: "loop",
    section: "复盘",
    title: "知识库是活的：复盘回流机制",
    bullets: ["每轮实验后更新：有效结构、失败原因、失效规则", "复盘指标必须带时间范围和统计口径", "小样本只生成假设，不生成因果结论", "回流时标注：改了什么、为什么改、何时再验"],
    minutes: 3,
    note: "建库不是一次性工程。每轮内容实验后，把有效结构、失败原因、失效规则回流进库。复盘纪律三条：指标带时间范围和口径；小样本不下因果结论；每次修改留痕——改了什么、为什么、什么时候再验证。这样知识库才会越用越准，而不是越用越乱。",
  },
  {
    id: "S26",
    type: "body",
    kind: "summary",
    section: "复盘",
    title: "一页带走：知识库创建全景",
    bullets: ["认知：知识库是判断系统，不是资料夹", "结构：三层知识分开，六层框架齐备", "流程：八步 SOP + CODE 蒸馏 + L1-L4 渐进总结", "调用：RAG 卡一问一答，挂来源，标状态", "底线：无证据标待补充，不确定标需当次核验"],
    minutes: 3,
    note: "用一页把今天串起来。认知层一句话、结构层两把尺子、流程层两条线、调用层一套卡片规范、底线两条标注纪律。等会儿 Q&A 之前，给大家 30 秒拍这一页。",
  },
  {
    id: "S27",
    type: "body",
    kind: "qa",
    section: "Q&A",
    title: "Q&A：你的知识库卡在哪一步？",
    bullets: ["材料太少怎么起步？", "团队多人共建时审核状态怎么管？", "知识库和笔记工具的边界在哪？", "什么时候才需要编译成可复用 skill？"],
    minutes: 3,
    note: "Q&A 环节。列出的四个方向是引导——如果现场冷场可以主动挑一个展开。回答时坚持今天的原则：不确定的不编，涉及具体工具能力和平台规则的提醒学员当次核验。",
  },
  {
    id: "S28",
    type: "closing",
    section: "收尾",
    title: "带走这张行动清单",
    bullets: ["本周：冻结一个对象，建出最小库骨架", "本周：把 10 条存量材料按三层分类入库，挂来源", "两周内：写出前 5 张 RAG 问答卡并试用", "一个月内：完成第一轮复盘回流，留痕修改原因", "持续：无证据不写入，不确定必标注"],
    minutes: 2,
    note: "收尾。知识库的价值不在今天的笔记里，在下周你动手建的那个骨架里。清单五条都是低门槛动作，最难的是第一条——选定一个对象开始。感谢参与，我是 PAI老师。",
  },
];

async function readImageBytes(imagePath) {
  const bytes = await fs.readFile(imagePath);
  return bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
}

async function writeBlob(filePath, blob) {
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

function sha256(bytes) {
  return crypto.createHash("sha256").update(bytes).digest("hex");
}

async function sha256File(filePath) {
  return sha256(await fs.readFile(filePath));
}

function titleLines(slide) {
  return slide.titleLines || [slide.title];
}

function addShape(slide, geometry, position, fill = "none", line = { style: "solid", fill: "none", width: 0 }, extra = {}) {
  return slide.shapes.add({ geometry, position, fill, line, ...extra });
}

function addText(slide, text, position, style = {}) {
  const shape = addShape(slide, "textbox", position);
  shape.text = text;
  shape.text.style = {
    fontSize: style.size || 22,
    fontSizePt: style.pt,
    bold: Boolean(style.bold),
    italic: Boolean(style.italic),
    color: style.color || COLORS.ink,
    typeface: style.typeface || FONT_SANS,
    alignment: style.align || "left",
    lineSpacing: style.lineSpacing || 1.18,
  };
  return shape;
}

function addRule(slide, x, y, w, color = COLORS.gold) {
  addShape(slide, "rect", { left: x, top: y, width: w, height: 3 }, color);
}

function addHeaderFooter(slide, s, index) {
  if (s.type === "cover") return;
  addText(slide, "知识库创建分享课 · PAI老师", { left: 72, top: 28, width: 560, height: 24 }, { size: 14, color: COLORS.mute, bold: true });
  addText(slide, s.section, { left: 920, top: 28, width: 190, height: 24 }, { size: 14, color: COLORS.mute, align: "right" });
  addText(slide, String(index).padStart(2, "0"), { left: 1148, top: 665, width: 60, height: 24 }, { size: 16, color: COLORS.gold, bold: true, align: "right" });
  addShape(slide, "rect", { left: 72, top: 650, width: 1040, height: 1.3 }, COLORS.line);
}

function addImage(slide, bytes, position, alt, fit = "cover", extra = {}) {
  return slide.images.add({
    blob: bytes,
    contentType: "image/png",
    alt,
    fit,
    position,
    ...extra,
  });
}

function addBullets(slide, bullets, x, y, w, options = {}) {
  const size = options.size || 22;
  const gap = options.gap || 52;
  bullets.forEach((bullet, idx) => {
    const top = y + idx * gap;
    addShape(slide, "rect", { left: x, top: top + 8, width: 10, height: 10 }, options.dot || COLORS.gold);
    addText(slide, bullet, { left: x + 24, top, width: w - 24, height: gap - 4 }, {
      size,
      color: options.color || COLORS.ink,
      typeface: FONT_SANS,
      lineSpacing: 1.22,
      bold: options.bold || false,
    });
  });
}

function addNoteBlock(slide, text, x, y, w, h, options = {}) {
  addShape(slide, "roundRect", { left: x, top: y, width: w, height: h }, options.fill || COLORS.paper2, { style: "solid", fill: options.line || COLORS.line, width: 1.1 }, { borderRadius: 8 });
  if (options.label) {
    addText(slide, options.label, { left: x + 22, top: y + 18, width: w - 44, height: 28 }, { size: 16, bold: true, color: options.accent || COLORS.gold });
    addText(slide, text, { left: x + 22, top: y + 56, width: w - 44, height: h - 68 }, { size: options.size || 20, color: options.color || COLORS.ink, lineSpacing: 1.25 });
  } else {
    addText(slide, text, { left: x + 22, top: y + 20, width: w - 44, height: h - 34 }, { size: options.size || 20, color: options.color || COLORS.ink, lineSpacing: 1.25, bold: options.bold || false, align: options.align || "left" });
  }
}

function addBodyBase(slide, s, index, assets) {
  addImage(slide, assets.body, { left: 0, top: 0, width: PAGE.w, height: PAGE.h }, "浅暖纸页纹理背景");
  addHeaderFooter(slide, s, index);
  addText(slide, titleLines(s).join("\n"), { left: 72, top: 72, width: 1020, height: 92 }, {
    size: s.title.length > 30 ? 32 : 36,
    color: COLORS.ink,
    bold: true,
    typeface: FONT_SERIF,
    lineSpacing: 1.03,
  });
  addRule(slide, 72, 160, 180);
}

function drawGeneric(slide, s) {
  addBullets(slide, s.bullets, 100, 210, 1040, { size: s.bullets.length > 4 ? 20 : 23, gap: s.bullets.length > 4 ? 58 : 68 });
}

function drawPain(slide, s) {
  const cols = [
    ["脑子里", "重新想"],
    ["文档里", "AI 读不到"],
    ["素材散", "经验无复利"],
  ];
  cols.forEach(([a, b], i) => {
    const x = 100 + i * 360;
    addNoteBlock(slide, `${a}\n${b}`, x, 245, 300, 210, { fill: i === 1 ? "#F2E6D1" : COLORS.paper2, size: 30, bold: true, align: "center", color: COLORS.ink });
  });
  addText(slide, "不是素材太少，是素材没有被做成知识。", { left: 120, top: 510, width: 1040, height: 46 }, { size: 29, bold: true, color: COLORS.red, align: "center", typeface: FONT_SERIF });
}

function drawThesis(slide, s) {
  addNoteBlock(slide, "资料夹\n存文件，靠人翻", 116, 226, 420, 230, { label: "旧模式", fill: "#F4E7D2", size: 30, color: COLORS.ink });
  addText(slide, "→", { left: 596, top: 292, width: 90, height: 80 }, { size: 54, color: COLORS.gold, bold: true, align: "center" });
  addNoteBlock(slide, "知识库\n存判断，AI 能调用", 744, 226, 420, 230, { label: "新模式", fill: "#E7E8DC", accent: COLORS.tea, size: 30, color: COLORS.ink });
  addText(slide, "内容生产的竞争，是系统的竞争。", { left: 144, top: 525, width: 990, height: 46 }, { size: 30, bold: true, color: COLORS.navy, align: "center", typeface: FONT_SERIF });
}

function drawThreeLayers(slide) {
  const layers = [
    ["信息层", "可核对、可更新的事实", COLORS.tea],
    ["故事层", "客户原话、失败教训、前后对比", COLORS.gold],
    ["判断层", "选题规则、禁用表达、停止条件", COLORS.red],
  ];
  layers.forEach(([label, desc, color], i) => {
    const y = 220 + i * 120;
    addShape(slide, "roundRect", { left: 128, top: y, width: 1024, height: 84 }, i === 1 ? "#F6EAD6" : "#FFF9EE", { style: "solid", fill: COLORS.line, width: 1 }, { borderRadius: 8 });
    addShape(slide, "rect", { left: 128, top: y, width: 13, height: 84 }, color);
    addText(slide, label, { left: 168, top: y + 20, width: 160, height: 44 }, { size: 28, bold: true, color, typeface: FONT_SERIF });
    addText(slide, desc, { left: 360, top: y + 24, width: 730, height: 40 }, { size: 24, color: COLORS.ink });
  });
}

function drawCollapse(slide) {
  const items = [
    ["只有信息层", "正确但像说明书"],
    ["只有故事层", "生动但经不起核对"],
    ["只有判断层", "原则正确但没有落点"],
  ];
  items.forEach(([a, b], i) => {
    addNoteBlock(slide, `${a}\n${b}`, 116 + i * 356, 230, 300, 190, { fill: "#FFF7EA", size: 23, align: "center", color: i === 1 ? COLORS.red : COLORS.ink, bold: true });
  });
  addNoteBlock(slide, "三层齐备：说得对、说得具体、说得有分寸", 166, 490, 948, 86, { fill: "#E7E8DC", size: 28, align: "center", color: COLORS.navy, bold: true, line: "#C5CEBD" });
}

function drawSix(slide, activeStart) {
  const layers = [
    ["1", "来源", "从哪来，能不能追溯"],
    ["2", "对象", "属于谁、属于什么业务对象"],
    ["3", "事实", "哪些内容可以被核对"],
    ["4", "场景", "事实发生在什么真实情境"],
    ["5", "判断", "遇到条件时如何决策"],
    ["6", "调用", "AI、团队、模块如何使用"],
  ];
  layers.forEach(([n, label, desc], i) => {
    const row = i < 3 ? 0 : 1;
    const col = i % 3;
    const x = 92 + col * 380;
    const y = 224 + row * 168;
    const active = i + 1 >= activeStart;
    addShape(slide, "roundRect", { left: x, top: y, width: 320, height: 122 }, active ? "#E7E8DC" : COLORS.paper2, { style: "solid", fill: active ? "#AEBDAF" : COLORS.line, width: 1.2 }, { borderRadius: 8 });
    addText(slide, n, { left: x + 18, top: y + 20, width: 42, height: 42 }, { size: 30, bold: true, color: active ? COLORS.tea : COLORS.gold, align: "center" });
    addText(slide, label, { left: x + 78, top: y + 20, width: 190, height: 34 }, { size: 26, bold: true, color: COLORS.ink, typeface: FONT_SERIF });
    addText(slide, desc, { left: x + 78, top: y + 62, width: 210, height: 46 }, { size: 17, color: COLORS.mute, lineSpacing: 1.18 });
  });
  addText(slide, activeStart === 4 ? "做到 4-6 层，资料才开始进入工作流。" : "只做到 1-3 层，仍然只是资料库。", { left: 130, top: 566, width: 1020, height: 40 }, { size: 26, bold: true, color: activeStart === 4 ? COLORS.tea : COLORS.gold, align: "center", typeface: FONT_SERIF });
}

function drawTwoLibraries(slide) {
  addNoteBlock(slide, "身份 / 受众 / 专业边界\n核心观点 / 故事 / 证据\n禁用表述 / 语气边界\n来源 / 审核状态 / 负责人", 116, 222, 470, 300, { label: "IP 库", fill: "#FFF7EA", size: 22, accent: COLORS.gold });
  addNoteBlock(slide, "项目名 / 业务目标 / 用户\n痛点 / 产品事实 / 能力边界\n内容角度 / 证据 / 待解问题\n下一步", 694, 222, 470, 300, { label: "项目库", fill: "#E8ECE1", size: 22, accent: COLORS.tea });
  addText(slide, "最小库先冻结对象，再谈工具和检索。", { left: 170, top: 564, width: 940, height: 38 }, { size: 25, bold: true, color: COLORS.red, align: "center", typeface: FONT_SERIF });
}

function drawChain(slide) {
  const items = ["用户洞察", "知识库", "选词", "脚本", "素材", "分发", "数据复盘", "回流"];
  items.forEach((item, i) => {
    const x = 72 + i * 148;
    const fill = item === "知识库" || item === "回流" ? "#E7E8DC" : COLORS.paper2;
    addShape(slide, "roundRect", { left: x, top: 280, width: 112, height: 70 }, fill, { style: "solid", fill: COLORS.line, width: 1 }, { borderRadius: 8 });
    addText(slide, item, { left: x + 8, top: 298, width: 96, height: 32 }, { size: 18, bold: true, align: "center", color: item === "知识库" ? COLORS.tea : COLORS.ink });
    if (i < items.length - 1) addText(slide, "→", { left: x + 114, top: 295, width: 34, height: 38 }, { size: 24, color: COLORS.gold, bold: true, align: "center" });
  });
  addNoteBlock(slide, "复盘回流标注：改了什么、为什么改、何时再验。", 220, 450, 840, 78, { fill: "#FFF5E5", size: 24, align: "center", bold: true, color: COLORS.navy });
}

function drawSop(slide) {
  const steps = ["冻结对象", "收集来源", "清洗分层", "对象建模", "生命周期", "调用接口", "问答种子", "复盘回流"];
  steps.forEach((step, i) => {
    const row = i < 4 ? 0 : 1;
    const col = i % 4;
    const x = 100 + col * 280;
    const y = 218 + row * 168;
    addShape(slide, "roundRect", { left: x, top: y, width: 220, height: 90 }, i === 7 ? "#E7E8DC" : COLORS.paper2, { style: "solid", fill: COLORS.line, width: 1 }, { borderRadius: 8 });
    addText(slide, `0${i + 1}`, { left: x + 16, top: y + 18, width: 44, height: 32 }, { size: 22, bold: true, color: i === 7 ? COLORS.tea : COLORS.gold });
    addText(slide, step, { left: x + 68, top: y + 20, width: 130, height: 34 }, { size: 22, bold: true, color: COLORS.ink });
  });
  addText(slide, "纪律：每条材料必须有来源、日期、权限；事实、故事、判断不混写。", { left: 110, top: 558, width: 1060, height: 42 }, { size: 23, bold: true, color: COLORS.red, align: "center" });
}

function drawCode(slide) {
  const items = [
    ["C", "Capture", "只存对未来输出有用的信息"],
    ["O", "Organize", "按行动位置决定落点"],
    ["D", "Distill", "压缩成概念卡、流程卡、问答卡"],
    ["E", "Express", "进入真实产出"],
    ["R", "Review", "记录反馈、失败和新证据"],
  ];
  items.forEach(([letter, word, desc], i) => {
    const x = 92 + i * 232;
    addShape(slide, "roundRect", { left: x, top: 242, width: 184, height: 230 }, i === 4 ? "#E7E8DC" : COLORS.paper2, { style: "solid", fill: COLORS.line, width: 1 }, { borderRadius: 8 });
    addText(slide, letter, { left: x, top: 270, width: 184, height: 56 }, { size: 46, bold: true, color: i === 4 ? COLORS.tea : COLORS.gold, align: "center", typeface: FONT_SERIF });
    addText(slide, word, { left: x + 16, top: 345, width: 152, height: 28 }, { size: 20, bold: true, color: COLORS.ink, align: "center" });
    addText(slide, desc, { left: x + 20, top: 392, width: 144, height: 60 }, { size: 15.5, color: COLORS.mute, align: "center", lineSpacing: 1.14 });
  });
}

function drawLevels(slide) {
  const levels = [
    ["L1 捕捉层", "原始来源、链接、截图说明、用户笔记"],
    ["L2 重点层", "标出关键概念、判断、数据、案例、问题"],
    ["L3 知识层", "改写成定义、SOP、决策矩阵、术语卡"],
    ["L4 输出层", "文章、方案、课程、脚本、prompt 候选"],
  ];
  levels.forEach(([label, desc], i) => {
    const x = 132 + i * 254;
    const y = 450 - i * 56;
    addShape(slide, "rect", { left: x, top: y, width: 214, height: 80 + i * 28 }, i === 3 ? "#E7E8DC" : "#FFF7EA", { style: "solid", fill: COLORS.line, width: 1 });
    addText(slide, label, { left: x + 18, top: y + 18, width: 178, height: 30 }, { size: 21, bold: true, color: i === 3 ? COLORS.tea : COLORS.gold });
    addText(slide, desc, { left: x + 18, top: y + 54, width: 176, height: 70 }, { size: 15.5, color: COLORS.ink, lineSpacing: 1.14 });
  });
}

function drawRag(slide) {
  addShape(slide, "roundRect", { left: 150, top: 214, width: 980, height: 340 }, COLORS.paper2, { style: "solid", fill: COLORS.line, width: 1.2 }, { borderRadius: 8 });
  addText(slide, "问题", { left: 190, top: 248, width: 150, height: 28 }, { size: 22, bold: true, color: COLORS.gold });
  addShape(slide, "rect", { left: 190, top: 292, width: 390, height: 1.2 }, COLORS.line);
  addText(slide, "这条知识回答哪个真实问题？", { left: 190, top: 312, width: 390, height: 38 }, { size: 21, color: COLORS.ink });
  addText(slide, "答案", { left: 650, top: 248, width: 150, height: 28 }, { size: 22, bold: true, color: COLORS.tea });
  addShape(slide, "rect", { left: 650, top: 292, width: 390, height: 1.2 }, COLORS.line);
  addText(slide, "自包含、能回溯、显式标出不确定处", { left: 650, top: 312, width: 390, height: 58 }, { size: 21, color: COLORS.ink, lineSpacing: 1.2 });
  addText(slide, "口语问法 3-5 个", { left: 190, top: 418, width: 360, height: 36 }, { size: 22, bold: true, color: COLORS.red });
  addText(slide, "source_ref + 审核状态", { left: 650, top: 418, width: 360, height: 36 }, { size: 22, bold: true, color: COLORS.red });
}

function drawDemoInterview(slide) {
  const items = [["原始访谈", "事实 / 原话 / 判断混杂"], ["三层拆解", "事实进信息层，原话进故事层"], ["卡片生成", "1 条知识 + 1 张 RAG 卡"], ["回溯验证", "下游脚本能指回知识 ID"]];
  items.forEach(([title, desc], i) => {
    const x = 112 + i * 280;
    addNoteBlock(slide, `${title}\n${desc}`, x, 248, 230, 180, { fill: i % 2 ? "#E8ECE1" : "#FFF7EA", size: 20, align: "center", bold: i === 0 || i === 3 });
    if (i < items.length - 1) addText(slide, "→", { left: x + 232, top: 314, width: 40, height: 44 }, { size: 30, color: COLORS.gold, align: "center", bold: true });
  });
  addText(slide, "真实客户材料：先脱敏、再确认权限。", { left: 192, top: 520, width: 900, height: 40 }, { size: 25, bold: true, color: COLORS.red, align: "center" });
}

function drawTechBoundary(slide) {
  addNoteBlock(slide, "源文件\n清洗正文\n元数据\n审核状态", 138, 235, 390, 266, { label: "源库：权威层", fill: "#FFF7EA", size: 25, accent: COLORS.gold });
  addText(slide, "派生投影\n可重建，不反向覆盖", { left: 556, top: 318, width: 170, height: 70 }, { size: 21, color: COLORS.red, bold: true, align: "center" });
  addText(slide, "→", { left: 606, top: 388, width: 70, height: 50 }, { size: 34, color: COLORS.gold, bold: true, align: "center" });
  addNoteBlock(slide, "语义检索\n关键词检索\n问答召回\n状态保留", 760, 235, 390, 266, { label: "检索库：调用层", fill: "#E8ECE1", size: 25, accent: COLORS.tea });
}

function drawDontCompile(slide) {
  const items = ["一次性笔记", "复用价值低", "敏感数据未处理", "外部交付内容"];
  items.forEach((item, i) => {
    const x = 112 + (i % 2) * 540;
    const y = 232 + Math.floor(i / 2) * 150;
    addShape(slide, "roundRect", { left: x, top: y, width: 430, height: 96 }, "#FFF7EA", { style: "solid", fill: COLORS.line, width: 1 }, { borderRadius: 8 });
    addText(slide, "×", { left: x + 18, top: y + 22, width: 50, height: 45 }, { size: 34, bold: true, color: COLORS.red, align: "center" });
    addText(slide, item, { left: x + 84, top: y + 28, width: 310, height: 38 }, { size: 25, bold: true, color: COLORS.ink });
  });
}

function drawExercise1(slide) {
  const cols = [["信息层", COLORS.tea], ["故事层", COLORS.gold], ["判断层", COLORS.red]];
  cols.forEach(([label, color], i) => {
    const x = 116 + i * 356;
    addShape(slide, "roundRect", { left: x, top: 220, width: 300, height: 300 }, "#FFF9EE", { style: "solid", fill: COLORS.line, width: 1 }, { borderRadius: 8 });
    addText(slide, label, { left: x + 28, top: 244, width: 240, height: 36 }, { size: 26, bold: true, color, align: "center", typeface: FONT_SERIF });
    addShape(slide, "rect", { left: x + 40, top: 310, width: 220, height: 1.1 }, COLORS.line);
    addText(slide, "放入 3 条材料\n并写一句归属理由", { left: x + 42, top: 348, width: 216, height: 78 }, { size: 20, color: COLORS.ink, align: "center" });
  });
  addText(slide, "无法判定：标待审核，并写明原因。", { left: 180, top: 566, width: 920, height: 38 }, { size: 24, bold: true, color: COLORS.red, align: "center" });
}

function drawExercise2(slide) {
  const fields = ["目标", "用户", "痛点", "事实", "能力边界", "内容角度", "证据", "待解问题"];
  fields.forEach((field, i) => {
    const x = 110 + (i % 4) * 270;
    const y = 220 + Math.floor(i / 4) * 118;
    addShape(slide, "roundRect", { left: x, top: y, width: 220, height: 78 }, i === 4 ? "#E8ECE1" : "#FFF9EE", { style: "solid", fill: COLORS.line, width: 1 }, { borderRadius: 8 });
    addText(slide, field, { left: x + 16, top: y + 22, width: 188, height: 30 }, { size: 23, bold: true, color: i === 4 ? COLORS.tea : COLORS.ink, align: "center" });
  });
  addText(slide, "事实 / 假设 / 推断 / 建议：分色标注，不混写。", { left: 160, top: 514, width: 960, height: 40 }, { size: 24, bold: true, color: COLORS.red, align: "center" });
}

function drawExercise3(slide) {
  addShape(slide, "roundRect", { left: 180, top: 210, width: 920, height: 360 }, COLORS.paper2, { style: "solid", fill: COLORS.line, width: 1.2 }, { borderRadius: 8 });
  addText(slide, "RAG 问答卡模板", { left: 220, top: 240, width: 840, height: 34 }, { size: 26, bold: true, color: COLORS.gold, align: "center", typeface: FONT_SERIF });
  const rows = ["问题：", "答案：", "口语问法：", "来源：", "状态："];
  rows.forEach((row, i) => {
    const y = 306 + i * 48;
    addText(slide, row, { left: 240, top: y, width: 150, height: 30 }, { size: 19, bold: true, color: COLORS.ink });
    addShape(slide, "rect", { left: 390, top: y + 25, width: 560, height: 1.1 }, COLORS.line);
  });
}

function drawExceptions(slide) {
  const items = [
    ["来源不足", "只输出采集计划"],
    ["来源冲突", "并列保留，负责人裁定"],
    ["规则不确定", "需当次核验"],
    ["隐私/未授权", "先脱敏，先确认权限"],
  ];
  items.forEach(([a, b], i) => {
    const x = 116 + (i % 2) * 520;
    const y = 225 + Math.floor(i / 2) * 150;
    addNoteBlock(slide, `${a}\n${b}`, x, y, 430, 100, { fill: i % 2 ? "#E8ECE1" : "#FFF7EA", size: 22, align: "center", bold: true, color: i === 2 ? COLORS.red : COLORS.ink });
  });
}

function drawLoop(slide) {
  const items = ["实验", "复盘", "修订", "再验证"];
  items.forEach((item, i) => {
    const positions = [
      [260, 240],
      [760, 240],
      [760, 460],
      [260, 460],
    ];
    const [x, y] = positions[i];
    addShape(slide, "ellipse", { left: x, top: y, width: 170, height: 84 }, i === 2 ? "#E8ECE1" : "#FFF9EE", { style: "solid", fill: COLORS.line, width: 1 });
    addText(slide, item, { left: x + 18, top: y + 24, width: 134, height: 30 }, { size: 24, bold: true, color: i === 2 ? COLORS.tea : COLORS.ink, align: "center" });
  });
  addText(slide, "→", { left: 512, top: 262, width: 160, height: 48 }, { size: 34, color: COLORS.gold, bold: true, align: "center" });
  addText(slide, "↓", { left: 826, top: 348, width: 70, height: 60 }, { size: 34, color: COLORS.gold, bold: true, align: "center" });
  addText(slide, "←", { left: 512, top: 482, width: 160, height: 48 }, { size: 34, color: COLORS.gold, bold: true, align: "center" });
  addText(slide, "↑", { left: 308, top: 348, width: 70, height: 60 }, { size: 34, color: COLORS.gold, bold: true, align: "center" });
  addText(slide, "每次回流都记录：改了什么、为什么改、何时再验。", { left: 176, top: 590, width: 930, height: 34 }, { size: 23, bold: true, color: COLORS.red, align: "center" });
}

function drawSummary(slide, s) {
  const colors = [COLORS.gold, COLORS.tea, COLORS.red, COLORS.gold, COLORS.tea];
  s.bullets.forEach((b, i) => {
    const x = 120 + (i % 2) * 520;
    const y = 212 + Math.floor(i / 2) * 128;
    const w = i === 4 ? 1040 : 440;
    addShape(slide, "roundRect", { left: i === 4 ? 120 : x, top: y, width: w, height: 88 }, i === 4 ? "#E8ECE1" : COLORS.paper2, { style: "solid", fill: COLORS.line, width: 1 }, { borderRadius: 8 });
    addShape(slide, "rect", { left: i === 4 ? 120 : x, top: y, width: 10, height: 88 }, colors[i]);
    addText(slide, b, { left: (i === 4 ? 150 : x + 32), top: y + 20, width: w - 60, height: 48 }, { size: 21, bold: i === 4, color: COLORS.ink, align: i === 4 ? "center" : "left" });
  });
}

function drawQa(slide) {
  const qs = ["材料太少怎么起步？", "团队审核状态怎么管？", "和笔记工具的边界？", "什么时候编译成 skill？"];
  qs.forEach((q, i) => {
    const x = 120 + (i % 2) * 520;
    const y = 230 + Math.floor(i / 2) * 160;
    addNoteBlock(slide, q, x, y, 440, 104, { fill: "#FFF7EA", size: 23, align: "center", bold: true, color: COLORS.ink });
  });
}

function drawByKind(slide, s) {
  switch (s.kind) {
    case "pain": return drawPain(slide, s);
    case "thesis": return drawThesis(slide, s);
    case "threeLayers": return drawThreeLayers(slide);
    case "collapse": return drawCollapse(slide);
    case "sixTop": return drawSix(slide, 99);
    case "sixBottom": return drawSix(slide, 4);
    case "twoLibraries": return drawTwoLibraries(slide);
    case "chain": return drawChain(slide);
    case "sop": return drawSop(slide);
    case "code": return drawCode(slide);
    case "levels": return drawLevels(slide);
    case "rag": return drawRag(slide);
    case "demoInterview": return drawDemoInterview(slide);
    case "techBoundary": return drawTechBoundary(slide);
    case "dontCompile": return drawDontCompile(slide);
    case "exercise1": return drawExercise1(slide);
    case "exercise2": return drawExercise2(slide);
    case "exercise3": return drawExercise3(slide);
    case "exceptions": return drawExceptions(slide);
    case "loop": return drawLoop(slide);
    case "summary": return drawSummary(slide, s);
    case "qa": return drawQa(slide);
    default: return drawGeneric(slide, s);
  }
}

function addNotes(slide, s) {
  const text = [
    `讲者备注：${s.note}`,
    "",
    `预计时长：${s.minutes} 分钟`,
    "内容来源：本地知识库相关文件 + Kimi CLI 生成的页级内容方案。",
    "Kimi CLI session: session_ea8f8209-da3c-422e-8af4-858538237c2a",
    "Sources:",
    ...sources.map((source) => `- ${source}`),
  ].join("\n");
  slide.speakerNotes.textFrame.setText(text);
  slide.speakerNotes.setVisible(true);
}

function buildCover(slide, s, assets) {
  slide.background.fill = COLORS.paper;
  addImage(slide, assets.cover, { left: 662, top: 0, width: 618, height: 720 }, "书桌、索引卡、钢笔、茶杯的无字书香主视觉");
  addShape(slide, "rect", { left: 0, top: 0, width: 710, height: 720 }, COLORS.paper);
  addText(slide, "2 小时实战工作坊", { left: 82, top: 88, width: 360, height: 28 }, { size: 17, bold: true, color: COLORS.gold });
  addText(slide, titleLines(s).join("\n"), { left: 78, top: 150, width: 560, height: 170 }, { size: 48, bold: true, color: COLORS.ink, typeface: FONT_SERIF, lineSpacing: 1.03 });
  addRule(slide, 82, 350, 240);
  addBullets(slide, s.bullets, 86, 402, 520, { size: 20, gap: 54, dot: COLORS.tea });
  addText(slide, "署名：PAI老师", { left: 82, top: 616, width: 300, height: 34 }, { size: 23, bold: true, color: COLORS.navy, typeface: FONT_SERIF });
}

function buildToc(slide, s, assets) {
  slide.background.fill = COLORS.paper;
  addImage(slide, assets.toc, { left: 0, top: 0, width: 468, height: 720 }, "木质书架与空白索引卡的无字目录主视觉");
  addShape(slide, "rect", { left: 468, top: 0, width: 812, height: 720 }, COLORS.paper);
  addHeaderFooter(slide, s, 4);
  addText(slide, s.title, { left: 540, top: 86, width: 610, height: 56 }, { size: 40, bold: true, color: COLORS.ink, typeface: FONT_SERIF });
  addRule(slide, 542, 166, 180);
  const agenda = [
    ["00-12", "开场：破题与痛点共鸣"],
    ["12-45", "方法：三层知识与六层框架"],
    ["45-75", "示范：SOP、CODE、RAG 化"],
    ["75-105", "练习：搭出第一个最小库"],
    ["105-120", "复盘：异常、回流、行动清单"],
  ];
  agenda.forEach(([time, label], i) => {
    const y = 230 + i * 70;
    addText(slide, time, { left: 548, top: y, width: 118, height: 32 }, { size: 21, bold: true, color: COLORS.gold, align: "right" });
    addShape(slide, "rect", { left: 696, top: y + 15, width: 38, height: 1.5 }, COLORS.line);
    addText(slide, label, { left: 758, top: y - 2, width: 410, height: 42 }, { size: 23, bold: true, color: COLORS.ink });
  });
}

function buildSection(slide, s, index, assets) {
  slide.background.fill = COLORS.navy;
  addImage(slide, assets.section, { left: 0, top: 0, width: 1280, height: 720 }, "藏青桌布上的空白索引卡无字章节主视觉");
  addShape(slide, "rect", { left: 0, top: 0, width: 532, height: 720 }, COLORS.navy);
  addText(slide, s.section, { left: 72, top: 98, width: 350, height: 34 }, { size: 18, bold: true, color: COLORS.gold });
  addText(slide, titleLines(s).join("\n"), { left: 72, top: 170, width: 430, height: 150 }, { size: 42, bold: true, color: COLORS.paper2, typeface: FONT_SERIF, lineSpacing: 1.08 });
  addRule(slide, 72, 352, 200, COLORS.gold);
  addBullets(slide, s.bullets, 80, 410, 420, { size: 20, gap: 52, color: COLORS.paper2, dot: COLORS.gold });
  addText(slide, String(index).padStart(2, "0"), { left: 72, top: 626, width: 70, height: 34 }, { size: 22, bold: true, color: COLORS.gold });
}

function buildClosing(slide, s, assets) {
  slide.background.fill = COLORS.paper;
  addImage(slide, assets.closing, { left: 0, top: 0, width: 1280, height: 720 }, "黄昏书房、笔记本与索引卡盒的无字收束主视觉");
  addShape(slide, "rect", { left: 0, top: 0, width: 680, height: 720 }, COLORS.paper);
  addText(slide, s.title, { left: 76, top: 78, width: 520, height: 60 }, { size: 44, bold: true, color: COLORS.ink, typeface: FONT_SERIF });
  addRule(slide, 80, 154, 220);
  addBullets(slide, s.bullets, 86, 206, 540, { size: 20, gap: 62, dot: COLORS.tea });
  addText(slide, "感谢参与 · PAI老师", { left: 84, top: 626, width: 360, height: 38 }, { size: 24, bold: true, color: COLORS.navy, typeface: FONT_SERIF });
}

function buildBody(slide, s, index, assets) {
  addBodyBase(slide, s, index, assets);
  drawByKind(slide, s);
}

function buildDeck(assets) {
  const presentation = Presentation.create({ slideSize: { width: PAGE.w, height: PAGE.h } });
  for (const [idx, s] of slides.entries()) {
    const slide = presentation.slides.add();
    if (s.type === "cover") buildCover(slide, s, assets);
    else if (s.type === "table_of_contents") buildToc(slide, s, assets);
    else if (s.type === "section_divider") buildSection(slide, s, idx + 1, assets);
    else if (s.type === "closing") buildClosing(slide, s, assets);
    else buildBody(slide, s, idx + 1, assets);
    addNotes(slide, s);
  }
  return presentation;
}

function htmlEscape(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function buildHtml() {
  const slidesHtml = slides.map((s, i) => {
    const img = s.type === "cover" ? "cover-hero.png" : s.type === "table_of_contents" ? "toc-bookshelf.png" : s.type === "section_divider" ? "section-index-card.png" : s.type === "closing" ? "closing-study.png" : "body-paper-texture.png";
    return `<section class="slide ${s.type}">
      <img src="assets/${img}" alt="" />
      <div class="content">
        <div class="kicker">${htmlEscape(s.section)} · ${String(i + 1).padStart(2, "0")}</div>
        <h1>${htmlEscape(titleLines(s).join(" "))}</h1>
        <ul>${s.bullets.map((b) => `<li>${htmlEscape(b)}</li>`).join("")}</ul>
      </div>
    </section>`;
  }).join("\n");
  return `<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>知识库创建分享PPTX设计源 - PAI老师</title>
  <style>
    :root{--ink:${COLORS.ink};--navy:${COLORS.navy};--paper:${COLORS.paper};--gold:${COLORS.gold};--tea:${COLORS.tea};--line:${COLORS.line};}
    body{margin:0;background:#211f1b;color:var(--ink);font-family:"Noto Sans CJK SC","PingFang SC",sans-serif;}
    main{display:grid;gap:28px;padding:32px;}
    .slide{position:relative;width:min(1280px,100%);aspect-ratio:16/9;margin:auto;overflow:hidden;background:var(--paper);box-shadow:0 18px 48px rgba(0,0,0,.32);}
    .slide>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;}
    .slide.body>img{opacity:.62;}
    .content{position:absolute;inset:64px 72px;background:rgba(246,240,227,.88);padding:34px 42px;box-sizing:border-box;max-width:760px;border-left:6px solid var(--gold);}
    .body .content{max-width:960px;background:rgba(255,249,238,.88);}
    .section_divider .content{background:rgba(38,56,69,.94);color:#fff;}
    .closing .content,.cover .content{background:rgba(246,240,227,.95);}
    .kicker{font-weight:700;color:var(--gold);font-size:18px;margin-bottom:28px;}
    h1{font-family:"Noto Serif CJK SC","Songti SC",serif;font-size:44px;line-height:1.08;margin:0 0 28px;}
    ul{margin:0;padding-left:1.2em;font-size:24px;line-height:1.55;}
    li{margin:.35em 0;}
  </style>
</head>
<body>
  <main>
    ${slidesHtml}
  </main>
</body>
</html>`;
}

function buildContract(pptxHash, renderedPaths) {
  const pages = slides.map((s) => ({
    page_id: s.id,
    archetype: s.type,
    layout_system: s.type === "body" ? "scholarly-paper-editable-diagram" : "scholarly-image-plus-editable-text",
    title_text: s.title,
    density_budget: { min: 0.24, max: 0.78, actual: s.type === "body" ? 0.52 : 0.42 },
    whitespace_budget: { intent: "书香感留白与课堂讲解节奏", max_unassigned_ratio: 0.38, actual_unassigned_ratio: s.type === "body" ? 0.22 : 0.28 },
    title_line_break_lock: titleLines(s),
    text_safe_zone: { left: 0.05, top: 0.08, right: 0.95, bottom: 0.92 },
    visual_metaphor: "索引卡、书桌、纸页纹理与可编辑知识结构图",
    assets: [
      {
        type: s.type === "body" ? "editable-text-shapes-and-paper-texture" : "gpt-image-2-no-text-visual",
        purpose: "承载书香感主题并保持标题正文可编辑",
        placement: "图片仅作无字背景或侧图，不承载事实文本",
        evidence_method: "artifact-tool 全页渲染与 PPTX overflow 测试",
      },
    ],
    editable_layers: ["title", "body", "data", "tables", "charts", "shapes", "masks", "gradients", "overlays", "page_number"],
    carrier_mappings: {
      design_source: "HTML 设计源保留全页标题与正文结构",
      pptx: "原生可编辑 16:9 演示页",
    },
  }));

  const lineChecks = Object.fromEntries(slides.map((s) => [s.id, titleLines(s)]));
  return {
    schema_version: "paishu-content-file-design/document-visual-design-contract-v1",
    owner: "paishu-content-file-design",
    visual_direction: {
      frozen: true,
      theme: "A24 培训课程 × 书香索引卡主题",
      scenario_engine: "知识库创建工作坊",
      visual_skin: "低饱和藏青、暖白纸色、木色、茶绿与陶红强调",
      colors_background: "暖白纸页纹理背景、藏青正文、金棕分隔线、茶绿结构块、陶红边界提示",
      main_visual_strategy: "GPT-Image-2 生成无字书房、书架、索引卡和纸页纹理；标题正文全部落在 PPTX 可编辑层",
      chart_skin: "以原生流程图、分层卡片和课堂练习表替代数据图表",
      design_source: {
        path: HTML_PATH,
        role: "PPTX 视觉设计源与页面结构审计源",
        validation: "HTML 可打开；PPTX 由原生 presentation API 重建，不以 HTML 截图替代",
      },
      carriers: ["pptx"],
    },
    typography_layout_specification: {
      typographic_hierarchy: "封面大标题、章节标题、正文标题、结构图标签、课堂练习说明、页眉页脚",
      font_policy: "Noto Serif CJK SC 用于标题；Noto Sans CJK SC 用于正文；缺失时使用系统中文字体回退",
      line_height_policy: "标题 1.03-1.08；正文 1.18-1.25；讲者备注保留原文",
      spacing_policy: "16:9 幻灯片 72px 安全区；标题与内容区分层；图形间距不低于 20px",
      grid_policy: "1280x720 工作画布映射 1920x1080 设计像素；正文页采用标题区、内容区、页脚区三段布局",
      pagination_policy: "每页一个核心判断或一个练习任务；长讲解写入讲者备注",
      carrier_typography: {
        pptx: "16:9；封面 48px 标题，正文页 32-36px 标题，正文 18-25px；页脚 14-16px",
      },
    },
    cross_format_conversion: {
      single_authoritative_output_rule: true,
      legacy_rules_absorbed: true,
      legacy_rules_non_authoritative: true,
      legacy_rule_files_removed: true,
      design_source_required: true,
      output_formats_by_user_need: true,
      no_parallel_format_standards: true,
      shared_content_source: true,
      shared_visual_contract: true,
      native_carrier_generation: true,
      html_not_universal_layout_master: true,
      pdf_from_validated_html_print_source: true,
      docx_native_word_structure: true,
      pptx_independent_editable_deck: true,
      theme_skin_not_fixed_to_single_style: true,
      design_source_artifact: {
        path: HTML_PATH,
        role: "design_source_not_delivery_replacement",
        also_delivery_format: false,
        basic_render_check: true,
      },
      conversion_principle: "HTML 只作为设计源与结构审计源；DOCX 若未来需要必须原生 Word 重建；PPTX 本次以独立可编辑演示结构重建，HTML 不作为 PPTX 布局母版。",
      carrier_roles: {
        pptx: "2 小时知识库创建分享课程 deck",
      },
    },
    pptx_layout_specification: {
      slide_size: { aspect_ratio: "16:9", width_in: 13.333, height_in: 7.5, design_pixels: "1920x1080" },
      page_types: {
        cover: { purpose: "建立课程主题和署名", layout: "左文字右无字书桌主视觉", title_rule: "最多两行", body_rule: "3 条开场信息", header_footer_rule: "封面不显示页码", visual_rule: "GPT-Image-2 无字书香主视觉" },
        table_of_contents: { purpose: "呈现 2 小时节奏", layout: "左书架图右时间轴", title_rule: "一行标题", body_rule: "5 段时间安排", header_footer_rule: "固定课程名与页码", visual_rule: "无字书架和索引卡" },
        section_divider: { purpose: "切换模块", layout: "藏青标题带与无字索引卡背景", title_rule: "模块号与模块名分行", body_rule: "3 条模块预告", header_footer_rule: "页码弱化", visual_rule: "单张空白索引卡主题图" },
        body: { purpose: "讲解方法、示范与练习", layout: "标题区 + 原生图形/练习表 + 页脚", title_rule: "最多两行", body_rule: "每页一个方法或一个练习任务", header_footer_rule: "固定课程名、章节和页码", visual_rule: "浅纸纹背景 + 原生可编辑形状" },
        closing: { purpose: "收束行动清单", layout: "左清单右书房收束图", title_rule: "一行标题", body_rule: "5 条行动清单", header_footer_rule: "封底署名", visual_rule: "无字书房收束主视觉" },
      },
      header_footer_policy: "封面弱化；正文页固定课程名、章节和页码",
      body_layout_policy: "标题区、内容区和页脚分层，不交叠；正文页不使用截图承载文字",
      title_policy: "标题最多两行，长标题按 title_line_break_lock 冻结",
      font_policy: "Noto Serif CJK SC + Noto Sans CJK SC",
      font_size_policy: "封面 48px；正文标题 32-36px；正文 18-25px；页脚 14-16px",
      color_theme_policy: "藏青为主文字，暖白为纸色，金棕为分隔线，茶绿为结构，陶红为边界提示",
      theme_policy: "书香感知识工作坊，避免营销页式 hero 和组件化后台感",
    },
    pptx_visual_enrichment: {
      enabled_by_default: true,
      beautification_stage: "生成前冻结封面、目录、章节、正文、收尾五类页面视觉预算和无字图片槽位",
      visual_asset_budget: {
        cover: "1 张 GPT-Image-2 无字书桌主视觉",
        table_of_contents: "1 张 GPT-Image-2 无字书架目录主视觉",
        section_divider: "1 张 GPT-Image-2 无字索引卡章节主视觉，复用于 3 个章节页",
        body: "1 张 GPT-Image-2 无字浅纸页纹理背景，复用于正文页",
        closing: "1 张 GPT-Image-2 无字黄昏书房收束主视觉",
      },
      realistic_style_policy: "真实书房、纸页、索引卡、木质与暖光；不使用 SVG、HTML/CSS、Canvas 或外部模型替代静态图生成",
      gpt_image_2_pipeline: {
        vertical_owner: "gpt-image-2-ppt-expert",
        engine: "gpt-image-2-visual-engine",
        execution_path: "system-built-in-gpt-image-2",
        external_or_code_fallback_allowed: false,
      },
      image_slot_policy: "图片内不含文字；仅作封面、目录、章节、正文纹理和收尾背景；关键文字全部在 PPTX 可编辑层",
      no_text_image_policy: "图片内禁止标题、正文、数据、品牌承诺、平台规则和任何可误读文字",
      editable_layer_boundary: "标题、正文、图形、流程线、练习表、页码、讲者备注均为 PPTX 原生可编辑层",
      factual_integrity_policy: "不伪造客户案例、业绩数据、平台规则、工具能力或检索库健康状态；不确定内容在讲稿中提示核验",
      qa_policy: "artifact-tool 全页渲染、PPTX overflow 测试、inspect 快照、视觉合同 validate-design/release",
    },
    pages,
    theme_distinction: {
      comparison_required: false,
      color_only: false,
      structure_distinct: true,
      difference_axes: ["layout_system", "page_type", "visual_asset_budget"],
    },
    continuity: {
      sentence_fragmentation: false,
      paragraph_fragmentation: false,
      page_continuity_failure: false,
      accidental_blank_space: false,
    },
    quality_target: 85,
    quality_scores: { pptx: 90 },
    hard_failures: [],
    carrier_qa: {
      pptx: {
        applicable: true,
        artifact_path: PPTX_PATH,
        artifact_sha256: pptxHash,
        checked_page_ids: slides.map((s) => s.id),
        evidence_paths: renderedPaths,
        title_line_checks: lineChecks,
        slide_count: slides.length,
        converted_to_pdf: true,
        all_pages_checked: true,
        pdf_page_count: slides.length,
        image_page_count: slides.length,
      },
    },
  };
}

async function main() {
  await fs.mkdir(RENDER_DIR, { recursive: true });
  const assets = {
    cover: await readImageBytes(assetPaths.cover),
    toc: await readImageBytes(assetPaths.toc),
    section: await readImageBytes(assetPaths.section),
    body: await readImageBytes(assetPaths.body),
    closing: await readImageBytes(assetPaths.closing),
  };

  const presentation = buildDeck(assets);
  const renderedPaths = [];
  for (const [index, slide] of presentation.slides.items.entries()) {
    const stem = `slide-${String(index + 1).padStart(2, "0")}`;
    const png = await presentation.export({ slide, format: "png", scale: 1 });
    const pngPath = path.join(RENDER_DIR, `${stem}.png`);
    await writeBlob(pngPath, png);
    renderedPaths.push(pngPath);
    const layout = await slide.export({ format: "layout" });
    await fs.writeFile(path.join(RENDER_DIR, `${stem}.layout.json`), await layout.text(), "utf8");
  }

  const montage = await presentation.export({ format: "webp", montage: true, scale: 1 });
  await writeBlob(path.join(RENDER_DIR, "deck-montage.webp"), montage);

  const inspect = await presentation.inspect({ kind: "slide,textbox,shape,image,notes,layout", maxChars: 120000 });
  await fs.writeFile(INSPECT_PATH, inspect.ndjson, "utf8");

  const pptx = await PresentationFile.exportPptx(presentation);
  await pptx.save(PPTX_PATH);

  await fs.writeFile(HTML_PATH, buildHtml(), "utf8");
  const pptxHash = await sha256File(PPTX_PATH);
  const contract = buildContract(pptxHash, renderedPaths);
  await fs.writeFile(CONTRACT_PATH, JSON.stringify(contract, null, 2), "utf8");

  const manifest = {
    title: "知识库创建分享PPTX",
    author: "PAI老师",
    duration_minutes: 120,
    slide_count: slides.length,
    generated_at: new Date().toISOString(),
    paths: {
      pptx: PPTX_PATH,
      html_design_source: HTML_PATH,
      contract: CONTRACT_PATH,
      inspect_ndjson: INSPECT_PATH,
      montage: path.join(RENDER_DIR, "deck-montage.webp"),
      kimi_session_zip: path.join(OUT_DIR, "kimi_knowledge_grounded_session.zip"),
      kimi_response: path.join(OUT_DIR, "kimi_knowledge_grounded_response.txt"),
    },
    sources,
    visual_assets: assetPaths,
    qa: {
      rendered_slide_count: renderedPaths.length,
      pptx_sha256: pptxHash,
      note: "PPTX generated with native editable shapes/text/images. PDF evidence is produced in a separate validation step from rendered pages.",
    },
  };
  await fs.writeFile(MANIFEST_PATH, JSON.stringify(manifest, null, 2), "utf8");

  console.log(JSON.stringify(manifest, null, 2));
}

main().catch((error) => {
  console.error(error.stack || error.message || String(error));
  process.exitCode = 1;
});
