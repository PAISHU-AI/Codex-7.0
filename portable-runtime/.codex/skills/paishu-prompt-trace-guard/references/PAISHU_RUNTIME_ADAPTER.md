# PAISHU Runtime 适配

来源：用户提供的 paishu-prompt-trace-guard.zip，原包版本 1.0.0。PAISHU 已确认其资产身份；权利声明见 `../LICENSE`。Current 与对外分发不在本次接入范围。

- 本安装允许受限语义调用。`assets/HOST_RULES.md` 的规则已接入全局固定引导 `yonghu-preferences/user-skills/routing-core.md`；每次改动已有对象时由 Host 在主 Owner 选定后加载本 Skill，B0/B1/B2 检查不夺取业务修改权。
- 不新增 hook、守护进程或定时任务；未读取 Skill 时不声称已运行检查。
- 主任务 Owner 和原生格式处理能力保持最终责任。
- 脚本只在明确的目标、范围、基线与授权下运行，不遍历未授权根。
