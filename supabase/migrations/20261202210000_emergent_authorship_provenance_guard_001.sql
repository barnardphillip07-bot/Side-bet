-- Keep authorship provenance separate from C5PO verification status.
-- A verified contribution remains human-authored; C5PO evidence is recorded
-- in verified_by_c5po and the independent verification table, not origin.
create or replace function private.cg_preserve_emergent_authorship_origin()
returns trigger
language plpgsql
security definer
set search_path to ''
as $function$
declare
  v_source uuid;
  v_origin public.cg_provenance_origin;
begin
  if tg_table_name='cg_knowledge_items' then
    if new.source_contribution_id is not null then
      new.origin:='human_original'::public.cg_provenance_origin;
      new.is_orig_dingoos_principle:=false;
    end if;
    return new;
  end if;

  select source_contribution_id,origin
    into v_source,v_origin
    from public.cg_knowledge_items
   where item_id=new.item_id;
  if v_source is not null then
    new.origin:=v_origin;
  end if;
  return new;
end;
$function$;

drop trigger if exists cg_preserve_emergent_authorship_origin_item
  on public.cg_knowledge_items;
create trigger cg_preserve_emergent_authorship_origin_item
before insert on public.cg_knowledge_items
for each row execute function private.cg_preserve_emergent_authorship_origin();

drop trigger if exists cg_preserve_emergent_authorship_origin_version
  on public.cg_knowledge_versions;
create trigger cg_preserve_emergent_authorship_origin_version
before insert on public.cg_knowledge_versions
for each row execute function private.cg_preserve_emergent_authorship_origin();
