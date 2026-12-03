-- Governed emergent-to-canonical knowledge handoff.
-- CommonGround remains the capture/staging surface. TAAP cg_knowledge_items and
-- cg_knowledge_versions remain the single published knowledge record store.
-- This adds exact source pointers; it does not copy data into a second ledger.

alter table public.cg_emergent_contributions
  add column if not exists approved_by uuid references auth.users(id) on delete restrict,
  add column if not exists approved_at timestamptz,
  add column if not exists published_by uuid references auth.users(id) on delete restrict,
  add column if not exists published_at timestamptz,
  add column if not exists canonical_item_id uuid;

alter table public.cg_knowledge_items
  add column if not exists source_contribution_id uuid,
  add column if not exists source_contribution_version integer;

do $$
begin
  if not exists (
    select 1 from pg_constraint
     where conname='cg_emergent_contributions_canonical_item_id_fkey'
       and conrelid='public.cg_emergent_contributions'::regclass
  ) then
    alter table public.cg_emergent_contributions
      add constraint cg_emergent_contributions_canonical_item_id_fkey
      foreign key(canonical_item_id) references public.cg_knowledge_items(item_id)
      on delete restrict;
  end if;
  if not exists (
    select 1 from pg_constraint
     where conname='cg_knowledge_items_source_contribution_id_fkey'
       and conrelid='public.cg_knowledge_items'::regclass
  ) then
    alter table public.cg_knowledge_items
      add constraint cg_knowledge_items_source_contribution_id_fkey
      foreign key(source_contribution_id) references public.cg_emergent_contributions(contribution_id)
      on delete restrict;
  end if;
  if not exists (
    select 1 from pg_constraint
     where conname='cg_knowledge_items_source_version_check'
       and conrelid='public.cg_knowledge_items'::regclass
  ) then
    alter table public.cg_knowledge_items
      add constraint cg_knowledge_items_source_version_check
      check (
        (source_contribution_id is null and source_contribution_version is null)
        or
        (source_contribution_id is not null and source_contribution_version > 0)
      );
  end if;
end $$;

create unique index if not exists cg_knowledge_items_source_contribution_version_uidx
  on public.cg_knowledge_items(source_contribution_id,source_contribution_version)
  where source_contribution_id is not null;
create index if not exists cg_emergent_contributions_canonical_item_idx
  on public.cg_emergent_contributions(canonical_item_id)
  where canonical_item_id is not null;

alter table public.cg_emergent_contributions
  drop constraint if exists cg_emergent_contributions_status_check;
alter table public.cg_emergent_contributions
  add constraint cg_emergent_contributions_status_check
  check (status = any (array['proposed','developing','review','approved','published','archived']));

-- Version changes reopen review/approval/publication and detach the current
-- prepared canonical pointer. Already-published canonical versions remain immutable.
create or replace function private.cg_add_emergent_version_impl(
  p_contribution_id uuid,
  p_content text,
  p_change_note text,
  p_c4po_brief_json text,
  p_c4po_brief_sha256 text
) returns integer
language plpgsql security definer set search_path to ''
as $function$
declare
  v_uid uuid:=auth.uid();
  v_role public.cg_role;
  v_item public.cg_emergent_contributions%rowtype;
  v_next integer;
  v_hash text;
  v_brief_hash text;
begin
  select p.role into v_role from public.cg_profiles p
   where p.user_id=v_uid and p.status='active';
  if v_uid is null or v_role is null then
    raise exception 'TAAP: active signed-in cohort member required';
  end if;
  if length(trim(coalesce(p_content,''))) not between 10 and 4000
     or length(trim(coalesce(p_change_note,''))) not between 3 and 500
     or p_c4po_brief_json is null or octet_length(p_c4po_brief_json)>100000
     or p_c4po_brief_sha256 is null or p_c4po_brief_sha256 !~ '^[0-9a-f]{64}$' then
    raise exception 'TAAP: content, change note or C4PO snapshot is invalid';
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

  select * into v_item from public.cg_emergent_contributions
   where contribution_id=p_contribution_id for update;
  if not found or v_item.status='archived' then
    raise exception 'TAAP: contribution unavailable';
  end if;
  if v_item.creator_id is distinct from v_uid and v_role not in ('admin','educator') then
    raise exception 'TAAP: only the contribution owner or an educator/administrator may append a version';
  end if;
  if v_item.status in ('approved','published') and v_role not in ('admin','educator') then
    raise exception 'TAAP: approved or published knowledge requires educator-controlled reopening';
  end if;

  v_next:=v_item.current_version+1;
  v_hash:=encode(extensions.digest(convert_to(p_content,'UTF8'),'sha256'),'hex');
  insert into public.cg_emergent_versions(
    contribution_id,version_number,contributor_id,content,change_note,
    provenance,content_sha256,c4po_brief_sha256,c4po_brief_json
  ) values (
    p_contribution_id,v_next,v_uid,p_content,p_change_note,
    'human_contribution',v_hash,p_c4po_brief_sha256,p_c4po_brief_json
  );

  update public.cg_emergent_contributions
     set current_version=v_next,
         status=case when status in ('review','approved','published')
                     then 'developing' else status end,
         canonical_item_id=null,
         approved_by=null,
         approved_at=null,
         published_by=null,
         published_at=null,
         updated_at=now()
   where contribution_id=p_contribution_id;
  return v_next;
end;
$function$;

