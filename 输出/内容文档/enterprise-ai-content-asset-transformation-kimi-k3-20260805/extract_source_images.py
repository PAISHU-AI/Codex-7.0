import base64
import re
from pathlib import Path


SOURCE = Path("/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/内容成品/2026-08-05_90天陪跑暗场短剧工作台版_v2/从诊断到资产化_90天陪跑_暗场短剧工作台版_v2.html")
DEST = Path(__file__).resolve().parent / "assets" / "source-html"


def main() -> None:
    text = SOURCE.read_text(encoding="utf-8")
    matches = re.findall(r"data:image/png;base64,([A-Za-z0-9+/=]+)", text)
    DEST.mkdir(parents=True, exist_ok=True)
    for index, payload in enumerate(matches, 1):
        (DEST / f"asset-{index:02d}.png").write_bytes(base64.b64decode(payload))
    print(f"extracted={len(matches)} dest={DEST}")


if __name__ == "__main__":
    main()

