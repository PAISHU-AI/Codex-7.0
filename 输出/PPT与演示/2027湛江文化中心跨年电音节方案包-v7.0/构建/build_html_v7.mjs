import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const buildDir = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(buildDir, '..');
const data = JSON.parse(fs.readFileSync(path.join(root, '内容源', 'master-content.json'), 'utf8'));
fs.mkdirSync(path.join(root, '制作证据'), { recursive: true });

const configs = {
  A: {
    filename: 'A_内部股东长期化与资源协同决策方案_v7.0.html',
    documentId: 'zj2027-shareholder-v7',
    audience: '内部股东长期化与资源协同决策方案',
    descriptor: 'LONG-HORIZON DECISION COCKPIT',
    mode: 'dark',
    accent: '#18D8FF',
    accent2: '#D8A84E',
    bg: '#031522',
    paper: '#09263A',
    ink: '#F4F8FB',
    muted: '#A8C0CE',
  },
  B: {
    filename: 'B_湛江文化中心联合共建与年度运营合作方案_v7.0.html',
    documentId: 'zj2027-venue-v7',
    audience: '湛江文化中心联合共建与年度运营合作方案',
    descriptor: 'CIVIC LANDMARK CO-CREATION',
    mode: 'light',
    accent: '#0A5AA8',
    accent2: '#B98A42',
    bg: '#EDF3F2',
    paper: '#FFFFFF',
    ink: '#092B42',
    muted: '#5F7683',
  },
  C: {
    filename: 'C_战略出资与年度共建伙伴方案_v7.0.html',
    documentId: 'zj2027-co-building-v7',
    audience: 'C｜战略出资与年度共建伙伴方案',
    descriptor: 'CULTURE-TECH PARTNER PRODUCT',
    mode: 'dark',
    accent: '#FF6548',
    accent2: '#18D8FF',
    bg: '#090D12',
    paper: '#151B22',
    ink: '#F7F8F8',
    muted: '#B8C2C9',
  },
};

const imageMap = {
  'master-cover': '共享视觉资产/04-湛江文化中心-潮流光效.png',
  directory: '共享视觉资产/01-master-cover.png',
  section: '共享视觉资产/03-section.png',
  venue: '共享视觉资产/04-湛江文化中心-潮流光效.png',
  sponsor: '共享视觉资产/05-sponsor.png',
  closing: '共享视觉资产/06-closing.png',
};

const layoutSets = {
  A: ['S22','S21','S03','S20','S22','S17','S08','S21','S17','S11','S08','S19','S20','S08','S22','S19','S21','S17','S20','S08','S22','S17','S08','S20','S10'],
  B: ['S22','S03','S21','S20','S19','S08','S17','S08','S17','S20','S08','S08','S20','S17','S22','S19','S19','S08','S22','S08','S17','S08','S10'],
  C: ['S22','S21','S22','S08','S17','S03','S08','S17','S22','S08','S22','S08','S17','S19','S22','S20','S08','S19','S20','S08','S03','S08','S17','S20','S10'],
};

