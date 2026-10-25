from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = Path('/Users/hinchamtsang/.codex/plugins/cache/openai-primary-runtime/presentations/26.813.12317/skills/presentations/container_tools')
sys.path.insert(0, str(TOOLS))

from render_slides import convert_to_pdf  # noqa: E402

FILES = {
    'A': 'A_内部股东长期化与资源协同决策方案_v7.0.pptx',
    'B': 'B_湛江文化中心联合共建与年度运营合作方案_v7.0.pptx',
    'C': 'C_战略出资与年度共建伙伴方案_v7.0.pptx',
}

out_dir = ROOT / 'QA' / 'pptx' / 'pdf'
out_dir.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(prefix='zj2027-pptx-pdf-') as tmp:
    for edition, name in FILES.items():
        pdf = Path(convert_to_pdf(str(ROOT / name), '', tmp, edition))
        if not pdf.is_file() or pdf.stat().st_size < 1024:
            raise RuntimeError(f'{edition}: PPTX-to-PDF conversion failed')
        target = out_dir / f'{edition}.pdf'
        shutil.copyfile(pdf, target)
        print(f'{edition}: {target} ({target.stat().st_size} bytes)')
