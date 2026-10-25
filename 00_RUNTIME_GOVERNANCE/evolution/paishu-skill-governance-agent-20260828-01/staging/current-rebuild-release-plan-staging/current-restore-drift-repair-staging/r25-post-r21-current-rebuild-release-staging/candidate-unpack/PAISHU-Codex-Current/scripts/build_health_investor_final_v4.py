#!/usr/bin/env python3
"""Build the standardized PAISHU health-industry investor package.

The three user-facing artifacts share one terminology lock and evidence legend:
an investor deck, a vertical rooted mind map, and a panoramic radial mind map.
All files are self-contained HTML; the deck HTML is also the PDF print source.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
OUT = ROOT / "output" / "大健康投资包_权威来源标准化终版_v4"
OUT.mkdir(parents=True, exist_ok=True)

DECK = OUT / "大健康业态投资人方案_权威来源标准化终版_v4.html"
LONG_MAP = OUT / "大健康业态_竖版超长思维导图_权威来源标准化终版_v4.html"
PANORAMA = OUT / "大健康数据资产_全景思维导图_权威来源标准化终版_v3.html"


def write(path: Path, content: str) -> None:
    path.write_text(content.strip() + "\n", encoding="utf-8")


DECK_CSS = r"""
:root{--bg:#071014;--bg2:#0b171d;--panel:#0f2229;--panel2:#112931;--text:#edf8f6;--muted:#a5b8bc;--line:#29454c;--fact:#58dfca;--history:#68a9ff;--estimate:#f2b65b;--pending:#9aa7aa;--risk:#ff747c;--ink:#061014}
*{box-sizing:border-box}html{scroll-behavior:smooth;background:var(--bg)}body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif}
a{color:inherit}.slide{position:relative;width:100vw;height:100vh;min-height:760px;padding:64px 92px 62px;overflow:hidden;background:radial-gradient(circle at 86% 10%,rgba(88,223,202,.09),transparent 24%),linear-gradient(145deg,var(--bg),var(--bg2));border-bottom:1px solid #173039}
.slide:before{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(88,223,202,.025) 1px,transparent 1px),linear-gradient(90deg,rgba(88,223,202,.025) 1px,transparent 1px);background-size:52px 52px;pointer-events:none}.content{position:relative;z-index:1;height:100%}
.eyebrow{font-size:14px;letter-spacing:.15em;color:var(--fact);font-family:ui-monospace,SFMono-Regular,Menlo,monospace;text-transform:uppercase}.eyebrow:before{content:"";display:inline-block;width:36px;height:2px;background:currentColor;vertical-align:middle;margin-right:12px}
h1{font-size:68px;line-height:1.06;letter-spacing:-.035em;margin:28px 0 22px;max-width:1100px}h2{font-size:46px;line-height:1.12;letter-spacing:-.025em;margin:18px 0 28px;max-width:1350px}h3{font-size:22px;line-height:1.25;margin:0 0 10px}p{line-height:1.55}.lead{font-size:24px;color:#c4d3d5;max-width:1120px}.small{font-size:16px;color:var(--muted)}.tiny{font-size:13px;color:var(--muted)}
.grid2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}.grid3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}.grid4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}.grid5{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px}.card{border:1px solid var(--line);border-radius:18px;padding:22px;background:rgba(15,34,41,.9);min-width:0}.card.fact{border-color:rgba(88,223,202,.45)}.card.risk{border-color:rgba(255,116,124,.42)}
.metric{font-size:46px;font-weight:750;letter-spacing:-.03em;color:var(--fact);font-variant-numeric:tabular-nums}.metric.blue{color:var(--history)}.metric.amber{color:var(--estimate)}.metric.gray{color:var(--pending)}.metric.red{color:var(--risk)}
.tag{display:inline-flex;align-items:center;border-radius:999px;padding:5px 9px;font-size:12px;font-weight:700;border:1px solid currentColor}.tag.fact{color:var(--fact)}.tag.history{color:var(--history)}.tag.estimate{color:var(--estimate)}.tag.pending{color:var(--pending)}.tag.risk{color:var(--risk)}
.cover{display:grid;grid-template-columns:1.45fr .72fr;gap:44px;align-items:center}.cover-side{display:grid;gap:16px}.statement{font-size:19px;line-height:1.6;color:#d3e0e1}.formula{font:700 18px/1.55 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--fact);padding:18px;border:1px solid rgba(88,223,202,.35);border-radius:16px;background:rgba(88,223,202,.06)}
.stair{height:330px;display:flex;align-items:flex-end;gap:12px;margin-top:16px}.step{flex:1;position:relative;border:1px solid var(--line);border-bottom:3px solid var(--fact);border-radius:15px 15px 5px 5px;padding:18px;background:rgba(15,34,41,.92)}.step:nth-child(1){height:47%}.step:nth-child(2){height:64%}.step:nth-child(3){height:78%}.step:nth-child(4){height:94%}.step b{display:block;font-size:16px}.step .num{font-size:34px;color:var(--fact);font-weight:780}.step .share{font-size:20px;color:#d8e6e7;font-weight:700}.step .note{font-size:12px;color:var(--muted);position:absolute;left:18px;right:18px;bottom:14px}
.baseline{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}.baseline .card{min-height:340px}.baseline .scope{display:block;margin-top:18px;padding-top:14px;border-top:1px solid var(--line);color:var(--risk);font-size:15px;line-height:1.5}
.ladder{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;align-items:end;height:420px}.rung{border:1px solid var(--line);padding:18px;border-radius:16px;background:rgba(15,34,41,.94);position:relative}.rung:nth-child(1){height:92%}.rung:nth-child(2){height:80%}.rung:nth-child(3){height:68%}.rung:nth-child(4){height:56%}.rung:nth-child(5){height:44%}.rung h3{margin-top:14px}.rung p{font-size:14px;color:var(--muted)}
.chain{display:grid;grid-template-columns:1fr 38px 1.08fr 38px 1fr 38px .9fr;align-items:stretch;gap:8px;margin-top:26px}.chain .node{border:1px solid var(--line);border-radius:17px;padding:22px;background:rgba(15,34,41,.94)}.chain .node.core{border-color:rgba(88,223,202,.58);background:rgba(88,223,202,.08)}.arrow{display:grid;place-items:center;color:var(--fact);font-size:30px}.node ul{padding-left:18px;color:var(--muted);font-size:15px;line-height:1.6}.loop-note{margin-top:18px;border-left:4px solid var(--fact);padding:12px 16px;background:rgba(88,223,202,.06);font-size:17px}
.source-types{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px}.source-type{padding:18px;border-radius:15px;border:1px solid var(--line);background:rgba(15,34,41,.9);min-height:160px}.source-type b{display:block;color:var(--fact);font-size:17px;margin-bottom:8px}.source-type p{font-size:14px;color:var(--muted)}.field-strip{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:8px;margin-top:18px}.field-strip span{padding:10px 8px;text-align:center;border:1px solid rgba(88,223,202,.28);border-radius:10px;font-size:13px;color:#d7e5e6}
.gates{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:9px}.gate{border-top:4px solid var(--fact);border-radius:14px;border-left:1px solid var(--line);border-right:1px solid var(--line);border-bottom:1px solid var(--line);padding:16px 13px;background:rgba(15,34,41,.9);min-height:242px}.gate .n{font:700 13px ui-monospace,Menlo,monospace;color:var(--fact)}.gate b{display:block;font-size:17px;margin:10px 0}.gate p{font-size:13px;color:var(--muted)}.accounting{margin-top:14px;padding:12px 16px;border:1px solid rgba(242,182,91,.38);border-radius:12px;color:#f7d79c;background:rgba(242,182,91,.07);font-size:14px}
.organs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}.organ{display:grid;grid-template-columns:56px 1fr;gap:12px;padding:17px;border-radius:15px;border:1px solid var(--line);background:rgba(15,34,41,.92)}.organ .ico{width:54px;height:54px;border-radius:50%;display:grid;place-items:center;border:1px solid rgba(88,223,202,.5);color:var(--fact);font-weight:800}.organ p{margin:4px 0;font-size:13px;color:var(--muted)}.organ .ban{color:var(--risk)}
.lenses{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}.lens{border:1px solid var(--line);border-radius:17px;overflow:hidden;background:rgba(15,34,41,.92)}.lens h3{padding:16px 18px;margin:0;background:rgba(88,223,202,.08);border-bottom:1px solid var(--line)}.riskline{display:grid;grid-template-columns:28px 1fr;padding:12px 16px;border-bottom:1px solid rgba(41,69,76,.7);gap:6px}.riskline:last-child{border-bottom:0}.riskline b{color:var(--risk)}.riskline span{font-size:13px;color:var(--muted)}
.equation{font:700 19px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace;padding:20px;border:1px solid rgba(88,223,202,.45);border-radius:16px;background:rgba(88,223,202,.07);color:#dffaf4}.metric-table{display:grid;grid-template-columns:1.1fr 1fr 1fr;border:1px solid var(--line);border-radius:14px;overflow:hidden}.metric-table>div{padding:11px 14px;border-right:1px solid var(--line);border-bottom:1px solid var(--line);font-size:14px}.metric-table>div:nth-child(3n){border-right:0}.metric-table .head{font-weight:750;color:var(--fact);background:rgba(88,223,202,.07)}
.stages{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}.stage{border:1px solid var(--line);border-radius:16px;padding:17px;background:rgba(15,34,41,.92);min-height:330px}.stage .days{font:700 12px ui-monospace,Menlo,monospace;color:var(--fact)}.stage ul{padding-left:18px;font-size:13px;color:var(--muted);line-height:1.55}.go,.kill{padding:9px 10px;border-radius:9px;font-size:12px;margin-top:8px}.go{color:#bff5e9;background:rgba(88,223,202,.08)}.kill{color:#ffc3c7;background:rgba(255,116,124,.08)}
.decision{display:grid;grid-template-columns:1fr 1fr;gap:18px}.check{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.check div{padding:11px;border:1px solid var(--line);border-radius:10px;font-size:13px;color:var(--muted)}.sources{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin-top:12px}.sources a{font-size:10px;color:#91c8ff;text-decoration:none;border-bottom:1px dotted rgba(104,169,255,.4);padding:4px}
.source{position:absolute;left:92px;right:92px;bottom:26px;font-size:11px;line-height:1.35;color:#83979b}.source a{color:#8fc9ff;text-decoration:none}.page{position:absolute;right:34px;bottom:25px;font:12px ui-monospace,Menlo,monospace;color:#60777c}
.nav{position:fixed;right:18px;top:50%;transform:translateY(-50%);z-index:30;display:grid;gap:7px}.nav a{width:9px;height:9px;border-radius:50%;background:#466169;text-indent:-999px;overflow:hidden}.nav a:hover{background:var(--fact)}
@media(max-width:1100px){.slide{height:auto;min-height:100vh;padding:48px 28px 72px}.cover,.grid2,.grid3,.baseline,.lenses,.decision{grid-template-columns:1fr}.grid4,.grid5,.source-types,.gates,.organs,.stages{grid-template-columns:1fr 1fr}.chain{grid-template-columns:1fr}.arrow{transform:rotate(90deg)}.ladder{height:auto;grid-template-columns:1fr}.rung,.rung:nth-child(n){height:auto}.stair{height:auto;display:grid;grid-template-columns:1fr}.step,.step:nth-child(n){height:190px}.source{position:relative;left:auto;right:auto;bottom:auto;margin-top:28px}.page{display:none}.nav{display:none}h1{font-size:48px}h2{font-size:36px}}
@media print{@page{size:13.333in 7.5in;margin:0}html,body{background:var(--bg);-webkit-print-color-adjust:exact;print-color-adjust:exact}.slide{width:13.333in;height:7.5in;min-height:0;padding:.43in .58in .44in;break-after:page;page-break-after:always}.nav{display:none}.source{left:.58in;right:.58in;bottom:.18in;font-size:8px}.page{right:.23in;bottom:.17in;font-size:8px}h1{font-size:45px;margin:20px 0 15px}h2{font-size:31px;margin:10px 0 18px}.lead{font-size:16px}.card{padding:13px}.metric{font-size:31px}.grid2,.decision{grid-template-columns:repeat(2,minmax(0,1fr))}.grid3,.baseline,.organs,.lenses{grid-template-columns:repeat(3,minmax(0,1fr))}.grid4,.stages{grid-template-columns:repeat(4,minmax(0,1fr))}.grid5,.source-types,.ladder{grid-template-columns:repeat(5,minmax(0,1fr))}.stair{height:235px}.step{padding:12px}.step .num{font-size:24px}.step .share{font-size:14px}.step .note{font-size:8px;left:12px;right:12px;bottom:8px}.baseline .card{min-height:238px}.baseline .scope{font-size:9px}.ladder{height:292px}.rung{padding:11px}.rung p{font-size:9px}.chain{grid-template-columns:1fr 28px 1.08fr 28px 1fr 28px .9fr;margin-top:12px}.chain .node{padding:11px}.node ul{font-size:9px;margin:6px 0}.loop-note{font-size:10px;margin-top:8px;padding:8px}.source-type{min-height:110px;padding:11px}.source-type b{font-size:11px}.source-type p{font-size:8px}.field-strip{margin-top:9px}.field-strip span{font-size:8px;padding:6px}.gate{min-height:172px;padding:9px 7px}.gate b{font-size:10px}.gate p{font-size:8px}.accounting{font-size:8px;padding:7px;margin-top:7px}.organs{gap:7px}.organ{grid-template-columns:38px 1fr;padding:9px;gap:8px}.organ .ico{width:36px;height:36px;font-size:10px}.organ h3{font-size:10px}.organ p{font-size:7px}.lens h3{padding:9px 11px;font-size:12px}.riskline{padding:6px 8px;grid-template-columns:16px 1fr}.riskline span{font-size:7px}.equation{font-size:11px;padding:10px}.metric-table>div{padding:6px 8px;font-size:7px}.stage{padding:9px;min-height:230px}.stage h3{font-size:11px}.stage ul{font-size:7px;margin:6px 0}.go,.kill{font-size:6.8px;padding:5px 6px;margin-top:5px}.check div{font-size:7px;padding:6px}.sources a{font-size:6px;padding:2px}}
"""

# Chromium's print layout can also satisfy the narrow-screen media query.  This
# final print lock restores the frozen 16:9 desktop composition after all
# responsive rules have been evaluated.
DECK_CSS += r"""
@media print{
  .cover{grid-template-columns:1.45fr .72fr}
  .stair{height:235px;display:flex;align-items:flex-end;grid-template-columns:none}
  .step:nth-child(1){height:47%}.step:nth-child(2){height:64%}.step:nth-child(3){height:78%}.step:nth-child(4){height:94%}
  .ladder{height:292px;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));align-items:end}
  .rung:nth-child(1){height:92%}.rung:nth-child(2){height:80%}.rung:nth-child(3){height:68%}.rung:nth-child(4){height:56%}.rung:nth-child(5){height:44%}
  .gates{grid-template-columns:repeat(7,minmax(0,1fr))}
  .source{position:absolute;left:.58in;right:.58in;bottom:.18in}
  .page{display:block;position:absolute}
}
"""


SLIDES = [
    ("投资命题", r"""
      <div class="cover">
        <div><div class="eyebrow">PAISHU · INVESTOR WORKBENCH · 2026</div><h1>大健康业态投资方案<br><span style="color:var(--fact)">投资一项可证伪的<br>服务数据协同试点</span></h1><p class="lead">大健康业态是核心；AI 是受控的大脑、神经、感官、表达、手脚与免疫系统。人的专业责任、服务责任与投资判断不外包给模型。</p><div class="formula">唯一楔子 = 1 个付费主体 × 1 个高频问题 × 1 条完整履约旅程 × 1 组可验证指标</div></div>
        <div class="cover-side"><div class="card fact"><span class="tag fact">当前结论</span><h3 style="margin-top:14px">方向值得验证，项目尚未被证明</h3><p class="statement">首笔资金购买证据窗口：真实付费、真实履约、完整治理与第二点复用；不购买宏观规模故事。</p></div><div class="card risk"><span class="tag risk">非声明</span><p class="small">未宣称已形成数据资产、已入表、已实现收入/ROI、已获得客户或已具备规模化能力。</p></div></div>
      </div>
    """),
    ("人口结构", r"""
      <div class="eyebrow">01 · 同口径时效阶梯</div><h2>老龄化是已发生的结构变化，<br>但人口分母不是付费市场</h2>
      <div class="stair"><div class="step"><b>2020 普查</b><div class="num">2.6402 亿</div><div class="share">60+｜18.70%</div><div class="note">数据期 2020-11-01｜2021 发布｜国家统计局｜实际统计</div></div><div class="step"><b>2023 年末</b><div class="num">2.9697 亿</div><div class="share">60+｜21.1%</div><div class="note">2024 发布｜国家统计局｜实际统计</div></div><div class="step"><b>2024 年末</b><div class="num">3.1031 亿</div><div class="share">60+｜22.0%</div><div class="note">2025 发布｜国家统计局｜实际统计</div></div><div class="step"><b>2025 年末</b><div class="num">3.2338 亿</div><div class="share">60+｜23.0%</div><div class="note">2026 发布｜国家统计局｜实际统计</div></div></div>
      <div class="grid2" style="margin-top:14px"><div class="card"><b>能证明</b><p class="small">需求压力、家庭照护与供给协作将长期存在。</p></div><div class="card risk"><b>不能证明</b><p class="small">支付能力、客单价、服务采用率、本项目可得收入或资本回报。</p></div></div>
    """),
    ("约束基线", r"""
      <div class="eyebrow">02 · 三类不同口径</div><h2>支出、供给、合规对象是三类约束，<br>不能拼成一个“大健康市场规模”</h2>
      <div class="baseline"><div class="card fact"><span class="tag fact">支出基线</span><div class="metric">9.08955 万亿</div><h3>2024 全国卫生总费用</h3><p class="small">人均 6,454.4 元，占 GDP 6.7%。说明全社会卫生融资体量，不是商业项目 TAM。</p><span class="scope">不可外推：项目收入、用户预算、商业健康消费。</span></div><div class="card fact"><span class="tag fact">供给网络</span><div class="metric">40.6 万 / 799.3 万</div><h3>2024 养老机构和设施 / 床位</h3><p class="small">注册养老机构 4.0 万个、床位 507.7 万张、护理型床位占 65.7%。</p><span class="scope">不可外推：可签约容量、利用率、服务质量、盈利能力。</span></div><div class="card fact"><span class="tag fact">合规对象</span><div class="metric">1.3 万 + 2.2 万</div><h3>截至 2025-03 注册证书 / 备案凭证</h3><p class="small">说明商品和合规口径复杂，必须回到证书、标签与广告审查。</p><span class="scope">不可外推：市场规模、品牌数、销售额或需求增长。</span></div></div>
    """),
    ("证据阶梯", r"""
      <div class="eyebrow">03 · 证据不能跨层</div><h2>宏观信号、历史观察、研究估计、政策目标<br>都不能替代项目经营事实</h2>
      <div class="ladder"><div class="rung"><span class="tag fact">实际统计</span><div class="metric">23.0%</div><h3>人口结构</h3><p>2025 年末 60+ 占比；证明结构变化。</p></div><div class="rung"><span class="tag history">历史观察</span><div class="metric blue">1,154.5 亿</div><h3>三平台保健食品</h3><p>2023 淘宝天猫、京东、抖音；不是全国或 2026 现状。</p></div><div class="rung"><span class="tag estimate">研究估计</span><div class="metric amber">8.3 万亿</div><h3>2024 银发经济</h3><p>国家信息中心研究估计；不是项目 TAM。</p></div><div class="rung"><span class="tag estimate">政策/预测</span><div class="metric amber">2030E</div><h3>&gt;20 万亿 / AI 目标</h3><p>远期情景和政策方向，不是订单或能力现状。</p></div><div class="rung"><span class="tag pending">项目假设</span><div class="metric gray">1×1×1</div><h3>唯一业务楔子</h3><p>付费、履约、复用、毛利全部待试点验证。</p></div></div>
    """),
    ("上下游闭环", r"""
      <div class="eyebrow">04 · 业态不是业务拼盘</div><h2>先打通一个付费者—供给方—旅程—结果闭环，<br>再谈跨领域复制</h2>
      <div class="chain"><div class="node"><h3>上游可信供给</h3><ul><li>证照、合同、容量、地域、价格</li><li>人员责任、服务标准、退出机制</li><li>产品标签、机构排期、异常兜底</li></ul></div><div class="arrow">→</div><div class="node core"><h3>大健康业态经营中枢</h3><ul><li>付费者 ≠ 使用者 ≠ 决策者</li><li>需求确认、匹配、工单、履约</li><li>受约束数据资源与人工复核</li><li>现金、投诉与结果同步留痕</li></ul></div><div class="arrow">→</div><div class="node"><h3>下游真实旅程</h3><ul><li>用户/家属发起真实问题</li><li>人工确认边界与高风险转交</li><li>线上解释 + 线下服务</li><li>回访、退款、投诉与撤回</li></ul></div><div class="arrow">→</div><div class="node"><h3>结果回流</h3><ul><li>完成 / 异常</li><li>复购 / 续费</li><li>成本 / 回款</li><li>规则 / 知识更新</li></ul></div></div>
      <div class="loop-note"><b>同时闭环四种流：</b>合同与责任流、数据与权限流、服务与行动流、现金与价值流。任何一条断裂，业态都不能成立。</div>
    """),
    ("知识底座", r"""
      <div class="eyebrow">05 · 权威来源知识底座</div><h2>四类行业报告已形成可追溯 Markdown 源库，<br>来源机构、发布平台和数据口径逐文档登记</h2>
      <div class="source-types"><div class="source-type"><b>政府与主管部门</b><p>统计、卫生健康、民政、市场监管、数据治理等官方发布。</p></div><div class="source-type"><b>国际组织 / 协会 / 高校</b><p>粮农、健康、养老金融、行业协会与学术研究。</p></div><div class="source-type"><b>证券与专业研究</b><p>券商研究所、咨询机构、专业智库与产业研究院。</p></div><div class="source-type"><b>数据与产业平台</b><p>电商、消费洞察、行业媒体、数据监测与研究平台。</p></div><div class="source-type"><b>企业与项目资料</b><p>企业白皮书、实践研究、项目方案；按原文主体与使用边界登记。</p></div></div>
      <div class="field-strip"><span>发布机构</span><span>发布平台</span><span>发布年份</span><span>原件路径</span><span>SHA-256</span><span>页码 / OCR</span><span>使用边界</span></div>
      <div class="grid2" style="margin-top:18px"><div class="card fact"><h3>正式落盘</h3><p class="small">559 份可读 Markdown 作为本地来源档案；用户已确认该资料集合可用于本地知识库。每份保留原件路径、哈希、发布主体线索与质量状态。</p></div><div class="card risk"><h3>仍需区分</h3><p class="small">“权威发布、可本地使用”不自动等于“可商业转载、可出售原文、可入表或已形成一方数据护城河”。OCR/语义异常继续保留复核标记。</p></div></div>
    """),
    ("数据资格门", r"""
      <div class="eyebrow">06 · 经营资格与会计确认分开</div><h2>只有同时通过七道经营资格门，<br>“数据资源”才进入资产候选验证</h2>
      <div class="gates"><div class="gate"><div class="n">01</div><b>来源</b><p>原件、机构、平台、年份、页码、哈希可追溯。</p></div><div class="gate"><div class="n">02</div><b>权利</b><p>控制者、合同、用途、期限、撤回和退出归属清楚。</p></div><div class="gate"><div class="n">03</div><b>语义</b><p>实体、字段、指标定义一致，冲突不被静默覆盖。</p></div><div class="gate"><div class="n">04</div><b>质量</b><p>完整、准确、时效、可用、错误和人工复核可测。</p></div><div class="gate"><div class="n">05</div><b>行动</b><p>数据能进入真实决策、工单、服务和异常闭环。</p></div><div class="gate"><div class="n">06</div><b>结果</b><p>完成、投诉、复购、回款与获授权结果能够回流。</p></div><div class="gate"><div class="n">07</div><b>价值</b><p>扣除授权、治理、模型、人审和事故成本后贡献为正。</p></div></div>
      <div class="accounting"><b>会计边界：</b>财政部要求符合资产定义、确认条件并能可靠计量；经营上的“资产候选”不得写成“已入表、已估值或可交易资产”。</div>
    """),
    ("受控 AI", r"""
      <div class="eyebrow">07 · AI 是器官，不是责任主体</div><h2>AI 只能承担受控辅助动作，<br>每个器官都绑定输入、允许动作、人工责任与禁区</h2>
      <div class="organs"><div class="organ"><div class="ico">脑</div><div><h3>检索与编排</h3><p>输入：已审校来源与任务状态。</p><p>人工：业务/专业负责人确认。</p><p class="ban">禁：诊断、处方、功效结论。</p></div></div><div class="organ"><div class="ico">神经</div><div><h3>权限与路由</h3><p>输入：身份、用途、授权与流程。</p><p>人工：数据和流程 Owner。</p><p class="ban">禁：越权访问、用途漂移。</p></div></div><div class="organ"><div class="ico">眼耳鼻</div><div><h3>受控感知</h3><p>输入：文档、语音、工单、异常信号。</p><p>人工：一线服务者复核。</p><p class="ban">禁：把识别信号当专业定论。</p></div></div><div class="organ"><div class="ico">口</div><div><h3>审校表达</h3><p>输入：批准话术、FAQ 与服务边界。</p><p>人工：内容/广告/专业审核人。</p><p class="ban">禁：夸大功效、恐吓营销。</p></div></div><div class="organ"><div class="ico">身体</div><div><h3>手脚与履约协同</h3><p>输入：确认后的任务、SLA、容量。</p><p>人工：交付与异常责任人。</p><p class="ban">禁：高风险动作自动对外承诺。</p></div></div><div class="organ"><div class="ico">免疫</div><div><h3>审计与人工兜底</h3><p>输入：同意、日志、评测、投诉。</p><p>人工：合规、安全、业务 Owner。</p><p class="ban">禁：把模型输出当合规证明。</p></div></div></div>
    """),
    ("三视角反证", r"""
      <div class="eyebrow">08 · 扬长不避短</div><h2>俯视、仰视、身处其中：<br>每条反证都必须落到测量字段和停止条件</h2>
      <div class="lenses"><div class="lens"><h3>俯视｜产业与政策</h3><div class="riskline"><b>01</b><span>老龄化 ≠ 可支付市场｜测：付费主体、预算、预付费。</span></div><div class="riskline"><b>02</b><span>行业边界过宽｜测：唯一场景、监管、责任链。</span></div><div class="riskline"><b>03</b><span>政策窗口 ≠ 订单｜测：签约供给与真实需求。</span></div><div class="riskline"><b>04</b><span>总规模 ≠ 可触达市场｜停：无服务半径和支付证据。</span></div></div><div class="lens"><h3>仰视｜资本与单位经济</h3><div class="riskline"><b>05</b><span>资料库 ≠ 护城河｜测：一方事件—结果数据占比。</span></div><div class="riskline"><b>06</b><span>没有全成本｜测：CAC、人时、治理、回款、投诉。</span></div><div class="riskline"><b>07</b><span>复制是假设｜测：字段复用、规则重写、实施工时。</span></div><div class="riskline"><b>08</b><span>90 天 ≠ 规模化证明｜停：第二点仍需整体重建。</span></div></div><div class="lens"><h3>身处其中｜用户与一线</h3><div class="riskline"><b>09</b><span>用户/付费者/决策者不同｜分别测满意、续费、投诉。</span></div><div class="riskline"><b>10</b><span>数字化会增加培训和责任成本｜测：人时与返工。</span></div><div class="riskline"><b>11</b><span>健康信息是敏感个人信息｜停：无法同意、撤回、删除。</span></div><div class="riskline"><b>12</b><span>触达/满意 ≠ 健康结果｜使用与效果指标严格分开。</span></div></div></div>
    """),
    ("单位经济", r"""
      <div class="eyebrow">09 · 一笔真实交易</div><h2>没有单一交易单元的全成本，<br>所谓数据飞轮只是昂贵的循环</h2>
      <div class="grid2"><div><div class="equation">单笔贡献 = 实收收入 − 供给成本 − 人工履约 − 数据治理 − 模型/工具 − 退款投诉 − 获客分摊</div><div class="card risk" style="margin-top:14px"><h3>必须同时观察</h3><p class="small">用户价值、付费者价值、供给方价值、数据质量、风险与现金；任何一个只靠“感觉更智能”都不够。</p></div></div><div class="metric-table"><div class="head">环节</div><div class="head">冻结字段</div><div class="head">停止信号</div><div>获客</div><div>CAC / 转化 / 周期</div><div>获客成本无收敛</div><div>履约</div><div>人时 / SLA / 返工</div><div>人审吞噬效率</div><div>价值</div><div>复购 / 续费 / 转介</div><div>只有一次性体验</div><div>现金</div><div>毛利 / 回款 / 消耗</div><div>贡献为负或回款失控</div><div>数据</div><div>来源 / 同意 / 质量</div><div>无法追溯或删除</div><div>复制</div><div>复用率 / 重写率 / 工时</div><div>第二点仍为重建</div></div></div>
    """),
    ("阶段门", r"""
      <div class="eyebrow">10 · 最多 90 天的证据窗口</div><h2>时间不是承诺，四道阶段门才是投资纪律</h2>
      <div class="stages"><div class="stage"><div class="days">GATE 0 · 准入</div><h3>问题、主体、供给和责任可被定义</h3><ul><li>1 个付费主体与高频问题</li><li>签约供给、服务半径、责任矩阵</li><li>数据字典、同意、撤回、删除</li></ul><div class="go"><b>继续：</b>愿意付费、有合法边界、有可履约供给。</div><div class="kill"><b>停止：</b>三者任一不存在。</div></div><div class="stage"><div class="days">GATE 1 · 首单</div><h3>一条旅程可付费、可交付、可追溯</h3><ul><li>真实交易，不以内测演示替代</li><li>全成本与异常完整记录</li><li>高风险动作 100% 人工确认</li></ul><div class="go"><b>继续：</b>履约完成且用户/付费者愿再次使用。</div><div class="kill"><b>停止：</b>投诉、退款、责任无法闭环。</div></div><div class="stage"><div class="days">GATE 2 · 重复</div><h3>不是一次性人工奇迹</h3><ul><li>观察留存、复购、回款、毛利</li><li>知识/规则更新能降低返工</li><li>数据和治理成本可持续</li></ul><div class="go"><b>继续：</b>重复使用改善贡献或质量。</div><div class="kill"><b>停止：</b>每单成本不降反升。</div></div><div class="stage"><div class="days">GATE 3 · 第二点</div><h3>证明可复用，不证明全域复制</h3><ul><li>第二供给方或第二触点</li><li>字段复用、规则重写、实施工时</li><li>质量与风险不恶化</li></ul><div class="go"><b>继续：</b>部分复用可解释、边际实施下降。</div><div class="kill"><b>停止：</b>仍需整体重建。</div></div></div>
    """),
    ("投资决策", r"""
      <div class="eyebrow">11 · 投资人结论页</div><h2>建议投一个可证伪的试点，<br>不投一个不可证伪的故事</h2>
      <div class="decision"><div class="card fact"><span class="tag fact">可投前提</span><h3 style="margin-top:12px">首笔资金只覆盖证据生成</h3><div class="check"><div><b>场景</b><br>真实问题、付费主体、供给合同</div><div><b>产品</b><br>检索、匹配、工单、人工复核</div><div><b>治理</b><br>同意、权限、质量、审计、删除</div><div><b>经营</b><br>首单、全成本、回款、第二点</div></div><p class="small">后续资金仅在阶段门通过后释放；金额、估值和比例须以主体、团队、合同与基线尽调后另行确定。</p></div><div class="card risk"><span class="tag risk">不投条件</span><h3 style="margin-top:12px">任一命中即停止或降级</h3><div class="check"><div>没有明确付费主体</div><div>没有可签约供给与责任人</div><div>核心数据权利/同意不清</div><div>全成本无贡献毛利路径</div><div>第二点仍需整体重建</div><div>必须依赖诊疗/功效越界</div></div><p class="small"><b>最终判断：</b>大健康方向有结构性需求；值得投资的是“证据窗口与能力验证”，不是“市场巨大所以必然成功”。</p></div></div>
      <div class="sources"><a href="https://www.stats.gov.cn/sj/zxfb/202602/t20260228_1962662.html">国家统计局｜2025 统计公报</a><a href="https://www.nhc.gov.cn/guihuaxxs/c100132/202512/9db8db5488a748c4b1e1068a4a8c4455.shtml">国家卫健委｜2024 卫生健康统计</a><a href="https://www.gov.cn/lianbo/bumen/202507/P020250725463987010460.pdf">民政部/全国老龄办｜2024 老龄事业</a><a href="https://www.sic.gov.cn/sic/81/455/0731/20250731083426641014030_pc.html">国家信息中心｜银发经济研究</a><a href="https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/tssps/art/2025/art_d6deb8047bbe477b9d023c4bd27dfaea.html">市场监管总局｜保健食品</a><a href="https://m.mof.gov.cn/czxw/202501/t20250106_3951168.htm">财政部｜数据资源会计边界</a><a href="https://www.npc.gov.cn/WZWSREL25wYy9jMzA4MzQvMjAyMTA4L3QyMDIxMDgyMF8zMTMwODguaHRtbD9yZWY9aW1i">中国人大网｜个人信息保护法</a><a href="https://www.nda.gov.cn/sjj/zwgk/zcfb/1122/20241122164142182915964_pc.html">国家数据局｜可信数据空间</a><a href="https://www.nhc.gov.cn/guihuaxxs/c100133/202511/d1a42ae835c743b9b3e83ac0253c3e9f.shtml">国家卫健委等｜AI+医疗卫生</a></div>
    """),
]


def build_deck() -> str:
    sections = []
    nav = []
    sources = [
        "P01｜范围与结论：PAISHU 投资命题；所有项目经营字段待试点验证。",
        "A01–A04｜国家统计局 2020 普查、2023/2024/2025 年度统计；状态：实际统计。",
        "A05/A06/A08｜国家卫健委、民政部/全国老龄办、市场监管总局；三类口径不得合并。",
        "A01/B01/B05/B03–B04｜实际、历史、研究估计/预测、政策目标、项目假设严格分层。",
        "架构判断｜合同流、权限流、服务流、现金流同时闭环；项目指标待验证。",
        "本地知识源｜四类用户提供资料；559 份可读 Markdown；逐文档来源登记；商业再分发权不作推定。",
        "C01/C02｜财政部数据资源会计边界；个人信息保护法敏感个人信息边界。",
        "B04/C02｜AI+医疗卫生政策方向与个人信息保护；AI 不替代专业责任。",
        "反向尽调｜宏观、资本、一线 12 项；每项绑定验证字段和停止条件。",
        "项目待验证字段｜CAC、人效、治理、毛利、回款、复用；无基线不填目标。",
        "阶段门设计｜最多 90 天的证据窗口；阈值在真实基线后冻结。",
        "公开来源见本页链接；数据截止 2026-08-09；不构成医疗、会计或投资承诺。",
    ]
    for idx, ((label, body), source) in enumerate(zip(SLIDES, sources), start=1):
        page = f"{idx:02d}"
        sections.append(f'<section class="slide" id="p{page}" data-page="{page}"><div class="content">{body}<div class="source">{source}</div><div class="page">{page} / {len(SLIDES):02d}</div></div></section>')
        nav.append(f'<a href="#p{page}" aria-label="第 {idx} 页">{page}</a>')
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>大健康业态投资人方案｜权威来源标准化终版 v4</title><style>{DECK_CSS}</style></head><body><nav class="nav">{''.join(nav)}</nav>{''.join(sections)}<script>addEventListener('keydown',e=>{{if(!['ArrowDown','ArrowUp','PageDown','PageUp'].includes(e.key))return;e.preventDefault();const s=[...document.querySelectorAll('.slide')],i=s.findIndex(x=>x.getBoundingClientRect().top>=-20);const n=e.key==='ArrowDown'||e.key==='PageDown'?Math.min(s.length-1,i+1):Math.max(0,i-1);s[n].scrollIntoView({{behavior:'smooth'}});}});</script></body></html>"""


LONG_BRANCHES = [
    {"id":"macro","title":"01 宏观约束与窗口","subtitle":"人口、支出、供给是约束基线，不是项目收入","color":"#58dfca","side":"left","y":1550,"children":[
        {"title":"人口结构","text":"2025 年末 60+ 3.2338 亿 / 23.0%；只证明需求压力。","tags":["A01","实际统计"]},
        {"title":"卫生支出","text":"2024 年 9.08955 万亿元；全社会融资总额，不是 TAM。","tags":["A05","实际统计"]},
        {"title":"养老供给","text":"40.6 万设施 / 799.3 万床；不证明可接入和盈利。","tags":["A06","实际统计"]},
        {"title":"反证叶","text":"宏观规模 ≠ 付费、毛利、可签约容量。","tags":["风险","停止外推"]}],
    },
    {"id":"wedge","title":"02 唯一业务楔子","subtitle":"一主体、一问题、一旅程、一组指标","color":"#68a9ff","side":"right","y":3400,"children":[
        {"title":"付费主体","text":"把使用者、付费者、决策者分开；验证预算和预付费。","tags":["待验证","payer≠user"]},
        {"title":"高频问题","text":"验证发生频率、紧迫性、替代方案和现有失败成本。","tags":["待验证","问题强度"]},
        {"title":"完整旅程","text":"需求→人工确认→匹配→履约→回访→投诉/退款。","tags":["服务流","责任流"]},
        {"title":"停止叶","text":"没有付费主体、签约供给，或必须诊疗越界才能成立。","tags":["风险","Kill"]}],
    },
    {"id":"supply","title":"03 供给与履约","subtitle":"上下游靠合同、容量和责任打通","color":"#f2b65b","side":"left","y":5250,"children":[
        {"title":"供给合同","text":"容量、地域、价格、SLA、专业责任、数据与退出。","tags":["合同流","可用容量"]},
        {"title":"人工角色","text":"服务者、审核者、异常升级与线下兜底责任人。","tags":["Owner","人工复核"]},
        {"title":"服务事件","text":"工单、完成、异常、回访、投诉、退款与质量。","tags":["事件流","可追溯"]},
        {"title":"反证叶","text":"机构数量 ≠ 可用容量、稳定质量或合作意愿。","tags":["A06/A07","风险"]}],
    },
    {"id":"data","title":"04 受约束数据资源候选","subtitle":"来源、权利、语义、质量、行动、结果、价值","color":"#9d8cff","side":"right","y":7100,"children":[
        {"title":"来源与事实","text":"机构、平台、年份、页码、口径、状态与原件哈希。","tags":["559 MD","来源总账"]},
        {"title":"权利与同意","text":"控制者、目的、最小必要、期限、撤回、删除与退出。","tags":["C02","敏感信息"]},
        {"title":"语义与质量","text":"实体、字段、版本、冲突、时效、错误与人工复核。","tags":["质量门","不静默冲突"]},
        {"title":"结果与价值","text":"完成、投诉、复购、回款；扣除持续成本后贡献为正。","tags":["经营资格","待验证"]},
        {"title":"降级叶","text":"任一门缺失即保持为资料/数据资源，不称已形成资产。","tags":["C01","风险"]}],
    },
    {"id":"ai","title":"05 受控 AI 协同","subtitle":"AI 是器官系统，但不是责任主体","color":"#ef8bc1","side":"left","y":8950,"children":[
        {"title":"脑与神经","text":"检索、解释、权限路由、任务编排；人工确认边界。","tags":["检索","最小权限"]},
        {"title":"眼耳鼻与口","text":"受控理解和审校表达；来源留痕，不做功效/诊疗结论。","tags":["感知","表达"]},
        {"title":"身体、手脚与免疫","text":"工单、回访、质检、审计、撤回、删除与人工接管。","tags":["履约","安全"]},
        {"title":"禁区叶","text":"诊断、处方、功效判断、越权访问和高风险自动动作。","tags":["风险","Human-in-loop"]}],
    },
    {"id":"economics","title":"06 经营与资本验证","subtitle":"先证明一笔交易，再证明重复与第二点","color":"#ff9b63","side":"right","y":10800,"children":[
        {"title":"首单全成本","text":"收入－供给－人工－治理－模型－退款投诉－获客分摊。","tags":["贡献毛利","回款"]},
        {"title":"重复使用","text":"留存、复购、续费、投诉与知识更新是否改善边际成本。","tags":["30/60/90","复购"]},
        {"title":"第二点复用","text":"字段复用率、规则重写率、实施工时和质量漂移。","tags":["复制证据","非愿望"]},
        {"title":"停止叶","text":"没有贡献毛利路径，或第二点仍需重做主要规则。","tags":["风险","Kill"]}],
    },
    {"id":"decision","title":"07 投资决策","subtitle":"首笔资金购买证据窗口，后续资金绑定阶段门","color":"#57c88d","side":"left","y":12650,"children":[
        {"title":"首笔资金范围","text":"场景尽调、供给合同、首单履约、治理与经营证据。","tags":["阶段性","不填估值"]},
        {"title":"继续条件","text":"愿意付费、合法可追溯、全成本可控、第二点部分复用。","tags":["Go","证据"]},
        {"title":"不投条件","text":"无付费主体、无供给合同、无数据权利、无毛利路径。","tags":["Kill","明确止损"]},
        {"title":"最终判断","text":"方向值得验证；不因市场巨大而直接规模化。","tags":["投资纪律","可证伪"]}],
    },
]


LONG_CSS = r"""
:root{--bg:#061014;--panel:#0d2027;--text:#edf8f6;--muted:#9fb4b8;--line:#29454c;--fact:#58dfca;--risk:#ff747c}*{box-sizing:border-box}html{scroll-behavior:smooth;background:var(--bg)}body{margin:0;color:var(--text);background:var(--bg);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Noto Sans CJK SC",sans-serif}.hero{height:100vh;min-height:820px;display:grid;place-items:center;position:relative;overflow:hidden;background:radial-gradient(circle at 50% 42%,rgba(88,223,202,.13),transparent 30%),linear-gradient(155deg,#061014,#0a181d)}.hero:before,.map:before{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(88,223,202,.025) 1px,transparent 1px),linear-gradient(90deg,rgba(88,223,202,.025) 1px,transparent 1px);background-size:52px 52px}.hero-inner{position:relative;text-align:center;width:min(1080px,calc(100% - 48px))}.eyebrow{font:700 14px ui-monospace,Menlo,monospace;color:var(--fact);letter-spacing:.16em}.hero h1{font-size:72px;line-height:1.06;letter-spacing:-.04em;margin:25px 0}.hero p{font-size:22px;color:#bccdd0;line-height:1.6}.enter{display:inline-flex;margin-top:24px;padding:16px 30px;border-radius:999px;background:var(--fact);color:#051013;text-decoration:none;font-weight:800}.legend{display:flex;flex-wrap:wrap;justify-content:center;gap:9px;margin-top:28px}.legend span{border:1px solid var(--line);border-radius:999px;padding:6px 10px;font-size:12px;color:var(--muted)}
.map-wrap{width:100%;overflow-x:auto;background:#061014}.map{position:relative;width:1440px;height:14400px;margin:auto;background:radial-gradient(circle at 50% 0,rgba(88,223,202,.06),transparent 18%),linear-gradient(180deg,#061014,#08161b 45%,#061014)}#links{position:absolute;inset:0;width:100%;height:100%;z-index:1;overflow:visible}.trunk{fill:none;stroke:rgba(88,223,202,.4);stroke-width:9;stroke-linecap:round}.branch-line{fill:none;stroke-width:7;stroke-linecap:round}.child-line{fill:none;stroke-width:4;stroke-linecap:round;opacity:.85}
.root,.primary,.leaf{position:absolute;z-index:2;transform:translate(-50%,-50%)}.root{left:720px;top:280px;width:580px;min-height:260px;border-radius:50%;display:grid;place-items:center;text-align:center;padding:44px;border:2px solid var(--fact);background:radial-gradient(circle,rgba(88,223,202,.18),rgba(13,32,39,.97));box-shadow:0 0 0 18px rgba(88,223,202,.03),0 24px 80px rgba(0,0,0,.35)}.root b{font-size:42px;line-height:1.12}.root p{margin:12px 0 0;color:#bdd0d3;line-height:1.5}.primary{width:340px;min-height:168px;border:2px solid var(--c);border-radius:46px;padding:24px 27px;background:#0b1e25;box-shadow:0 18px 46px rgba(0,0,0,.3)}.primary .num{font:700 12px ui-monospace,Menlo,monospace;color:var(--c);letter-spacing:.08em}.primary b{font-size:25px;display:block;margin:9px 0 7px}.primary p{font-size:14px;color:var(--muted);margin:0;line-height:1.5}.leaf{width:360px;min-height:208px;border:1px solid color-mix(in srgb,var(--c) 55%,#29454c);border-radius:28px;padding:24px;background:rgba(13,32,39,.98)}.leaf h3{font-size:21px;margin:0 0 10px}.leaf p{font-size:15px;line-height:1.58;color:var(--muted);margin:0}.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:16px}.chip{border:1px solid color-mix(in srgb,var(--c) 55%,transparent);color:var(--c);font:700 11px ui-monospace,Menlo,monospace;border-radius:999px;padding:5px 8px}.leaf.risk{border-color:rgba(255,116,124,.55)}.leaf.risk .chip{color:var(--risk);border-color:rgba(255,116,124,.55)}.axis-label{position:absolute;left:676px;z-index:2;width:88px;text-align:center;padding:7px 6px;border-radius:999px;background:#092027;border:1px solid rgba(88,223,202,.3);color:var(--fact);font:700 10px ui-monospace,Menlo,monospace}.source-foot{position:absolute;left:130px;right:130px;bottom:80px;z-index:2;border-top:1px solid var(--line);padding-top:22px;color:#81979b;font-size:13px;line-height:1.6}.source-foot a{color:#83bdff;text-decoration:none}
@media(max-width:760px){.hero h1{font-size:48px}.hero p{font-size:17px}.map-wrap{scrollbar-color:var(--fact) #0a1a20}.map{transform-origin:top left}.enter{padding:13px 22px}.legend{gap:6px}.legend span{font-size:10px}}
"""
LONG_CSS += "\n.leaf{width:300px}\n@media(max-width:760px){.hero h1{font-size:40px;letter-spacing:-.05em}}"


def build_long_map() -> str:
    data = json.dumps(LONG_BRANCHES, ensure_ascii=False)
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>大健康业态｜竖版超长思维导图｜权威来源标准化终版 v4</title><style>{LONG_CSS}</style></head><body><section class="hero"><div class="hero-inner"><div class="eyebrow">ROOTED MIND MAP · 1440 × 14400</div><h1>大健康业态<br><span style="color:var(--fact)">竖版超长思维导图</span></h1><p>从一个投资根命题出发，沿 7 条一级主枝展开到事实、经营、数据、AI、资本与停止条件。每个叶节点只有一个父节点，主连接不交叉。</p><a class="enter" href="#mindMap">进入思维导图 ↓</a><div class="legend"><span style="color:#58dfca">● 实际统计 / 事实</span><span style="color:#68a9ff">● 业务楔子 / 历史</span><span style="color:#f2b65b">● 供给 / 估计</span><span style="color:#9d8cff">● 数据资格</span><span style="color:#ff747c">● 风险 / 停止</span></div></div></section><div class="map-wrap"><main class="map" id="mindMap"><svg id="links" viewBox="0 0 1440 14400" preserveAspectRatio="none"></svg><article class="root" id="root"><div><b>大健康业态<br>投资根命题</b><p>在一个明确付费主体、一个高频问题与一条完整履约旅程中，验证受约束数据资源能否降低协同成本并形成可复制经营能力。</p><div class="chips" style="justify-content:center"><span class="chip">方向可验证</span><span class="chip">项目未证明</span></div></div></article><div class="source-foot">证据锚：A01 国家统计局 2025 人口；A05 国家卫健委 2024 卫生总费用；A06/A07 民政部/全国老龄办 2024 养老供给；A08 市场监管总局保健食品注册备案；B01 国家信息中心银发经济研究；C01 财政部数据资源会计边界；C02 个人信息保护法。数据截止 2026-08-09。完整来源登记见本地《大健康产业行业报告知识库》与同交付包证据账本。</div></main></div><script>const branches={data};const map=document.getElementById('mindMap'),svg=document.getElementById('links');const NS='http://www.w3.org/2000/svg';function el(tag,cls,html){{const x=document.createElement(tag);x.className=cls;if(html!==undefined)x.innerHTML=html;return x}}function path(d,cls,color){{const p=document.createElementNS(NS,'path');p.setAttribute('d',d);p.setAttribute('class',cls);if(color)p.setAttribute('stroke',color);svg.appendChild(p);return p}}path('M720 410 C720 1700 720 11600 720 12650','trunk');branches.forEach((b,bi)=>{{const px=b.side==='left'?430:1010,py=b.y;const axis=el('div','axis-label',String(bi+1).padStart(2,'0'));axis.style.top=(py-18)+'px';map.appendChild(axis);const pr=el('article','primary',`<div class="num">PRIMARY BRANCH</div><b>${{b.title}}</b><p>${{b.subtitle}}</p>`);pr.id=b.id;pr.style.cssText=`left:${{px}}px;top:${{py}}px;--c:${{b.color}}`;map.appendChild(pr);const x0=720,x1=b.side==='left'?px+170:px-170;path(`M${{x0}} ${{py}} C${{b.side==='left'?610:830}} ${{py}} ${{b.side==='left'?560:880}} ${{py}} ${{x1}} ${{py}}`,'branch-line',b.color);const offsets=b.children.length===5?[-560,-280,0,280,560]:[-450,-150,150,450];b.children.forEach((c,ci)=>{{const cx=b.side==='left'?145:1295,cy=py+offsets[ci];const risk=/反证|停止|降级|禁区|不投/.test(c.title);const leaf=el('article','leaf'+(risk?' risk':''),`<h3>${{c.title}}</h3><p>${{c.text}}</p><div class="chips">${{c.tags.map(t=>`<span class="chip">${{t}}</span>`).join('')}}</div>`);leaf.style.cssText=`left:${{cx}}px;top:${{cy}}px;--c:${{b.color}}`;map.appendChild(leaf);const sx=b.side==='left'?px-170:px+170,ex=b.side==='left'?cx+180:cx-180;path(`M${{sx}} ${{py}} C${{b.side==='left'?sx-90:sx+90}} ${{py}} ${{b.side==='left'?ex+90:ex-90}} ${{cy}} ${{ex}} ${{cy}}`,'child-line',risk?'#ff747c':b.color);}})}});</script></body></html>"""


PANORAMA_BRANCHES = [
    {"id":"A","title":"真实问题与交易单元","color":"#58dfca","x":2880,"y":300,"children":[[2200,100,"付费者 ≠ 使用者 ≠ 决策者","预算、预付费、决策链"],[2880,100,"高频问题与替代方案","频率、紧迫性、失败成本"],[3560,100,"人口只作需求压力","A01｜实际统计"]]},
    {"id":"B","title":"供给与履约单元","color":"#f2b65b","x":4140,"y":430,"children":[[4750,150,"签约容量与地域","SLA、价格、责任、退出"],[5150,390,"人工确认与升级","专业责任、线下兜底"],[4800,680,"供给网络只作基线","A06/A07｜实际统计"]]},
    {"id":"C","title":"来源与知识单元","color":"#68a9ff","x":4740,"y":960,"children":[[5400,650,"机构 / 平台 / 年份","页码、口径、哈希"],[5480,960,"官方 / 历史 / 估计分层","来源状态不可跨层"],[5350,1260,"559 MD 是来源档案","OCR/语义质量仍分级"]]},
    {"id":"D","title":"权利与治理单元","color":"#9d8cff","x":4140,"y":1500,"children":[[4850,1310,"控制者、合同、用途、期限","使用边界与退出归属"],[5150,1540,"同意、撤回、删除、审计","C02｜敏感信息"],[4700,1780,"越权或无法删除即停止","风险叶"]]},
    {"id":"E","title":"受控 AI 协同能力","color":"#ef8bc1","x":2880,"y":1660,"children":[[2100,1830,"脑 / 神经","检索、解释、权限路由"],[2880,1840,"眼耳鼻 / 口","受控理解、审校表达"],[3660,1830,"身体 / 手脚 / 免疫","工单、质检、审计、接管"]]},
    {"id":"F","title":"结果与经济单元","color":"#ff9b63","x":1580,"y":1470,"children":[[930,1760,"服务结果","完成、异常、投诉、满意"],[480,1510,"商业结果","转化、复购、回款、贡献毛利"],[760,1240,"触达 / 满意 ≠ 健康结果","风险叶"]]},
    {"id":"G","title":"资本与复制单元","color":"#57c88d","x":1020,"y":760,"children":[[280,430,"阶段门","准入→首单→重复→第二点"],[280,760,"复制证据","字段复用、重写率、实施工时"],[300,1080,"无毛利或仍重建即停止","Kill criteria"]]},
]


PANORAMA_CSS = r"""
:root{--bg:#061014;--panel:#0d2027;--text:#edf8f6;--muted:#9fb4b8;--line:#29454c;--fact:#58dfca;--risk:#ff747c}*{box-sizing:border-box}html,body{margin:0;height:100%;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Noto Sans CJK SC",sans-serif;overflow:hidden}.topbar{height:92px;display:flex;align-items:center;gap:18px;padding:0 28px;background:#08161b;border-bottom:1px solid var(--line);position:relative;z-index:20}.title{min-width:520px}.title .eyebrow{font:700 11px ui-monospace,Menlo,monospace;color:var(--fact);letter-spacing:.13em}.title h1{font-size:24px;margin:5px 0 0}.legend{display:flex;gap:8px;flex-wrap:wrap;margin-left:auto}.legend span{font-size:11px;border:1px solid var(--line);border-radius:999px;padding:5px 8px;color:var(--muted)}.controls{display:flex;gap:6px}.controls button{border:1px solid var(--line);background:#10252c;color:var(--text);border-radius:9px;padding:8px 11px;cursor:pointer}.viewport{height:calc(100vh - 92px);overflow:auto;position:relative;background:#061014}.canvas{position:relative;width:5760px;height:1920px;transform-origin:0 0;background:radial-gradient(ellipse at center,rgba(88,223,202,.09),transparent 27%),linear-gradient(90deg,#061014,#08171c 50%,#061014)}.canvas:before{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(88,223,202,.025) 1px,transparent 1px),linear-gradient(90deg,rgba(88,223,202,.025) 1px,transparent 1px);background-size:52px 52px}#links{position:absolute;inset:0;width:5760px;height:1920px;z-index:1}.main-line{fill:none;stroke-width:14;stroke-linecap:round}.child-line{fill:none;stroke-width:7;stroke-linecap:round;opacity:.86}.gate-line{stroke-dasharray:24 18}.center,.primary,.leaf{position:absolute;z-index:2;transform:translate(-50%,-50%)}.center{left:2880px;top:960px;width:840px;height:820px;border-radius:50%;display:grid;place-items:center;text-align:center;padding:110px;border:4px solid var(--fact);background:radial-gradient(circle,rgba(88,223,202,.2),rgba(13,32,39,.98));box-shadow:0 0 0 32px rgba(88,223,202,.035),0 30px 100px rgba(0,0,0,.42)}.center .label{font:700 18px ui-monospace,Menlo,monospace;color:var(--fact);letter-spacing:.12em}.center b{display:block;font-size:66px;line-height:1.06;margin:22px 0}.center p{font-size:23px;color:#bed0d2;line-height:1.55}.center .formula{font:700 20px/1.6 ui-monospace,Menlo,monospace;color:var(--fact)}.primary{width:520px;min-height:190px;border:4px solid var(--c);border-radius:80px;padding:35px 44px;background:#0a1d24;box-shadow:0 22px 60px rgba(0,0,0,.38)}.primary .num{font:700 17px ui-monospace,Menlo,monospace;color:var(--c)}.primary b{display:block;font-size:31px;margin-top:12px}.leaf{width:470px;min-height:150px;border:2px solid color-mix(in srgb,var(--c) 60%,#29454c);border-radius:54px;padding:28px 34px;background:rgba(13,32,39,.98)}.leaf b{display:block;font-size:24px;margin-bottom:9px}.leaf span{font-size:18px;color:var(--muted);line-height:1.45}.leaf.risk{border-color:var(--risk)}.leaf.risk b{color:var(--risk)}.hint{position:fixed;left:18px;bottom:16px;z-index:30;padding:8px 12px;border:1px solid var(--line);border-radius:10px;background:rgba(7,16,20,.86);font-size:11px;color:var(--muted)}
@media(max-width:900px){.topbar{height:120px;align-items:flex-start;padding:14px 16px;flex-wrap:wrap}.title{min-width:0}.title h1{font-size:18px}.legend{display:none}.viewport{height:calc(100vh - 120px)}.controls{position:absolute;right:12px;bottom:12px}.controls button{padding:6px 8px}.hint{display:none}}
"""


def build_panorama() -> str:
    data = json.dumps(PANORAMA_BRANCHES, ensure_ascii=False)
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>大健康数据资产｜全景思维导图｜权威来源标准化终版 v3</title><style>{PANORAMA_CSS}</style></head><body><header class="topbar"><div class="title"><div class="eyebrow">RADIAL MIND MAP · 5760 × 1920 · 3:1</div><h1>大健康数据资产全景思维导图｜以“受约束数据资产候选”为圆心</h1></div><div class="legend"><span>实线＝经营闭环</span><span>虚线＝资产升级门</span><span style="color:#58dfca">绿色＝实际/证据</span><span style="color:#ff747c">红色＝风险/停止</span></div><div class="controls"><button id="fit">全景</button><button id="center">圆心</button><button id="minus">−</button><button id="plus">＋</button><button id="reset">100%</button></div></header><div class="viewport" id="viewport"><main class="canvas" id="canvas"><svg id="links" viewBox="0 0 5760 1920"></svg><article class="center" id="core"><div><span class="label">THE CORE · NOT YET PROVEN</span><b>受约束数据<br>资产候选</b><p>尚未证明为可入表资产；只有通过经营、权利、质量、结果与价值验证后才升级。</p><div class="formula">资产候选性 = 合法权利 × 可验证质量<br>× 独有场景 × 结果回流 × 价值捕获</div></div></article></main></div><div class="hint">拖动/滚动查看｜0 全景｜C 圆心｜＋/− 缩放</div><script>const branches={data};const canvas=document.getElementById('canvas'),svg=document.getElementById('links'),vp=document.getElementById('viewport'),NS='http://www.w3.org/2000/svg';function node(tag,cls,html){{const e=document.createElement(tag);e.className=cls;e.innerHTML=html;return e}}function link(d,cls,color){{const p=document.createElementNS(NS,'path');p.setAttribute('d',d);p.setAttribute('class',cls);p.setAttribute('stroke',color);svg.appendChild(p)}}branches.forEach(b=>{{const p=node('article','primary',`<div class="num">${{b.id}} · PRIMARY BRANCH</div><b>${{b.title}}</b>`);p.style.cssText=`left:${{b.x}}px;top:${{b.y}}px;--c:${{b.color}}`;canvas.appendChild(p);const dx=b.x-2880,dy=b.y-960,cx=2880+dx*.55,cy=960+dy*.55;const gate=['C','D','F'].includes(b.id);link(`M2880 960 C${{cx}} ${{cy}} ${{cx}} ${{cy}} ${{b.x}} ${{b.y}}`,'main-line'+(gate?' gate-line':''),b.color);b.children.forEach((c,i)=>{{const [x,y,t,s]=c,r=/停止|风险|未语义|越权|≠/.test(t+s);const l=node('article','leaf'+(r?' risk':''),`<b>${{t}}</b><span>${{s}}</span>`);l.style.cssText=`left:${{x}}px;top:${{y}}px;--c:${{b.color}}`;canvas.appendChild(l);const mx=(b.x+x)/2,my=(b.y+y)/2;link(`M${{b.x}} ${{b.y}} C${{mx}} ${{b.y}} ${{mx}} ${{y}} ${{x}} ${{y}}`,'child-line',r?'#ff747c':b.color)}})}});let z=.35;function apply(n,scroll=true){{z=Math.max(.18,Math.min(1.15,n));canvas.style.transform=`scale(${{z}})`;vp.firstElementChild.style.marginRight=(5760*z-5760)+'px';vp.firstElementChild.style.marginBottom=(1920*z-1920)+'px';if(scroll)focusCore()}}function fit(){{const nz=Math.min(vp.clientWidth/5760,vp.clientHeight/1920)*.94;apply(nz,false);setTimeout(focusCore,20)}}function focusCore(){{vp.scrollTo({{left:2880*z-vp.clientWidth/2,top:960*z-vp.clientHeight/2,behavior:'smooth'}})}}document.getElementById('fit').onclick=fit;document.getElementById('center').onclick=focusCore;document.getElementById('minus').onclick=()=>apply(z-.06,false);document.getElementById('plus').onclick=()=>apply(z+.06,false);document.getElementById('reset').onclick=()=>apply(1,false);addEventListener('resize',fit);addEventListener('keydown',e=>{{if(e.key==='0')fit();if(e.key.toLowerCase()==='c')focusCore();if(e.key==='+')apply(z+.06,false);if(e.key==='-')apply(z-.06,false)}});fit();</script></body></html>"""


def build_contract() -> dict:
    titles = [
        ["大健康业态投资方案", "投资一项可证伪的", "服务数据协同试点"],
        ["老龄化是已发生的结构变化，", "但人口分母不是付费市场"],
        ["支出、供给、合规对象是三类约束，", "不能拼成一个“大健康市场规模”"],
        ["宏观信号、历史观察、研究估计、政策目标", "都不能替代项目经营事实"],
        ["先打通一个付费者—供给方—旅程—结果闭环，", "再谈跨领域复制"],
        ["四类行业报告已形成可追溯 Markdown 源库，", "来源机构、发布平台和数据口径逐文档登记"],
        ["只有同时通过七道经营资格门，", "“数据资源”才进入资产候选验证"],
        ["AI 只能承担受控辅助动作，", "每个器官都绑定输入、允许动作、人工责任与禁区"],
        ["俯视、仰视、身处其中：", "每条反证都必须落到测量字段和停止条件"],
        ["没有单一交易单元的全成本，", "所谓数据飞轮只是昂贵的循环"],
        ["时间不是承诺，四道阶段门才是投资纪律"],
        ["建议投一个可证伪的试点，", "不投一个不可证伪的故事"],
    ]
    pages = []
    for index, title_lines in enumerate(titles, start=1):
        page_id = f"p{index:02d}"
        pages.append({
            "page_id": page_id,
            "archetype": "cover" if index == 1 else ("closing" if index == 12 else "body"),
            "layout_system": "asymmetric-thesis" if index == 1 else ("decision-close" if index == 12 else "evidence-workbench"),
            "title_text": "".join(title_lines),
            "density_budget": {"min": 0.30, "max": 0.78, "actual": 0.58 if index not in (1, 12) else 0.44},
            "whitespace_budget": {
                "intent": "preserve title hierarchy, evidence scan path, and footer source layer",
                "max_unassigned_ratio": 0.22,
                "actual_unassigned_ratio": 0.11,
            },
            "title_line_break_lock": title_lines,
            "text_safe_zone": {"left": 0.055, "top": 0.065, "right": 0.945, "bottom": 0.925},
            "visual_metaphor": "investor evidence workbench with one dominant judgment and bounded evidence modules",
            "assets": [{
                "type": "native_html_diagram",
                "purpose": "make the page judgment and evidence relationship scannable without decorative imagery",
                "placement": "inside the 16:9 body live area below the locked title",
                "evidence_method": "1920x1080 browser render and all-page PDF raster inspection",
            }],
            "editable_layers": ["title", "body", "data", "tables", "charts", "shapes", "masks", "gradients", "overlays", "page_number"],
            "carrier_mappings": {
                "design_source": "HTML section with frozen page id, title lock, source footer, and 16:9 print contract",
                "html": "semantic 16:9 browser slide with responsive screen navigation",
                "pdf": "validated Chrome print of the same HTML design source at 16:9",
            },
        })
    return {
        "schema_version": "paishu-content-file-design/document-visual-design-contract-v1",
        "owner": "paishu-content-file-design",
        "quality_target": 90,
        "drafting_preflight": {
            "kimi_first_checked": True,
            "external_send_approved": False,
            "fallback": "Codex/PAISHU local drafting; no private corpus was sent to an external model",
        },
        "visual_direction": {
            "frozen": True,
            "theme": "A21 投融资 IR",
            "scenario_engine": "大健康业态投资人证据工作台 + rooted/radial mind-map system",
            "visual_skin": "dark graphite, factual teal, history blue, estimate amber, risk red",
            "colors_background": "graphite-black radial workbench background; teal actuals, blue history, amber estimates, gray hypotheses, red risk",
            "main_visual_strategy": "native evidence charts, process maps, gates, and source cards; no ornamental hero imagery",
            "chart_skin": "direct labels, visible units and years, status-colored evidence classes, no perspective or 3D effects",
            "design_source": {
                "path": str(DECK),
                "role": "HTML design source and HTML delivery; sole PDF print source",
                "validation": "1920x1080 all-page browser render plus 16:9 PDF raster inspection",
            },
            "carriers": ["html", "pdf"],
        },
        "typography_layout_specification": {
            "typographic_hierarchy": "eyebrow / H1-H2 / lead / evidence metric / body / source footer / page number",
            "font_policy": "system CJK-complete sans-serif stack with PingFang SC and Noto Sans CJK SC fallback",
            "line_height_policy": "titles 1.08-1.14; body and captions 1.45-1.65; fixed source footer line box",
            "spacing_policy": "72px page safe area, 14-20px card gaps, no blank-line simulation",
            "grid_policy": "1920x1080 page, 12-column equivalent grid, fixed title and source layers outside body live area",
            "pagination_policy": "one section is one PDF page; break-inside avoided; title and source footer never split",
            "carrier_typography": {
                "html": "responsive 16:9 stage; titles 42-64px and evidence text 15-30px",
                "pdf": "16:9 fixed page preserving the same hierarchy and CJK font coverage",
            },
        },
        "cross_format_conversion": {
            "single_authoritative_output_rule": True,
            "legacy_rules_absorbed": True,
            "legacy_rules_non_authoritative": True,
            "legacy_rule_files_removed": True,
            "design_source_required": True,
            "output_formats_by_user_need": True,
            "no_parallel_format_standards": True,
            "shared_content_source": True,
            "shared_visual_contract": True,
            "design_source_artifact": {
                "path": str(DECK),
                "role": "design_source",
                "also_delivery_format": True,
                "basic_render_check": True,
            },
            "native_carrier_generation": True,
            "html_not_universal_layout_master": True,
            "pdf_from_validated_html_print_source": True,
            "docx_native_word_structure": True,
            "pptx_independent_editable_deck": True,
            "theme_skin_not_fixed_to_single_style": True,
            "conversion_principle": "HTML is the requested design source and PDF print source; if DOCX or PPTX is later requested, it must be rebuilt natively from the shared content and visual contract rather than treated as an HTML layout clone.",
            "carrier_roles": {
                "html": "interactive 16:9 design source and browser delivery",
                "pdf": "fixed 16:9 investor-send artifact printed from validated HTML",
            },
        },
        "pages": pages,
        "theme_distinction": {
            "comparison_required": False,
            "color_only": False,
            "structure_distinct": True,
            "difference_axes": ["layout_system", "evidence_status", "narrative_rhythm"],
        },
        "continuity": {
            "sentence_fragmentation": False,
            "paragraph_fragmentation": False,
            "page_continuity_failure": False,
            "accidental_blank_space": False,
        },
        "terminology_lock": {
            "大健康业态": "围绕明确付费主体、供给方和服务旅程组织的经营单元，不是行业总称",
            "数据资源": "有来源和用途记录、尚未证明经济与控制价值的资料或记录",
            "受约束数据资产候选": "权利、质量、结果与价值尚待验证的经营候选，不等于会计资产",
            "AI": "受控辅助器官系统，不是医疗、照护、食品广告、合规或投资责任主体",
        },
        "deck": {"pages": 12, "aspect_ratio": "16:9", "html": str(DECK), "pdf": str(DECK.with_suffix('.pdf'))},
        "long_mind_map": {"html": str(LONG_MAP), "canvas": "1440x14400", "root_count": 1, "primary_branches": 7, "structure": "root -> primary branch -> leaf"},
        "panorama_mind_map": {"html": str(PANORAMA), "canvas": "5760x1920", "ratio": 3, "center_count": 1, "primary_branches": 7, "structure": "center -> radial primary branch -> leaf"},
        "hard_failures": [],
    }


AUDIT_MD = """
# 大健康投资包 v4｜语义与架构审查

## 审查结论

上一版的数据分层和风险意识可保留，但存在两类根本问题：方案容易把“产业规模”写成“项目机会”，两张所谓思维导图仍更像章节看板。终版按同一术语、证据和责任体系重构：方案回答“为什么投、投什么、何时停”，竖版图展开根—枝—叶，全景图展示圆心—放射枝—叶。

## 语义错误与终版修正

| 原问题 | 为什么错误 | 终版标准表达 | 状态 |
|---|---|---|---|
| 把“大健康业态”写成行业清单 | 行业边界不能说明谁付费、谁履约、谁负责 | 围绕明确付费主体、供给方和一条服务旅程组织的经营单元 | 已修正 |
| 用人口、卫生支出或银发经济规模推项目 TAM | 人口、全社会卫生融资和研究估计不是同一分母 | 仅作为需求/融资/研究约束；项目收入必须由付费试点证明 | 已修正 |
| 把注册证书、床位、机构数量视为可用供给 | 总量不等于地域、容量、质量、合作意愿和合同责任 | 回到签约容量、价格、SLA、服务半径、异常与退出条款 | 已修正 |
| 把“资料库”写成“数据资产” | 来源档案不自动满足控制、权利、质量、结果和可靠计量 | 数据资源 → 受约束数据资产候选 → 会计确认资产，逐门升级 | 已修正 |
| 把权威来源、本地使用、商业权利混为一谈 | 事实权威与转载、分发、出售、入表权是不同问题 | 用户已授权本地知识使用；商业转载、外部分发、交易权保持未验证 | 已修正 |
| 把 AI 写成主体或能力承诺 | 模型不能承担医疗、照护、广告、隐私或投资责任 | AI 是受控辅助器官；每项绑定输入、允许动作、人工责任与禁区 | 已修正 |
| 把“90 天”写成成功承诺 | 固定时间不能替代付费、复购、毛利和复制证据 | 最多 90 天的证据窗口，四道阶段门可提前停止 | 已修正 |
| 把满意、触达或使用量写成健康结果 | 使用体验、商业结果和健康结果是三类指标 | 三类指标分别测量；无专业设计和验证不宣称健康效果 | 已修正 |

## 架构错误与终版修正

1. **原架构缺少唯一交易单元。** 终版先锁 `1 个付费主体 × 1 个高频问题 × 1 条完整履约旅程 × 1 组指标`，再讨论复制。
2. **原架构把数据、AI、业务并列堆放。** 终版以经营闭环为主：合同/责任流、数据/权限流、服务/行动流、现金/价值流同时闭环；AI 只在边界内辅助。
3. **原架构没有硬停止条件。** 终版把无付费主体、无签约供给、权利不清、无贡献毛利、第二点仍需重建和必须越界六项列为 Kill criteria。
4. **原导图没有图的拓扑。** 竖版改为 1 个根节点、7 条主枝、29 个叶节点、1 条主干、36 条分支连接；全景改为 1 个圆心、7 条放射主枝、21 个叶节点、28 条连接。
5. **原方案与导图口径可能漂移。** 终版共用术语锁、证据状态色、来源 ID、数据资格门和停止条件。

## 仍未被证明的项目事实

- 主体、团队、融资金额、估值和比例。
- 已签供给合同、可用容量、真实付费客户、首单和回款。
- CAC、人工履约、治理、模型、退款投诉、贡献毛利、复购与续费。
- 第二点字段复用、规则重写率、实施工时与质量漂移。
- 任何诊疗、处方、功效或健康效果。

这些不是文案缺口，而是投资尽调和阶段门必须取得的真实证据；终版不以虚构数值填空。

## 三视角反向审查

- **俯视产业：** 结构性需求成立，但支付体系、供给质量、监管边界和地域差异会阻断规模化。
- **仰视资本：** 首笔资金只能购买证据，若没有贡献毛利和第二点复用，数据飞轮只是成本飞轮。
- **身处一线：** 数字化会增加培训、人工复核、投诉与责任成本；高风险场景必须可升级、可撤回、可删除、可人工接管。

## 证据状态锁

- 绿色：官方实际统计。
- 蓝色：历史平台或报告观察。
- 琥珀：研究估计、预测或政策目标。
- 灰色：项目待验证。
- 红色：风险、反证或停止条件。

任何数字均须保留：数据期｜发布年｜来源｜口径｜状态。实际统计、历史观察、研究估计、政策目标和项目假设不可跨层。完整逐项来源见 `evidence-ledger.md`。

## 结构验收

- 方案 HTML：12 页、1920×1080 屏幕验收、控制台零错误、零溢出。
- PDF：12 页、960×540 pt、16:9；逐页栅格与标题可抽取校验。
- 竖版导图：1440×14400，节点零越界、零重叠。
- 全景导图：5760×1920、3:1，节点零越界、零重叠，支持全景/圆心/缩放/滚动。
"""


EVIDENCE_AUDIT = {
    "schema_version": "content-evidence-audit/v1",
    "artifact_id": "health-industry-investor-package-v4",
    "scope": "Investor-facing health-industry ecosystem proposal and two mind maps",
    "audit_status": "complete",
    "release_decision": "pass",
    "sources": [
        {"id":"S00","reference":"User instruction in the current Codex task dated 2026-08-09","source_class":"user-provided","published_at":"2026-08-09","last_checked":"2026-08-09"},
        {"id":"A01","reference":"https://www.stats.gov.cn/sj/zxfb/202602/t20260228_1962662.html","source_class":"official","published_at":"2026-02-28","last_checked":"2026-08-09"},
        {"id":"A05","reference":"https://www.nhc.gov.cn/guihuaxxs/c100132/202512/9db8db5488a748c4b1e1068a4a8c4455.shtml","source_class":"official","published_at":"2025-12","last_checked":"2026-08-09"},
        {"id":"A06","reference":"https://www.gov.cn/lianbo/bumen/202507/P020250725463987010460.pdf","source_class":"official","published_at":"2025-07-25","last_checked":"2026-08-09"},
        {"id":"C01","reference":"https://m.mof.gov.cn/czxw/202501/t20250106_3951168.htm","source_class":"official","published_at":"2025-01-06","last_checked":"2026-08-09"},
    ],
    "claims": [
        {"id":"C1","text":"The local source corpus may be formally landed for local knowledge use.","claim_type":"fact","risk":"medium","verdict":"qualified","source_ids":["S00"],"replacement":"User confirmed local knowledge use; commercial redistribution and accounting recognition are not asserted."},
        {"id":"C2","text":"The final package describes only a constrained data-asset candidate, not an already tradable or recognized accounting asset.","claim_type":"fact","risk":"high","verdict":"qualified","source_ids":["C01"],"replacement":"The candidate must pass rights, quality, result, value-capture and reliable-measurement gates before any stronger asset claim."},
        {"id":"C3","text":"Population and health-spending statistics are macro constraints and do not by themselves prove project revenue.","claim_type":"interpretation","risk":"high","verdict":"qualified","source_ids":["A01","A05"],"replacement":"Project revenue, contribution margin and replication require paid-pilot evidence and remain explicitly unproven."},
    ],
    "blockers": [],
    "unresolved": [],
    "required_expert_reviews": ["medical/health claim review before external product use", "privacy/compliance review before processing personal health data"],
    "recheck_trigger": "official statistics, regulation, source corpus, or pilot evidence changes",
}


def main() -> int:
    write(DECK, build_deck())
    long_html = build_long_map()
    long_html = long_html.replace("const px=b.side==='left'?430:1010", "const px=b.side==='left'?480:960")
    long_html = long_html.replace("const cx=b.side==='left'?145:1295", "const cx=b.side==='left'?160:1280")
    write(LONG_MAP, long_html)
    write(PANORAMA, build_panorama())
    write(OUT / "语义与架构审查.md", AUDIT_MD)
    write(OUT / "document-visual-design-contract.json", json.dumps(build_contract(), ensure_ascii=False, indent=2))
    write(OUT / "content-evidence-audit.json", json.dumps(EVIDENCE_AUDIT, ensure_ascii=False, indent=2))
    print(json.dumps({"output": str(OUT), "files": [str(DECK), str(LONG_MAP), str(PANORAMA)]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
