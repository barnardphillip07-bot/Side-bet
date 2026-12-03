-- Only the contribution owner or an educator/administrator may append versions.
-- C4PO snapshot and content-hash verification remain mandatory.
create or replace function private.cg_add_emergent_version_impl(
  p_contribution_id uuid,
  p_content text,
  p_change_note text,
  p_c4po_brief_json text,
  p_c4po_brief_sha256 text
) returns integer
language plpgsql
security definer
set search_path to ''
as $function$
declare
  v_uid uuid := auth.uid();
  v_role public.cg_role;
  v_item public.cg_emergent_contributions%rowtype;
  v_next integer;
  v_hash text;
  v_brief_hash text;
begin
  select p.role into v_role
    from public.cg_profiles p
   where p.user_id = v_uid and p.status = 'active';
  if v_uid is null or v_role is null then
    raise exception 'TAAP: active signed-in cohort member required';
  end if;
  if length(trim(coalesce(p_content,''))) not between 10 and 4000
     or length(trim(coalesce(p_change_note,''))) not between 3 and 500
     or p_c4po_brief_json is null
     or octet_length(p_c4po_brief_json) > 100000
     or p_c4po_brief_sha256 is null
     or p_c4po_brief_sha256 !~ '^[0-9a-f]{64}$' then
    raise exception 'TAAP: content, change note or C4PO snapshot is invalid';
  end if;
  begin
    perform p_c4po_brief_json::jsonb;
  exception when others then
    raise exception 'TAAP: C4PO brief must be valid JSON';
  end;
  v_brief_hash := encode(
    extensions.digest(convert_to(p_c4po_brief_json,'UTF8'),'sha256'),'hex'
  );
  if v_brief_hash is distinct from p_c4po_brief_sha256 then
    raise exception 'TAAP: C4PO brief digest does not match submitted bytes';
  end if;

  select * into v_item
    from public.cg_emergent_contributions
   where contribution_id = p_contribution_id
   for update;
  if not found or v_item.status = 'archived' then
    raise exception 'TAAP: contribution unavailable';
  end if;
  if v_item.creator_id is distinct from v_uid
     and v_role not in ('admin','educator') then
    raise exception 'TAAP: only the contribution owner or an educator/administrator may append a version';
  end if;
  if v_item.status = 'approved'
     and v_role not in ('admin','educator') then
    raise exception 'TAAP: approved knowledge requires educator-controlled reopening';
  end if;

  v_next := v_item.current_version + 1;
  v_hash := encode(
    extensions.digest(convert_to(p_content,'UTF8'),'sha256'),'hex'
  );
  insert into public.cg_emergent_versions(
    contribution_id,version_number,contributor_id,content,change_note,
    provenance,content_sha256,c4po_brief_sha256,c4po_brief_json
  ) values (
    p_contribution_id,v_next,v_uid,p_content,p_change_note,
    'human_contribution',v_hash,p_c4po_brief_sha256,p_c4po_brief_json
  );

  update public.cg_emergent_contributions
     set current_version = v_next,
         status = case when status in ('review','approved')
                       then 'developing' else status end,
         updated_at = now()
   where contribution_id = p_contribution_id;
  return v_next;
end;
$function$;
