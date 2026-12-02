-- Remove the role helper from the exposed public API surface.
-- Authenticated users can call the narrowly scoped helper inside RLS policies only.
create or replace function private.cg_current_role()
returns public.cg_role language sql stable security definer set search_path = ''
as $$
  select p.role from public.cg_profiles p
  where p.user_id = (select auth.uid()) and p.status = 'active'
$$;
revoke all on function private.cg_current_role() from public,anon;
grant usage on schema private to authenticated;
grant execute on function private.cg_current_role() to authenticated;

drop policy if exists "active users read permitted knowledge" on public.cg_knowledge_items;
create policy "active users read permitted knowledge"
on public.cg_knowledge_items for select to authenticated
using (
  deleted_at is null
  and exists (select 1 from public.cg_profiles p
    where p.user_id=(select auth.uid()) and p.status='active')
  and (
    owner_id=(select auth.uid())
    or (classification in ('public','community') and status='published')
    or (classification='confidential' and private.cg_current_role() in ('admin','educator','verifier_c5po'))
    or (classification='restricted' and private.cg_current_role() in ('admin','verifier_c5po'))
  )
);
drop policy if exists "active owners and reviewers read knowledge versions" on public.cg_knowledge_versions;
create policy "active owners and reviewers read knowledge versions"
on public.cg_knowledge_versions for select to authenticated
using (
  exists (select 1 from public.cg_knowledge_items k
    where k.item_id=cg_knowledge_versions.item_id and k.deleted_at is null
    and (
      k.owner_id=(select auth.uid())
      or (k.classification in ('public','community') and k.status='published')
      or (k.classification='confidential' and private.cg_current_role() in ('admin','educator','verifier_c5po'))
      or (k.classification='restricted' and private.cg_current_role() in ('admin','verifier_c5po'))
    ))
);
drop function public.cg_current_role();

create index if not exists cg_knowledge_approved_by_idx on public.cg_knowledge_items(approved_by) where approved_by is not null;
create index if not exists cg_knowledge_created_by_idx on public.cg_knowledge_items(created_by) where created_by is not null;
create index if not exists cg_knowledge_verified_by_idx on public.cg_knowledge_items(verified_by_c5po) where verified_by_c5po is not null;
create index if not exists cg_versions_recorded_by_idx on public.cg_knowledge_versions(recorded_by) where recorded_by is not null;
create index if not exists cg_audit_actor_idx on private.cg_audit_log(actor_id) where actor_id is not null;
create index if not exists cg_governance_updated_by_idx on private.cg_governance_state(updated_by) where updated_by is not null;
create index if not exists cg_invitation_inviter_idx on private.cg_invitations(invited_by);
