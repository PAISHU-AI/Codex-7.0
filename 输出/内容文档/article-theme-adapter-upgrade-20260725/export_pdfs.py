from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent / "deliverables"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def main() -> None:
    html_files = sorted(ROOT.glob("*HTML语义母版.html"))
    for html_path in html_files:
        pdf_path = html_path.with_name(
            html_path.stem.replace("HTML语义母版", "PDF打印验证样张") + ".pdf"
        )
        if pdf_path.exists() and pdf_path.stat().st_size > 0:
            print(f"exists {pdf_path.name} {pdf_path.stat().st_size}")
            continue
        user_data_dir = tempfile.mkdtemp(prefix="chrome-theme-adapter-")
        command = [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            f"--user-data-dir={user_data_dir}",
            "--virtual-time-budget=8000",
            "--hide-scrollbars",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            html_path.resolve().as_uri(),
        ]
        print(f"printing {html_path.name}")
        try:
            subprocess.run(command, check=True, timeout=45)
        except subprocess.TimeoutExpired:
            if pdf_path.exists() and pdf_path.stat().st_size > 0:
                print(f"timeout-after-write {pdf_path.name} {pdf_path.stat().st_size}")
                continue
            raise
    print(f"pdf_count {len(list(ROOT.glob('*PDF打印验证样张.pdf')))}")


if __name__ == "__main__":
    main()