function esc(value = '') {
  return String(value)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function editable(tag, cls, text, extra = '') {
  return `<${tag}${cls ? ` class="${cls}"` : ''} data-paishu-editable ${extra}>${esc(text)}</${tag}>`;
}

function sourceNote(slide) {
  const ids = slide.source_ids || [];
  if (!ids.length) return '内部策划口径｜数据、价格、容量与执行边界以正式核验为准';
  return ids.map((id) => `${id} ${data.sources[id]?.label || id}`).join('｜');
}

function mediaInfo(slide, edition) {
  const visual = slide.visual;
  if (!visual || !imageMap[visual]) return null;
  if (visual === 'venue' || (slide.type === 'cover' && ['A','B'].includes(edition))) {
    return {
      src: imageMap.venue,
      alt: '湛江文化中心真实照片的潮流光效视觉化处理',
      note: '湛江文化中心｜真实照片的灯光视觉化处理',
      role: 'factual-venue-stylized',
    };
  }
  return {
    src: imageMap[visual],
    alt: '跨年电音节无文字概念视觉',
    note: visual === 'sponsor' ? '活动氛围概念视觉｜不代表真实客流或已签约品牌' : '潮汐光轨概念视觉｜不代表真实场景或最终搭建',
    role: 'conceptual',
  };
}

function mediaLayer(slide, edition, className = '') {
  const info = mediaInfo(slide, edition);
  if (!info) return '';
  return `<figure class="media ${className}" data-paishu-replace-target data-asset-role="${info.role}" style="--media-image:url('${info.src}')">
    <span class="media-overlay" aria-hidden="true"></span>
    ${editable('figcaption', 'visual-note', info.note)}
  </figure>`;
}

function listBlock(slide, edition) {
  const bullets = slide.bullets || [];
  return `<div class="editorial-list" data-count="${bullets.length}">${bullets.map((item, index) => `
    <article class="list-row">
      <span class="list-index" aria-hidden="true">${String(index + 1).padStart(2, '0')}</span>
      ${editable('p', 'list-text', item)}
    </article>`).join('')}</div>`;
}

function metricBlock(slide) {
  const metrics = slide.metrics || [];
  return `<div class="metric-rail">${metrics.map(([value, label], index) => `
    <article class="metric-item">
      <span class="metric-index" aria-hidden="true">${String(index + 1).padStart(2, '0')}</span>
      ${editable('strong', 'metric-value', value)}
      ${editable('p', 'metric-label', label)}
    </article>`).join('')}</div>
    <div class="metric-notes">${(slide.bullets || []).map((item, i) => `<div class="metric-note"><span>${String(i + 1).padStart(2, '0')}</span>${editable('p', '', item)}</div>`).join('')}</div>`;
}

function tableBlock(slide) {
  const table = slide.table;
  if (!table) return listBlock(slide);
  return `<div class="table-wrap"><table><thead><tr>${table.headers.map((h) => editable('th', '', h)).join('')}</tr></thead><tbody>${table.rows.map((row) => `<tr>${row.map((cell) => editable('td', '', cell)).join('')}</tr>`).join('')}</tbody></table></div>
    <div class="table-notes">${(slide.bullets || []).map((item, i) => `<div><span>${String(i + 1).padStart(2, '0')}</span>${editable('p', '', item)}</div>`).join('')}</div>`;
}

function timelineBlock(slide) {
  const bullets = slide.bullets || [];
  return `<div class="timeline-grid">${bullets.map((item, index) => `
    <article class="timeline-item">
      <span class="timeline-index">${String(index + 1).padStart(2, '0')}</span>
      ${editable('p', 'timeline-text', item)}
    </article>`).join('')}</div>`;
}

function headerBlock(slide, config) {
  return `<header class="slide-header">
    <div class="eyebrow-row">
      ${editable('p', 'kicker', slide.kicker || slide.id)}
      ${editable('p', 'edition-label', config.audience)}
    </div>
    ${editable('h2', 'slide-title', slide.title)}
    ${slide.claim ? editable('p', 'claim', slide.claim) : ''}
  </header>`;
}

function bodyContent(slide, edition, config) {
  if (slide.type === 'metrics' || slide.type === 'waterfall' || slide.metrics) {
    return `${headerBlock(slide, config)}<main class="slide-body body-metrics">${metricBlock(slide)}</main>`;
  }
  if (['table','scenarios','compare'].includes(slide.type)) {
    return `${headerBlock(slide, config)}<main class="slide-body body-table">${tableBlock(slide)}</main>`;
  }
  if (['timeline','journey'].includes(slide.type)) {
    return `${headerBlock(slide, config)}<main class="slide-body body-timeline">${timelineBlock(slide)}</main>`;
  }
  if (['statement','feature'].includes(slide.type)) {
    return `${headerBlock(slide, config)}<main class="slide-body body-feature"><div class="feature-symbol" aria-hidden="true">${edition === 'C' ? '×' : '↗'}</div>${listBlock(slide, edition)}</main>${mediaLayer(slide, edition, 'media-feature')}`;
  }
  if (slide.type === 'split' || mediaInfo(slide, edition)) {
    return `${headerBlock(slide, config)}<main class="slide-body body-split">${listBlock(slide, edition)}</main>${mediaLayer(slide, edition, 'media-split')}`;
  }
  return `${headerBlock(slide, config)}<main class="slide-body body-list">${listBlock(slide, edition)}</main>`;
}

function coverContent(slide, edition, config, closing = false) {
  const coverSlide = { ...slide, visual: closing ? 'closing' : (edition === 'C' ? 'sponsor' : 'venue') };
  return `${mediaLayer(coverSlide, edition, 'media-cover')}
    <div class="cover-frame ${closing ? 'is-closing' : ''}">
      <div class="cover-topline">${editable('span', '', config.descriptor)}${editable('span', '', closing ? 'NEXT ACTION' : '2027 / ZHANJIANG')}</div>
      ${editable('p', 'cover-kicker', slide.kicker || '')}
      ${editable(closing ? 'h2' : 'h1', closing ? 'closing-title' : 'cover-title', slide.title)}
      ${editable('p', closing ? 'closing-claim' : 'cover-claim', slide.claim || '')}
      <div class="cover-points">${(slide.bullets || []).map((item, i) => `<div><span>${String(i + 1).padStart(2, '0')}</span>${editable('p', '', item)}</div>`).join('')}</div>
    </div>`;
}

function slideHtml(slide, edition, config, index, total) {
  const layout = layoutSets[edition][index] || 'S03';
  const isCover = slide.type === 'cover';
  const isClosing = slide.type === 'closing';
  const inner = isCover || isClosing ? coverContent(slide, edition, config, isClosing) : bodyContent(slide, edition, config);
  return `<section class="slide edition-${edition.toLowerCase()} ${isCover ? 'slide-cover' : ''} ${isClosing ? 'slide-closing' : ''} slide-type-${esc(slide.type)} layout-${layout.toLowerCase()}" data-slide-id="${esc(slide.id)}" data-slide-index="${index}" data-layout="${layout}" aria-hidden="${index ? 'true' : 'false'}">
    <div class="grid-layer" aria-hidden="true"></div>
    <div class="beam-layer" aria-hidden="true"></div>
    <div class="slide-content">${inner}</div>
    <footer class="slide-footer">
      ${editable('p', 'source-note', sourceNote(slide))}
      ${editable('p', 'page-number', `${String(index + 1).padStart(2, '0')} / ${String(total).padStart(2, '0')}`)}
    </footer>
  </section>`;
}

function visualEnhancementCss(config, edition) {
  const editionTone = edition === 'A'
    ? { field: '#0A1A2F', secondary: '#12335B', accent: '#2ED3C6', warm: '#C9A86A', glow: 'rgba(46,211,198,.14)', media: 'rgba(10,26,47,.38)' }
    : edition === 'B'
      ? { field: '#0E2A4A', secondary: '#123D61', accent: '#2ED3C6', warm: '#B5D9E9', glow: 'rgba(46,211,198,.12)', media: 'rgba(10,26,47,.32)' }
      : { field: '#060D1A', secondary: '#101C31', accent: '#2ED3C6', warm: '#E84FA8', glow: 'rgba(232,79,168,.11)', media: 'rgba(10,26,47,.40)' };
  return `
    /* v7 visual lift: 海港夜色 × 潮汐能量 × 当代非遗肌理；仅视觉样式，不改变内容 DOM */
    :root{--v7-field:${editionTone.field};--v7-secondary:${editionTone.secondary};--v7-accent:${editionTone.accent};--v7-warm:${editionTone.warm};--v7-glow:${editionTone.glow};--v7-media:${editionTone.media};--v7-white:#F7FAFF;--v7-safe-x:108px;--v7-safe-top:58px;--v7-safe-bottom:92px;--font-sans:"Alibaba PuHuiTi 3.0","Source Han Sans SC","PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif;--font-display:"Alibaba PuHuiTi 3.0","Source Han Sans SC","PingFang SC",sans-serif}
    .deck{border-radius:0;background:var(--v7-field);box-shadow:0 30px 110px rgba(0,0,0,.52)}
    .slide{background:radial-gradient(1160px 680px at 88% -8%,${editionTone.glow},transparent 62%),radial-gradient(900px 610px at 8% 114%,rgba(46,211,198,.055),transparent 64%),linear-gradient(155deg,var(--v7-secondary) 0%,var(--v7-field) 54%,#040913 100%)}
    .edition-b.slide{background:radial-gradient(1040px 620px at 82% -10%,rgba(46,211,198,.13),transparent 63%),radial-gradient(780px 520px at 0% 110%,rgba(255,255,255,.07),transparent 62%),linear-gradient(155deg,#123D61 0%,#0E2A4A 54%,#071B31 100%)}
    .slide::before{content:"";position:absolute;z-index:0;left:-7%;right:-7%;bottom:-12%;height:31%;border-top:1px solid rgba(46,211,198,.17);border-radius:50% 50% 0 0/32% 32% 0 0;box-shadow:0 -28px 86px rgba(46,211,198,.045);transform:rotate(-2deg);pointer-events:none}
    .slide::after{content:"";position:absolute;z-index:0;right:8%;bottom:14%;width:42%;height:1px;background:linear-gradient(90deg,transparent,rgba(46,211,198,.42),transparent);box-shadow:0 0 16px rgba(46,211,198,.18);opacity:.58;pointer-events:none}
    .grid-layer{background:none;opacity:0!important;mask-image:none}
    .beam-layer{top:54px;left:auto!important;right:196px;width:1px;height:412px;background:linear-gradient(to bottom,transparent,var(--v7-accent),transparent);box-shadow:0 0 24px var(--v7-accent);opacity:.34}
    .slide-header{left:var(--v7-safe-x);right:var(--v7-safe-x);top:var(--v7-safe-top)}
    .eyebrow-row{height:31px;border-top:1px solid rgba(247,250,255,.34);padding-top:12px}
    .eyebrow-row::before{content:"";display:block;position:absolute;margin-top:-13px;width:80px;height:2px;background:var(--v7-accent);box-shadow:0 0 15px rgba(46,211,198,.42)}
    .kicker,.edition-label{font-size:14px;letter-spacing:.17em;color:var(--v7-accent);font-weight:720}.edition-label{color:rgba(247,250,255,.54);letter-spacing:.08em}
    .slide-title{margin-top:46px;max-width:1470px;font-family:var(--font-display);font-size:64px;line-height:1.07;letter-spacing:-.05em;font-weight:780;color:var(--v7-white);text-shadow:0 5px 26px rgba(1,8,18,.42)}
    .slide-title::after{content:"";display:block;width:88px;height:3px;margin-top:24px;background:linear-gradient(90deg,var(--v7-accent),rgba(46,211,198,0));border-radius:10px}
    .edition-b .slide-title{font-family:"Noto Serif CJK SC","Source Han Serif SC","Songti SC",serif;font-weight:700;letter-spacing:-.038em}
    .claim{max-width:1410px;margin-top:18px;font-size:27px;line-height:1.46;color:rgba(237,246,250,.78);font-weight:490}
    .slide-body{left:var(--v7-safe-x);right:var(--v7-safe-x);top:345px;bottom:116px}
    .editorial-list{column-gap:68px;row-gap:0;align-content:center}
    .list-row{border-top:1px solid rgba(247,250,255,.13);padding:19px 3px 18px;min-height:96px}.list-row::before{content:"";grid-column:1/2;width:2px;height:26px;background:var(--v7-accent);opacity:.68;margin-top:3px}
    .list-index{grid-column:1/2;grid-row:1;font-size:13px;letter-spacing:.11em;color:var(--v7-accent);font-weight:780;padding:6px 0 0 12px}.list-text{grid-column:2;margin:0;font-size:24px;line-height:1.5;font-weight:560;letter-spacing:-.014em}
    .body-list .editorial-list[data-count="7"] .list-row{min-height:78px;padding-top:14px;padding-bottom:13px}.body-list .editorial-list[data-count="7"] .list-text{font-size:21px;line-height:1.35}
    .metric-rail{gap:14px;border:0;height:304px;background:none}.metric-item{border:1px solid rgba(46,211,198,.20)!important;border-radius:14px;background:linear-gradient(155deg,rgba(247,250,255,.075),rgba(247,250,255,.018));padding:31px 30px!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.08),0 18px 42px rgba(0,0,0,.14)}.metric-item:last-child{border-right:1px solid rgba(46,211,198,.20)!important}
    .metric-index{font-size:13px;color:var(--v7-accent);letter-spacing:.15em}.metric-value{margin-top:27px;font-size:80px;line-height:.9;color:var(--v7-white);text-shadow:0 0 30px rgba(46,211,198,.18)}.metric-label{margin-top:15px;font-size:21px;line-height:1.45;color:rgba(237,246,250,.73)}
    .metric-notes{gap:0 60px;margin-top:31px}.metric-note{border-top:1px solid rgba(247,250,255,.13);padding-top:14px}.metric-note span{color:var(--v7-warm);font-size:12px}.metric-note p{font-size:19px;line-height:1.4;font-weight:520}
    .table-wrap{border:1px solid rgba(247,250,255,.14);border-radius:14px;overflow:hidden;background:rgba(255,255,255,.025);box-shadow:0 18px 44px rgba(0,0,0,.13)}table{border-collapse:separate;border-spacing:0}th{padding:15px 17px!important;border-bottom:2px solid rgba(46,211,198,.33)!important;font-size:14px!important;letter-spacing:.075em!important;color:var(--v7-accent)!important;background:rgba(2,12,26,.54)!important}td{padding:15px 17px!important;border-bottom:1px solid rgba(247,250,255,.09)!important;font-size:17px!important;line-height:1.42!important;color:rgba(247,250,255,.86)}tbody tr:nth-child(odd){background:rgba(247,250,255,.035)}tbody tr:nth-child(even){background:rgba(247,250,255,.012)}td:first-child{color:var(--v7-white)!important;font-weight:700}.edition-b th{background:rgba(3,22,41,.45)!important}.edition-b td{color:rgba(247,250,255,.9)}
    .table-notes{gap:0 58px;margin-top:23px}.table-notes>div{border-top:1px solid rgba(247,250,255,.13);padding-top:12px}.table-notes span{font-size:12px;color:var(--v7-warm)}.table-notes p{font-size:17px;line-height:1.35;font-weight:500}
    .timeline-grid{gap:38px 45px;position:relative}.timeline-grid::before{content:"";position:absolute;left:0;right:0;top:30%;height:2px;background:linear-gradient(90deg,rgba(46,211,198,.16),var(--v7-accent),rgba(46,211,198,.16));box-shadow:0 0 18px rgba(46,211,198,.25);opacity:.72}.timeline-item{z-index:1;border-top:0;padding:16px 18px 18px;min-height:158px;border:1px solid rgba(46,211,198,.15);border-radius:12px;background:rgba(4,17,31,.58);box-shadow:inset 0 1px 0 rgba(255,255,255,.06)}.timeline-index{font-size:13px;letter-spacing:.15em;color:var(--v7-accent);text-shadow:0 0 14px rgba(46,211,198,.36)}.timeline-text{margin-top:15px;font-size:21px;line-height:1.45;font-weight:570}
    .body-feature{grid-template-columns:210px 1fr;gap:54px;right:780px}.feature-symbol{font-size:200px;color:var(--v7-accent);text-shadow:0 0 38px rgba(49,230,255,.25)}.edition-c .feature-symbol{color:#EB4DFF;text-shadow:0 0 38px rgba(235,77,255,.25)}.body-feature .list-row{min-height:74px;padding:12px 0}.body-feature .list-text{font-size:21px}.body-split{right:824px}.body-split .list-row{min-height:74px;padding:13px 0}.body-split .list-text{font-size:22px}
    .media{border-radius:14px;box-shadow:0 24px 60px rgba(0,0,0,.27);border:1px solid rgba(247,250,255,.13)}.media[data-asset-role="factual-venue-stylized"]{background-size:contain;background-repeat:no-repeat;background-color:#0A1A2F}.media-split,.media-feature{left:1135px;right:108px;top:345px;bottom:116px;border-top:1px solid rgba(46,211,198,.72)}.media-split .media-overlay,.media-feature .media-overlay{background:linear-gradient(90deg,var(--v7-media),rgba(10,26,47,.10) 70%),linear-gradient(0deg,rgba(10,26,47,.38),transparent 52%)}.visual-note{right:16px;bottom:15px;background:rgba(3,10,20,.62);border:1px solid rgba(247,250,255,.13);border-radius:8px;padding:7px 9px;font-size:11px;letter-spacing:.02em;color:rgba(247,250,255,.82)}
    .slide-footer{left:var(--v7-safe-x);right:var(--v7-safe-x);bottom:34px;border-top:1px solid rgba(247,250,255,.13);padding-top:11px;color:rgba(247,250,255,.48)}.source-note,.page-number{font-size:12px;line-height:1.3}.page-number{color:rgba(247,250,255,.83);letter-spacing:.14em}
    .media-cover{border:0;border-radius:0;box-shadow:none;background-position:center 56%}.media-cover .media-overlay{background:linear-gradient(90deg,rgba(10,26,47,.93) 0%,rgba(10,26,47,.82) 48%,rgba(10,26,47,.35) 82%),linear-gradient(0deg,rgba(10,26,47,.44),transparent 55%)}.edition-b .media-cover .media-overlay{background:linear-gradient(90deg,rgba(10,26,47,.86) 0%,rgba(10,26,47,.69) 48%,rgba(10,26,47,.30) 82%),linear-gradient(0deg,rgba(10,26,47,.38),transparent 55%)}.slide-closing .media-cover .media-overlay{background:linear-gradient(90deg,rgba(10,26,47,.95) 0%,rgba(10,26,47,.86) 64%,rgba(10,26,47,.42) 100%),linear-gradient(0deg,rgba(10,26,47,.50),transparent 55%)}
    .slide-cover::before,.slide-closing::before{z-index:2;bottom:-16%;height:46%;border-top-color:rgba(46,211,198,.28)}.slide-cover .beam-layer,.slide-closing .beam-layer{z-index:3;right:324px;left:auto!important;top:48px;height:720px;opacity:.58}.cover-frame{left:var(--v7-safe-x);top:56px;width:960px;bottom:104px}.cover-topline{border-top:1px solid rgba(247,250,255,.48);padding-top:12px;color:rgba(247,250,255,.78);font-size:13px;letter-spacing:.18em}.cover-topline::before{content:"";position:absolute;margin-top:-13px;width:88px;height:2px;background:var(--v7-accent);box-shadow:0 0 16px rgba(46,211,198,.46)}.cover-kicker{margin-top:112px;font-size:16px;letter-spacing:.19em;color:var(--v7-accent)}.cover-title,.closing-title{margin-top:26px;max-width:930px;font-family:var(--font-display);font-size:102px;line-height:.98;letter-spacing:-.07em;font-weight:800;text-shadow:0 8px 34px rgba(0,0,0,.28)}.cover-claim,.closing-claim{margin-top:26px;font-size:29px;line-height:1.38;color:rgba(237,246,250,.82)}.cover-points{width:870px;gap:0 44px}.cover-points>div{border-top:1px solid rgba(247,250,255,.24);border-left:2px solid rgba(46,211,198,.56);padding:12px 0 0 13px}.cover-points span{color:var(--v7-accent)}.cover-points p{font-size:15px;line-height:1.4;color:rgba(247,250,255,.88)}.cover-frame.is-closing{width:1070px}.closing-title{font-size:76px}.closing-claim{font-size:26px}
    .toolbar{border-radius:12px;border-color:rgba(247,250,255,.17);background:rgba(3,11,23,.84);box-shadow:0 14px 42px rgba(0,0,0,.36)}.toolbar button{border-radius:7px;background:rgba(247,250,255,.07);font-weight:580}.toolbar .primary{background:var(--v7-accent);color:#07111D}.pager{border-radius:999px;padding:8px 11px;backdrop-filter:blur(18px);background:rgba(3,10,20,.64);border-color:rgba(247,250,255,.13)}.pager button{border-radius:999px;background:rgba(247,250,255,.36)}.pager button.active{background:var(--v7-accent);box-shadow:0 0 12px rgba(46,211,198,.45)}.overview{background:rgba(3,10,20,.96)}.overview button{border-radius:12px;background:#0B1C31}.overview strong{color:var(--v7-accent)}
    @media(prefers-reduced-motion:no-preference){.slide.active .slide-title{animation:v7Rise .44s cubic-bezier(.2,.7,.2,1) both}.slide.active .slide-body{animation:v7Rise .54s cubic-bezier(.2,.7,.2,1) .05s both}@keyframes v7Rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}}
    @media(prefers-reduced-motion:reduce){.slide{transition:opacity .01s linear!important}.slide.active .slide-title,.slide.active .slide-body{animation:none!important}}
  `;
}

function css(config, edition) {
  const light = config.mode === 'light';
  return `
    :root{--bg:${config.bg};--paper:${config.paper};--ink:${config.ink};--muted:${config.muted};--accent:${config.accent};--accent2:${config.accent2};--line:${light ? 'rgba(9,43,66,.22)' : 'rgba(255,255,255,.18)'};--line-soft:${light ? 'rgba(9,43,66,.10)' : 'rgba(255,255,255,.09)'};--font-sans:"Noto Sans CJK SC","Source Han Sans SC","PingFang SC","Microsoft YaHei",sans-serif;--font-serif:"Noto Serif CJK SC","Source Han Serif SC","Songti SC",serif}
    *{box-sizing:border-box}
    html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#020508;color:var(--ink);font-family:var(--font-sans)}
    button,input{font:inherit}
    #viewport{position:fixed;inset:0;overflow:hidden;background:${light ? '#DDE8EA' : '#02070B'}}
    .deck{position:absolute;left:50%;top:50%;width:1920px;height:1080px;transform-origin:center center;background:var(--bg);box-shadow:0 30px 110px rgba(0,0,0,.38);overflow:hidden}
    .slide{position:absolute;inset:0;overflow:hidden;background:var(--bg);opacity:0;visibility:hidden;transform:translate3d(52px,0,0);transition:opacity .34s ease,transform .46s cubic-bezier(.2,.7,.2,1);pointer-events:none}
    .slide.active{opacity:1;visibility:visible;transform:none;pointer-events:auto}
    .slide-content{position:absolute;inset:0;z-index:3}
    .grid-layer{position:absolute;inset:0;z-index:0;background-image:linear-gradient(var(--line-soft) 1px,transparent 1px),linear-gradient(90deg,var(--line-soft) 1px,transparent 1px);background-size:120px 120px;opacity:${light ? '.34' : '.24'};mask-image:linear-gradient(to bottom,#000 0%,rgba(0,0,0,.5) 72%,transparent 100%)}
    .beam-layer{position:absolute;z-index:1;top:-80px;left:${edition === 'A' ? '74%' : edition === 'B' ? '19%' : '82%'};width:2px;height:760px;background:linear-gradient(to bottom,transparent,var(--accent2),var(--accent),transparent);box-shadow:0 0 28px var(--accent2);opacity:.68}
    .slide-header{position:absolute;left:112px;right:112px;top:68px;z-index:5}
    .eyebrow-row{height:30px;display:flex;justify-content:space-between;align-items:flex-start;border-top:2px solid var(--accent);padding-top:13px}
    .kicker,.edition-label{margin:0;font-size:15px;font-weight:760;letter-spacing:.16em;text-transform:uppercase;color:var(--accent)}
    .edition-label{color:var(--muted);letter-spacing:.08em}
    .slide-title{margin:53px 0 0;max-width:1500px;font-size:66px;line-height:1.03;letter-spacing:-.055em;font-weight:830;text-wrap:balance}
    ${edition === 'B' ? '.slide-title{font-family:var(--font-serif);font-weight:760;letter-spacing:-.04em}' : ''}
    .claim{margin:20px 0 0;max-width:1450px;font-size:27px;line-height:1.42;color:var(--muted);font-weight:520}
    .slide-body{position:absolute;left:112px;right:112px;top:352px;bottom:118px;z-index:5}
    .editorial-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:72px;row-gap:0;height:100%;align-content:center}
    .list-row{display:grid;grid-template-columns:54px 1fr;gap:16px;align-items:start;border-top:1px solid var(--line);padding:21px 0 18px;min-height:104px}
    .list-index{font-size:15px;letter-spacing:.14em;color:var(--accent);font-weight:800;padding-top:5px}
    .list-text{margin:0;font-size:25px;line-height:1.35;font-weight:620;text-wrap:pretty}
    .body-list .editorial-list[data-count="7"]{grid-template-columns:repeat(2,1fr)}
    .body-list .editorial-list[data-count="7"] .list-row{min-height:86px;padding-top:16px}.body-list .editorial-list[data-count="7"] .list-text{font-size:22px}
    .metric-rail{display:grid;grid-template-columns:repeat(3,1fr);border-top:2px solid var(--accent);border-bottom:1px solid var(--line);height:316px}
    .metric-item{position:relative;padding:38px 34px;border-right:1px solid var(--line);overflow:hidden}.metric-item:last-child{border-right:0}
    .metric-index{font-size:14px;letter-spacing:.18em;color:var(--accent2);font-weight:800}
    .metric-value{display:block;margin-top:35px;font-size:86px;line-height:.92;letter-spacing:-.075em;color:var(--accent);font-weight:850;white-space:nowrap}
    .metric-label{margin:19px 0 0;max-width:420px;font-size:22px;line-height:1.35;color:var(--muted);font-weight:620}
    .metric-notes{display:grid;grid-template-columns:repeat(2,1fr);gap:0 72px;margin-top:42px}
    .metric-note{display:grid;grid-template-columns:42px 1fr;gap:14px;border-top:1px solid var(--line);padding-top:15px}.metric-note span{font-size:13px;color:var(--accent2);font-weight:800}.metric-note p{margin:0;font-size:20px;line-height:1.35;font-weight:600}
    .table-wrap{border-top:2px solid var(--accent);border-bottom:1px solid var(--line);background:${light ? 'rgba(255,255,255,.54)' : 'rgba(255,255,255,.025)'}}
    table{width:100%;border-collapse:collapse;table-layout:fixed}th,td{text-align:left;border-bottom:1px solid var(--line);padding:16px 18px;vertical-align:middle;font-size:17px;line-height:1.3}th{font-size:15px;letter-spacing:.04em;color:${light ? '#FFF' : 'var(--accent)'};background:${light ? 'var(--ink)' : 'rgba(255,255,255,.04)'};font-weight:760}td:first-child{font-weight:730;color:var(--accent)}tbody tr:last-child td{border-bottom:0}
    .table-notes{display:grid;grid-template-columns:repeat(2,1fr);gap:0 72px;margin-top:28px}.table-notes>div{display:grid;grid-template-columns:38px 1fr;gap:12px;border-top:1px solid var(--line);padding-top:13px}.table-notes span{font-size:13px;color:var(--accent2);font-weight:800}.table-notes p{margin:0;font-size:18px;line-height:1.34;font-weight:580}
    .timeline-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:42px 56px;align-content:center;height:100%}
    .timeline-item{position:relative;border-top:2px solid var(--accent);padding-top:22px;min-height:170px}.timeline-index{display:block;color:var(--accent2);font-size:14px;letter-spacing:.16em;font-weight:800}.timeline-text{margin:20px 0 0;font-size:23px;line-height:1.38;font-weight:640}
    .body-feature{display:grid;grid-template-columns:250px 1fr;gap:68px;right:760px}.feature-symbol{font-size:226px;line-height:.85;color:var(--accent);font-weight:180;letter-spacing:-.1em;align-self:center}.body-feature .editorial-list{grid-template-columns:1fr;align-content:center}.body-feature .list-row{min-height:82px;padding:15px 0}.body-feature .list-text{font-size:22px}
    .body-split{right:880px}.body-split .editorial-list{grid-template-columns:1fr;align-content:center}.body-split .list-row{min-height:86px;padding:16px 0}.body-split .list-text{font-size:23px}
    .media{margin:0;position:absolute;background-image:var(--media-image);background-size:cover;background-position:center;overflow:hidden}
    .media>.media-replacement{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center;z-index:0}
    .media-overlay{position:absolute;inset:0;z-index:1;pointer-events:none}
    .visual-note{position:absolute;z-index:2;right:22px;bottom:18px;margin:0;color:#E7F2F6;background:rgba(2,8,13,.68);padding:9px 12px;font-size:12px;letter-spacing:.035em}
    .media-split,.media-feature{z-index:4;left:1110px;right:112px;top:352px;bottom:118px;border-top:3px solid var(--accent)}
    .media-split .media-overlay,.media-feature .media-overlay{background:linear-gradient(90deg,rgba(3,12,19,.14),transparent 48%)}
    ${edition === 'B' ? '.media-split,.media-feature{box-shadow:0 18px 60px rgba(16,47,63,.14)}' : ''}
    .slide-footer{position:absolute;z-index:9;left:112px;right:112px;bottom:43px;border-top:1px solid var(--line);padding-top:13px;display:flex;justify-content:space-between;gap:48px;color:var(--muted)}
    .source-note,.page-number{margin:0;font-size:12px;line-height:1.25}.source-note{max-width:1480px}.page-number{color:var(--ink);font-weight:780;letter-spacing:.12em;white-space:nowrap}
    .media-cover{z-index:1;inset:0;background-position:center 56%}.media-cover .media-overlay{background:${edition === 'B' ? 'linear-gradient(90deg,rgba(6,21,32,.95) 0%,rgba(6,21,32,.74) 42%,rgba(6,21,32,.10) 78%),linear-gradient(0deg,rgba(2,9,16,.65),transparent 48%)' : 'linear-gradient(90deg,rgba(2,8,14,.96) 0%,rgba(2,8,14,.72) 44%,rgba(2,8,14,.08) 82%),linear-gradient(0deg,rgba(1,6,10,.76),transparent 56%)'}}
    .slide-closing .media-cover .media-overlay{background:linear-gradient(90deg,rgba(2,10,16,.99) 0%,rgba(2,10,16,.94) 60%,rgba(2,10,16,.30) 100%),linear-gradient(0deg,rgba(1,6,10,.72),transparent 55%)}
    .media-cover .visual-note{right:112px;bottom:50px}
    .slide-cover .grid-layer,.slide-closing .grid-layer{z-index:2;opacity:.16;mask-image:linear-gradient(90deg,#000,transparent 72%)}
    .slide-cover .beam-layer,.slide-closing .beam-layer{z-index:3;left:68%;height:910px}
    .cover-frame{position:absolute;z-index:5;left:112px;top:66px;width:990px;bottom:112px;color:#F5FAFC}
    .cover-topline{display:flex;justify-content:space-between;border-top:2px solid var(--accent);padding-top:13px;font-size:14px;letter-spacing:.16em;font-weight:760;color:var(--accent)}
    .cover-kicker{margin:126px 0 0;font-size:18px;letter-spacing:.22em;color:var(--accent);font-weight:800}
    .cover-title,.closing-title{margin:28px 0 0;max-width:980px;font-size:108px;line-height:.94;letter-spacing:-.072em;font-weight:880;text-wrap:balance}
    .cover-claim,.closing-claim{margin:31px 0 0;max-width:870px;font-size:31px;line-height:1.32;color:#BFD4DF;font-weight:590}
    .cover-points{position:absolute;left:0;bottom:0;width:880px;display:grid;grid-template-columns:repeat(2,1fr);gap:0 54px}
    .cover-points>div{display:grid;grid-template-columns:38px 1fr;gap:12px;border-top:1px solid rgba(255,255,255,.28);padding-top:13px}.cover-points span{font-size:12px;color:var(--accent2);font-weight:800}.cover-points p{margin:0;font-size:16px;line-height:1.35;font-weight:600}
    .cover-frame.is-closing{width:1120px}.closing-title{font-size:82px;max-width:1080px}.closing-claim{font-size:27px}.is-closing .cover-kicker{margin-top:112px}
    ${edition === 'B' ? '.cover-title,.closing-title{font-family:var(--font-serif);font-weight:760;letter-spacing:-.05em}' : ''}
    [contenteditable="true"]{outline:2px dashed var(--accent2);outline-offset:4px;background:rgba(255,255,255,.04)}
    button:focus-visible,[data-paishu-editable]:focus-visible{outline:3px solid var(--accent2);outline-offset:3px}
    .toolbar{position:fixed;z-index:10000;top:12px;left:50%;transform:translateX(-50%);display:flex;gap:6px;padding:7px;background:rgba(4,11,17,.92);border:1px solid rgba(255,255,255,.15);box-shadow:0 12px 42px rgba(0,0,0,.32);backdrop-filter:blur(18px)}
    .toolbar button{border:0;background:rgba(255,255,255,.08);color:#fff;padding:8px 11px;cursor:pointer;font-size:12px;font-weight:650}.toolbar button:hover{background:rgba(255,255,255,.16)}.toolbar .primary{background:var(--accent);color:${edition === 'C' ? '#101010' : '#031018'}}
    .status{position:fixed;z-index:10000;top:64px;left:50%;transform:translateX(-50%);padding:7px 11px;background:rgba(4,11,17,.9);color:#fff;font-size:12px;opacity:0;pointer-events:none}.status.show{opacity:1}
    .pager{position:fixed;z-index:9000;bottom:15px;left:50%;transform:translateX(-50%);display:flex;gap:6px;padding:8px;background:rgba(4,11,17,.72);border:1px solid rgba(255,255,255,.14)}.pager button{width:7px;height:7px;padding:0;border:0;background:#6B7881;cursor:pointer}.pager button.active{width:28px;background:var(--accent)}
    .overview{position:fixed;z-index:9500;inset:0;background:rgba(2,7,11,.96);padding:84px 64px;display:none;overflow:auto}.overview.open{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;align-content:start}.overview button{aspect-ratio:16/9;border:1px solid rgba(255,255,255,.18);background:#0A1720;color:#fff;text-align:left;padding:18px;cursor:pointer}.overview strong{display:block;color:var(--accent);font-size:12px;letter-spacing:.14em}.overview span{display:block;margin-top:12px;font-size:18px;line-height:1.35;font-weight:720}
    body.chrome-hidden .toolbar,body.chrome-hidden .status{opacity:0;pointer-events:none}
    @media(max-width:900px){.toolbar{left:8px;right:8px;transform:none;overflow-x:auto}.toolbar button{white-space:nowrap}.overview.open{grid-template-columns:repeat(2,1fr)}}
    @media(prefers-reduced-motion:reduce){*,*:before,*:after{transition:none!important}}
    ${visualEnhancementCss(config, edition)}
    @page{size:13.333in 7.5in;margin:0}
    @media print{html,body{overflow:visible;background:#fff}#viewport{position:static;overflow:visible}.deck{position:static;transform:none!important;width:13.333in;height:auto;box-shadow:none}.slide{position:relative;width:13.333in;height:7.5in;opacity:1!important;visibility:visible!important;transform:none!important;page-break-after:always}.toolbar,.status,.pager,.overview,[data-paishu-editor-chrome]{display:none!important}}
  `;
}

function editorScript(config, slides) {
  const overviewData = JSON.stringify(slides.map((s) => ({ id: s.id, title: s.title })));
  return `
    const MODULE_MARKER='PAISHU_HTML_EDIT_MODE_V1';
    const CANVAS_EXPORT='Canvas';
    const WORD_DOCX_MIME='application/vnd.openxmlformats-officedocument.wordprocessingml.document';
    const PDF_MIME='application/pdf';
    const root=document.documentElement;
    const deck=document.querySelector('.deck');
    const slides=[...document.querySelectorAll('.slide')];
    const pager=document.querySelector('.pager');
    const overview=document.querySelector('.overview');
    const statusNode=document.querySelector('.status');
    const storageKey='paishu-html:'+root.dataset.paishuDocumentId;
    let active=0,editing=false,wheelAt=0,touchX=0;
    function fit(){const s=Math.min(innerWidth/1920,innerHeight/1080);deck.style.transform='translate(-50%,-50%) scale('+s+')'}
    addEventListener('resize',fit);fit();
    function status(message){statusNode.textContent=message;statusNode.classList.add('show');setTimeout(()=>statusNode.classList.remove('show'),1600)}
    function show(index){active=Math.max(0,Math.min(slides.length-1,index));slides.forEach((s,i)=>{s.classList.toggle('active',i===active);s.setAttribute('aria-hidden',i===active?'false':'true')});[...pager.children].forEach((d,i)=>d.classList.toggle('active',i===active));}
    slides.forEach((s,i)=>{if(i===0)s.classList.add('active');const d=document.createElement('button');d.type='button';d.ariaLabel='第'+(i+1)+'页';d.onclick=()=>show(i);pager.appendChild(d)});
    ${overviewData}.forEach((item,i)=>{const b=document.createElement('button');b.type='button';const st=document.createElement('strong');st.textContent=item.id;const sp=document.createElement('span');sp.textContent=item.title;b.append(st,sp);b.onclick=()=>{overview.classList.remove('open');show(i)};overview.appendChild(b)});show(0);document.body.classList.add('chrome-hidden');
    window.PAISHU_DECK={show,count:slides.length,get active(){return active}};
    addEventListener('keydown',e=>{if(e.target.closest('input,button,[contenteditable="true"]')&&e.key!=='Escape')return;if(e.key.toLowerCase()==='h'){document.body.classList.toggle('chrome-hidden');return}if(['ArrowRight','PageDown'].includes(e.key)){e.preventDefault();show(active+1)}if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();show(active-1)}if(e.key==='Home')show(0);if(e.key==='End')show(slides.length-1);if(e.key==='Escape')overview.classList.toggle('open')});
    addEventListener('wheel',e=>{if(editing||overview.classList.contains('open')||Date.now()-wheelAt<620||Math.abs(e.deltaY)<24)return;wheelAt=Date.now();show(active+(e.deltaY>0?1:-1))},{passive:true});
    deck.addEventListener('touchstart',e=>touchX=e.touches[0].clientX,{passive:true});deck.addEventListener('touchend',e=>{const d=e.changedTouches[0].clientX-touchX;if(Math.abs(d)>55)show(active+(d<0?1:-1))},{passive:true});
    function setEditing(next){editing=next;document.querySelectorAll('[data-paishu-editable]').forEach(n=>n.contentEditable=editing?'true':'false');document.querySelector('[data-paishu-edit-toggle]').textContent=editing?'完成编辑':'文字编辑';status(editing?'已开启文字编辑':'已关闭文字编辑')}
    document.querySelector('[data-paishu-edit-toggle]').onclick=()=>setEditing(!editing);
    function applyMedia(target,value){target.dataset.paishuMediaData=value;let img=target.querySelector('.media-replacement');if(!img){img=document.createElement('img');img.className='media-replacement';img.alt='用户替换的本地图片';target.prepend(img)}img.src=value}
    function snapshot(){return{text:[...document.querySelectorAll('[data-paishu-editable]')].map(n=>n.innerHTML),media:[...document.querySelectorAll('[data-paishu-replace-target]')].map(n=>n.dataset.paishuMediaData||''),active}}
    function restore(v){if(!v)return;document.querySelectorAll('[data-paishu-editable]').forEach((n,i)=>{if(v.text?.[i]!=null)n.innerHTML=v.text[i]});document.querySelectorAll('[data-paishu-replace-target]').forEach((n,i)=>{if(v.media?.[i])applyMedia(n,v.media[i])});show(v.active||0)}
    try{restore(JSON.parse(localStorage.getItem(storageKey)||'null'))}catch{}
    document.querySelector('[data-paishu-edit-save]').onclick=()=>{localStorage.setItem(storageKey,JSON.stringify(snapshot()));status('已保存到浏览器本地')};
    const fileInput=document.querySelector('[data-paishu-file-input]');document.querySelector('[data-paishu-asset-replace]').onclick=()=>fileInput.click();fileInput.onchange=()=>{const file=fileInput.files?.[0];if(!file)return;const reader=new FileReader();reader.onload=()=>{let target=slides[active].querySelector('[data-paishu-replace-target]');if(!target)return status('当前页没有图片槽位');applyMedia(target,String(reader.result));status('当前页素材已替换')};reader.readAsDataURL(file)};
    function download(blob,name){const u=URL.createObjectURL(blob);const a=document.createElement('a');a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}
    document.querySelector('[data-paishu-edit-export]').onclick=()=>{setEditing(false);download(new Blob(['<!doctype html>\\n'+document.documentElement.outerHTML],{type:'text/html;charset=utf-8'}),'${config.documentId}-new.html')};
    document.querySelector('[data-paishu-export-md]').onclick=()=>{const md=slides.map(s=>'# '+(s.querySelector('h1,h2')?.innerText||'')+'\\n\\n'+[...s.querySelectorAll('.claim,.list-text,.metric-value,.metric-label,th,td,.timeline-text')].map(n=>n.innerText).join('\\n')).join('\\n\\n---\\n\\n');download(new Blob([md],{type:'text/markdown;charset=utf-8'}),'${config.documentId}.md')};
    document.querySelector('[data-paishu-export-word]').onclick=()=>{const body=slides.map(s=>'<section>'+s.querySelector('.slide-content').innerHTML+'</section>').join('<hr>');download(new Blob(['<!doctype html><meta charset="utf-8"><style>body{font-family:Arial,sans-serif}section{page-break-after:always}img{max-width:100%}</style>'+body],{type:'application/msword'}),'${config.documentId}.doc')};
    document.querySelector('[data-paishu-download-pdf]').onclick=()=>{setEditing(false);print()};
    document.querySelector('[data-paishu-export-poster]').onclick=async()=>{
      const canvas=document.createElement('canvas');canvas.width=1920;canvas.height=1080;const ctx=canvas.getContext('2d');
      const styles=getComputedStyle(root);ctx.fillStyle=styles.getPropertyValue('--bg');ctx.fillRect(0,0,1920,1080);
      ctx.fillStyle=styles.getPropertyValue('--accent');ctx.fillRect(112,108,190,6);
      const title=slides[active].querySelector('h1,h2')?.innerText||'';const claim=slides[active].querySelector('.claim,.cover-claim,.closing-claim')?.innerText||'';
      function wrap(text,size,maxWidth){ctx.font='bold '+size+'px Arial';const rows=[];let row='';for(const ch of text){const next=row+ch;if(ctx.measureText(next).width>maxWidth&&row){rows.push(row);row=ch}else row=next}if(row)rows.push(row);return rows}
      let size=82,rows=wrap(title,size,1540);while((rows.length>3||rows.length*size*1.18>330)&&size>42){size-=4;rows=wrap(title,size,1540)}
      if(rows.length>3){rows=rows.slice(0,3);while(ctx.measureText(rows[2]+'…').width>1540)rows[2]=rows[2].slice(0,-1);rows[2]+='…'}
      ctx.fillStyle=styles.getPropertyValue('--ink');ctx.font='bold '+size+'px Arial';rows.forEach((line,i)=>ctx.fillText(line,112,245+i*size*1.18));
      if(claim){ctx.fillStyle=styles.getPropertyValue('--muted');ctx.font='600 30px Arial';const claimRows=wrap(claim,30,1450).slice(0,3);claimRows.forEach((line,i)=>ctx.fillText(line,112,610+i*46))}
      ctx.fillStyle=styles.getPropertyValue('--accent2');ctx.fillRect(112,872,760,2);ctx.fillStyle=styles.getPropertyValue('--muted');ctx.font='600 20px Arial';ctx.fillText('${config.descriptor}',112,920);
      canvas.toBlob(b=>download(b,'${config.documentId}-'+String(active+1).padStart(2,'0')+'.png'),'image/png');
    };
  `;
}

function htmlFor(edition, config) {
  const slides = data.decks[edition].slides;
  const manifest = {
    schema: 'paishu-html-visual-source/v7',
    edition,
    source: '内容源/master-content.json',
    slideSize: { html: [1920,1080], pptx: [1280,720] },
    slides: slides.map((slide, i) => ({ id: slide.id, type: slide.type, layout: layoutSets[edition][i] || 'S03' })),
  };
  const rendered = slides.map((slide, i) => slideHtml(slide, edition, config, i, slides.length)).join('\n');
  return `<!doctype html>
<html lang="zh-CN" data-paishu-edit-mode="PAISHU_HTML_EDIT_MODE_V1" data-paishu-document-id="${config.documentId}" data-paishu-edition="${edition}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="description" content="${esc(data.meta.event_title)}｜${esc(config.audience)}"><title>${esc(config.audience)}｜${esc(data.meta.event_title)}</title><style>${css(config, edition)}</style></head>
<body>
  <div class="toolbar" data-paishu-editor-chrome aria-label="文档编辑与导出工具栏">
    <button type="button" data-paishu-edit-toggle>文字编辑</button><button type="button" data-paishu-asset-replace>替换素材</button><button type="button" data-paishu-export-poster>导出海报</button><button type="button" data-paishu-export-word>导出 Word</button><button type="button" data-paishu-export-md>导出 MD</button><button type="button" data-paishu-download-pdf>下载 PDF</button><button type="button" data-paishu-edit-save>保存本地</button><button type="button" class="primary" data-paishu-edit-export>保存新版 HTML</button><input type="file" accept="image/*" data-paishu-file-input hidden>
  </div>
  <div class="status" data-paishu-editor-chrome role="status"></div>
  <div id="viewport"><main class="deck deck-${edition.toLowerCase()}" data-paishu-export-root aria-label="${esc(config.audience)}，共${slides.length}页">${rendered}</main></div>
  <nav class="pager" data-paishu-editor-chrome aria-label="幻灯片分页"></nav><aside class="overview" data-paishu-editor-chrome aria-label="幻灯片总览"></aside>
  <script id="paishu-visual-manifest" type="application/json">${JSON.stringify(manifest)}</script><script>${editorScript(config, slides)}</script>
</body></html>`;
}

for (const [edition, config] of Object.entries(configs)) {
  const output = path.join(root, config.filename);
  fs.writeFileSync(output, htmlFor(edition, config), 'utf8');
  const manifestMatch = fs.readFileSync(output, 'utf8').match(/<script id="paishu-visual-manifest" type="application\/json">([\s\S]*?)<\/script>/);
  fs.writeFileSync(path.join(root, '制作证据', `visual-layout-${edition}.json`), JSON.stringify(JSON.parse(manifestMatch[1]), null, 2));
  console.log(output);
}
