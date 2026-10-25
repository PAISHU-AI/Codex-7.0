# 性能维度审查参考

Read When: 已选定代码审查 Owner 需要核对性能维度时。
Owner: 当前质量或性能 Domain Owner；本文件不启动工具或生产负载。
Update Trigger: 规模上界、调用频率、数据访问或并发模型变化。
Validation: 复杂度由调用路径论证，数值由真实测量支撑；未测量不得承诺延迟。

## 建立规模模型

1. 明确输入大小、单次资源上界、批量数、调用频率以及正常和极端路径。若上界来自配置或调用者，验证真实约束而非仅引用说明。
2. 检查嵌套循环、重复编码、排序和对象复制。保留承担合同验证的必要步骤，不为减少行数而删除正确性或安全检查。
3. 沿调用链查找逐条数据库或网络请求、重复读文件和重复解析。没有外部 I/O 时写明不适用；不能用假数据量估算真实服务延迟。
4. 大量记录需明确分页、流式处理或批次上限，区分单条失败与整批失败。取消、超时、重试和背压必须有明确执行者与停止条件。
5. 同步阻塞、并发共享状态和缓存失效应按实际运行环境评价。不要在没有复现证据时把异步、缓存或并行当成必需优化。
6. 对短小纯函数，可报告有界线性处理、有限临时空间和输入上界；一次功能测试的总耗时不代表函数 benchmark。
7. 如确需 benchmark，先冻结数据、基线、环境、次数和接受阈值，再经执行边界运行。不得擅自对生产服务发负载或安装依赖。
8. 比较变化时同时核对输出等价、错误行为和资源消耗。提速若依赖丢记录、跳校验或降精度，必须显式说明并经业务接受。

## 报告和停止

性能发现须区分推导出的复杂度、观测到的瓶颈和未验证猜测。写明数据规模、测量范围与不可外推条件。
只有优化需求匹配且接口受支持时才调用专项性能能力；缺少安全负载边界、真实数据或环境证明时停止执行并给出所需输入。
保持基础代码健康审查五轴完整；性能便利不能削弱输入、权限、来源或结果合同。

## 本文件许可

Copyright (c) 2026 PAISHU
SPDX-License-Identifier: MIT

此许可仅适用于本任务独立编写的这份参考文档，不证明父 Skill 的历史版权或整项许可；是否晋升由精确审批决定。

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

<!-- PAISHU_META created_at=2026-10-03T04:13:08.354552+00:00 updated_at=2026-10-03T04:55:57.566047+00:00 last_verified_at=2026-10-03T04:55:57.566047+00:00 authority_scope=portable source_hash=sha256:98d931f320f67b184c012d38eb5c412843b37929c52d4be41e5c5a47f502bc27 freshness_status=current supersedes=none superseded_by=none -->
