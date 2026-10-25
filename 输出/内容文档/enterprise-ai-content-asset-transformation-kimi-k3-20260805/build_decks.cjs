const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const PptxGenJS = require('pptxgenjs');
const sharp = require('sharp');

const ROOT = __dirname;
const BUILD = path.join(ROOT, 'build');
const ASSETS = path.join(ROOT, 'assets');
const SRC_ASSETS = path.join(ASSETS, 'source-html');
fs.mkdirSync(BUILD, { recursive: true });

const OUT = {
  shareHtml: path.join(BUILD, '企业AI内容资产化转型_31页_暗场工作台蓝色版_KimiK3.html'),
  sharePptx: path.join(BUILD, '企业AI内容资产化转型_31页_暗场工作台蓝色版_KimiK3.pptx'),
  courseHtml: path.join(BUILD, '企业AI内容资产化转型_7天方法论实战课_200页_暗场工作台蓝色版_KimiK3.html'),
  coursePptx: path.join(BUILD, '企业AI内容资产化转型_7天方法论实战课_200页_暗场工作台蓝色版_KimiK3.pptx'),
};

const COLORS = {
  bg: '07090D', panel: '11151B', panel2: '171C24', text: 'F6F7F9', muted: 'A7AFBA',
  blue: '30A8FF', cyan: '4FE4FF', pink: 'FF4F9A', yellow: 'FFE600', red: 'FF3B3B', line: '343B46'
};
const FONT = 'PingFang SC';
const BANNED = ['路演','引流','主噱头','工程','学员','讲师','老师','Skills','工作流Skills','回流','保证增长','行业第一'];

function stripProviderNoise(text) {
  let s = text.replace(/^\uFEFF/, '').trim();
  s = s.replace(/^[•·]\s*/, '');
  s = s.replace(/^```(?:json)?\s*/i, '').replace(/\s*```$/, '');
  return s.trim();
}

function loadProviderJson(file) {
  return JSON.parse(stripProviderNoise(fs.readFileSync(file, 'utf8')));
}

const share = loadProviderJson(path.join(ROOT, 'kimi-roadshow', 'enterprise-ai-transformation-31.response.txt')).deck;
const shareTitleFixes = {
  '17': '真人 IP：一男一女写实资产组',
  '18': '咕咕AI语音键盘：产品AI资产版',
  '19': '显性道具AI资产版',
  '20': '神秘道具AI资产版'
};
share.slides.forEach(slide => {
  if (shareTitleFixes[slide.number]) slide.title = shareTitleFixes[slide.number];
});
const openPages = loadProviderJson(path.join(ROOT, 'kimi-courseware-chunks', 'open', 'enterprise-ai-course-open.response.txt')).module.pages;
const d1Pages = loadProviderJson(path.join(ROOT, 'kimi-courseware-chunks', 'd1', 'enterprise-ai-course-d1.response.txt')).module.pages;

function parseSpecs(day, section, raw) {
  return raw.trim().split('\n').map(line => {
    const [visual_type, title, tool = ''] = line.split('|');
    return { day, section, visual_type, title, tool };
  });
}

