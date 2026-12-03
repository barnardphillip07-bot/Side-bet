-- C5PO verification is evidence, not human approval.
-- This migration preserves the existing CommonGround contribution tables and audit chain.
create table if not exists public.cg_emergent_verifications (
  verification_id uuid primary key default gen_random_uuid(),
  contribution_id uuid not null references public.cg_emergent_contributions(contribution_id),
  verified_version integer not null check (verified_version > 0),
  verifier_id uuid not null references auth.users(id),
  passed boolean not null,
  evidence_sha256 text not null check (evidence_sha256 ~ '^[0-9a-f]{64}$'),
  notes text not null check (length(trim(notes)) between 3 and 2000),
  created_at timestamptz not null default now(),
  unique (contribution_id, verified_version, verifier_id)
);

alter table public.cg_emergent_verifications enable row level security;
revoke all on public.cg_emergent_verifications from anon, authenticated;
grant select on public.cg_emergent_verifications to authenticated;

drop policy if exists cg_emergent_verifications_active_read on public.cg_emergent_verifications;
create policy cg_emergent_verifications_active_read
  on public.cg_emergent_verifications
  for select to authenticated
  using (exists (
    select 1 from public.cg_profiles p
     where p.user_id = auth.uid() and p.status = 'active'
  ));

create or replace function public.cg_record_emergent_c5po_verification(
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
  v_id uuid;
begin
  select role into v_role
    from public.cg_profiles
   where user_id = v_uid and status = 'active';

  if v_uid is null or v_role is distinct from 'verifier_c5po'::public.cg_role then
    raise exception 'TAAP: independent C5PO verifier role required';
  end if;
  if p_evidence_sha256 !~ '^[0-9a-f]{64}$'
     or length(trim(coalesce(p_notes,''))) not between 3 and 2000 then
    raise exception 'TAAP: full evidence SHA-256 and review notes required';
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

  insert into public.cg_emergent_verifications(
    contribution_id, verified_version, verifier_id, passed, evidence_sha256, notes
  ) values (
    p_contribution_id, v_item.current_version, v_uid, p_passed,
    p_evidence_sha256, p_notes
  ) returning verification_id into v_id;

  perform private.cg_append_audit(
    v_uid, v_role::text, 'EMERGENT_C5PO_VERIFICATION_RECORDED',
    'cg_emergent_verifications', v_id, p_notes,
    jsonb_build_object(
      'contribution_id', p_contribution_id,
      'version', v_item.current_version,
      'passed', p_passed,
      'evidence_sha256', p_evidence_sha256
    )
  );
  return v_id;
end;
$function$;

revoke all on function public.cg_record_emergent_c5po_verification(uuid, boolean, text, text) from public, anon;
grant execute on function public.cg_record_emergent_c5po_verification(uuid, boolean, text, text) to authenticated;

-- Replace the existing transition function with the same workflow, but remove
-- verifier_c5po from the human approval permission set.
create or replace function public.cg_transition_emergent_contribution(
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
  if p_status not in ('developing','review','approved','archived','proposed')
     or length(trim(coalesce(p_reason,''))) not between 5 and 500 then
    raise exception 'TAAP: invalid transition or reason';
  end if;

  select * into v_item
    from public.cg_emergent_contributions
   where contribution_id = p_contribution_id
   for update;
  if not found then raise exception 'TAAP: contribution unavailable'; end if;

  if p_status = 'approved' then
    if v_role not in ('admin','educator') then
      raise exception 'TAAP: human approval requires educator or administrator';
    end if;
    if not exists (
      select 1 from public.cg_emergent_verifications v
       where v.contribution_id = p_contribution_id
         and v.verified_version = v_item.current_version
         and v.passed = true
         and v.verifier_id <> v_item.creator_id
    ) then
      raise exception 'TAAP: current version requires independent passing C5PO verification';
    end if;
  end if;
  if p_status = 'archived' and v_role not in ('admin','educator')
     and v_item.creator_id <> v_uid then
    raise exception 'TAAP: archive permission denied';
  end if;
  if p_status = 'review' and v_item.creator_id <> v_uid
     and v_role not in ('admin','educator') then
    raise exception 'TAAP: only contributor or educator can request review';
  end if;
  if p_status = 'developing' and v_item.status not in ('proposed','developing','review') then
    raise exception 'TAAP: invalid development transition';
  end if;
  if p_status = 'proposed' and v_item.status <> 'developing' then
    raise exception 'TAAP: only developing work can return to proposal';
  end if;

  update public.cg_emergent_contributions
     set status = p_status, updated_at = now()
   where contribution_id = p_contribution_id;

  perform private.cg_append_audit(
    v_uid, v_role::text, 'EMERGENT_STATUS_CHANGED',
    'cg_emergent_contributions', p_contribution_id, p_reason,
    jsonb_build_object('from',v_item.status,'to',p_status,'version',v_item.current_version)
  );
  return p_status;
end;
$function$;
