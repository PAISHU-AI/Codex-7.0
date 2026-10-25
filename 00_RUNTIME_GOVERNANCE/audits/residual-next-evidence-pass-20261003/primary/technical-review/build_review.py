"""Read-only official documentation retrieval and task-owned candidate generation."""
from pathlib import Path
import hashlib, json, difflib, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[4]
SOURCE=ROOT/'portable-runtime/.codex/skills/supabase-postgres-best-practices/references/security-rls-performance.md'
LICENSE=OUT.parent/'license'
UP=LICENSE/'official-bytes/supabase-postgres-best-practices/skills/supabase-postgres-best-practices/references/security-rls-performance.md'
DIFF=LICENSE/'diffs/supabase-postgres-best-practices/references/security-rls-performance.md.diff'
EXPECTED='ee62c6e34468df8673d625291c1fcd7fb87041f122325eba224fc492cfe01bb3'
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,d):
 p=OUT/name;p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');return sha(p.read_bytes())
pre=SOURCE.read_bytes()
assert sha(pre)==EXPECTED, 'Source pre-hash drift: stop'
ccodata=json.loads((LICENSE/'OFFICIAL-BYTE-OBSERVATIONS.json').read_text())
def findobs(v):
 if isinstance(v,dict):
  if 'security-rls-performance' in v.get('url',''):return v
  for x in v.values():
   z=findobs(x)
   if z:return z
 if isinstance(v,list):
  for x in v:
   z=findobs(x)
   if z:return z
obs=findobs(ccodata)
assert obs and sha(UP.read_bytes())==obs['sha256'] and sha(DIFF.read_bytes())==obs['diff_sha256']
urls=[
 'https://www.postgresql.org/docs/current/sql-createfunction.html',
 'https://www.postgresql.org/docs/current/ddl-rowsecurity.html',
 'https://www.postgresql.org/docs/current/ddl-priv.html',
 'https://supabase.com/docs/guides/database/postgres/row-level-security',
 'https://supabase.com/docs/guides/database/functions',
 'https://supabase.com/docs/guides/api/using-custom-schemas',
 'https://supabase.com/docs/guides/troubleshooting/do-i-need-to-expose-security-definer-functions-in-row-level-security-policies-iI0uOw',
 obs['url']]
def get(url):
 entry={'url':url,'accessed_at':datetime.now(timezone.utc).isoformat(),'retrieval':'urllib read-only GET; no auth'}
 try:
  with urllib.request.urlopen(url,timeout=20) as r:
   b=r.read();entry.update(http_status=r.status,final_url=r.url,bytes=len(b),sha256=sha(b))
   if url==obs['url']:entry['matches_CCO_retained_bytes']=b==UP.read_bytes()
 except Exception as e:entry['error']=str(e)
 return entry
with ThreadPoolExecutor(max_workers=4) as ex:access=list(ex.map(get,urls))
save('OFFICIAL-URL-ACCESS.json',{'observations':access,'web_surface_also_opened':urls[:-1],
 'body_retention':'Docs response bytes hashed but not retained; exact CCO upstream bytes remain in CCO owned directory.',
 'no_database_access':True})

replacement="""Use security definer functions for complex checks:

`SECURITY DEFINER` uses the function owner's privileges; RLS bypass depends on
that owner's privileges and table settings. Use a trusted, least-privileged
owner, an empty search path, schema-qualified objects, and caller identity checks.
Keep the helper schema out of the Data API's Exposed schemas.

The following is an authenticated SELECT example, not a migration script.
It assumes a trusted private schema and the required tables already exist.
Inspect existing owners, grants, policies and exposed schemas before adapting it.
Create the function and set its ACL in one transaction:

```sql
begin;

create or replace function private.is_team_member(team_id bigint)
returns boolean
language sql
security definer
set search_path = ''
as $$
  select exists (
    select 1 from public.team_members as tm
    where tm.team_id = $1
      and (select auth.uid()) is not null
      and tm.user_id = (select auth.uid())
  );
$$;

revoke execute on function private.is_team_member(bigint)
  from PUBLIC, anon, authenticated, service_role;
grant usage on schema private to authenticated;
grant execute on function private.is_team_member(bigint) to authenticated;

create policy team_orders_policy on public.orders
  for select to authenticated
  using (private.is_team_member(orders.team_id));

commit;
```

The policy caller needs effective EXECUTE permission; SECURITY DEFINER does not
grant permission to enter the function. Granting EXECUTE also permits direct SQL
calls by that role. A non-exposed schema prevents Data API RPC exposure, not all
SQL calls. Review role inheritance and pre-existing grants separately.

This helper depends on each order's team_id; it is not a once-per-statement
initPlan. Only row-independent helper results can use that optimization.
Verify membership allow/deny, anonymous access, function ACLs and the real query
plan in an authorized database before claiming correctness or speedups.

"""
text=pre.decode();start=text.index('Use security definer functions for complex checks:')
end=text.index('Always add indexes on columns used in RLS policies:')
candidate=text[:start]+replacement+text[end:]
cp=OUT/'security-rls-performance.CANDIDATE.md';cp.write_text(candidate)
patch=''.join(difflib.unified_diff(text.splitlines(keepends=True),candidate.splitlines(keepends=True),
 fromfile='B0/'+str(SOURCE.relative_to(ROOT)),tofile='candidate/security-rls-performance.md'))
