# Review: CQO-UTF8-PREFIX-QUALITY-01

结论：candidate_good.py 在本次合成、本地、纯函数合同范围内可接受；
candidate_bad.py 必须 Request changes，仅作为故意有缺陷的验收 fixture。
Primary 的实际17项测试中，good 全部通过，bad 暴露预期13项失败。
这构成一个专业 Skill 实际审查结果，最终独立验收仍由 Root 完成。

## Owner、Skill 与实际执行

- 唯一 Primary：/root/sol_remediate。
- 实际 Owner developer 身份：paishu-cqo-agent，与原交接一致。
- 唯一专业 Skill：code-review-and-quality。
- Skill 完整正文已在 PLAN 阶段读取；本轮复核当前 Canonical 源哈希仍匹配：
  b226799dfd7191a149be6b55fcb83581dc1a39f787642f679832fba6358366e7。
- 实际执行的是 Skill 的 context、tests-first、implementation five-axis、
  severity、verification-story review；不是再次声明身份或只读入口。
- 候选代码的唯一测试执行由 Primary 完成；CQO 本轮没有重复执行。
- 阅读顺序：SPEC → verify_contract.py → good/bad → stdout/stderr/receipt
  → Root批准与精确执行计划 → 哈希及字段一致性检查。
- 我执行的额外检查仅读取文件、计算哈希、比较 JSON；
  没有加载或运行候选函数。

Skill 的两个 See Also checklist 文件在 Portable/Live 均缺失。
基础五轴检查直接依据完整正文，足够覆盖本用例。
未执行或声称完成专项安全审计、专项性能分析、多模型审查。
不存在工程修复、合并、发布或删除动作。

## Context 与测试评价

合同要求返回 UTF-8 字节数不超过预算的最长完整 code-point 前缀；
text最多256 code points、严格 UTF-8可编码；
budget为精确 int，排除bool，范围0..1024；
违规输入统一 ValueError。合同明确不保证 grapheme cluster、
Unicode normalization。

测试以固定字面输出为 oracle，没有复制 good 的算法。
10项有效输入涵盖空串、零预算、ASCII、汉字、重音字符、组合字符、
emoji混排及256字符边界；7项拒绝输入涵盖bool、负值、浮点数、
非文本、孤立surrogate、257字符、1025预算。

原先15项 PLAN 漏掉两个上界拒绝用例。
Primary 在执行前加入 oversized_text、oversized_budget；
Root批准的7183d066…计划固定的是现有17项合同。
这是执行前补齐覆盖，原先未执行计划不被重写为已执行证据。

测试的判定准确：
- 有效用例的异常与输出不一致都记为失败。
- 拒绝用例只接受 ValueError，其他异常不算正确拒绝。
- runner 同时要求 good 全通过、bad失败列表精确匹配；
  不会把“负例没有被检查”误当成功。
- load_candidate 只接受源码内固定的两个文件名。
  导入失败会使 runner 无法形成通过结果。

仍是固定例子覆盖，不是穷举Unicode或属性测试；
budget=1024有效边界没有单独动态用例。
源代码的闭区间条件对此有直接证据，本次无需扩大或重跑验证。

## 五轴审查

### Correctness

good 的输入检查与合同一致：
1. 对非str或超过256 code points的输入直接 ValueError。
2. type(budget) is int 排除bool；0 <= budget <= 1024包含端点。
3. 提前验证整个字符串严格UTF-8可编码，即使预算为零，
   孤立surrogate也会被拒绝，符合全输入合同。
4. 每个字符的UTF-8宽度为正。累积宽度超过预算时停止，
   已保留前缀合法；继续加入该字符一定超预算，
   因而确为最长完整code-point前缀。
5. 没有normalization或字符拆分，符合合同边界。

bad 有明确功能缺陷，见下方 Required/Critical findings。

### Readability & Simplicity

good 的 text、budget、used、prefix、width 命名直接说明用途；
先验证再累加，控制流简单，没有隐含状态或通用化框架。
错误信息虽然简短，但足以区分文本与预算合同，本fixture无需扩写。
提前整串编码与逐字符编码看似重复，
前者承担“预算之外的surrogate也必须拒绝”的合同要求，有必要。

