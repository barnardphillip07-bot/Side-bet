-- Preserve the exact C4PO handoff bytes alongside their verified digest.
alter table public.cg_emergent_versions add column if not exists c4po_brief_json text;
alter table public.cg_emergent_versions
  drop constraint if exists cg_emergent_versions_c4po_brief_json_size_check;
alter table public.cg_emergent_versions
  add constraint cg_emergent_versions_c4po_brief_json_size_check
  check (c4po_brief_json is null or octet_length(c4po_brief_json) <= 100000);

create or replace function public.cg_create_emergent_contribution_with_brief(
  p_title text,
  p_type text,
  p_content text,
  p_c4po_brief_json text,
  p_c4po_brief_sha256 text
) returns uuid
language plpgsql security definer set search_path to ''
as $function$
declare v_uid uuid:=auth.uid(); v_id uuid; v_hash text; v_brief_hash text;
begin
  if v_uid is null or not exists(select 1 from public.cg_profiles p where p.user_id=v_uid and p.status='active') then
    raise exception 'TAAP: active signed-in cohort member required';
  end if;
  if length(trim(coalesce(p_title,''))) not between 3 and 100
     or p_type is null or p_type not in ('idea','question','discovery','experiment','design')
     or length(trim(coalesce(p_content,''))) not between 10 and 4000
     or p_c4po_brief_json is null or octet_length(p_c4po_brief_json)>100000
     or p_c4po_brief_sha256 is null or p_c4po_brief_sha256 !~ '^[0-9a-f]{64}$' then
    raise exception 'TAAP: title, type, content or C4PO brief is invalid';
  end if;
  begin
    perform p_c4po_brief_json::jsonb;
  exception when others then
    raise exception 'TAAP: C4PO brief must be valid JSON';
  end;
  v_brief_hash:=encode(extensions.digest(convert_to(p_c4po_brief_json,'UTF8'),'sha256'),'hex');
  if v_brief_hash is distinct from p_c4po_brief_sha256 then
    raise exception 'TAAP: C4PO brief digest does not match submitted bytes';
  end if;
  v_hash:=encode(extensions.digest(convert_to(p_content,'UTF8'),'sha256'),'hex');
  insert into public.cg_emergent_contributions(creator_id,title,contribution_type)
  values(v_uid,trim(p_title),p_type) returning contribution_id into v_id;
  insert into public.cg_emergent_versions(contribution_id,version_number,contributor_id,content,
    change_note,provenance,content_sha256,c4po_brief_sha256,c4po_brief_json)
  values(v_id,1,v_uid,p_content,'Original spontaneous contribution','human_contribution',
    v_hash,p_c4po_brief_sha256,p_c4po_brief_json);
  return v_id;
end;
$function$;

revoke all on function public.cg_create_emergent_contribution_with_brief(text,text,text,text) from public,anon,authenticated;
revoke all on function public.cg_create_emergent_contribution_with_brief(text,text,text,text,text) from public,anon;
grant execute on function public.cg_create_emergent_contribution_with_brief(text,text,text,text,text) to authenticated;
