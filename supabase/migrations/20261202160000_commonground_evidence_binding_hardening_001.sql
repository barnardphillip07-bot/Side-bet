-- Harden exact-version evidence binding and reject NULL brief digests.
create or replace function public.cg_record_emergent_c5po_verification(
  p_contribution_id uuid,
  p_passed boolean,
  p_evidence_sha256 text,
  p_notes text
) returns uuid
language plpgsql security definer set search_path to ''
as $function$
declare
  v_uid uuid := auth.uid();
  v_role public.cg_role;
  v_item public.cg_emergent_contributions%rowtype;
  v_version public.cg_emergent_versions%rowtype;
  v_id uuid;
begin
  select role into v_role from public.cg_profiles
   where user_id=v_uid and status='active';
  if v_uid is null or v_role is distinct from 'verifier_c5po'::public.cg_role then
    raise exception 'TAAP: independent C5PO verifier role required';
  end if;
  if p_evidence_sha256 is null or p_evidence_sha256 !~ '^[0-9a-f]{64}$'
     or length(trim(coalesce(p_notes,''))) not between 3 and 2000
     or p_passed is null then
    raise exception 'TAAP: full evidence SHA-256, result and review notes required';
  end if;
  select * into v_item from public.cg_emergent_contributions
   where contribution_id=p_contribution_id for share;
  if not found then raise exception 'TAAP: contribution unavailable'; end if;
  if v_item.creator_id=v_uid then raise exception 'TAAP: contributor cannot independently verify own work'; end if;
  if v_item.status not in ('review','developing') then raise exception 'TAAP: contribution is not in a reviewable state'; end if;
  select * into v_version from public.cg_emergent_versions
   where contribution_id=p_contribution_id and version_number=v_item.current_version;
  if not found then raise exception 'TAAP: current contribution version unavailable'; end if;
  if v_version.content_sha256 is distinct from p_evidence_sha256 then
    raise exception 'TAAP: evidence digest must match the exact current contribution version';
  end if;
  insert into public.cg_emergent_verifications(
    contribution_id,verified_version,verifier_id,passed,evidence_sha256,notes
  ) values(p_contribution_id,v_item.current_version,v_uid,p_passed,p_evidence_sha256,p_notes)
  returning verification_id into v_id;
  perform private.cg_append_audit(v_uid,v_role::text,'EMERGENT_C5PO_VERIFICATION_RECORDED',
    'cg_emergent_verifications',v_id,p_notes,
    jsonb_build_object('contribution_id',p_contribution_id,'version',v_item.current_version,
      'passed',p_passed,'evidence_sha256',p_evidence_sha256));
  return v_id;
end;
$function$;

create or replace function public.cg_create_emergent_contribution_with_brief(
  p_title text,p_type text,p_content text,p_c4po_brief_sha256 text
) returns uuid
language plpgsql security definer set search_path to ''
as $function$
declare v_uid uuid:=auth.uid(); v_id uuid; v_hash text;
begin
  if v_uid is null or not exists(select 1 from public.cg_profiles p where p.user_id=v_uid and p.status='active') then
    raise exception 'TAAP: active signed-in cohort member required';
  end if;
  if length(trim(coalesce(p_title,''))) not between 3 and 100
     or p_type is null or p_type not in ('idea','question','discovery','experiment','design')
     or length(trim(coalesce(p_content,''))) not between 10 and 4000
     or p_c4po_brief_sha256 is null or p_c4po_brief_sha256 !~ '^[0-9a-f]{64}$' then
    raise exception 'TAAP: title, type, content or C4PO brief digest is invalid';
  end if;
  v_hash:=encode(extensions.digest(convert_to(p_content,'UTF8'),'sha256'),'hex');
  insert into public.cg_emergent_contributions(creator_id,title,contribution_type)
  values(v_uid,trim(p_title),p_type) returning contribution_id into v_id;
  insert into public.cg_emergent_versions(contribution_id,version_number,contributor_id,content,
    change_note,provenance,content_sha256,c4po_brief_sha256)
  values(v_id,1,v_uid,p_content,'Original spontaneous contribution','human_contribution',v_hash,p_c4po_brief_sha256);
  return v_id;
end;
$function$;
