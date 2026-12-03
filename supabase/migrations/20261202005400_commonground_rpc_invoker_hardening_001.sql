-- Convert app-level RPC operations to SECURITY INVOKER and enforce them through RLS.
create policy "matching participant proposes exchange"
on public.cg_exchanges for insert to authenticated
with check (
 proposed_by=(select auth.uid()) and proposed_by in (offer_owner_id,request_owner_id)
 and exists(select 1 from public.cg_entries o,public.cg_entries r
  where o.entry_id=offer_id and r.entry_id=request_id and o.owner_id=offer_owner_id and r.owner_id=request_owner_id
  and o.kind='offer' and r.kind='request' and o.status='active' and r.status='active'
  and lower(trim(o.topic))=lower(trim(r.topic)) and o.owner_id<>r.owner_id)
 and exists(select 1 from public.cg_profiles p where p.user_id=(select auth.uid()) and p.status='active')
);
grant insert on public.cg_exchanges to authenticated;
create policy "other exchange participant confirms"
on public.cg_exchanges for update to authenticated
using(status='proposed' and (offer_owner_id=(select auth.uid()) or request_owner_id=(select auth.uid()))
 and proposed_by<>(select auth.uid()))
with check(status='accepted' and accepted_by=(select auth.uid()) and accepted_by<>proposed_by
 and (offer_owner_id=(select auth.uid()) or request_owner_id=(select auth.uid())));
grant update(status,accepted_by,accepted_at) on public.cg_exchanges to authenticated;
create policy "entry owner may withdraw own active entry"
on public.cg_entries for update to authenticated
using(owner_id=(select auth.uid()) and status='active')
with check(owner_id=(select auth.uid()) and status='withdrawn');
grant update(status,withdrawn_at) on public.cg_entries to authenticated;
create policy "educators may publish submitted notes"
on public.cg_learning_notes for update to authenticated
using(status='submitted' and private.cg_current_role() in ('admin','educator'))
with check(status='published' and private.cg_current_role() in ('admin','educator'));
grant update(status,published_at) on public.cg_learning_notes to authenticated;
alter function public.cg_propose_exchange(uuid,uuid) security invoker;
alter function public.cg_confirm_exchange(uuid) security invoker;
alter function public.cg_withdraw_entry(uuid) security invoker;
alter function public.cg_publish_learning_note(uuid) security invoker;