const localSpecs = [
  ...parseSpecs('D2', '短剧定位', `
section|D2成果与短剧定位任务
framework|短剧化不是拍视频
framework|IP品牌产品三条叙事线
canvas|经营命题提取画布|经营命题画布
matrix|受众矛盾四象限|受众矛盾矩阵
example|咕咕真实使用场景
framework|品牌角色的三种站位
canvas|品牌角色定位画布|品牌角色画布
framework|产品证据五级阶梯
review|产品证据审计
framework|企业IP角色原型
checklist|创始人出镜边界
framework|人物欲望与代价
framework|人物阻力与选择
steps|人物弧光起点终点
canvas|短剧世界观画布|短剧世界观画布
framework|系列母题与长期表达
matrix|IP短剧内容边界
matrix|品牌短剧内容边界
matrix|产品短剧内容边界
matrix|三类短剧组合策略
checklist|同质化定位排除清单
example|咕咕短剧经营命题
example|咕咕受众矛盾拆解
example|咕咕角色关系设定
practice|团队共创短剧定位
scorecard|短剧定位质量量表|短剧定位量表
recap|D2定位成果验收
  `),
  ...parseSpecs('D3', '脚本实战', `
section|D3连续短剧脚本任务
checklist|当日脚本交付清单
framework|冲突是短剧发动机
scorecard|冲突强度四级量表|冲突强度量表
framework|场景选择三项标准
matrix|场景成本价值矩阵|场景决策矩阵
framework|三段式单集结构
template|八拍节奏脚本表|八拍脚本表
framework|五类开场钩子
practice|开场十秒改写训练
framework|反转必须改变判断
matrix|产品植入四个层级
steps|把产品证据变成动作
framework|行动设计不等于口号
framework|人物弧光跨集推进
matrix|角色关系与冲突网络
framework|连续剧的承接机制
canvas|整季主题路线图|整季主题画布
template|分集规划表|分集规划表
template|标准短剧脚本格式|短剧脚本模板
steps|从场到镜头的写作顺序
checklist|对白去说明化清单
example|咕咕第一集完整拆解
practice|个人完成一集初稿
practice|团队编剧室共创
review|脚本桌读与问题标注
matrix|分镜决策与镜头价值
checklist|最小拍摄清单
workflow|复盘改写循环
recap|D3脚本成果验收
  `),
  ...parseSpecs('D4', '智能底座', `
section|D4智能底座搭建任务
checklist|当日知识资产交付物
framework|企业Agent的职责本质
matrix|老板团队业务角色矩阵
checklist|Agent任务边界
framework|判断标准显性化
workflow|输入判断输出契约
template|企业Agent任务书|Agent任务书
matrix|多Agent调用关系
scorecard|Agent回答测试量表|Agent测试量表
example|咕咕售前Agent演示
framework|十二类企业知识全景
asset|企业故事与创始人知识
asset|品牌与项目知识
asset|产品与客户知识
asset|销售与SOP知识
asset|内容与案例证据知识
asset|合规与数据反馈知识
framework|知识单元最小颗粒
steps|知识切片四步法
template|知识元数据标签表|知识标签表
workflow|检索问答链路
matrix|角色权限与知识边界
checklist|知识清洗检查表
steps|首批知识导入顺序
practice|高频问题检索测试
example|咕咕知识问答演示
practice|团队搭建首个知识域
scorecard|知识库可用性量表|知识库质量量表
recap|D4底座成果验收
  `),
  ...parseSpecs('D5', '流程助手', `
section|D5流程助手搭建任务
framework|流程助手解决什么
matrix|高价值流程筛选矩阵|流程价值矩阵
checklist|流程现状输入清单
steps|SOP七要素拆解
framework|触发条件必须可判断
framework|输入字段必须可获得
steps|步骤动作必须可执行
matrix|判断分支与例外路径
checklist|异常处理清单
framework|输出格式标准化
scorecard|验收标准量化|流程验收量表
template|流程助手任务书|流程助手任务书
workflow|人机协作责任边界
example|咕咕售后流程演示
example|差评响应流程演示
practice|个人拆解一条SOP
practice|团队搭建流程助手
review|跨角色压力测试
steps|失败案例定位方法
workflow|流程版本迭代机制
scorecard|流程助手质量量表|流程助手质量量表
checklist|上线前检查清单
recap|D5流程成果验收
  `),
  ...parseSpecs('D6', '视觉增长', `
section|D6视觉与分发任务
framework|AI视觉资产不是单张图
matrix|视觉资产六类目录
asset|真人 IP：一男一女写实资产组
asset|真人 IP：服装与动作AI资产
asset|咕咕产品AI资产版
asset|显性道具AI资产版
asset|神秘道具AI资产版
template|视觉资产规格表|视觉资产规格表
steps|视觉命名与版本规则
matrix|视觉授权与使用边界
matrix|平台场景适配矩阵
review|视觉一致性评审
framework|一条母内容多端拆分
matrix|短视频图文直播矩阵
template|内容ID与版本台账|内容版本台账
timeline|七日发布节奏|发布节奏表
framework|差评是高价值信号
steps|差评转化五步法
framework|好评增长的触发设计
steps|好评素材再利用
framework|售后转化的服务节点
workflow|评论私信预约承接
example|咕咕差评转化演示
example|咕咕好评增长演示
practice|团队设计分发闭环
scorecard|内容增长质量量表|增长质量量表
recap|D6视觉增长成果验收
  `),
  ...parseSpecs('D7', '数据闭环', `
section|D7数据与综合验收任务
framework|数据复盘服务于决策
matrix|内容经营指标树|指标树模板
template|最小数据记录表|数据记录表
steps|从现象到原因的归因
framework|复盘会议四个问题
steps|有效内容结构提取
checklist|失败原因标签清单
workflow|知识更新闭环
workflow|Agent迭代触发条件
workflow|流程助手迭代触发条件
example|咕咕一轮复盘演示
practice|团队完成数据复盘
practice|综合项目冲刺
review|跨模块成果评审
scorecard|七天成果验收量表|综合验收量表
timeline|83天线上协作接口
recap|D7阶段成果确认
  `),
  ...parseSpecs('CLOSE', '结业运行', `
section|综合结业项目发布
checklist|完整资产包检查
matrix|资产责任人矩阵|责任人矩阵
timeline|83天四阶段里程碑|83天协作路线图
timeline|每周线上协作节奏|周协作节奏表
workflow|问题升级与纠偏机制
scorecard|最终验收评分卡|最终验收评分卡
workflow|知识持续更新机制
checklist|企业持续运行承诺
recap|从内容生产走向资产经营
  `)
];

