-- CommonGround emergent tables: least-privilege browser access.
-- Authenticated users may read only through existing RLS policies.
-- All mutation paths remain explicit, audited database RPCs.
revoke all privileges on table public.cg_emergent_contributions from public, anon, authenticated;
revoke all privileges on table public.cg_emergent_versions from public, anon, authenticated;
revoke all privileges on table public.cg_emergent_verifications from public, anon, authenticated;

grant select on table public.cg_emergent_contributions to authenticated;
grant select on table public.cg_emergent_versions to authenticated;
grant select on table public.cg_emergent_verifications to authenticated;

do $$
begin
  if not (select relrowsecurity from pg_class where oid = 'public.cg_emergent_contributions'::regclass) then
    raise exception 'RLS must remain enabled on cg_emergent_contributions';
  end if;
  if not (select relrowsecurity from pg_class where oid = 'public.cg_emergent_versions'::regclass) then
    raise exception 'RLS must remain enabled on cg_emergent_versions';
  end if;
  if not (select relrowsecurity from pg_class where oid = 'public.cg_emergent_verifications'::regclass) then
    raise exception 'RLS must remain enabled on cg_emergent_verifications';
  end if;
end $$;
