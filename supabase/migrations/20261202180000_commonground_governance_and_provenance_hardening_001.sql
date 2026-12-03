-- DingoOS CommonGround governance hardening.
-- Public RPCs are SECURITY INVOKER facades. Privileged implementations live in
-- the non-exposed private schema and retain explicit authenticated-role checks.
-- This preserves existing tables, version history and audit triggers.

-- 1. Restrict access to detailed C5PO review notes.
drop policy if exists cg_emergent_verifications_active_read
  on public.cg_emergent_verifications;
create policy cg_emergent_verifications_participant_review_read
  on public.cg_emergent_verifications
  for select to authenticated
  using (
    exists (
      select 1
        from public.cg_emergent_contributions c
       where c.contribution_id = cg_emergent_verifications.contribution_id
         and (
           c.creator_id = (select auth.uid())
           or cg_emergent_verifications.verifier_id = (select auth.uid())
           or exists (
             select 1
               from public.cg_profiles p
              where p.user_id = (select auth.uid())
                and p.status = 'active'
                and p.role in ('admin','educator')
           )
         )
    )
  );

-- 2. Version append now requires and persists the exact C4PO handoff snapshot.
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
  v_item public.cg_emergent_contributions%rowtype;
  v_next integer;
  v_hash text;
  v_brief_hash text;
begin
  if v_uid is null or not exists (
    select 1 from public.cg_profiles p
     where p.user_id = v_uid and p.status = 'active'
  ) then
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
  if v_item.status = 'approved'
     and private.cg_current_role() not in ('admin','educator') then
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

  -- Any version change invalidates earlier review/approval for that contribution.
  update public.cg_emergent_contributions
     set current_version = v_next,
         status = case when status in ('review','approved')
                       then 'developing' else status end,
         updated_at = now()
   where contribution_id = p_contribution_id;
  return v_next;
end;
$function$;

-- 3. Move the full-brief create implementation out of the exposed API schema.
create or replace function private.cg_create_emergent_contribution_with_brief_impl(
  p_title text,
  p_type text,
  p_content text,
  p_c4po_brief_json text,
  p_c4po_brief_sha256 text
) returns uuid
language plpgsql
security definer
set search_path to ''
as $function$
declare
  v_uid uuid := auth.uid();
  v_id uuid;
  v_hash text;
  v_brief_hash text;
begin
  if v_uid is null or not exists (
    select 1 from public.cg_profiles p
     where p.user_id = v_uid and p.status = 'active'
  ) then
    raise exception 'TAAP: active signed-in cohort member required';
  end if;
  if length(trim(coalesce(p_title,''))) not between 3 and 100
     or p_type is null or p_type not in ('idea','question','discovery','experiment','design')
     or length(trim(coalesce(p_content,''))) not between 10 and 4000
     or p_c4po_brief_json is null or octet_length(p_c4po_brief_json) > 100000
     or p_c4po_brief_sha256 is null
     or p_c4po_brief_sha256 !~ '^[0-9a-f]{64}$' then
    raise exception 'TAAP: title, type, content or C4PO brief is invalid';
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
  v_hash := encode(
    extensions.digest(convert_to(p_content,'UTF8'),'sha256'),'hex'
  );
  insert into public.cg_emergent_contributions(creator_id,title,contribution_type)
  values(v_uid,trim(p_title),p_type)
  returning contribution_id into v_id;

  insert into public.cg_emergent_versions(
    contribution_id,version_number,contributor_id,content,change_note,
    provenance,content_sha256,c4po_brief_sha256,c4po_brief_json
  ) values(
    v_id,1,v_uid,p_content,'Original spontaneous contribution',
    'human_contribution',v_hash,p_c4po_brief_sha256,p_c4po_brief_json
  );
  return v_id;
end;
$function$;

