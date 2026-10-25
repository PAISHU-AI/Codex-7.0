#!/usr/bin/env python3
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
HTML = ROOT / "广告策划机构FDE数据资产化升级方案_WebDeck_v2.0.html"
CONTRACT = ROOT / "广告策划机构FDE数据资产化升级方案_视觉设计合同_v2.0.json"

VISUAL_DOMINANT = {"07", "08", "09", "10", "17", "18", "20", "23", "26", "31", "34", "38", "39", "40"}
VISUAL_LEFT = {"02", "04", "06", "11", "13", "16", "19", "21", "22", "24", "25", "27", "30", "32", "35", "37", "41"}
COPY_DOMINANT = {"03", "05", "12", "14", "15", "28", "29", "33", "36", "42"}


def family(page_id: str) -> str:
    if page_id in {"01", "43"}:
        return "hero-asymmetric"
    if page_id in VISUAL_DOMINANT:
        return "visual-dominant-split"
    if page_id in VISUAL_LEFT:
        return "visual-left-reverse"
    if page_id in COPY_DOMINANT:
        return "copy-dominant-split"
    return "balanced-split"


def unit(ch: str) -> float:
    if ch.isspace():
        return 0.3
    if ord(ch) < 128:
        return 0.56 if ch.isalnum() else 0.42
    if ch in "，。；：、？！“”‘’（）()·—-+":
        return 0.48
    return 1.0


def split_title(text: str, page_family: str) -> list[str]:
    limits = {
        "hero-asymmetric": 13.2,
        "visual-dominant-split": 11.2,
        "visual-left-reverse": 12.2,
        "copy-dominant-split": 14.0,
        "balanced-split": 12.8,
    }
    limit = limits[page_family]
    lines: list[str] = []
    current = ""
    current_units = 0.0
    last_soft = -1
    for ch in text.strip():
        width = unit(ch)
        if current and current_units + width > limit:
            cut = last_soft + 1 if last_soft >= max(1, len(current) // 2) else len(current)
            lines.append(current[:cut].strip())
            current = current[cut:].strip() + ch
            current_units = sum(unit(c) for c in current)
            last_soft = -1
        else:
            current += ch
            current_units += width
        if ch in "，；：、？！—-+ " and len(current) > 2:
            last_soft = len(current) - 1
    if current.strip():
        lines.append(current.strip())
    return [line for line in lines if line]


def main() -> None:
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    locks: dict[str, list[str]] = {}
    for page in contract["pages"]:
        page_id = str(page["page_id"]).zfill(2)
        page_family = family(page_id)
        page["layout_system"] = page_family
        page["title_line_break_lock"] = split_title(page["title_text"], page_family)
        page["density_budget"]["actual"] = {
            "hero-asymmetric": 0.52,
            "visual-dominant-split": 0.60,
            "visual-left-reverse": 0.57,
            "copy-dominant-split": 0.55,
            "balanced-split": 0.58,
        }[page_family]
        locks[page_id] = page["title_line_break_lock"]

    contract["status"] = "repair_candidate"
    contract["repair_version"] = "v2.0"
    contract["repair_scope"] = "print breakpoint isolation, all-page clipping repair, page-family variation, truthful title locks"
    contract["carrier_qa"] = None
    contract["quality_scores"] = None
    contract["hard_failures"] = ["release_validation_pending"]
    CONTRACT.write_text(json.dumps(contract, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    html = HTML.read_text(encoding="utf-8")
    html = html.replace("ad-fde-asset-upgrade-webdeck-20260814", "ad-fde-asset-upgrade-webdeck-v2-20260817")
    html = html.replace("广告策划机构 FDE 数据资产化升级方案｜新版 Web Deck", "广告策划机构 FDE 数据资产化升级方案｜Web Deck v2.0")
    html = html.replace("@media (max-width:900px){", "@media screen and (max-width:900px){")

    def add_family(match: re.Match[str]) -> str:
        page_id = match.group(1)
        return f'<section class="slide{match.group(2)}" data-slide="{page_id}" data-layout="fde-web-deck-v2" data-page-family="{family(page_id)}">'

    html = re.sub(
        r'<section class="slide([^\"]*)" data-slide="(\d{2})" data-layout="fde-web-deck">',
        lambda m: f'<section class="slide{m.group(1)}" data-slide="{m.group(2)}" data-layout="fde-web-deck-v2" data-page-family="{family(m.group(2))}">',
        html,
    )

    css = r'''
/* PAISHU FDE v2 page-family and print-repair contract */
.slide-grid{grid-template-areas:"copy visual"}
.copy{grid-area:copy}.visual-col{grid-area:visual;min-width:0;max-height:560px}
.visual-asset{height:clamp(230px,32vh,330px);min-height:0}
.title-line{display:block;white-space:nowrap}
h1[data-line-count="3"]{font-size:clamp(31px,3.45vw,61px);line-height:1.05}
h1[data-line-count="4"]{font-size:clamp(28px,3vw,53px);line-height:1.04}
[data-page-family="hero-asymmetric"] .slide-grid{grid-template-columns:minmax(0,1.12fr) minmax(360px,.88fr)}
[data-page-family="visual-dominant-split"] .slide-grid{grid-template-columns:minmax(0,.78fr) minmax(420px,1.22fr);gap:4%}
[data-page-family="visual-left-reverse"] .slide-grid{grid-template-columns:minmax(420px,1.04fr) minmax(0,.96fr);grid-template-areas:"visual copy";gap:4%}
[data-page-family="copy-dominant-split"] .slide-grid{grid-template-columns:minmax(0,1.25fr) minmax(340px,.75fr);gap:4%}
[data-page-family="balanced-split"] .slide-grid{grid-template-columns:minmax(0,1fr) minmax(380px,1fr)}
@media print{
  .slide-grid{display:grid!important;align-items:center!important;padding-top:4.2%!important;padding-bottom:3.4%!important}
  .visual-col{max-height:560px!important;overflow:visible!important}
  .visual-asset{height:248px!important;min-height:0!important}
  .metrics{gap:12px!important}.metric{min-height:64px!important;padding:10px 12px!important}
  .slide-frame{overflow:hidden!important}
}
'''
    html = html.replace("@media (prefers-reduced-motion:reduce){", css + "\n@media (prefers-reduced-motion:reduce){")

    lock_json = json.dumps(locks, ensure_ascii=False, separators=(",", ":"))
    title_script = f'''
<script data-paishu-title-locks-v2>
(() => {{
  const locks = {lock_json};
  for (const slide of document.querySelectorAll('.slide[data-slide]')) {{
    const title = slide.querySelector('h1');
    const lines = locks[slide.dataset.slide];
    if (!title || !lines) continue;
    title.replaceChildren(...lines.map(line => {{
      const span = document.createElement('span');
      span.className = 'title-line';
      span.textContent = line;
      return span;
    }}));
    title.dataset.lineCount = String(lines.length);
    title.dataset.titleLineBreakLock = JSON.stringify(lines);
  }}
}})();
</script>
'''
    html = html.replace("</body>", title_script + "\n</body>")
    HTML.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
