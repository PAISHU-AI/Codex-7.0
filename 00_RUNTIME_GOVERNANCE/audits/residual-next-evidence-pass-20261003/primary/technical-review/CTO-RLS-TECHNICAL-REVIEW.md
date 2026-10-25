# CTO：真实 RLS 文档安全审查

结论：当前文档有需要纠正的安全与性能教学风险；最新上游SQL也不能直接照抄。
本次审查 complete，候选未采纳，数据库行为验收 not_run。

## 已核对的真实输入

- local reference SHA256: ee62c6e34468df8673d625291c1fcd7fb87041f122325eba224fc492cfe01bb3。
- CCO latest pin: c9be0e931b7930f7d02126d04774d904c381e7d7，bytes SHA256: 2e1faeca7d5746e246b1c78f9492fe2a9cfa41c4d7fa1e23c402d58fa18ea014。
- CCO historical pin: f4e22777fd8573537297b568c16e5a45a25927da；local与历史reference相同。
- CCO diff SHA256: e9e9af6ff7b1d91bd085dc5bd4b17ced07a5ad19a30dbd598c03f6692790e883。
- 当前上游commit实际GET与CCO保留bytes一致性见 OFFICIAL-URL-ACCESS.json；文档访问记录含UTC、HTTP状态、实际bytes hash。

## Calling path 与风险

1. Data API -> exposed orders SELECT -> authenticated role -> RLS表达式 -> helper EXECUTE检查 -> SECURITY DEFINER函数体 -> team_members读取。
   policy表达式按查询用户权限执行；definer改变函数体执行身份，不赋予调用权。
   [PostgreSQL RLS](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
   [PostgreSQL privileges](https://www.postgresql.org/docs/current/ddl-priv.html)
2. upstream从PUBLIC/anon/authenticated/service_role撤销EXECUTE，却无authenticated补回。
   若authenticated不是owner且没有其他有效继承或grant，policy查询可能permission denied。
   这是官方权限模型下的条件推断；未连接实际数据库确认其ACL。
   [PostgreSQL function safety](https://www.postgresql.org/docs/current/sql-createfunction.html#SQL-CREATEFUNCTION-SECURITY)
   [Supabase functions](https://supabase.com/docs/guides/database/functions#function-privileges)
3. local未限定函数schema，实际落在哪个schema取决于建函数时环境；未撤销默认PUBLIC权限。
   若落在exposed schema且调用角色有权限，可能经RPC调用definer。
   local已包含auth.uid()过滤及search_path=''，不能误报为缺少身份检查或空search_path。
   没有证据证明实际部署、泄漏、真实数据库暴露或当前owner。
4. private非exposed控制RPC；EXECUTE和schema USAGE控制SQL入口。policy可引用非exposed helper。
   给authenticated执行权后仍能直接SQL调用，因此“仅policy可调”不是普通ACL能证明的隔离。
   [Supabase non-exposed helper](https://supabase.com/docs/guides/troubleshooting/do-i-need-to-expose-security-definer-functions-in-row-level-security-policies-iI0uOw)
5. definer是否绕过RLS取决于owner的superuser/BYPASSRLS、表owner与FORCE RLS等实际条件，不能无条件声称绕过所有表。
6. is_team_member(team_id)依赖订单行，select包装不保证只算一次；没有实测不能据此签100x或索引命中。
   [Supabase RLS recommendations](https://supabase.com/docs/guides/database/postgres/row-level-security#call-functions-with-select)

## 最小文档候选

只替换security-definer示例段落；其他区块逐字节保留，包括已有表索引示例、标题和独立auth.uid示例。
候选保持caller UID与空search_path，限定private helper，说明owner权限条件。
示例在同一transaction撤销默认/指定角色EXECUTE，再仅给authenticated USAGE和本helper EXECUTE。
它把演示范围明确为authenticated SELECT，其他操作与角色需另行设计，不是完整访问策略或现有库migration。
改成private并不移动/删除旧public helper；已有函数、policy重名、owner与遗留grant必须另审，不能直接apply。
修正逐行依赖说明，保留实际query-plan验收缺口。候选不扩大6-license-Source清单。

## 冻结反例 / 后续动态验收（本轮全部未运行）

- authenticated成员但非owner：应能读取自己team订单，不能permission denied。
- authenticated非成员：应无该team订单；另一个用户不能借team参数读别人membership。
- 缺失/过期用户上下文：UID为NULL，应不能允许访问。
- revoke authenticated且无继承grant：预期helper入口拒绝；definer不应魔法绕过EXECUTE。
- private误列exposed：RPC隔离条件失效，必须拒绝安全验收。
- definer owner无RLS绕过或FORCE RLS适用：不能声称该helper必然破除递归或绕过策略。
- 两订单team_id不同：结果可能不同，不能签statement常量/一次缓存。
- granted authenticated可直接SQL调helper：仍按其UID过滤；不能声称SQL直调全禁。
- 创建private版本但旧exposed helper还在：不能宣称迁移完成或旧入口消失。

## 实际边界

真实CTO会话 /root/residual_primary_v3/next_agent_cto；复用会话，不spawn。
无SQL执行、DB连接、PG/tempDB启动、账号/permission/provider写入。
Source/Live/Current/Queue/Memory零写；仅technical-review目录产出。
报告与候选由Primary/Root独立接受，Source是否另scope采纳由Root决定。
unnamed Host选择及backend身份签证未验，不把此真实职责审查升级为18完整工作流。
