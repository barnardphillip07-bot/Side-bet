-- Close lifecycle metadata and remaining foreign-key index gaps.
create index if not exists cg_emergent_contributions_approved_by_idx
  on public.cg_emergent_contributions(approved_by);
create index if not exists cg_emergent_contributions_published_by_idx
  on public.cg_emergent_contributions(published_by);

create or replace function private.cg_set_emergent_approval_metadata()
returns trigger
language plpgsql
security definer
set search_path to ''
as $function$
begin
  if new.status='approved' and old.status is distinct from new.status then
    new.approved_by:=auth.uid();
    new.approved_at:=clock_timestamp();
  elsif new.status in ('developing','review','proposed') and old.status='approved' then
    new.approved_by:=null;
    new.approved_at:=null;
    new.published_by:=null;
    new.published_at:=null;
    new.canonical_item_id:=null;
  end if;
  return new;
end;
$function$;

drop trigger if exists cg_set_emergent_approval_metadata
  on public.cg_emergent_contributions;
create trigger cg_set_emergent_approval_metadata
before update of status on public.cg_emergent_contributions
for each row execute function private.cg_set_emergent_approval_metadata();