-- 4. Keep exact-version, independent C5PO validation in the private implementation.
create or replace function private.cg_record_emergent_c5po_verification_impl(
  p_contribution_id uuid,
  p_passed boolean,
  p_evidence_sha256 text,
  p_notes text
) returns uuid
language plpgsql
security definer
set search_path to ''
as $function$
declare
  v_uid uuid := auth.uid();
  v_role public.cg_role;
  v_item public.cg_emergent_contributions%rowtype;
  v_version public.cg_emergent_versions%rowtype;
  v_id uuid;
begin
  select role into v_role
    from public.cg_profiles
   where user_id = v_uid and status = 'active';
  if v_uid is null or v_role is distinct from 'verifier_c5po'::public.cg_role then
    raise exception 'TAAP: independent C5PO verifier role required';
  end if;
  if p_evidence_sha256 is null
     or p_evidence_sha256 !~ '^[0-9a-f]{64}$'
     or length(trim(coalesce(p_notes,''))) not between 3 and 2000
     or p_passed is null then
    raise exception 'TAAP: full evidence SHA-256, result and review notes required';
  end if;

  select * into v_item
    from public.cg_emergent_contributions
   where contribution_id = p_contribution_id
   for share;
  if not found then raise exception 'TAAP: contribution unavailable'; end if;
  if v_item.creator_id = v_uid then
    raise exception 'TAAP: contributor cannot independently verify own work';
  end if;
  if v_item.status not in ('review','developing') then
    raise exception 'TAAP: contribution is not in a reviewable state';
  end if;

  select * into v_version
    from public.cg_emergent_versions
   where contribution_id = p_contribution_id
     and version_number = v_item.current_version
   for share;
  if not found then raise exception 'TAAP: current contribution version unavailable'; end if;
  if v_version.content_sha256 is distinct from p_evidence_sha256 then
    raise exception 'TAAP: evidence digest must match the exact current contribution version';
  end if;

  insert into public.cg_emergent_verifications(
    contribution_id,verified_version,verifier_id,passed,evidence_sha256,notes
  ) values(
    p_contribution_id,v_item.current_version,v_uid,p_passed,p_evidence_sha256,p_notes
  ) returning verification_id into v_id;

  perform private.cg_append_audit(
    v_uid,v_role::text,'EMERGENT_C5PO_VERIFICATION_RECORDED',
    'cg_emergent_verifications',v_id,p_notes,
    jsonb_build_object(
      'contribution_id',p_contribution_id,
      'version',v_item.current_version,
      'passed',p_passed,
      'evidence_sha256',p_evidence_sha256
    )
  );
  return v_id;
end;
$function$;

-- 5. State machine: only contributors/coordinators develop or request review;
-- only educators/admins approve; approval requires active independent C5PO evidence.
create or replace function private.cg_transition_emergent_contribution_impl(
  p_contribution_id uuid,
  p_status text,
  p_reason text
) returns text
language plpgsql
security definer
set search_path to ''
as $function$
declare
  v_uid uuid := auth.uid();
  v_item public.cg_emergent_contributions%rowtype;
  v_role public.cg_role;