const methodCopy = {
  section: title => [
    '明确本阶段要解决的核心经营问题',
    `把“${title}”转化为当日可交付成果`,
    '统一角色分工、时间盒与完成标准'
  ],
  framework: title => [
    `先定义“${title}”服务的业务目标与使用场景`,
    '把隐性经验拆成输入、判断、动作和输出',
    '区分必须沉淀、暂缓处理与禁止使用的内容',
    '最终形成企业团队能够复述和复用的方法口径'
  ],
  steps: title => [
    `围绕“${title}”先锁定触发条件和责任角色`,
    '按真实业务顺序逐步拆开动作与判断节点',
    '为例外情况准备兜底路径和升级条件',
    '用一条真实任务从头到尾验证操作结果'
  ],
  canvas: title => [
    `画布中心只保留“${title}”对应的一个经营命题`,
    '左侧填写事实、证据与限制条件',
    '右侧填写角色选择、表达动作与预期输出',
    '团队用同一案例校准后再进入正式填写'
  ],
  template: title => [
    `模板先固定“${title}”所需字段和填写顺序`,
    '每个字段注明来源、责任人和完成时间',
    '示例内容必须与正式输入分区保存',
    '提交前按完整性、准确性和可执行性自检'
  ],
  matrix: title => [
    `用“${title}”比较价值、成本、风险与复用频次`,
    '优先处理高价值且可快速验证的象限',
    '对争议项记录判断依据而不是只投票',
    '矩阵结论必须对应下一步负责人和动作'
  ],
  checklist: title => [
    `逐项核对“${title}”是否有事实和责任人支撑`,
    '缺失项标记为待补，不用假设性内容代替',
    '边界项写明可用、限用和禁用场景',
    '全部勾选后再进入下一阶段制作'
  ],
  workflow: title => [
    `为“${title}”定义触发、处理、复核和更新四个环节`,
    '每个环节只指定一个主要责任角色',
    '状态变化必须留下版本和依据记录',
    '真实运行后将有效经验写入知识更新闭环'
  ],
  example: title => [
    `以咕咕AI语音键盘演示“${title}”的完整过程`,
    '案例产品没有实体键盘，核心行为是自然语音输入',
    '先展示错误做法，再展示方法修正后的输出',
    '只使用示例数据，不把演示结果当作真实业绩'
  ],
  practice: title => [
    `任务：企业团队围绕“${title}”完成一次真实操作`,
    '输入：现有资料、业务场景、责任角色和限制条件',
    '输出：一份可复用模板或一项可运行成果',
    '时间到后必须展示选择依据和未解决问题'
  ],
  review: title => [
    `评审“${title}”是否回应真实经营问题`,
    '检查事实、角色、流程和表达是否彼此一致',
    '优先指出会影响运行的关键缺口',
    '修改意见必须落到责任人、动作和完成时间'
  ],
  scorecard: title => [
    `量表从完整、准确、可执行、可复用四个维度评分`,
    '每个维度都要对应可观察的证据',
    '未达标项不讨论美观，先修复底层逻辑',
    `“${title}”达到通过线后才能进入下一阶段`
  ],
  asset: title => [
    `明确“${title}”的标准形态、使用场景与输出尺寸`,
    '资产必须绑定名称、版本、来源和授权边界',
    '同一角色或产品保持外观、材质与表达一致',
    '通过实际内容任务验证资产是否能够被持续调用'
  ],
  timeline: title => [
    `把“${title}”拆为启动、共创、验证和验收节点`,
    '每个节点只设置一个明确成果和责任人',
    '延误时优先处理依赖关系而不是压缩验收',
    '线上协作记录必须能够追踪版本与决策变化'
  ],
  recap: title => [
    `回看“${title}”是否形成可调用、可复用的企业资产`,
    '核对成果、责任人、版本和下一步使用场景',
    '列出未达标项、补齐动作与完成期限',
    '确认通过后再进入下一阶段运行'
  ]
};

function activityFor(spec) {
  if (spec.visual_type === 'practice') return `任务：完成“${spec.title}”；输入：企业真实资料与场景；输出：可评审成果和选择依据。`;
  if (spec.visual_type === 'example') return `演示：用咕咕案例走完“${spec.title}”；输入：示例资料；输出：过程记录与方法结论。`;
  if (spec.visual_type === 'review' || spec.visual_type === 'scorecard') return `评审：依据量表检查“${spec.title}”；输入：阶段成果；输出：通过项、缺口和修改责任人。`;
  return '';
}

function toolFor(spec) {
  if (spec.tool) return spec.tool;
  if (['canvas','template','matrix','scorecard','timeline'].includes(spec.visual_type)) return `${spec.title}工具`;
  return '';
}

function checkpointFor(spec) {
  const map = {
    section: '团队能复述目标、成果与通过标准', framework: '方法可连接真实输入、判断与输出',
    steps: '每一步都有责任角色和可检查结果', canvas: '画布字段完整且基于事实填写',
    template: '模板可直接进入下一次真实任务', matrix: '象限结论对应明确行动与责任人',
    checklist: '缺口、边界与补齐动作全部可追踪', workflow: '流程可触发、可复核并可持续更新',
    example: '案例演示能说明方法而非制造结论', practice: '现场形成可评审的真实成果',
    review: '关键缺口已转为修改任务', scorecard: '各维度达到阶段通过线',
    asset: '资产具备版本、授权与调用场景', timeline: '每个里程碑都有成果与责任人',
    recap: '阶段成果通过并完成下一步交接'
  };
  return map[spec.visual_type] || '本页形成可检查的明确输出';
}

function makeLocalPage(spec, number) {
  const content = (methodCopy[spec.visual_type] || methodCopy.framework)(spec.title);
  return {
    number: String(number).padStart(3, '0'), day: spec.day, section: spec.section,
    title: spec.title, objective: `掌握“${spec.title}”并形成可验证的企业成果`,
    content, activity: activityFor(spec), tool: toolFor(spec), checkpoint: checkpointFor(spec),
    visual_type: spec.visual_type,
    facilitator_note: `带领者先让企业团队说明“${spec.title}”在真实业务中的使用位置，再用咕咕案例演示判断过程。现场追问事实来源、责任角色和验收依据，避免只讨论概念。完成后随机抽取一组复述方法，并把未解决问题记录到后续线上协作清单。`
  };
}

