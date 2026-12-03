-- DINGOOS-CG-SEC-PRIV-001
-- Remove table-level capabilities that are not required by the browser application.
-- RLS policies and the existing narrowly granted DML/SELECT privileges remain unchanged.
do $$
declare
  t record;
begin
  for t in
    select c.relname
    from pg_class c
    join pg_namespace n on n.oid = c.relnamespace
    where n.nspname = 'public'
      and c.relkind in ('r', 'p')
  loop
    execute format(
      'revoke references, trigger, truncate on table public.%I from anon, authenticated',
      t.relname
    );
  end loop;
end
$$;

comment on schema public is
  'DingoOS CommonGround: table-level REFERENCES, TRIGGER and TRUNCATE privileges are not granted to anon or authenticated application roles; row access remains governed by RLS and explicit DML grants.';