begin
  select role into v_role
    from public.cg_profiles
   where user_id = v_uid and status = 'active';
  if v_uid is null or v_role is null then
    raise exception 'TAAP: active signed-in cohort member required';
  end if;
  if p_status is null
     or p_status not in ('developing','review','approved','archived','proposed')
     or length(trim(coalesce(p_reason,''))) not between 5 and 500 then
    raise exception 'TAAP: invalid transition or auditable reason';
  end if;

  select * into v_item
    from public.cg_emergent_contributions
   where contribution_id = p_contribution_id
   for update;
  if not found then raise exception 'TAAP: contribution unavailable'; end if;
  if v_item.status = 'archived' then
    raise exception 'TAAP: archived contributions cannot be reopened through this transition';
  end if;
  if p_status = v_item.status then
    raise exception 'TAAP: contribution is already in the requested state';
  end if;

  if p_status in ('developing','review','proposed') then
    if v_uid <> v_item.creator_id and v_role not in ('admin','educator') then
      raise exception 'TAAP: contributor or educator permission required';
    end if;
  end if;

  if p_status = 'developing'
     and v_item.status not in ('proposed','developing','review') then
    raise exception 'TAAP: invalid development transition';
  end if;
  if p_status = 'review'
     and v_item.status not in ('proposed','developing') then
    raise exception 'TAAP: only proposed or developing work can enter review';
  end if;
  if p_status = 'proposed' and v_item.status <> 'developing' then
    raise exception 'TAAP: only developing work can return to proposal';
  end if;

  if p_status = 'approved' then
    if v_role not in ('admin','educator') then
      raise exception 'TAAP: human approval requires educator or administrator';
    end if;
    if v_item.status <> 'review' then
      raise exception 'TAAP: only reviewed contributions can be approved';
    end if;
    if not exists (
      select 1
        from public.cg_emergent_verifications v
        join public.cg_profiles verifier
          on verifier.user_id = v.verifier_id
         and verifier.status = 'active'
         and verifier.role = 'verifier_c5po'
        join public.cg_emergent_versions ev
          on ev.contribution_id = v.contribution_id
         and ev.version_number = v.verified_version
       where v.contribution_id = p_contribution_id
         and v.verified_version = v_item.current_version
         and v.passed = true
         and v.evidence_sha256 = ev.content_sha256
         and v.verifier_id <> v_item.creator_id
    ) then
      raise exception 'TAAP: current version requires passing evidence from an active independent C5PO verifier';
    end if;
  end if;

  if p_status = 'archived'
     and v_role not in ('admin','educator')
     and v_item.creator_id <> v_uid then
    raise exception 'TAAP: archive permission denied';
  end if;
  if p_status = 'archived' and v_item.status = 'approved'
     and v_role not in ('admin','educator') then
    raise exception 'TAAP: only an educator or administrator may archive approved knowledge';
  end if;

  update public.cg_emergent_contributions
     set status = p_status, updated_at = now()
   where contribution_id = p_contribution_id;

  perform private.cg_append_audit(
    v_uid,v_role::text,'EMERGENT_STATUS_CHANGED',
    'cg_emergent_contributions',p_contribution_id,p_reason,
    jsonb_build_object('from',v_item.status,'to',p_status,'version',v_item.current_version)
  );
  return p_status;
end;
$function$;

-- 6. Exposed RPCs are invoker wrappers; sensitive table changes happen only
-- in the authenticated, role-checking private implementations.
create or replace function public.cg_add_emergent_version(
  p_contribution_id uuid,
  p_content text,
  p_change_note text,
  p_c4po_brief_json text,
  p_c4po_brief_sha256 text
) returns integer
language sql
security invoker
set search_path to ''
as $function$
  select private.cg_add_emergent_version_impl(
    p_contribution_id,p_content,p_change_note,p_c4po_brief_json,p_c4po_brief_sha256
  );
$function$;

create or replace function public.cg_create_emergent_contribution_with_brief(
  p_title text,
  p_type text,
  p_content text,
  p_c4po_brief_json text,
  p_c4po_brief_sha256 text
) returns uuid
language sql
security invoker
set search_path to ''
as $function$
  select private.cg_create_emergent_contribution_with_brief_impl(
    p_title,p_type,p_content,p_c4po_brief_json,p_c4po_brief_sha256
  );
$function$;

create or replace function public.cg_record_emergent_c5po_verification(
  p_contribution_id uuid,
  p_passed boolean,
  p_evidence_sha256 text,
  p_notes text
) returns uuid
language sql
security invoker
set search_path to ''
as $function$
  select private.cg_record_emergent_c5po_verification_impl(
    p_contribution_id,p_passed,p_evidence_sha256,p_notes
  );
$function$;

create or replace function public.cg_transition_emergent_contribution(
  p_contribution_id uuid,
  p_status text,
  p_reason text
) returns text
language sql
security invoker
set search_path to ''
as $function$
  select private.cg_transition_emergent_contribution_impl(
    p_contribution_id,p_status,p_reason
  );
$function$;

-- Retire the old brief-less overloads.
revoke all on function public.cg_add_emergent_version(uuid,text,text)
  from public,anon,authenticated,service_role;
