from __future__ import annotations

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PYTHON = Path("/Users/hinchamtsang/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3")
WRAPPER = Path("/Users/hinchamtsang/.codex/skills/kimi-cli-adapter/scripts/kimi_run.py")
SKILLS_DIR = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /output/generated-skills/kimi-native-skills")

VISUAL_TYPES = "section、framework、steps、canvas、template、example、practice、review、checklist、matrix、timeline、asset、workflow、scorecard、recap"
FORBIDDEN = "路演、引流、主噱头、工程、学员、讲师、老师、Skills、工作流Skills、回流、保证增长、行业第一"


def prompt_for(module: dict) -> str:
    count = module["end"] - module["start"] + 1
    return f"""你是资深企业AI转型课程总设计师。生成《企业AI内容资产化转型｜7天方法论与实战》200页正课中的一个独立模块，必须是真正可教、可练、可产出、可验收的企业内训内容，不能写成推介或宣讲。

本次只生成第{module['start']:03d}-{module['end']:03d}页，共{count}页；day字段固定为{module['day']}；模块名称为“{module['name']}”。页码必须逐页连续，不得增减、合并或跳号。

模块重点：{module['focus']}

课程总事实：7天面对面深度共创完成关键资产搭建，之后83天通过线上辅导、协作、纠偏和验收推动真实运行。核心主线是企业IP、品牌、产品短剧化。案例品牌“咕咕”，产品是没有实体键盘的AI语音输入产品“AI语音键盘”。案例只用于方法演示，不得虚构业绩、客户结果或数据。企业诊断与解决方案设计不属于正课，只能作为已完成的输入，禁止教授诊断方法。

模块内部必须形成递进教学链，按页数合理分布：模块目标、核心框架、概念辨析、决策规则、输入清单、步骤拆解、工具模板、咕咕案例演示、个人练习、团队共创、成果评审、常见错误、纠偏方法、质量量表、阶段验收、课后行动。不要机械重复同一套标题或句式。每一页只承担一个明确教学动作。

每页对象必须包含：
- number：三位数字字符串。
- day：固定为{module['day']}。
- section：不超过10个汉字。
- title：不超过24个汉字。
- objective：不超过42个汉字，说明本页教学目的。
- content：3到5条，每条14到48个汉字，必须包含可操作信息。
- activity：练习、演示、评审页必须写清任务、输入和输出，其他页面写空字符串。
- tool：涉及模板、画布、量表时给出工具名称，否则写空字符串。
- checkpoint：一句不超过32个汉字的判断或验收标准。
- visual_type：只能从{VISUAL_TYPES}中选择。
- facilitator_note：80到150个汉字，包含带领重点、现场提问或操作提示，不能复述页面。

禁止在任何字段出现：{FORBIDDEN}。统一用“参与者”“企业团队”“带领者”“企业AI流程助手”“知识更新闭环”。

只输出严格JSON对象，不要Markdown，不要解释，格式为：
{{"module":{{"id":"{module['id']}","name":"{module['name']}","pages":[{count}个页面对象]}}}}
"""


def run_module(module: dict) -> tuple[str, int, str]:
    module_dir = ROOT / "kimi-courseware-chunks" / module["id"]
    module_dir.mkdir(parents=True, exist_ok=True)
    prompt_path = ROOT / "kimi-courseware-chunks" / f"{module['id']}.prompt.md"
    prompt_path.write_text(prompt_for(module), encoding="utf-8")
    command = [
        str(PYTHON), str(WRAPPER),
        "--skills-dir", str(SKILLS_DIR),
        "--formal-carrier", "html",
        "--prompt-file", str(prompt_path),
        "--out-dir", str(module_dir),
        "--label", f"enterprise-ai-course-{module['id']}",
        "--timeout-seconds", "420",
        "--max-attempts", "1",
        "--confirm-external-send",
    ]
    process = subprocess.run(command, text=True, capture_output=True)
    output = (process.stdout + "\n" + process.stderr).strip()
    return module["id"], process.returncode, output


def main() -> int:
    modules = json.loads((ROOT / "course_modules.json").read_text(encoding="utf-8"))
    failures = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = {pool.submit(run_module, module): module for module in modules}
        for future in as_completed(futures):
            module_id, returncode, output = future.result()
            print(f"[{module_id}] returncode={returncode}", flush=True)
            if output:
                print(output[-1200:], flush=True)
            if returncode != 0:
                failures.append(module_id)
    if failures:
        print("failed_modules=" + ",".join(failures), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

