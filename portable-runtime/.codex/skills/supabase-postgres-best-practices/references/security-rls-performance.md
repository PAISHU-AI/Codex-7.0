---
title: Optimize RLS Policies for Performance
impact: HIGH
impactDescription: 5-10x faster RLS queries with proper patterns
tags: rls, performance, security, optimization
---

## Optimize RLS Policies for Performance

Poorly written RLS policies can cause severe performance issues. Use subqueries and indexes strategically.

**Incorrect (function called for every row):**

```sql
create policy orders_policy on orders
  using (auth.uid() = user_id);  -- auth.uid() called per row!

-- With 1M rows, auth.uid() is called 1M times
```

**Correct (wrap functions in SELECT):**

```sql
create policy orders_policy on orders
  using ((select auth.uid()) = user_id);  -- Called once, cached

-- 100x+ faster on large tables
```

Use security definer functions for complex checks:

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

Always add indexes on columns used in RLS policies:

```sql
create index orders_user_id_idx on orders (user_id);
```

Reference: [RLS Performance](https://supabase.com/docs/guides/database/postgres/row-level-security#rls-performance-recommendations)