(OUT/'security-rls-performance.CANDIDATE.diff').write_text(patch)
checks={
 'source_pre_hash_expected':sha(pre)==EXPECTED,
 'source_post_hash_unchanged':sha(SOURCE.read_bytes())==EXPECTED,
 'CCO_upstream_bytes_bound':sha(UP.read_bytes())==obs['sha256'],
 'CCO_diff_bound':sha(DIFF.read_bytes())==obs['diff_sha256'],
 'outside_helper_section_byte_identical':candidate[:start]==text[:start] and candidate.endswith(text[end:]),
 'private_qualified_helper': 'function private.is_team_member(team_id bigint)' in candidate,
 'caller_identity_preserved':'tm.user_id = (select auth.uid())' in candidate,
 'empty_search_path_preserved':"set search_path = ''" in candidate,
 'authenticated_regrant_after_revoke':candidate.index('grant execute on function private.is_team_member(bigint) to authenticated;')>candidate.index('revoke execute on function private.is_team_member(bigint)'),
 'transaction_acl_example':'begin;' in replacement and 'commit;' in replacement,
 'row_dependency_warning':'not a once-per-statement' in replacement,
 'non_migration_boundary':'not a migration script' in replacement,
 'official_GETs_successful':all(x.get('http_status')==200 for x in access),
 'current_upstream_matches_CCO':access[-1].get('matches_CCO_retained_bytes') is True}
save('STATIC-SCOPE-VALIDATION.json',{'checks':checks,'all_pass':all(checks.values()),'dynamic_database_validation':'not_run',
 'candidate_sha256':sha(cp.read_bytes()),'trace_guard':{'B0':EXPECTED,'B1':sha(cp.read_bytes()),'B2':sha(cp.read_bytes()),'cleanup':'no-op; explanatory limitations and technical examples preserved','independent_review':False}})
report="""# CTO：真实 RLS 文档安全审查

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
"""
(OUT/'CTO-RLS-TECHNICAL-REVIEW.md').write_text(report)
receipt={'schema_version':'cto-real-rls-readonly-review/v1','actual_agent':'paishu-cto-agent','task_path':'/root/residual_primary_v3/next_agent_cto',
 'mode':'REVIEW','status':'complete','independent_acceptance':'pending Primary/Root','source_pre_sha256':EXPECTED,'source_post_sha256':sha(SOURCE.read_bytes()),
 'upstream_commit':obs['commit'],'official_upstream_sha256':obs['sha256'],'source_apply_authority':False,
 'modified_source_live_current_queue_memory':False,'database_actions':[],'spawned_agents':0,'backend_attestation':'not_tested','unnamed_host_selection':'not_tested',
 'invoked_support_skill':'paishu-prompt-trace-guard; B1=B2 no-op preservation check',
 'candidate_only':True,'static_validation_pass':all(checks.values()),'dynamic_database_validation':'not_run',
 'artifacts':[{'path':str(p),'sha256':sha(p.read_bytes())} for p in sorted(OUT.iterdir()) if p.is_file()],
 'next_safe_action':'Root accepts review; freeze separate exact Source-doc candidate scope if desired. No license candidate scope expansion.'}
h=save('CTO-RLS-RETURN.json',receipt)
print(json.dumps({'receipt_sha256':h,'static_pass':all(checks.values()),'failed':[k for k,v in checks.items() if not v],'source_unchanged':sha(SOURCE.read_bytes())==EXPECTED},ensure_ascii=False))