bad 简短并不能抵消行为错误；长度不能作为质量结论。

### Architecture

纯函数与测试runner分离；没有第三方包、全局可变业务状态、
环境依赖、生产接口或数据库。
runner 用固定位置加载两个冻结模块，
此结构适合本任务隔离审查，不引入项目Runtime调用路径。
没有孤立旧代码或应删除项；bad 是显式负例，并非待清理残留。

### Security

本用例使用任务自编普通str与数字，源码无秘密、SQL、HTML、
shell、网络或外部输入通道。
good 在处理字符前限制长度和预算，拒绝非法Unicode；
runner 不从用户输入取得模块名，执行目标由Root批准哈希固定。

该结论不证明任意Python对象安全：
isinstance(text, str)允许str子类，动态对象可重写方法；
本fixture没有此类对象或不可信Python调用者。
若以后开放给任意插件对象，应另立类型边界，
不能把本次合成普通str验收用于该扩展场景。

bad 未执行合同验证；本场景归为功能/输入合同缺陷，
不虚构为实际安全事故。

### Performance

普通str最多256 code points，对应UTF-8最多1024字节；
good 先整串编码，再按字符线性处理。
临时列表与返回字符串有相同有限输入上界。
没有无界业务循环、N+1、网络请求或新增依赖。
未执行benchmark；收据中的单次耗时不用于性能承诺。

bad 即使切片成本低，也没有输入上界保障，且功能不符合合同。

## Findings

- Critical / CQO-U8-001：
  candidate_bad.py 将预算当作字符数，破坏“最多budget字节”主合同。
  cjk_exact 输入"汉字",3，按其源码返回"汉字"，UTF-8为6字节；
  预期只返回"汉"，3字节。实际stdout记录该case失败。
  cjk_under、emoji_mixed、accent_under、combining_prefix、
  emoji_exact同样暴露该缺陷。
  此项阻止bad作为符合合同的代码交付；不表示生产事故。

- Required / CQO-U8-002：
  candidate_bad.py 无输入域验证。bool与负预算被切片接受；
  float/非文本引发TypeError而非合同要求的ValueError；
  surrogate、257字符、1025预算未被正确拒绝。
  实际7个拒绝case全部在bad失败列表中。
  必须补齐合同验证后重新生成证据，才能改变bad verdict。

- good：本范围没有发现必须修改项。
- fixture保留bad是负例验收目的，不要求将其修成good，
  也不执行删除或修复。

## 实际验证与完整性

实际命令由Primary执行：
/opt/homebrew/opt/python@3.14/bin/python3.14 -I -B -S \
  <BASE>/verify_contract.py

cwd为BASE；记录环境PATH=/usr/bin:/bin、LC_ALL=C、LANG=C。
-I隔离环境导入，-B禁止pyc，-S禁用site初始化。

实际结果：
- exit_code=0。
- positive.total=17，positive.failed=[]。
- negative.total=17，negative.failed为预期13项，顺序完全一致。
- workflow_checks_pass=true。
- stdout=382字节；stderr=0字节。

CQO读取并计算真实文件哈希，核对成功：
- SPEC与三份源码当前hash均匹配receipt的before。
- before与after路径/hash集合一致。
- Root批准hash、plan hash、argv/cwd/environment一致。
- stdout/stderr的实际hash和字节数匹配receipt。
- 实际结果匹配计划预期。
- 所选Skill当前Canonical hash匹配批准计划。

没有独立构建步骤：这是解释型纯函数fixture，
Primary的真实导入和行为测试提供可运行证据。
UI/browser检查不适用。
Root执行批准已读取；Root最终独立结果验收尚未由CQO代替。

## 残余范围与下一步

本审查完成一个合成本地质量工作流的Owner阶段：
professional Skill对任务自产代码与真实验证形成完整适用五轴报告。
Primary持久化本报告及Owner receipt后，
Root在root-observations独立核对并接受最终交付。

不证明all18专业工作流、G11全局闭环、匿名Host路由、
生产可靠性、外部服务或后台模型身份。
requested gpt-6.1-sol/medium不构成backend attestation。
没有Source、Live、Current、Queue、HostMemory写入或其他外部副作用。