-- Stage a C5PO-verified, human-approved source version into the existing TAAP
-- canonical knowledge store. This is not publication; the item remains VERIFIED.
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
    'community'::public.cg_classification,'c5po_verified'::public.cg_provenance_origin,
    'verified'::public.cg_knowledge_status,false,1,v_version.content_sha256,
    v_uid,v_verifier,p_contribution_id,v_item.current_version
  ) returning item_id into v_id;

  insert into public.cg_knowledge_versions(
    item_id,version_num,title,body,origin,status,content_sha256,recorded_by
  ) values (
    v_id,1,v_item.title,v_version.content,
    'c5po_verified'::public.cg_provenance_origin,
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

-- Only permit TAAP publication of a source-linked item if its exact source
-- contribution is still approved at the version pinned by the canonical row.
create or replace function private.cg_guard_source_linked_knowledge_publish()
returns trigger
language plpgsql security definer set search_path to ''
as $function$
declare
  v_item public.cg_emergent_contributions%rowtype;
  v_verifier uuid;
begin
  if new.status='published'::public.cg_knowledge_status
     and old.status is distinct from new.status
     and new.source_contribution_id is not null then
    if new.deleted_at is not null then
      raise exception 'TAAP: deleted canonical items cannot be published';
    end if;
    select * into v_item from public.cg_emergent_contributions
     where contribution_id=new.source_contribution_id;
    if not found or v_item.status<>'approved'
       or v_item.current_version is distinct from new.source_contribution_version then
      raise exception 'TAAP: source contribution is no longer approved at this exact version';
    end if;
    select v.verifier_id into v_verifier
      from public.cg_emergent_verifications v
      join public.cg_profiles p on p.user_id=v.verifier_id
     where v.contribution_id=v_item.contribution_id
       and v.verified_version=v_item.current_version
       and v.passed=true
       and v.evidence_sha256=new.content_sha256
       and v.verifier_id<>v_item.creator_id
       and p.status='active'
       and p.role='verifier_c5po'
     order by v.created_at desc
     limit 1;
    if v_verifier is null or new.verified_by_c5po is distinct from v_verifier then
      raise exception 'TAAP: canonical publication requires an active independent C5PO verifier for the exact content';
    end if;
  end if;
  return new;
end;
$function$;

drop trigger if exists cg_guard_source_linked_knowledge_publish
  on public.cg_knowledge_items;
create trigger cg_guard_source_linked_knowledge_publish
before update of status on public.cg_knowledge_items
for each row execute function private.cg_guard_source_linked_knowledge_publish();

-- Finalise the staging record only after TAAP has actually published the
-- canonical item. Idempotent so a client retry cannot create duplicate records.
create or replace function private.cg_finalize_emergent_publication_impl(
  p_contribution_id uuid
) returns uuid
language plpgsql security definer set search_path to ''
as $function$
declare
  v_uid uuid:=auth.uid();
  v_role public.cg_role;
  v_item public.cg_emergent_contributions%rowtype;
  v_knowledge public.cg_knowledge_items%rowtype;
begin
  select role into v_role from public.cg_profiles
   where user_id=v_uid and status='active';
  if v_uid is null or v_role not in ('admin','educator') then
    raise exception 'TAAP: educator or administrator required';
  end if;
  select * into v_item from public.cg_emergent_contributions
   where contribution_id=p_contribution_id for update;
  if not found or v_item.canonical_item_id is null then
    raise exception 'TAAP: canonical knowledge mapping unavailable';
  end if;
  select * into v_knowledge from public.cg_knowledge_items
   where item_id=v_item.canonical_item_id;
  if not found or v_knowledge.status<>'published'
     or v_knowledge.source_contribution_id is distinct from p_contribution_id
     or v_knowledge.source_contribution_version is distinct from v_item.current_version then
    raise exception 'TAAP: canonical TAAP item has not been published for the current source version';
  end if;
  if v_item.status='published' then
    return v_knowledge.item_id;
  end if;
  if v_item.status<>'approved' then
    raise exception 'TAAP: source contribution is not in approved state';
  end if;
  update public.cg_emergent_contributions
     set status='published',published_by=v_uid,published_at=now(),updated_at=now()
   where contribution_id=p_contribution_id;
  perform private.cg_append_audit(
    v_uid,v_role::text,'EMERGENT_PUBLICATION_FINALISED',
    'cg_emergent_contributions',p_contribution_id,
    'Finalise source lifecycle after canonical TAAP publication',
    jsonb_build_object('canonical_item_id',v_knowledge.item_id,
      'source_version',v_item.current_version)
  );
  return v_knowledge.item_id;
end;
$function$;

-- Public API endpoints are invoker wrappers over guarded private implementations.
create or replace function public.cg_stage_emergent_for_publication(
  p_contribution_id uuid
) returns jsonb
language sql security invoker set search_path to ''
as $function$
  select private.cg_stage_emergent_for_publication_impl(p_contribution_id);
$function$;

create or replace function public.cg_finalize_emergent_publication(
  p_contribution_id uuid
) returns uuid
language sql security invoker set search_path to ''
as $function$
  select private.cg_finalize_emergent_publication_impl(p_contribution_id);
$function$;

revoke all on function public.cg_stage_emergent_for_publication(uuid)
  from public,anon,authenticated,service_role;
revoke all on function public.cg_finalize_emergent_publication(uuid)
  from public,anon,authenticated,service_role;
grant execute on function public.cg_stage_emergent_for_publication(uuid)
  to authenticated;
grant execute on function public.cg_finalize_emergent_publication(uuid)
  to authenticated;

grant usage on schema private to authenticated;
revoke all on function private.cg_stage_emergent_for_publication_impl(uuid)
  from public,anon,authenticated,service_role;
revoke all on function private.cg_finalize_emergent_publication_impl(uuid)
  from public,anon,authenticated,service_role;
grant execute on function private.cg_stage_emergent_for_publication_impl(uuid)
  to authenticated;
grant execute on function private.cg_finalize_emergent_publication_impl(uuid)
  to authenticated;
