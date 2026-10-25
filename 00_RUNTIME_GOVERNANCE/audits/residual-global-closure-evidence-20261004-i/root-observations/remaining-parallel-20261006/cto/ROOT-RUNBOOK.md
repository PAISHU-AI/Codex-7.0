# Root 执行入口与证据边界

候选已冻结：APPLY-MAP.json 是 Source 6 件和新增测试 1 件的准确
preSHA/postSHA 与候选路径；LIVE-MAP.json 是同 6 件 Agent 模块的镜像提案。
CTO 未执行 Source 晋级、Live 同步、Current 构建或生产 Queue 变更。
TEST-RECEIPT.json 的最后稳定回归为 39/39，五条命令均退出 0。

Root 完成 Primary 首验后，用本轮已有用户授权进行精确 Source 事务。
新 Source 的实际 audit、测试、Source manifest、Script Behavior 源码捕获
失效登记和独立新 Current 构建必须形成新证据。不能沿用旧 7/7，
不能改旧源码捕获哈希，也不能重标旧失败。Root 必须独立验收
Source14/Live/current 六件；构建的 typed acceptance 使用现有
paishu/root-postbuild-new-current-evidence-v1，记录真实命令 SHA、
实际 build result、Source pins、Current 六件 postSHA。

prepare_source_upgrade_draft.py 可运行，但只写 draft-unapproved。
它读取独立指定的旧 context/SHA、Queue SHA/revision、新的四字段
root_profile_context 文件及已接受的新构建 typed proof。
新 Source/Live/Current 字节必须匹配 build proof；旧 Queue 保持。
旧 repair keys 留在 parent 的 previous context，移除新 active 的旧
repair pins；新的 caller_environment_bindings 来自新 Root envelope、
对应 selection policy 和真实 current-package-source-manifest.json SHA。
这些草案需要 Root 用本轮已有授权独立确认并完成绑定，不需要用户重复授权。

例：下列参数由 Root 的新实际证据填入。输出目录必须是项目 audits
下 root-observations 的直接子目录，且尚不存在；最终三个文件名
位于其父 root-observations。prepare 不创建这三个已批准的最终文件。

```sh
python3 -B prepare_source_upgrade_draft.py \
  --previous-context /absolute/previous-Root-context.json \
  --previous-context-sha256 EXACT_OLD_CONTEXT_SHA \
  --queue-sha256 EXACT_QUEUE_SHA \
  --queue-revision EXACT_REVISION \
  --new-profile-context /absolute/new-four-field-profile-context.json \
  --new-profile-context-sha256 EXACT_NEW_PROFILE_CONTEXT_SHA \
  --new-current-acceptance /absolute/new-actual-build-acceptance.json \
  --new-current-acceptance-sha256 EXACT_NEW_BUILD_ACCEPTANCE_SHA \
  --output-directory /absolute/root-observations/new-upgrade-drafts \
  --final-context-name ROOT-NEW-SOURCE-CONTEXT.json \
  --final-migration-proof-name ROOT-NEW-SOURCE-MIGRATION.json \
  --final-root-authorization-name ROOT-NEW-SOURCE-AUTH.json
```

Root 的最终绑定顺序：
1. 独立接受新 Source/Live、真实 build、旧完整成功 epoch 和两失败历史。
2. 在 migration proof 中确认 decision=approved，填写当前 issued_at 与
   有界 expires_at，按 0600 保存最终 proof。旧 proof 不改。
3. context.source_upgrade_rebind.approval_sha256 绑定最终 proof 原始 SHA。
4. context.source_upgrade_parent_sha256 绑定：
   sha({schema_version: paishu/postbuild-source-upgrade-parent-v1,
        epoch: 原 Queue.postbuild_resume 完整对象,
        **context.source_upgrade_rebind})。
5. 创建 fresh Root auth（原 AUTH_SCHEMA 的准确字段集合）；
   context_sha256=sha(context 排除 authorization_sha256)。
   时间窗必须当前有效；host_memory/source_current/public_distribution
   三个授权字段仍全部 false。
6. context.authorization_sha256 绑定 auth 原字节 SHA；保存最终
   context 为 0600，Root 独立传入该文件 SHA。
7. 使用新 Source CLI 的 source-upgrade-rebind，并传准确 Queue CAS；
   然后按六个固定任务依次 attempt。每次重新读 Queue revision/SHA。

```sh
python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/postbuild_resume_cli.py \
  source-upgrade-rebind \
  --root-context /absolute/root-observations/ROOT-NEW-SOURCE-CONTEXT.json \
  --root-context-sha256 EXACT_NEW_ROOT_CONTEXT_SHA \
  --expected-revision EXACT_QUEUE_REVISION \
  --expected-queue-sha256 EXACT_QUEUE_SHA
```

新 active 六项全部等待真实新验证；Source 升级不会继承原 SUCCEEDED。
parent 完整保留旧成功与其两失败历史；旧 native tasks/events 不改。
本 API 只允许一个 source_upgrade_parent，再次 Source 升级拒绝。
新六项成功之后，同 Source 的 success-rebind 可以由每份独立 fresh
Root 精确授权续期；parent、attempts 和失败 history 保持。
原 V8 envelope、selection policy、Source/Live/Current/engine 也必须有效，
单独续期 resume auth 不会放宽这些验证。

inspect 走 readonly 构造，无 install，无全局 Root context/SDK hook 修改。
已发行的过期 resume 授权只用于历史检查，所有执行入口拒绝；
来源、Queue/context、历史或 Current 漂移仍拒绝。
旧生产 context 在新 Source 上因 engine/module pins 失效必须拒绝；
Root 使用新迁移凭据，不能改旧 context 伪装无漂移。

测试边界：Source selection/Memory metadata 为合成 transport；
SDK engine、allowlist、preflight、CAS、CLI 和子进程是真实候选代码。
真实生产旧 context 的迁移、新 Source/Current 的 fixed6，以及完整
全局 Runtime/账号/后台身份验收未由 CTO 执行；Raw Memory parity 不升级。
