from __future__ import annotations

import subprocess
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "deliverables"
SHOT_DIR = ROOT / "rendered-previews"
CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def profile_slug(prefix: str, html: Path) -> str:
    digest = hashlib.sha256(str(html).encode("utf-8")).hexdigest()[:12]
    return f"/private/tmp/chrome-theme-v2-{prefix}-{digest}"


def run(cmd: list[str], timeout: int = 45) -> None:
    try:
        subprocess.run(cmd, check=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        # Chrome sometimes writes the file and keeps background work alive.
        target = next((Path(arg.split("=", 1)[1]) for arg in cmd if arg.startswith("--print-to-pdf=") or arg.startswith("--screenshot=")), None)
        if target and target.exists() and target.stat().st_size > 0:
            print("timeout-after-write", target)
            return
        raise


def main() -> None:
    if not CHROME.exists():
        raise SystemExit(f"missing chrome: {CHROME}")
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    for html in sorted(OUT.glob("*文章HTML设计母版_v2.html")):
        pdf = OUT / html.name.replace("文章HTML设计母版_v2.html", "PDF打印验证_v2.pdf")
        cmd = [
            str(CHROME),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            f"--user-data-dir={profile_slug('pdf', html)}",
            "--virtual-time-budget=12000",
            "--hide-scrollbars",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf}",
            html.resolve().as_uri(),
        ]
        run(cmd, timeout=35)
        print("pdf", pdf, pdf.stat().st_size)
    for html in sorted(OUT.glob("*HTML*_v2.html")):
        png = SHOT_DIR / (html.stem + ".png")
        cmd = [
            str(CHROME),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            f"--user-data-dir={profile_slug('shot', html)}",
            "--window-size=1440,1080",
            "--hide-scrollbars",
            f"--screenshot={png}",
            html.resolve().as_uri(),
        ]
        run(cmd, timeout=35)
        print("shot", png, png.stat().st_size)


if __name__ == "__main__":
    main()
