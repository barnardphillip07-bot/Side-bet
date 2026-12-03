-- CommonGround TAAP foundation. Applied to commonground-app-poc on 2026-12-02.
-- Source migration for invitation-gated identity, classified knowledge, provenance,
-- version history, emergency AI suspension and serialised hash-chained audit.
create extension if not exists pgcrypto with schema extensions;
create schema if not exists private;
revoke all on schema private from public, anon, authenticated;
grant usage on schema private to service_role;

do $$ begin create type public.cg_role as enum ('admin','educator','participant','verifier_c5po');
exception when duplicate_object then null; end $$;
do $$ begin create type public.cg_classification as enum ('public','community','confidential','restricted');
exception when duplicate_object then null; end $$;
do $$ begin create type public.cg_provenance_origin as enum ('human_original','ai_proposal','human_approved','c5po_verified');
exception when duplicate_object then null; end $$;
do $$ begin create type public.cg_knowledge_status as enum ('submitted','approved','verified','published');
exception when duplicate_object then null; end $$;

create table public.cg_profiles (
  user_id uuid primary key references auth.users(id) on delete restrict,
  role public.cg_role not null default 'participant',
  status text not null default 'pending' check (status in ('pending','active','suspended')),
  consent_accepted_at timestamptz,
  consent_version text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
alter table public.cg_profiles enable row level security;
create policy "profile owner reads own profile"
on public.cg_profiles for select to authenticated
using (user_id = (select auth.uid()));

create table public.cg_knowledge_items (
  item_id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete restrict,
  created_by uuid references auth.users(id) on delete restrict,
  title text not null check (length(title) between 1 and 180),
  body text not null check (length(body) between 1 and 20000),
  classification public.cg_classification not null default 'community',
  origin public.cg_provenance_origin not null,
  status public.cg_knowledge_status not null default 'submitted',
  is_orig_dingoos_principle boolean not null default false,
  version_num integer not null default 1 check (version_num > 0),
  content_sha256 text not null check (content_sha256 ~ '^[0-9a-f]{64}$'),
  approved_by uuid references auth.users(id) on delete restrict,
  verified_by_c5po uuid references auth.users(id) on delete restrict,
  deleted_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint cg_no_ai_claim_of_original check (
    not (is_orig_dingoos_principle and origin = 'ai_proposal')
  ),
  constraint cg_verified_requires_approval check (
    status not in ('verified','published') or (approved_by is not null and verified_by_c5po is not null)
  )
);
create index cg_knowledge_owner_idx on public.cg_knowledge_items(owner_id, created_at desc);
create index cg_knowledge_visibility_idx on public.cg_knowledge_items(classification, status) where deleted_at is null;
alter table public.cg_knowledge_items enable row level security;
create or replace function public.cg_current_role()
returns public.cg_role
language sql stable security definer
set search_path = ''
as $
  select p.role from public.cg_profiles p
  where p.user_id = (select auth.uid()) and p.status = 'active'
$;
revoke all on function public.cg_current_role() from public, anon;
grant execute on function public.cg_current_role() to authenticated;

create policy "active users read permitted knowledge"
on public.cg_knowledge_items for select to authenticated
using (
  deleted_at is null
  and exists (select 1 from public.cg_profiles p
              where p.user_id = (select auth.uid()) and p.status = 'active')
  and (
    owner_id = (select auth.uid())
    or (classification in ('public','community') and status = 'published')
    or (classification = 'confidential' and public.cg_current_role() in ('admin','educator','verifier_c5po'))
    or (classification = 'restricted' and public.cg_current_role() in ('admin','verifier_c5po'))
  )
);
create policy "public published knowledge is readable"
on public.cg_knowledge_items for select to anon
using (deleted_at is null and classification = 'public' and status = 'published');

create table public.cg_knowledge_versions (
  version_id uuid primary key default gen_random_uuid(),
  item_id uuid not null references public.cg_knowledge_items(item_id) on delete restrict,
  version_num integer not null,
  title text not null,
  body text not null,
  origin public.cg_provenance_origin not null,
  status public.cg_knowledge_status not null,
  content_sha256 text not null,
  recorded_by uuid references auth.users(id) on delete restrict,
  created_at timestamptz not null default now(),
  unique(item_id, version_num)
);
alter table public.cg_knowledge_versions enable row level security;
create policy "active owners and reviewers read knowledge versions"
on public.cg_knowledge_versions for select to authenticated
using (
  exists (
    select 1 from public.cg_knowledge_items k
    where k.item_id = cg_knowledge_versions.item_id and k.deleted_at is null
      and (
        k.owner_id = (select auth.uid())
        or (k.classification in ('public','community') and k.status = 'published')
        or (k.classification = 'confidential' and public.cg_current_role() in ('admin','educator','verifier_c5po'))
        or (k.classification = 'restricted' and public.cg_current_role() in ('admin','verifier_c5po'))
      )
  )
);

create table private.cg_invitations (
  invite_id uuid primary key default gen_random_uuid(),
  email_normalised text not null,
  assigned_role public.cg_role not null check (assigned_role in ('educator','participant')),
  token_sha256 text not null unique check (token_sha256 ~ '^[0-9a-f]{64}$'),
  invited_by uuid not null references auth.users(id) on delete restrict,
  expires_at timestamptz not null,
  redeemed_at timestamptz,
  revoked_at timestamptz,
  created_at timestamptz not null default now()
);
create index cg_invites_email_pending_idx on private.cg_invitations(email_normalised, expires_at)
where redeemed_at is null and revoked_at is null;

create table private.cg_privacy_consents (
  consent_id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete restrict,
  consent_type text not null check (consent_type in ('privacy_notice','community_terms')),
  consent_version text not null,
  accepted_at timestamptz not null default now(),
  withdrawn_at timestamptz,
  unique(user_id, consent_type, consent_version)
);

create table private.cg_governance_state (
  id integer primary key check (id = 1),
  ai_suspended boolean not null default true,
  suspension_reason text not null default 'Initial fail-closed state until governance is configured',
  updated_by uuid references auth.users(id) on delete restrict,
  updated_at timestamptz not null default now()
);
insert into private.cg_governance_state(id, ai_suspended)
values (1,true) on conflict (id) do nothing;

create table private.cg_audit_head (
  id integer primary key check (id = 1),
  last_seq bigint not null default 0,
  last_hash text not null default 'GENESIS_DINGOOS_TAAP_000000000000'
);
insert into private.cg_audit_head(id) values (1) on conflict (id) do nothing;

create table private.cg_audit_log (
  seq bigint primary key,
  event_id uuid not null unique default gen_random_uuid(),
  actor_id uuid references auth.users(id) on delete restrict,
  actor_role text not null,
  action text not null,
  target_table text not null,
  target_id uuid,
  reason text not null,
  metadata jsonb not null default '{}'::jsonb,
  prev_hash text not null,
  entry_hash text not null check (entry_hash ~ '^[0-9a-f]{64}$'),
  created_at timestamptz not null
);

create or replace function private.cg_append_audit(
  p_actor_id uuid, p_actor_role text, p_action text, p_target_table text,
  p_target_id uuid, p_reason text, p_metadata jsonb default '{}'::jsonb
) returns bigint
language plpgsql security definer set search_path = ''
as $$
declare
  v_seq bigint; v_prev text; v_created timestamptz := clock_timestamp();
  v_payload text; v_hash text;
begin
  select h.last_seq, h.last_hash into v_seq, v_prev
  from private.cg_audit_head h where h.id = 1 for update;
  v_seq := v_seq + 1;
  v_payload := jsonb_build_object(
    'seq',v_seq,'actor_id',p_actor_id,'actor_role',p_actor_role,'action',p_action,
    'target_table',p_target_table,'target_id',p_target_id,'reason',p_reason,
    'metadata',coalesce(p_metadata,'{}'::jsonb),
    'created_at',to_char(v_created at time zone 'UTC','YYYY-MM-DD"T"HH24:MI:SS.US"Z"')
  )::text;
  v_hash := encode(extensions.digest(convert_to(v_prev || '|' || v_payload,'UTF8'),'sha256'),'hex');
  insert into private.cg_audit_log(
    seq,actor_id,actor_role,action,target_table,target_id,reason,metadata,prev_hash,entry_hash,created_at
  ) values (v_seq,p_actor_id,p_actor_role,p_action,p_target_table,p_target_id,p_reason,
            coalesce(p_metadata,'{}'::jsonb),v_prev,v_hash,v_created);
  update private.cg_audit_head set last_seq=v_seq,last_hash=v_hash where id=1;
  return v_seq;
end;
$$;
revoke all on function private.cg_append_audit(uuid,text,text,text,uuid,text,jsonb)
from public,anon,authenticated,service_role;

create or replace function public.cg_taap_invite(
  p_inviter_id uuid,p_email text,p_assigned_role public.cg_role,
  p_token_sha256 text,p_expires_at timestamptz,p_mfa_verified boolean
) returns uuid
language plpgsql security definer set search_path = ''
as $$
declare v_role public.cg_role; v_id uuid;
begin
  select p.role into v_role from public.cg_profiles p
  where p.user_id=p_inviter_id and p.status='active';
  if v_role is null or v_role not in ('admin','educator') then raise exception 'TAAP: inviter is not authorised'; end if;
  if v_role='admin' and not coalesce(p_mfa_verified,false) then raise exception 'TAAP: administrator MFA required'; end if;
  if p_assigned_role not in ('educator','participant') then raise exception 'TAAP: this role cannot be assigned by invitation'; end if;
  if v_role='educator' and p_assigned_role<>'participant' then raise exception 'TAAP: educators may invite participants only'; end if;
  if p_email is null or position('@' in p_email)<2 then raise exception 'TAAP: valid email required'; end if;
  if p_expires_at<=now() or p_expires_at>now()+interval '7 days' then raise exception 'TAAP: invitation expiry must be within seven days'; end if;
  if p_token_sha256 !~ '^[0-9a-f]{64}$' then raise exception 'TAAP: invalid invitation token digest'; end if;
  insert into private.cg_invitations(email_normalised,assigned_role,token_sha256,invited_by,expires_at)
  values(lower(trim(p_email)),p_assigned_role,p_token_sha256,p_inviter_id,p_expires_at)
  returning invite_id into v_id;
  perform private.cg_append_audit(p_inviter_id,v_role::text,'INVITATION_CREATED',
    'cg_invitations',v_id,'Invitation created',
    jsonb_build_object('email_sha256',encode(extensions.digest(convert_to(lower(trim(p_email)),'UTF8'),'sha256'),'hex'),
                       'assigned_role',p_assigned_role,'expires_at',p_expires_at));
  return v_id;
end;
$$;

create or replace function public.cg_taap_redeem_invitation(
  p_user_id uuid,p_email text,p_token_sha256 text,p_consent_version text,p_consent boolean
) returns public.cg_role
language plpgsql security definer set search_path = ''
as $$
declare v_inv private.cg_invitations%rowtype;
begin
  if p_user_id is null or p_email is null or p_consent is distinct from true
     or nullif(trim(p_consent_version),'') is null then
    raise exception 'TAAP: verified identity and explicit current consent required';
  end if;
  select * into v_inv from private.cg_invitations i
  where i.token_sha256=p_token_sha256 and i.email_normalised=lower(trim(p_email))
    and i.redeemed_at is null and i.revoked_at is null and i.expires_at>now()
  for update;
  if not found then raise exception 'TAAP: invitation invalid, expired, revoked, or already redeemed'; end if;
  update private.cg_invitations set redeemed_at=now() where invite_id=v_inv.invite_id;
  insert into public.cg_profiles(user_id,role,status,consent_accepted_at,consent_version)
  values(p_user_id,v_inv.assigned_role,'active',now(),p_consent_version)
  on conflict(user_id) do update set role=excluded.role,status='active',
    consent_accepted_at=excluded.consent_accepted_at,consent_version=excluded.consent_version,updated_at=now();
  insert into private.cg_privacy_consents(user_id,consent_type,consent_version)
  values(p_user_id,'privacy_notice',p_consent_version),(p_user_id,'community_terms',p_consent_version)
  on conflict do nothing;
  perform private.cg_append_audit(p_user_id,v_inv.assigned_role::text,'INVITATION_REDEEMED',
    'cg_invitations',v_inv.invite_id,'Invitation redeemed after verified email and consent',
    jsonb_build_object('consent_version',p_consent_version));
  return v_inv.assigned_role;
end;
$$;

create or replace function public.cg_taap_apply_action(
  p_actor_id uuid,p_action text,p_item_id uuid default null,p_owner_id uuid default null,
  p_title text default null,p_body text default null,
  p_classification public.cg_classification default 'community',
  p_is_orig_dingoos_principle boolean default false,p_reason text default null,
  p_mfa_verified boolean default false
) returns uuid
language plpgsql security definer set search_path = ''
as $$
declare
  v_role public.cg_role; v_item public.cg_knowledge_items%rowtype;
  v_id uuid; v_ai_suspended boolean; v_hash text;
begin
  if p_action not in ('submit','ai_propose','approve','verify','publish','soft_delete','restore','suspend_ai','resume_ai') then
    raise exception 'TAAP: unsupported action';
  end if;
  if nullif(trim(p_reason),'') is null then raise exception 'TAAP: an auditable reason is required'; end if;

  if p_action='ai_propose' then
    select s.ai_suspended into v_ai_suspended from private.cg_governance_state s where s.id=1;
    if coalesce(v_ai_suspended,true) then raise exception 'TAAP: AI is suspended'; end if;
    if p_owner_id is null or not exists (
      select 1 from public.cg_profiles p where p.user_id=p_owner_id and p.status='active'
        and p.role in ('admin','educator','participant')
    ) then raise exception 'TAAP: active human owner required for AI proposal'; end if;
    if nullif(trim(p_title),'') is null or nullif(trim(p_body),'') is null
      or length(p_title)>180 or length(p_body)>20000 then raise exception 'TAAP: valid title and body required'; end if;
    if coalesce(p_is_orig_dingoos_principle,false) then raise exception 'TAAP: AI cannot claim original principles'; end if;
    v_hash := encode(extensions.digest(convert_to(p_title || E'\n' || p_body,'UTF8'),'sha256'),'hex');
    insert into public.cg_knowledge_items(owner_id,created_by,title,body,classification,origin,status,is_orig_dingoos_principle,content_sha256)
    values(p_owner_id,null,p_title,p_body,coalesce(p_classification,'community'),'ai_proposal','submitted',false,v_hash)
    returning item_id into v_id;
    insert into public.cg_knowledge_versions(item_id,version_num,title,body,origin,status,content_sha256,recorded_by)
    values(v_id,1,p_title,p_body,'ai_proposal','submitted',v_hash,null);
    perform private.cg_append_audit(null,'ai_c4po','AI_PROPOSAL_CREATED','cg_knowledge_items',v_id,p_reason,
      jsonb_build_object('owner_id',p_owner_id,'content_sha256',v_hash));
    return v_id;
  end if;

  if p_actor_id is null then raise exception 'TAAP: authenticated human actor required'; end if;
  select p.role into v_role from public.cg_profiles p
  where p.user_id=p_actor_id and p.status='active';
  if v_role is null then raise exception 'TAAP: active authorised profile required'; end if;
  if v_role='admin' and not coalesce(p_mfa_verified,false) then raise exception 'TAAP: administrator MFA required'; end if;

  if p_action in ('suspend_ai','resume_ai') then
    if v_role<>'admin' then raise exception 'TAAP: administrator required'; end if;
    update private.cg_governance_state set ai_suspended=(p_action='suspend_ai'),
      suspension_reason=case when p_action='suspend_ai' then p_reason else 'AI resumed by authorised administrator' end,
      updated_by=p_actor_id,updated_at=now() where id=1;
    perform private.cg_append_audit(p_actor_id,v_role::text,upper(p_action),'cg_governance_state',null,p_reason,'{}'::jsonb);
    return null;
  end if;

  if p_action='submit' then
    if v_role not in ('admin','educator','participant') then raise exception 'TAAP: human contributor role required'; end if;
    if p_owner_id is distinct from p_actor_id then raise exception 'TAAP: submissions must be owned by the submitting user'; end if;
    if nullif(trim(p_title),'') is null or nullif(trim(p_body),'') is null
      or length(p_title)>180 or length(p_body)>20000 then raise exception 'TAAP: valid title and body required'; end if;
    if coalesce(p_is_orig_dingoos_principle,false) and v_role<>'admin' then
      raise exception 'TAAP: only an authorised administrator may classify an original principle';
    end if;
    v_hash := encode(extensions.digest(convert_to(p_title || E'\n' || p_body,'UTF8'),'sha256'),'hex');
    insert into public.cg_knowledge_items(owner_id,created_by,title,body,classification,origin,status,is_orig_dingoos_principle,content_sha256)
    values(p_actor_id,p_actor_id,p_title,p_body,coalesce(p_classification,'community'),'human_original','submitted',
      coalesce(p_is_orig_dingoos_principle,false),v_hash) returning item_id into v_id;
    insert into public.cg_knowledge_versions(item_id,version_num,title,body,origin,status,content_sha256,recorded_by)
    values(v_id,1,p_title,p_body,'human_original','submitted',v_hash,p_actor_id);
    perform private.cg_append_audit(p_actor_id,v_role::text,'KNOWLEDGE_SUBMITTED','cg_knowledge_items',v_id,p_reason,
      jsonb_build_object('classification',p_classification,'content_sha256',v_hash));
    return v_id;
  end if;

  select * into v_item from public.cg_knowledge_items k where k.item_id=p_item_id for update;
  if not found then raise exception 'TAAP: knowledge item not found'; end if;

  if p_action='approve' then
    if v_role not in ('admin','educator') then raise exception 'TAAP: educator or administrator approval required'; end if;
    if v_item.status<>'submitted' or v_item.owner_id=p_actor_id then raise exception 'TAAP: item must be submitted by another contributor'; end if;
    update public.cg_knowledge_items set status='approved',approved_by=p_actor_id,
      origin=case when origin='ai_proposal' then 'human_approved'::public.cg_provenance_origin else origin end,
      version_num=version_num+1,updated_at=now() where item_id=p_item_id returning * into v_item;
  elsif p_action='verify' then
    if v_role<>'verifier_c5po' then raise exception 'TAAP: independent C5PO verifier role required'; end if;
    if v_item.status<>'approved' or v_item.approved_by=p_actor_id
      or (v_item.created_by is not null and v_item.created_by=p_actor_id) then
      raise exception 'TAAP: independent verification requires a separately approved item';
    end if;
    update public.cg_knowledge_items set status='verified',verified_by_c5po=p_actor_id,
      origin='c5po_verified',version_num=version_num+1,updated_at=now()
      where item_id=p_item_id returning * into v_item;
  elsif p_action='publish' then
    if v_role not in ('admin','educator') then raise exception 'TAAP: educator or administrator publication required'; end if;
    if v_item.status<>'verified' then raise exception 'TAAP: only independently verified items may be published'; end if;
    update public.cg_knowledge_items set status='published',version_num=version_num+1,updated_at=now()
      where item_id=p_item_id returning * into v_item;
  elsif p_action='soft_delete' then
    if v_role<>'admin' and v_item.owner_id<>p_actor_id then raise exception 'TAAP: owner or administrator required'; end if;
    if v_item.deleted_at is not null then raise exception 'TAAP: item already deleted'; end if;
    update public.cg_knowledge_items set deleted_at=now(),version_num=version_num+1,updated_at=now()
      where item_id=p_item_id returning * into v_item;
  elsif p_action='restore' then
    if v_role<>'admin' and v_item.owner_id<>p_actor_id then raise exception 'TAAP: owner or administrator required'; end if;
    if v_item.deleted_at is null then raise exception 'TAAP: item is not deleted'; end if;
    update public.cg_knowledge_items set deleted_at=null,version_num=version_num+1,updated_at=now()
      where item_id=p_item_id returning * into v_item;
  end if;

  insert into public.cg_knowledge_versions(item_id,version_num,title,body,origin,status,content_sha256,recorded_by)
  values(v_item.item_id,v_item.version_num,v_item.title,v_item.body,v_item.origin,v_item.status,v_item.content_sha256,p_actor_id);
  perform private.cg_append_audit(p_actor_id,v_role::text,upper(p_action),'cg_knowledge_items',p_item_id,p_reason,
    jsonb_build_object('version_num',v_item.version_num,'origin',v_item.origin,'status',v_item.status));
  return p_item_id;
end;
$$;

create or replace function public.cg_taap_audit_verify()
returns jsonb language plpgsql security definer set search_path = ''
as $$
declare
  v record; v_expected_prev text := 'GENESIS_DINGOOS_TAAP_000000000000';
  v_payload text; v_hash text; v_count bigint := 0; v_head private.cg_audit_head%rowtype;
begin
  for v in select * from private.cg_audit_log order by seq loop
    v_count := v_count+1;
    if v.seq<>v_count or v.prev_hash<>v_expected_prev then
      return jsonb_build_object('valid',false,'checked',v_count,'failed_seq',v.seq,'reason','sequence_or_previous_hash_mismatch');
    end if;
    v_payload := jsonb_build_object('seq',v.seq,'actor_id',v.actor_id,'actor_role',v.actor_role,'action',v.action,
      'target_table',v.target_table,'target_id',v.target_id,'reason',v.reason,'metadata',v.metadata,
      'created_at',to_char(v.created_at at time zone 'UTC','YYYY-MM-DD"T"HH24:MI:SS.US"Z"'))::text;
    v_hash := encode(extensions.digest(convert_to(v.prev_hash || '|' || v_payload,'UTF8'),'sha256'),'hex');
    if v_hash<>v.entry_hash then return jsonb_build_object('valid',false,'checked',v_count,'failed_seq',v.seq,'reason','entry_hash_mismatch'); end if;
    v_expected_prev := v.entry_hash;
  end loop;
  select * into v_head from private.cg_audit_head where id=1;
  if v_head.last_seq<>v_count or v_head.last_hash<>v_expected_prev then
    return jsonb_build_object('valid',false,'checked',v_count,'reason','audit_head_mismatch');
  end if;
  return jsonb_build_object('valid',true,'checked',v_count,'head_hash',v_expected_prev);
end;
$$;

create or replace function private.cg_handle_new_auth_user()
returns trigger language plpgsql security definer set search_path = ''
as $$
begin
  insert into public.cg_profiles(user_id,role,status)
  values(new.id,'participant','pending') on conflict(user_id) do nothing;
  return new;
end;
$$;
drop trigger if exists cg_on_auth_user_created on auth.users;
create trigger cg_on_auth_user_created after insert on auth.users
for each row execute function private.cg_handle_new_auth_user();

revoke all on public.cg_profiles from anon,authenticated;
grant select on public.cg_profiles to authenticated;
revoke insert,update,delete on public.cg_profiles from anon,authenticated;
revoke insert,update,delete on public.cg_knowledge_items from anon,authenticated;
grant select on public.cg_knowledge_items to anon,authenticated;
revoke insert,update,delete on public.cg_knowledge_versions from anon,authenticated;
grant select on public.cg_knowledge_versions to authenticated;
revoke all on all tables in schema private from public,anon,authenticated,service_role;
revoke all on function public.cg_taap_invite(uuid,text,public.cg_role,text,timestamptz,boolean) from public,anon,authenticated;
revoke all on function public.cg_taap_redeem_invitation(uuid,text,text,text,boolean) from public,anon,authenticated;
revoke all on function public.cg_taap_apply_action(uuid,text,uuid,uuid,text,text,public.cg_classification,boolean,text,boolean) from public,anon,authenticated;
revoke all on function public.cg_taap_audit_verify() from public,anon,authenticated;
grant execute on function public.cg_taap_invite(uuid,text,public.cg_role,text,timestamptz,boolean) to service_role;
grant execute on function public.cg_taap_redeem_invitation(uuid,text,text,text,boolean) to service_role;
grant execute on function public.cg_taap_apply_action(uuid,text,uuid,uuid,text,text,public.cg_classification,boolean,text,boolean) to service_role;
grant execute on function public.cg_taap_audit_verify() to service_role;