revoke all on function public.cg_create_emergent_contribution_with_brief(text,text,text,text)
  from public,anon,authenticated,service_role;

-- Least-privilege execution grants.
revoke all on function public.cg_add_emergent_version(uuid,text,text,text,text)
  from public,anon,authenticated,service_role;
revoke all on function public.cg_create_emergent_contribution_with_brief(text,text,text,text,text)
  from public,anon,authenticated,service_role;
revoke all on function public.cg_record_emergent_c5po_verification(uuid,boolean,text,text)
  from public,anon,authenticated,service_role;
revoke all on function public.cg_transition_emergent_contribution(uuid,text,text)
  from public,anon,authenticated,service_role;

grant execute on function public.cg_add_emergent_version(uuid,text,text,text,text) to authenticated;
grant execute on function public.cg_create_emergent_contribution_with_brief(text,text,text,text,text) to authenticated;
grant execute on function public.cg_record_emergent_c5po_verification(uuid,boolean,text,text) to authenticated;
grant execute on function public.cg_transition_emergent_contribution(uuid,text,text) to authenticated;

grant usage on schema private to authenticated;
revoke all on function private.cg_add_emergent_version_impl(uuid,text,text,text,text)
  from public,anon,authenticated,service_role;
revoke all on function private.cg_create_emergent_contribution_with_brief_impl(text,text,text,text,text)
  from public,anon,authenticated,service_role;
revoke all on function private.cg_record_emergent_c5po_verification_impl(uuid,boolean,text,text)
  from public,anon,authenticated,service_role;
revoke all on function private.cg_transition_emergent_contribution_impl(uuid,text,text)
  from public,anon,authenticated,service_role;

grant execute on function private.cg_add_emergent_version_impl(uuid,text,text,text,text) to authenticated;
grant execute on function private.cg_create_emergent_contribution_with_brief_impl(text,text,text,text,text) to authenticated;
grant execute on function private.cg_record_emergent_c5po_verification_impl(uuid,boolean,text,text) to authenticated;
grant execute on function private.cg_transition_emergent_contribution_impl(uuid,text,text) to authenticated;

-- 7. Cover the public foreign keys Supabase identified as unindexed.
create index if not exists cg_emergent_verifications_verifier_id_idx
  on public.cg_emergent_verifications(verifier_id);
create index if not exists cg_emergent_versions_contributor_id_idx
  on public.cg_emergent_versions(contributor_id);

create index if not exists cg_exchanges_accepted_by_idx
  on public.cg_exchanges(accepted_by);
create index if not exists cg_exchanges_offer_owner_id_idx
  on public.cg_exchanges(offer_owner_id);
create index if not exists cg_exchanges_proposed_by_idx
  on public.cg_exchanges(proposed_by);
create index if not exists cg_exchanges_request_id_idx
  on public.cg_exchanges(request_id);
create index if not exists cg_exchanges_request_owner_id_idx
  on public.cg_exchanges(request_owner_id);

create index if not exists cg_learning_notes_contributor_id_idx
  on public.cg_learning_notes(contributor_id);
create index if not exists cg_learning_notes_exchange_id_idx
  on public.cg_learning_notes(exchange_id);
create index if not exists cg_moderation_actions_moderator_id_idx
  on public.cg_moderation_actions(moderator_id);

create index if not exists cg_safety_appeals_appellant_id_idx
  on public.cg_safety_appeals(appellant_id);
create index if not exists cg_safety_appeals_decided_by_idx
  on public.cg_safety_appeals(decided_by);

create index if not exists cg_safety_reports_assigned_to_idx
  on public.cg_safety_reports(assigned_to);
create index if not exists cg_safety_reports_resolved_by_idx
  on public.cg_safety_reports(resolved_by);
create index if not exists cg_safety_reports_target_entry_id_idx
  on public.cg_safety_reports(target_entry_id);
create index if not exists cg_safety_reports_target_user_id_idx
  on public.cg_safety_reports(target_user_id);
