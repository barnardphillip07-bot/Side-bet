drop policy if exists "other exchange participant confirms" on public.cg_exchanges;
create policy "other exchange participant confirms"
on public.cg_exchanges for update to authenticated
using(status='proposed' and (offer_owner_id=(select auth.uid()) or request_owner_id=(select auth.uid()))
 and proposed_by<>(select auth.uid()))
with check(status='accepted' and accepted_by=(select auth.uid()) and accepted_by<>proposed_by
 and (offer_owner_id=(select auth.uid()) or request_owner_id=(select auth.uid())));