const localPages = localSpecs.map((spec, index) => makeLocalPage(spec, 33 + index));
const coursePages = [...openPages, ...d1Pages, ...localPages];

function assertContent() {
  if (share.slides.length !== 31) throw new Error(`31页内容数量错误: ${share.slides.length}`);
  if (coursePages.length !== 200) throw new Error(`课程页数错误: ${coursePages.length}`);
  const shareNumbers = share.slides.map(s => s.number);
  const courseNumbers = coursePages.map(s => s.number);
  for (let i = 0; i < 31; i++) if (shareNumbers[i] !== String(i + 1).padStart(2, '0')) throw new Error(`31页页码错误: ${i}`);
  for (let i = 0; i < 200; i++) if (courseNumbers[i] !== String(i + 1).padStart(3, '0')) throw new Error(`课程页码错误: ${i}`);
  const allText = JSON.stringify({ share, coursePages });
  const bad = BANNED.filter(word => allText.includes(word));
  if (bad.length) throw new Error(`禁用词命中: ${bad.join(',')}`);
}

async function blueShift(input, output) {
  const image = sharp(input);
  const { data, info } = await image.raw().toBuffer({ resolveWithObject: true });
  for (let i = 0; i < data.length; i += info.channels) {
    const r = data[i], g = data[i + 1], b = data[i + 2];
    if (g > 82 && g > b * 1.24 && g >= r * 0.82) {
      const lum = Math.max(80, g);
      data[i] = Math.min(45, Math.round(r * 0.18));
      data[i + 1] = Math.min(190, Math.round(lum * 0.68 + 45));
      data[i + 2] = Math.min(255, Math.round(lum * 1.34));
    }
  }
  await sharp(data, { raw: info }).png().toFile(output);
}

function mimeData(file) {
  const ext = path.extname(file).toLowerCase();
  const mime = ext === '.mp4' ? 'video/mp4' : 'image/png';
  return `data:${mime};base64,${fs.readFileSync(file).toString('base64')}`;
}

