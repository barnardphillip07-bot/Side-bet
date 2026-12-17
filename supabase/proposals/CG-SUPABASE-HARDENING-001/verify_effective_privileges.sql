-- READ-ONLY verification query — run only after the proposed DDL is
-- reviewed and applied to an isolated branch/test project.
-- It does not modify any database objects or rows.

with targets(table_name) as (
  values
    ('cg_entries'),
    ('cg_exchanges'),
    ('cg_knowledge_versions'),
    ('cg_learning_notes'),
    ('cg_moderation_actions'),
    ('cg_safety_appeals'),
    ('cg_safety_reports')
),
privileges(privilege_type) as (
  values
    ('SELECT'),
    ('INSERT'),
    ('UPDATE'),
    ('DELETE'),
    ('TRUNCATE'),
    ('REFERENCES'),
    ('TRIGGER'),
    ('MAINTAIN')
)
select
  t.table_name,
  c.relrowsecurity as rls_enabled,
  bool_and(
    not has_table_privilege(
      'anon',
      format('public.%I', t.table_name),
      p.privilege_type
    )
  ) as anon_has_no_effective_table_privileges,
  not exists (
    select 1
    from pg_policies pol
    where pol.schemaname = 'public'
      and pol.tablename = t.table_name
      and ('anon' = any(pol.roles) or 'public' = any(pol.roles))
  ) as no_anon_rls_policy,
  string_agg(p.privilege_type, ', ' order by p.privilege_type) filter (
    where has_table_privilege(
      'authenticated',
      format('public.%I', t.table_name),
      p.privilege_type
    )
  ) as authenticated_effective_privileges,
  string_agg(p.privilege_type, ', ' order by p.privilege_type) filter (
    where has_table_privilege(
      'service_role',
      format('public.%I', t.table_name),
      p.privilege_type
    )
  ) as service_role_effective_privileges
from targets t
join pg_class c on c.relname = t.table_name
join pg_namespace n on n.oid = c.relnamespace and n.nspname = 'public'
cross join privileges p
group by t.table_name, c.relrowsecurity
order by t.table_name;

-- Acceptance: every row must have rls_enabled = true,
-- anon_has_no_effective_table_privileges = true, and
-- no_anon_rls_policy = true. Compare authenticated/service_role privileges
-- with the pre-change baseline in the proposal document.