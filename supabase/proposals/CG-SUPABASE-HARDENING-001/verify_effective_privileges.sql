-- READ-ONLY post-change verification query.
-- Run only in an isolated Supabase branch/test project after the proposal DDL.
-- It compares effective privileges to the live pre-change baseline recorded in Rev 0.2.
-- It never changes schema, roles, policies, or data.

WITH targets(table_name, expected_authenticated) AS (
  VALUES
    ('cg_entries', ARRAY['INSERT','MAINTAIN','SELECT']::text[]),
    ('cg_exchanges', ARRAY['INSERT','MAINTAIN','SELECT']::text[]),
    ('cg_knowledge_versions', ARRAY['MAINTAIN','SELECT']::text[]),
    ('cg_learning_notes', ARRAY['INSERT','MAINTAIN','SELECT']::text[]),
    ('cg_moderation_actions', ARRAY['INSERT','MAINTAIN','SELECT']::text[]),
    ('cg_safety_appeals', ARRAY['INSERT','MAINTAIN','SELECT','UPDATE']::text[]),
    ('cg_safety_reports', ARRAY['INSERT','MAINTAIN','SELECT','UPDATE']::text[])
),
privileges(privilege_type) AS (
  VALUES ('SELECT'),('INSERT'),('UPDATE'),('DELETE'),('TRUNCATE'),('REFERENCES'),('TRIGGER'),('MAINTAIN')
),
actual AS (
  SELECT t.table_name, c.relrowsecurity AS rls_enabled,
    COALESCE(array_agg(p.privilege_type ORDER BY p.privilege_type) FILTER (WHERE has_table_privilege('anon',format('public.%I',t.table_name),p.privilege_type)), ARRAY[]::text[]) AS anon_privileges,
    COALESCE(array_agg(p.privilege_type ORDER BY p.privilege_type) FILTER (WHERE has_table_privilege('authenticated',format('public.%I',t.table_name),p.privilege_type)), ARRAY[]::text[]) AS authenticated_privileges,
    COALESCE(array_agg(p.privilege_type ORDER BY p.privilege_type) FILTER (WHERE has_table_privilege('service_role',format('public.%I',t.table_name),p.privilege_type)), ARRAY[]::text[]) AS service_role_privileges,
    t.expected_authenticated
  FROM targets t
  JOIN pg_class c ON c.relname=t.table_name
  JOIN pg_namespace n ON n.oid=c.relnamespace AND n.nspname='public'
  CROSS JOIN privileges p
  GROUP BY t.table_name,c.relrowsecurity,t.expected_authenticated
)
SELECT table_name, rls_enabled,
  anon_privileges = ARRAY[]::text[] AS anon_has_no_effective_table_privileges,
  NOT EXISTS (SELECT 1 FROM pg_policies pol WHERE pol.schemaname='public' AND pol.tablename=actual.table_name AND ('anon'=ANY(pol.roles) OR 'public'=ANY(pol.roles))) AS no_anon_or_public_rls_policy,
  authenticated_privileges, authenticated_privileges = expected_authenticated AS authenticated_baseline_preserved,
  service_role_privileges,
  service_role_privileges = ARRAY['DELETE','INSERT','MAINTAIN','REFERENCES','SELECT','TRIGGER','TRUNCATE','UPDATE']::text[] AS service_role_baseline_preserved
FROM actual ORDER BY table_name;

-- Public published-knowledge exception: anon must have SELECT only.
WITH privileges(privilege_type) AS (
  VALUES ('SELECT'),('INSERT'),('UPDATE'),('DELETE'),('TRUNCATE'),('REFERENCES'),('TRIGGER'),('MAINTAIN')
)
SELECT c.relrowsecurity AS rls_enabled,
  COALESCE(array_agg(p.privilege_type ORDER BY p.privilege_type) FILTER (WHERE has_table_privilege('anon','public.cg_knowledge_items',p.privilege_type)), ARRAY[]::text[]) AS anon_effective_privileges,
  has_table_privilege('anon','public.cg_knowledge_items','SELECT') AS anon_select_retained,
  NOT has_table_privilege('anon','public.cg_knowledge_items','MAINTAIN') AS anon_maintain_revoked,
  EXISTS (SELECT 1 FROM pg_policies pol WHERE pol.schemaname='public' AND pol.tablename='cg_knowledge_items' AND 'anon'=ANY(pol.roles) AND pol.cmd='SELECT') AS anon_published_select_policy_retained,
  NOT EXISTS (SELECT 1 FROM pg_policies pol WHERE pol.schemaname='public' AND pol.tablename='cg_knowledge_items' AND 'anon'=ANY(pol.roles) AND pol.cmd <> 'SELECT') AS no_anon_write_policy,
  (array_agg(p.privilege_type ORDER BY p.privilege_type) FILTER (WHERE has_table_privilege('authenticated','public.cg_knowledge_items',p.privilege_type))) = ARRAY['MAINTAIN','SELECT']::text[] AS authenticated_baseline_preserved,
  (array_agg(p.privilege_type ORDER BY p.privilege_type) FILTER (WHERE has_table_privilege('service_role','public.cg_knowledge_items',p.privilege_type))) = ARRAY['DELETE','INSERT','MAINTAIN','REFERENCES','SELECT','TRIGGER','TRUNCATE','UPDATE']::text[] AS service_role_baseline_preserved
FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace CROSS JOIN privileges p
WHERE n.nspname='public' AND c.relname='cg_knowledge_items'
GROUP BY c.relrowsecurity;

-- Acceptance: seven target rows have RLS on, no anon effective privileges,
-- no anon/PUBLIC policies, and authenticated/service_role baselines unchanged.
-- cg_knowledge_items has RLS on, anon_effective_privileges = {SELECT},
-- anon SELECT retained, MAINTAIN revoked, public-read policy retained,
-- no anon write policy, and authenticated/service_role baselines unchanged.
-- Catalog checks do not replace pgTAP or real API positive/negative tests.