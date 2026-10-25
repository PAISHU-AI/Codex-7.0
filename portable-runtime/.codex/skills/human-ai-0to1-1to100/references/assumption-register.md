# Assumption Register
用于防止隐含假设在多轮执行后被误当事实。

记录：`id | assumption | why_needed | affected_rules | risk_if_wrong | evidence | falsification_test | status | review_trigger`。
状态：proposed / provisional / supported / challenged / rejected / superseded。
高影响假设必须给出证伪方式，或明确为何暂不可证伪。假设被挑战或否定后，追踪所有受影响规则。
