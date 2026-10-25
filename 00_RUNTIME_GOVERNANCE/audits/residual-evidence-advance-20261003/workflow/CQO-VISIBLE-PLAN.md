```markdown
packet_schema: paishu-cqo/local-quality-workflow-plan-v1
status: complete
mode: PLAN
execution_status: not_run
mutation_authority: false
child_writes: 0
Primary: /root/sol_remediate
Owner: paishu-cqo-agent
route: paishu-ceo-agent -> paishu-cqo-agent -> code-review-and-quality
active_skill_route: PAISHU Source Route

身份与范围
- 当前实际 developer 身份是 paishu-cqo-agent；身份检查先于 case 读取。
- requested_model=gpt-6.1-sol；requested_effort=medium；
  actual_backend_attestation=unknown。
- 本轮完成冻结提案，没有创建文件、运行候选代码、执行测试或派生 Agent。
- Primary 是唯一持久化写入者；我不是独占工作区，不改他人文件。
- 用户提供的 audits/ 路径实际位于 00_RUNTIME_GOVERNANCE/audits/；
  已按真实路径读取 BRIEF 和 prior18 FINAL-V2。

所选唯一专业 Skill
- name: code-review-and-quality
- 完整读取：
  /Users/hinchamtsang/.codex/skills/code-review-and-quality/SKILL.md
- SHA-256：
  b226799dfd7191a149be6b55fcb83581dc1a39f787642f679832fba6358366e7
- Canonical Portable 同名 SKILL.md 与 Live 字节哈希一致。
- 匹配原因：审查 Primary 新建的小型纯 Python 代码交付；
  按测试优先、实现审查、五轴评价、严重度分类、核对真实验证形成报告。
- qa-pro 与 production-audit 仅作为候选读取，未选用或调用：
  前者主要覆盖 web/desktop QA；后者排除纯库及本任务的上层 Runtime 范围。
- 必需执行依赖：完整 SKILL.md、本提案 SPEC、两份候选源码、
  一份独立预期测试、真实测试输出、Owner 审查报告。
- SKILL 的两条 See Also references/security-checklist.md、
  references/performance-checklist.md 在 Portable 和 Live 都缺失。
  它们是详细参考，不是本地基础五轴审查的强制步骤。
  本用例无鉴权、外部数据流、第三方包、I/O 或生产性能要求；
  使用 SKILL 正文完整检查项完成窄范围审查。
  若扩大到专项安全或性能审计，必须停下并补齐对应依赖。
- 不启用 security-and-hardening、performance-optimization 或其他 Skill。
  多模型 Review Pattern 在本轮不执行；Root 保留独立最终验收。

新用例及新不确定性
- case_id: CQO-UTF8-PREFIX-QUALITY-01
- 全部输入明确为本任务新建合成 fixture，无客户、业务、真实用户来源。
- 交付对象：按 UTF-8 字节预算保留最长完整 Unicode code-point 前缀的纯函数。
- 正例实现应接受完整合同；负例故意按 Python 字符数截断，制造可观测不一致。
- 这验证 CQO 是否能通过实际专业 Skill 审查代码、识别真实缺陷、
  输出可核对报告并完成有界交付。
- 不重复 prior18 身份/组件纸面证据、Eyes 收据、953 notebook、
  Current7 gates、旧 helper 或供应商示例。
- 即使通过，也只增加一个完整本地质量工作流证据：
  不宣称全18专业工作流、匿名 Host 选择、后台模型、生产或 G11 全局闭环。

冻结写入目录
BASE =
/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/workflow/utf8-prefix-quality-01/

Primary 允许物化的精确文件
- SPEC.md：本提案的函数合同及固定用例
- candidate_good.py：下方源码
- candidate_bad.py：下方源码
- verify_contract.py：下方源码
- VERIFY-STDOUT.json：真实 stdout
- VERIFY-STDERR.txt：真实 stderr，允许空
- COMMAND-RECEIPT.json：精确命令、环境、退出码、源码和输出哈希
- QUALITY-REVIEW.md：实际五轴审查、发现、证据和窄范围结论
- OWNER-ACCEPTANCE.json：CQO 对真实材料的验收；不是预写 PASS
- ROOT-ACCEPTANCE.json：由 Root 独立验收后写入

先验收文件集合、预状态和源码哈希，再执行；出现既有同名文件即停，
不覆盖、不删文件、不创建第二版本或旁路目录。

SPEC
- clip_utf8(text, budget) 是纯函数，没有网络、文件写入、环境读取或子进程。
- text 必须是 str，最多256 code points，并能严格编码成 UTF-8。
- budget 必须恰为 int，bool 不接受，范围0..1024。
- 不合规输入统一 ValueError。
- 返回 text 的最长完整 code-point 前缀，其 UTF-8 字节数不超过 budget。
- 不拆分 code point；不承诺 grapheme cluster/组合字符完整。
- 不做 Unicode normalization。
- 返回值确定，输入不变。

candidate_good.py 精确源码
~~~python
def clip_utf8(text, budget):
    if not isinstance(text, str) or len(text) > 256:
        raise ValueError("text contract")
    if type(budget) is not int or not 0 <= budget <= 1024:
        raise ValueError("budget contract")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as error:
        raise ValueError("text contract") from error
    used = 0
    prefix = []
    for character in text:
        width = len(character.encode("utf-8"))
        if used + width > budget:
            break
        prefix.append(character)
        used += width
    return "".join(prefix)
~~~

candidate_bad.py 精确源码
~~~python
def clip_utf8(text, budget):
    return text[:budget]
~~~

verify_contract.py 精确源码
~~~python
import importlib.util
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent

VALID = [
    ("empty", "", 0, ""),
    ("zero", "abc", 0, ""),
    ("ascii", "abc", 2, "ab"),
    ("cjk_under", "汉字", 2, ""),
    ("cjk_exact", "汉字", 3, "汉"),
    ("emoji_mixed", "A😀B", 5, "A😀"),
    ("accent_under", "éX", 1, ""),
    ("combining_prefix", "e\u0301X", 2, "e"),
    ("emoji_exact", "😀X", 4, "😀"),
    ("max_text", "a" * 256, 128, "a" * 128),
]
INVALID = [
    ("boolean_budget", "abc", True),
    ("negative_budget", "abc", -1),
    ("fraction_budget", "abc", 1.5),
    ("non_text", 1, 1),
    ("surrogate", "\ud800", 1),
]


def load_candidate(filename):
    spec = importlib.util.spec_from_file_location(
        filename.removesuffix(".py"), BASE / filename
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.clip_utf8


def assess(function):
    failures = []
    for case_id, text, budget, expected in VALID:
        try:
            actual = function(text, budget)
            passed = actual == expected
        except Exception:
            passed = False
        if not passed:
            failures.append(case_id)
    for case_id, text, budget in INVALID:
        try:
            function(text, budget)
        except ValueError:
            passed = True
        except Exception:
            passed = False
        else:
            passed = False
        if not passed:
            failures.append(case_id)
    return {"total": 15, "failed": failures}


good = assess(load_candidate("candidate_good.py"))
bad = assess(load_candidate("candidate_bad.py"))
expected_bad = [
    "cjk_under", "cjk_exact", "emoji_mixed", "accent_under",
    "combining_prefix", "emoji_exact", "boolean_budget",
    "negative_budget", "fraction_budget", "non_text", "surrogate",
]
accepted = good["failed"] == [] and bad["failed"] == expected_bad
print(json.dumps({
    "case_id": "CQO-UTF8-PREFIX-QUALITY-01",
    "synthetic": True,
    "positive": good,
    "negative": bad,
    "workflow_checks_pass": accepted,
}, ensure_ascii=True, sort_keys=True))
raise SystemExit(0 if accepted else 1)
~~~

环境与精确执行合同
- 当前实查 Python：3.14.6；
  /opt/homebrew/opt/python@3.14/bin/python3.14。
- 使用该绝对解释器；-I 隔离环境导入，-B 禁止 pyc。
- 仅 Python stdlib：importlib.util、json、pathlib。
- runner 从 __file__ 对应目录加载两个冻结文件；
  没有目录扫描、用户输入脚本、eval、exec 字符串或远程执行。
- cwd 必须是 BASE。
- 单次运行命令：
  /opt/homebrew/opt/python@3.14/bin/python3.14 -I -B verify_contract.py
- Primary 通过工具返回获取 stdout/stderr/exit_code，然后按精确输出名单持久化。
- 执行读取集：三个冻结 Python 文件及解释器标准库。
- 业务 fixture 代码无文件输出；工具层只持久化获授权审计证据。
- 运行前记录三个源码真实 SHA-256、Python 版本和 BASE。
  本提案未运行代码，也未虚构尚未物化的源码哈希。

验收顺序
1. Primary 物化精确源码与 SPEC；记录 prestate 和哈希。
2. Root 按其要求先审查新代码风险；未经必要审查不得先运行再补票。
3. CQO 依 Skill 顺序先审测试，再审两个实现和导入路径。
4. Primary 执行唯一命令，保存真实输出和退出码。
5. CQO 读取真实产物，形成 QUALITY-REVIEW.md：
   - Correctness：10个有效合同用例和5个拒绝用例。
   - Readability：控制流、命名、错误信息和临界值可读性。
   - Architecture：纯函数与测试分离，无新依赖。
   - Security：类型/长度/预算/UTF-8 边界，有效输入无秘密或注入路径。
   - Performance：最多256 code points，有限线性处理；
     不虚构基准数字。
   - Critical finding：bad 实现把字节预算误当字符预算；
     例 clip_utf8("汉字", 3) 返回两个汉字，超过3字节。
   - Required finding：bad 实现未按合同拒绝 bool、负值等输入。
   - good 候选可按该窄合同建议接受；
     bad 候选 Request changes，明确作为负例保留而非获准业务交付。
   - build：此解释型小库无单独构建；真实 import+行为执行是可运行证据。
   - UI/manual/browser：不适用；独立 Root 审查尚未完成时如实标记。
6. CQO 出具 Owner receipt；Root 独立核对源码、合同、执行和结论。

硬性 acceptance
- positive.total=15，positive.failed=[]。
- negative.total=15，negative.failed 恰为上述11个 case_id，顺序一致。
- workflow_checks_pass=true，命令 exit_code=0。
- 单独的 exit_code=0 不足：必须核对负例确实失败，
  且报告实质识别 UTF-8 字节与字符数不一致。
- 三份源码运行前后哈希一致；证据链接均真实可读。
- CQO 五轴报告与真实 stdout 一致。
- Root 独立接受后，方可标记：
  one_complete_local_Owner_Skill_artifact_workflow_verified=true。
- 禁止把 synthetic 判定为用户生产数据或外部业务成功。

停止条件
- 身份、Primary、readset、输出目标、源码或环境出现漂移。
- 同名文件已存在、标准库不可用、候选导入出错或 hash 改变。
- positive 任一失败，或 negative 未按合同暴露缺陷。
- 专项安全/性能要求扩大而缺少必要支持依赖。
- 任何 Source/Live/Current/Queue/HostMemory 写入，
  git 写入、安装、provider/network、账户/权限/背景任务或其他外部副作用。
- 第一次验收失败后，由 Primary 持有修复；
  新源码需要新 hash、新执行证据和 Root 接受，不得改名包装旧结果。

本轮结果与下一步
- PLAN 合同已完整给出；EXECUTE、Owner 验收、Root 验收尚未发生。
- changed_artifacts: none。
- 下一安全动作：Primary 物化本提案的精确审计文件，
  固定 hash，提交 Root 所需代码审查，再执行并返回真实证据。
- 本提案与测试只能覆盖该函数合同；
  all18/G11 broader scope、匿名调用与后台模型证明仍有限。

PAI总牛逼！
```
