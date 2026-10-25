# 方法依据与设计边界

编写时检索日期：2026-09-12。本文件记录方法参考，不构成对未来任何具体主张的事实证据。以下均为简要概括；判定枚举、使用策略和 JSON 接口是本 Skill 的设计，不是这些机构联合发布的标准。

## M1 · Agent Skills Specification
来源：https://agentskills.io/specification
用途：采用目录内的 `SKILL.md`、YAML `name`／`description`、按需加载的参考与资源文件；不依赖某个平台的专有工具名。
边界：文件格式符合约定不等于宿主已经安装、自动加载或验证了行为效果。

## M2 · AFP Fact Check — How we work
来源：https://factcheck.afp.com/How-we-work
用途：参考其独立信源交叉核实、公开证据路径和追溯原始材料的方法。
边界：AFP 对其事实核查中心主张要求至少两个独立信息来源；本 Skill 不把该机构的编辑规则机械推广到每个任务。窄范围、可由决定性原始记录确认的事实允许单源判定，并说明依据。

## M3 · Crossref — Crossmark
来源：https://www.crossref.org/services/crossmark/
用途：参考其对研究记录更新、更正和撤稿状态的展示机制，在文献审核中检查出版后变化。
边界：标识符存在不证明研究结论正确；未发现更新记录不等于没有更新。

## M4 · C2PA and Content Credentials Explainer · 2.4
来源：https://spec.c2pa.org/specifications/specifications/2.4/explainer/Explainer.html
定位：第 2 节 Goals and Non-goals；第 7.2.2 节。
用途：区分内容来源／历史／完整性与内容是否真实准确；来源凭证不能单独确认现实事件。
边界：本 Skill 不是 C2PA 验证实现；没有实际工具结果时不得声称验证签名或凭证。

## M5 · OWASP — LLM Prompt Injection Prevention Cheat Sheet
来源：https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html
定位：Remote/Indirect Prompt Injection；Agent-Specific Defenses；Least Privilege。
用途：把外部内容与任务指令隔离，限制工具权限，警惕从网页、文件和附件引入的间接指令。
边界：文字规则不是完整安全边界。正式部署仍需宿主的权限隔离、工具调用验证和可审计执行记录；不承诺仅凭 Skill 消除提示注入。
