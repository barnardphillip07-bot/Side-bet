-- Keep authorship origin independent from the separate verification status.
-- The canonical record remains status=verified with verified_by_c5po populated.
create or replace function private.cg_stage_emergent_for_publication_impl(
  p_contribution_id uuid
) returns jsonb
language plpgsql security definer set search_path to ''
as $function$
declare
  v_uid uuid:=auth.uid();
  v_role public.cg_role;
  v_item public.cg_emergent_contributions%rowtype;
  v_version public.cg_emergent_versions%rowtype;
  v_verifier uuid;
  v_canonical public.cg_knowledge_items%rowtype;
  v_id uuid;
begin
  select role into v_role from public.cg_profiles
   where user_id=v_uid and status='active';
  if v_uid is null or v_role not in ('admin','educator') then
    raise exception 'TAAP: educator or administrator required to stage canonical knowledge';
  end if;

  select * into v_item from public.cg_emergent_contributions
   where contribution_id=p_contribution_id for update;
  if not found or v_item.status not in ('approved','published') then
    raise exception 'TAAP: contribution must be independently verified and human-approved first';
  end if;
  select * into v_version from public.cg_emergent_versions
   where contribution_id=p_contribution_id and version_number=v_item.current_version;
  if not found or v_version.c4po_brief_json is null
     or v_version.c4po_brief_sha256 is null then
    raise exception 'TAAP: exact C4PO handoff snapshot is missing';
  end if;
  if encode(extensions.digest(convert_to(v_version.c4po_brief_json,'UTF8'),'sha256'),'hex')
     is distinct from v_version.c4po_brief_sha256 then
    raise exception 'TAAP: stored C4PO handoff snapshot failed digest verification';
  end if;

  select v.verifier_id into v_verifier
    from public.cg_emergent_verifications v
    join public.cg_profiles p on p.user_id=v.verifier_id
   where v.contribution_id=p_contribution_id
     and v.verified_version=v_item.current_version
     and v.passed=true
     and v.evidence_sha256=v_version.content_sha256
     and v.verifier_id<>v_item.creator_id
     and p.status='active'
     and p.role='verifier_c5po'
   order by v.created_at desc
   limit 1;
  if v_verifier is null then
    raise exception 'TAAP: an active independent C5PO verifier must have passed the exact current version';
  end if;

  if v_item.canonical_item_id is not null then
    select * into v_canonical from public.cg_knowledge_items
     where item_id=v_item.canonical_item_id;
    if found and v_canonical.source_contribution_id=p_contribution_id
       and v_canonical.source_contribution_version=v_item.current_version
       and v_canonical.deleted_at is null
       and v_canonical.status in ('verified','published') then
      return jsonb_build_object(
        'item_id',v_canonical.item_id,
        'status',v_canonical.status::text,
        'version_num',v_canonical.version_num,
        'source_version',v_item.current_version
      );
    end if;
  end if;

  insert into public.cg_knowledge_items(
    owner_id,created_by,title,body,classification,origin,status,
    is_orig_dingoos_principle,version_num,content_sha256,approved_by,
    verified_by_c5po,source_contribution_id,source_contribution_version
  ) values (
    v_item.creator_id,v_item.creator_id,v_item.title,v_version.content,
    'community'::public.cg_classification,'human_original'::public.cg_provenance_origin,
    'verified'::public.cg_knowledge_status,false,1,v_version.content_sha256,
    v_uid,v_verifier,p_contribution_id,v_item.current_version
  ) returning item_id into v_id;

  insert into public.cg_knowledge_versions(
    item_id,version_num,title,body,origin,status,content_sha256,recorded_by
  ) values (
    v_id,1,v_item.title,v_version.content,
    'human_original'::public.cg_provenance_origin,
    'verified'::public.cg_knowledge_status,v_version.content_sha256,v_uid
  );

  update public.cg_emergent_contributions
     set canonical_item_id=v_id,updated_at=now()
   where contribution_id=p_contribution_id;

  perform private.cg_append_audit(
    v_uid,v_role::text,'EMERGENT_STAGED_TO_CANONICAL',
    'cg_knowledge_items',v_id,
    'Stage independently verified emergent contribution for separate human publication',
    jsonb_build_object(
      'contribution_id',p_contribution_id,
      'source_version',v_item.current_version,
      'content_sha256',v_version.content_sha256,
      'c4po_brief_sha256',v_version.c4po_brief_sha256,
      'c5po_verifier_id',v_verifier
    )
  );

  return jsonb_build_object(
    'item_id',v_id,'status','verified','version_num',1,
    'source_version',v_item.current_version
  );
end;
$function$;