function esc(value = '') {
  return String(value).replace(/[&<>\"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
}

function commonHtmlStyles() {
  return `
*{box-sizing:border-box}html,body{margin:0;background:#030508;color:#f6f7f9;font-family:"PingFang SC","Microsoft YaHei",Arial,sans-serif}body{padding:24px}.deck{display:flex;flex-direction:column;gap:28px;align-items:center}.slide{position:relative;width:1280px;height:720px;overflow:hidden;background:#07090d;border:1px solid #26303a;box-shadow:0 18px 48px #000;page-break-after:always}.slide:before{content:"";position:absolute;inset:28px;border:1px solid #26303a;pointer-events:none}.topline{position:absolute;left:56px;right:56px;top:38px;height:28px;border-bottom:1px solid #343b46;color:#30a8ff;font-size:13px;font-weight:700;display:flex;justify-content:space-between;align-items:flex-start}.num{position:absolute;left:58px;top:91px;font-size:26px;color:#30a8ff;font-weight:800}.title{position:absolute;left:112px;right:70px;top:82px;font-size:38px;line-height:1.18;font-weight:800;letter-spacing:0}.subtitle,.objective{position:absolute;left:112px;right:90px;top:145px;color:#a7afba;font-size:20px;line-height:1.45}.content{position:absolute;left:88px;right:88px;top:226px;bottom:86px;display:grid;grid-template-columns:1.2fr .8fr;gap:38px}.bullets{display:flex;flex-direction:column;justify-content:center;gap:18px}.bullet{border-left:4px solid #30a8ff;padding:10px 8px 10px 22px;font-size:21px;line-height:1.45;background:#0d1117}.side{border-left:1px solid #343b46;padding:24px 0 12px 34px;display:flex;flex-direction:column;justify-content:center;gap:20px}.label{color:#30a8ff;font-size:13px;font-weight:800}.takeaway,.checkpoint{font-size:26px;line-height:1.35;font-weight:750}.activity,.tool{font-size:16px;line-height:1.5;color:#c8ced6}.footer{position:absolute;left:56px;right:56px;bottom:35px;display:flex;justify-content:space-between;color:#67717e;font-size:12px}.cover .title{left:76px;right:380px;top:210px;font-size:68px}.cover .subtitle{left:80px;top:390px;font-size:26px;color:#30a8ff}.cover .content{display:none}.cover .num{display:none}.cover:after{content:"AI";position:absolute;right:70px;top:145px;color:#111d28;font-size:220px;font-weight:900}.video-stage{position:absolute;left:70px;right:70px;top:115px;bottom:70px;border:1px solid #30a8ff;background:#000;display:flex;align-items:center;justify-content:center}.video-stage video,.video-stage img{width:100%;height:100%;object-fit:cover}.asset-layout{position:absolute;left:70px;right:70px;top:190px;bottom:64px;display:grid;grid-template-columns:360px 1fr;gap:26px}.asset-copy{padding:26px;border-left:4px solid #30a8ff;background:#0d1117}.asset-copy .takeaway{font-size:28px;margin:18px 0}.asset-copy p{color:#b8c0ca;font-size:18px;line-height:1.55}.asset-image{position:relative;background:#11151b;border:1px solid #344352;overflow:hidden}.asset-image img{width:100%;height:100%;object-fit:contain}.asset-image:after{content:"BLUE ASSET SYSTEM";position:absolute;right:14px;bottom:10px;color:#30a8ff;font-size:11px;font-weight:700}.course .content{grid-template-columns:1.35fr .65fr;top:208px}.course .bullet{font-size:18px;padding-top:8px;padding-bottom:8px}.course .takeaway{font-size:22px}.course.section .title{top:225px;font-size:56px;right:260px}.course.section .objective{top:375px;font-size:24px;color:#30a8ff}.course.section .content{display:none}.course.section:after{content:attr(data-day);position:absolute;right:80px;top:175px;font-size:180px;font-weight:900;color:#101a24}.accent-pink .bullet{border-color:#ff4f9a}.accent-yellow .bullet{border-color:#ffe600}.accent-red .bullet{border-color:#ff3b3b}@media print{@page{size:13.333in 7.5in;margin:0}body{padding:0}.deck{gap:0}.slide{box-shadow:none;border:0}}@media(max-width:1300px){body{padding:0}.slide{transform-origin:top left}}`;
}

function htmlShell(title, slidesHtml) {
  return `<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${esc(title)}</title><style>${commonHtmlStyles()}</style></head><body><main class="deck">${slidesHtml}</main></body></html>`;
}

function shareSlideHtml(s, index, assets) {
  const isCover = index === 0;
  if (index === 1) return `<section class="slide"><div class="topline"><span>ENTERPRISE AI CONTENT ASSETIZATION</span><span>OPENING FILM</span></div><div class="video-stage"><video controls preload="metadata" poster="${assets.poster}"><source src="${assets.video}" type="video/mp4"></video></div><div class="footer"><span>企业AI内容资产化转型</span><span>02 / 31</span></div></section>`;
  const assetIndex = {16:0,17:1,18:2,19:3}[index];
  if (assetIndex !== undefined) {
    return `<section class="slide"><div class="topline"><span>AI VISUAL ASSET SYSTEM</span><span>${esc(s.section)}</span></div><div class="num">${esc(s.number)}</div><div class="title">${esc(s.title)}</div><div class="asset-layout"><div class="asset-copy"><div class="label">ASSET ${assetIndex + 1}</div><div class="takeaway">${esc(s.takeaway)}</div><p>${esc(s.subtitle)}</p><p>${s.bullets.map(x => esc(x)).join('<br>')}</p></div><div class="asset-image"><img src="${assets.images[assetIndex]}" alt="${esc(s.title)}"></div></div><div class="footer"><span>企业AI内容资产化转型</span><span>${esc(s.number)} / 31</span></div></section>`;
  }
  return `<section class="slide ${isCover ? 'cover' : ''}"><div class="topline"><span>ENTERPRISE AI CONTENT ASSETIZATION</span><span>${esc(s.section)}</span></div><div class="num">${esc(s.number)}</div><div class="title">${esc(s.title)}</div><div class="subtitle">${esc(s.subtitle)}</div><div class="content"><div class="bullets">${s.bullets.map(x => `<div class="bullet">${esc(x)}</div>`).join('')}</div><div class="side"><div class="label">KEY TAKEAWAY</div><div class="takeaway">${esc(s.takeaway)}</div></div></div><div class="footer"><span>从诊断到资产化：90天陪跑</span><span>${esc(s.number)} / 31</span></div></section>`;
}

function courseSlideHtml(p, index, assets) {
  const accent = p.day === 'D2' || p.day === 'D3' ? 'accent-pink' : p.day === 'D6' ? 'accent-yellow' : p.day === 'D7' ? 'accent-red' : '';
  const assetMap = {'真人 IP：一男一女写实资产组':0,'咕咕产品AI资产版':1,'显性道具AI资产版':2,'神秘道具AI资产版':3};
  const ai = assetMap[p.title];
  if (ai !== undefined) {
    return `<section class="slide course ${accent}"><div class="topline"><span>${esc(p.day)} · ${esc(p.section)}</span><span>7天方法论与实战</span></div><div class="num">${esc(p.number)}</div><div class="title">${esc(p.title)}</div><div class="asset-layout"><div class="asset-copy"><div class="label">METHOD + ASSET</div><div class="takeaway">${esc(p.checkpoint)}</div><p>${p.content.map(x => esc(x)).join('<br>')}</p></div><div class="asset-image"><img src="${assets.images[ai]}" alt="${esc(p.title)}"></div></div><div class="footer"><span>企业AI内容资产化转型</span><span>${esc(p.number)} / 200</span></div></section>`;
  }
  const isSection = p.visual_type === 'section';
  return `<section class="slide course ${accent} ${isSection ? 'section' : ''}" data-day="${esc(p.day)}"><div class="topline"><span>${esc(p.day)} · ${esc(p.section)}</span><span>METHOD + PRACTICE</span></div><div class="num">${esc(p.number)}</div><div class="title">${esc(p.title)}</div><div class="objective">${esc(p.objective)}</div><div class="content"><div class="bullets">${p.content.map(x => `<div class="bullet">${esc(x)}</div>`).join('')}</div><div class="side">${p.tool ? `<div><div class="label">工具</div><div class="tool">${esc(p.tool)}</div></div>` : ''}${p.activity ? `<div><div class="label">现场任务</div><div class="activity">${esc(p.activity)}</div></div>` : ''}<div><div class="label">通过标准</div><div class="checkpoint">${esc(p.checkpoint)}</div></div></div></div><div class="footer"><span>企业AI内容资产化转型｜7天方法论与实战</span><span>${esc(p.number)} / 200</span></div></section>`;
}

function addRect(slide, x, y, w, h, fill, line = fill) {
  slide.addShape('rect', { x, y, w, h, fill: { color: fill }, line: { color: line, width: 0.7 } });
}

function addText(slide, text, x, y, w, h, opts = {}) {
  slide.addText(String(text), {
    x, y, w, h, fontFace: FONT, fontSize: opts.fontSize || 18, color: opts.color || COLORS.text,
    bold: opts.bold || false, margin: opts.margin === undefined ? 0 : opts.margin,
    breakLine: false, valign: opts.valign || 'mid', align: opts.align || 'left',
    fit: 'shrink', paraSpaceAfterPt: 0, ...opts
  });
}

function baseSlide(pptx, label, number, total, accent = COLORS.blue) {
  const slide = pptx.addSlide();
  slide.background = { color: COLORS.bg };
  addRect(slide, 0.28, 0.28, 12.77, 6.94, COLORS.bg, COLORS.line);
  slide.addShape('line', { x: 0.58, y: 0.73, w: 12.15, h: 0, line: { color: COLORS.line, width: 1 } });
  addText(slide, label, 0.58, 0.37, 6.3, 0.25, { fontSize: 9, color: accent, bold: true });
  addText(slide, `${String(number).padStart(String(total).length, '0')} / ${total}`, 11.3, 0.37, 1.4, 0.25, { fontSize: 9, color: COLORS.muted, align: 'right' });
  slide.addShape('line', { x: 0.58, y: 7.02, w: 12.15, h: 0, line: { color: COLORS.line, width: 1 } });
  addText(slide, total === 31 ? '企业AI内容资产化转型' : '企业AI内容资产化转型｜7天方法论与实战', 0.58, 7.09, 9.5, 0.18, { fontSize: 8, color: '67717E' });
  return slide;
}

function containSize(imageW, imageH, x, y, w, h) {
  const ratio = Math.min(w / imageW, h / imageH);
  const rw = imageW * ratio, rh = imageH * ratio;
  return { x: x + (w - rw) / 2, y: y + (h - rh) / 2, w: rw, h: rh };
}

async function buildSharePptx(assetPaths) {
  const pptx = new PptxGenJS();
  pptx.layout = 'LAYOUT_WIDE';
  pptx.author = 'PAISHU × Kimi K3 × Codex';
  pptx.subject = '企业AI内容资产化转型';
  pptx.title = '企业AI内容资产化转型';
  pptx.company = '派航科技';
  pptx.lang = 'zh-CN';
  pptx.theme = { headFontFace: FONT, bodyFontFace: FONT, lang: 'zh-CN' };
  share.slides.forEach((s, index) => {
    const slide = baseSlide(pptx, `${s.section} · ENTERPRISE AI CONTENT ASSETIZATION`, index + 1, 31);
    if (index === 0) {
      addText(slide, '企业AI内容', 0.72, 1.76, 8.2, 0.78, { fontSize: 47, bold: true });
      addText(slide, '资产化转型', 0.72, 2.55, 8.2, 0.9, { fontSize: 55, bold: true, color: COLORS.blue });
      addText(slide, s.subtitle, 0.76, 3.68, 7.5, 0.5, { fontSize: 22, color: COLORS.muted });
      addText(slide, '7天面对面深度共创 + 83天线上协作', 0.76, 4.48, 6.8, 0.42, { fontSize: 19, color: COLORS.text, bold: true });
      addText(slide, 'AI', 9.15, 1.35, 3.0, 2.8, { fontSize: 150, color: '101B25', bold: true, align: 'center' });
      addRect(slide, 9.55, 4.6, 2.2, 0.08, COLORS.blue);
      addText(slide, 'CONTENT ASSETIZATION', 8.4, 4.9, 3.7, 0.35, { fontSize: 12, color: COLORS.blue, bold: true, align: 'center' });
    } else if (index === 1) {
      addText(slide, '开场：先看一条产品短剧', 0.78, 0.92, 8.0, 0.55, { fontSize: 30, bold: true });
      addRect(slide, 0.78, 1.62, 11.75, 4.82, '000000', COLORS.blue);
      slide.addMedia({ type: 'video', path: path.join(ASSETS, 'media1.mp4'), x: 0.82, y: 1.66, w: 11.67, h: 4.74, cover: mimeData(path.join(ASSETS, 'image1.png')) });
      addText(slide, '点击画面播放', 10.58, 6.52, 1.92, 0.25, { fontSize: 11, color: COLORS.blue, align: 'right' });
    } else if (index >= 16 && index <= 19) {
      const ai = index - 16;
      addText(slide, s.number, 0.76, 1.0, 0.6, 0.4, { fontSize: 20, bold: true, color: COLORS.blue });
      addText(slide, s.title, 1.46, 0.92, 10.6, 0.6, { fontSize: 31, bold: true });
      addRect(slide, 0.76, 1.72, 3.45, 4.82, COLORS.panel, COLORS.line);
      addText(slide, s.takeaway, 1.02, 2.06, 2.95, 0.92, { fontSize: 23, bold: true, color: COLORS.blue, valign: 'top' });
      addText(slide, s.subtitle, 1.02, 3.08, 2.95, 0.78, { fontSize: 15, color: COLORS.muted, valign: 'top' });
      addText(slide, s.bullets.map(x => `• ${x}`).join('\n'), 1.02, 4.02, 2.95, 1.92, { fontSize: 14, color: COLORS.text, breakLine: false, valign: 'top', margin: 0.03 });
      addRect(slide, 4.48, 1.72, 8.05, 4.82, COLORS.panel2, COLORS.line);
      slide.addImage({ path: assetPaths[ai], ...containSize(1024, ai === 3 ? 1535 : 1536, 4.52, 1.76, 7.97, 4.74) });
    } else {
      addText(slide, s.number, 0.76, 1.0, 0.6, 0.4, { fontSize: 20, bold: true, color: COLORS.blue });
      addText(slide, s.title, 1.46, 0.88, 10.5, 0.72, { fontSize: 30, bold: true });
      addText(slide, s.subtitle, 1.46, 1.55, 10.0, 0.48, { fontSize: 17, color: COLORS.muted });
      const bulletY = 2.25;
      s.bullets.slice(0, 4).forEach((bullet, bi) => {
        const y = bulletY + bi * 0.88;
        addRect(slide, 0.9, y, 0.07, 0.58, COLORS.blue);
        addRect(slide, 1.05, y, 7.35, 0.58, '0D1117', '0D1117');
        addText(slide, bullet, 1.25, y + 0.04, 6.9, 0.48, { fontSize: 18, valign: 'mid' });
      });
      addRect(slide, 8.76, 2.25, 3.76, 3.46, COLORS.panel, COLORS.line);
      addText(slide, 'KEY TAKEAWAY', 9.04, 2.58, 3.18, 0.25, { fontSize: 10, color: COLORS.blue, bold: true });
      addText(slide, s.takeaway, 9.04, 3.08, 3.18, 1.32, { fontSize: 25, bold: true, valign: 'top' });
      addRect(slide, 9.04, 4.85, 2.86, 0.07, COLORS.blue);
    }
    slide.addNotes(`${s.speaker_note}\n\n[Sources]\n- Kimi K3 first-pass content source; PAISHU/Codex local editing and QA.`);
  });
  await pptx.writeFile({ fileName: OUT.sharePptx });
}

function accentForDay(day) {
  if (day === 'D2' || day === 'D3') return COLORS.pink;
  if (day === 'D6') return COLORS.yellow;
  if (day === 'D7') return COLORS.red;
  return COLORS.blue;
}

async function buildCoursePptx(assetPaths) {
  const pptx = new PptxGenJS();
  pptx.layout = 'LAYOUT_WIDE';
  pptx.author = 'PAISHU × Kimi K3 × Codex';
  pptx.subject = '7天方法论与实战';
  pptx.title = '企业AI内容资产化转型｜7天方法论与实战';
  pptx.company = '派航科技';
  pptx.lang = 'zh-CN';
  pptx.theme = { headFontFace: FONT, bodyFontFace: FONT, lang: 'zh-CN' };
  const assetMap = {'真人 IP：一男一女写实资产组':0,'咕咕产品AI资产版':1,'显性道具AI资产版':2,'神秘道具AI资产版':3};
  coursePages.forEach((p, index) => {
    const accent = accentForDay(p.day);
    const slide = baseSlide(pptx, `${p.day} · ${p.section} · METHOD + PRACTICE`, index + 1, 200, accent);
    const ai = assetMap[p.title];
    if (p.visual_type === 'section') {
      addText(slide, p.number, 0.78, 1.24, 1.0, 0.5, { fontSize: 25, bold: true, color: accent });
      addText(slide, p.title, 0.78, 2.28, 8.8, 1.15, { fontSize: 43, bold: true, valign: 'top' });
      addText(slide, p.objective, 0.82, 3.85, 8.2, 0.65, { fontSize: 21, color: accent });
      addText(slide, p.day, 9.35, 1.55, 2.55, 2.4, { fontSize: 112, bold: true, color: '101A24', align: 'center' });
      addRect(slide, 9.55, 4.52, 2.1, 0.07, accent);
      addText(slide, p.checkpoint, 8.6, 4.88, 4.0, 0.7, { fontSize: 17, color: COLORS.muted, align: 'center' });
    } else if (ai !== undefined) {
      addText(slide, p.number, 0.78, 1.0, 0.8, 0.35, { fontSize: 18, bold: true, color: accent });
      addText(slide, p.title, 1.55, 0.9, 10.2, 0.6, { fontSize: 28, bold: true });
      addRect(slide, 0.78, 1.72, 3.5, 4.85, COLORS.panel, COLORS.line);
      addText(slide, p.content.map(x => `• ${x}`).join('\n'), 1.02, 2.0, 3.0, 3.28, { fontSize: 14, valign: 'top', margin: 0.02 });
      addText(slide, p.checkpoint, 1.02, 5.55, 3.0, 0.65, { fontSize: 16, bold: true, color: accent, valign: 'top' });
      addRect(slide, 4.55, 1.72, 7.98, 4.85, COLORS.panel2, COLORS.line);
      slide.addImage({ path: assetPaths[ai], ...containSize(1024, ai === 3 ? 1535 : 1536, 4.59, 1.76, 7.9, 4.77) });
    } else {
      addText(slide, p.number, 0.78, 1.0, 0.8, 0.35, { fontSize: 18, bold: true, color: accent });
      addText(slide, p.title, 1.55, 0.88, 10.1, 0.64, { fontSize: 27, bold: true });
      addText(slide, p.objective, 1.55, 1.48, 10.0, 0.38, { fontSize: 15, color: COLORS.muted });
      p.content.slice(0, 5).forEach((bullet, bi) => {
        const y = 2.08 + bi * 0.72;
        addRect(slide, 0.82, y, 0.06, 0.5, accent);
        addRect(slide, 0.96, y, 7.55, 0.5, '0D1117', '0D1117');
        addText(slide, bullet, 1.16, y + 0.02, 7.08, 0.45, { fontSize: 15.5 });
      });
      addRect(slide, 8.78, 2.08, 3.76, 3.72, COLORS.panel, COLORS.line);
      let sy = 2.36;
      if (p.tool) {
        addText(slide, '工具', 9.04, sy, 3.15, 0.22, { fontSize: 9, color: accent, bold: true });
        addText(slide, p.tool, 9.04, sy + 0.26, 3.15, 0.44, { fontSize: 16, bold: true });
        sy += 0.92;
      }
      if (p.activity) {
        addText(slide, '现场任务', 9.04, sy, 3.15, 0.22, { fontSize: 9, color: accent, bold: true });
        addText(slide, p.activity, 9.04, sy + 0.25, 3.15, 1.08, { fontSize: 12.5, color: COLORS.muted, valign: 'top' });
        sy += 1.46;
      }
      addText(slide, '通过标准', 9.04, Math.max(sy, 4.15), 3.15, 0.22, { fontSize: 9, color: accent, bold: true });
      addText(slide, p.checkpoint, 9.04, Math.max(sy, 4.15) + 0.27, 3.15, 0.72, { fontSize: 16, bold: true, valign: 'top' });
      addRect(slide, 9.04, 5.98, 2.95, 0.06, accent);
    }
    const source = index < 32 ? 'Kimi K3 first-pass content source' : 'PAISHU/Codex local continuation under frozen Kimi module architecture';
    slide.addNotes(`${p.facilitator_note}\n\n[Sources]\n- ${source}; local editing and QA.`);
  });
  await pptx.writeFile({ fileName: OUT.coursePptx });
}

function writeJsonOutputs() {
  fs.writeFileSync(path.join(BUILD, 'share-31.normalized.json'), JSON.stringify({ deck: share }, null, 2));
  fs.writeFileSync(path.join(BUILD, 'course-200.normalized.json'), JSON.stringify({ course: { title: '企业AI内容资产化转型｜7天方法论与实战', subtitle: '7天面对面深度共创 + 83天线上协作', pages: coursePages } }, null, 2));
}

function sha256(file) {
  return crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
}

async function main() {
  assertContent();
  const blueAssets = [];
  for (let i = 1; i <= 4; i++) {
    const input = path.join(SRC_ASSETS, `asset-${String(i).padStart(2, '0')}.png`);
    const output = path.join(ASSETS, `blue-asset-${String(i).padStart(2, '0')}.png`);
    await blueShift(input, output);
    blueAssets.push(output);
  }
  const htmlAssets = {
    images: blueAssets.map(mimeData),
    poster: mimeData(path.join(ASSETS, 'image1.png')),
    video: mimeData(path.join(ASSETS, 'media1.mp4'))
  };
  fs.writeFileSync(OUT.shareHtml, htmlShell('企业AI内容资产化转型', share.slides.map((s, i) => shareSlideHtml(s, i, htmlAssets)).join('')));
  fs.writeFileSync(OUT.courseHtml, htmlShell('企业AI内容资产化转型｜7天方法论与实战', coursePages.map((p, i) => courseSlideHtml(p, i, htmlAssets)).join('')));
  writeJsonOutputs();
  await buildSharePptx(blueAssets);
  await buildCoursePptx(blueAssets);
  const manifest = {
    schema: 'paishu-enterprise-ai-content-assetization-delivery/v1',
    created_at: new Date().toISOString(),
    products: [
      { name: '企业AI内容资产化转型', pages: 31, content_source: 'Kimi K3 complete 31-page source', html: path.basename(OUT.shareHtml), pptx: path.basename(OUT.sharePptx), embedded_video: true },
      { name: '企业AI内容资产化转型｜7天方法论与实战', pages: 200, content_source: 'Kimi K3 OPEN+D1 (32 pages) plus local continuation (168 pages) after provider quota/timeout', html: path.basename(OUT.courseHtml), pptx: path.basename(OUT.coursePptx) }
    ],
    visual_contract: '暗场短剧工作台·电光蓝',
    assets: blueAssets.map(file => ({ file: path.basename(file), sha256: sha256(file) })),
    outputs: Object.values(OUT).map(file => ({ file: path.basename(file), bytes: fs.statSync(file).size, sha256: sha256(file) }))
  };
  fs.writeFileSync(path.join(BUILD, 'delivery-manifest.json'), JSON.stringify(manifest, null, 2));
  console.log(JSON.stringify(manifest, null, 2));
}

main().catch(error => { console.error(error); process.exitCode = 1; });
