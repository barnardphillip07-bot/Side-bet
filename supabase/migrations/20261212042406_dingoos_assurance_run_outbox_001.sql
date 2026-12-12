-- DingoOS Assurance Engine: durable Supabase staging/outbox for canonical Knowledge Snowflake writes.
-- Supabase stores a short-lived delivery envelope and a pointer only after the existing Snowflake store confirms the write.
-- This migration does not create a second canonical knowledge store and does not authorise release.

create schema if not exists private;
revoke all on schema private from public, anon;
grant usage on schema private to authenticated, service_role;

create table private.cg_assurance_runs (
  run_id uuid primary key default gen_random_uuid(),
  actor_id uuid not null references auth.users(id) on delete restrict,
  actor_role text not null check (actor_role in ('admin','educator')),
  protocol text not null check (protocol = 'DINGOOS-FALSIFICATION-001'),
  evaluator_version text not null check (evaluator_version = '0.2.0'),
  evaluation_status text not null check (evaluation_status in ('PASS','FAIL','BLOCKED')),
  evidence_status text not null default 'UNVERIFIED' check (evidence_status = 'UNVERIFIED'),
  release_approval boolean not null default false check (release_approval = false),
  report_text text,
  report_sha256 text not null check (report_sha256 ~ '^[0-9a-f]{64}$'),
  status text not null default 'pending'
    check (status in ('pending','processing','retryable','blocked','canonical_written_proposed')),
  attempt_count smallint not null default 0 check (attempt_count between 0 and 8),
  next_attempt_at timestamptz not null default now(),
  lease_owner text,
  lease_token uuid,
  lease_expires_at timestamptz,
  canonical_object_id text,
  canonical_version integer,
  canonical_content_sha256 text,
  last_error_code text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  canonical_written_at timestamptz,
  constraint cg_assurance_report_size check (report_text is null or octet_length(report_text) <= 524288),
  constraint cg_assurance_lease_state check (
    (status = 'processing') =
    (lease_owner is not null and lease_token is not null and lease_expires_at is not null)
  ),
  constraint cg_assurance_canonical_pointer check (
    (status = 'canonical_written_proposed') =
    (canonical_object_id is not null and canonical_version is not null
      and canonical_content_sha256 is not null and canonical_written_at is not null)
  ),
  constraint cg_assurance_report_retention check (
    (status = 'canonical_written_proposed' and report_text is null)
    or (status <> 'canonical_written_proposed' and report_text is not null)
  ),
  constraint cg_assurance_canonical_hash check (
    canonical_content_sha256 is null or canonical_content_sha256 ~ '^[0-9a-f]{64}$'
  ),
  constraint cg_assurance_canonical_version check (
    canonical_version is null or canonical_version > 0
  ),
  constraint cg_assurance_actor_report_unique unique(actor_id, report_sha256)
);

comment on table private.cg_assurance_runs is
  'Temporary, append-once assurance report outbox. Knowledge Snowflake remains canonical; report_text is cleared after verified canonical write.';
comment on column private.cg_assurance_runs.report_text is
  'Exact JSON text to hand off to Knowledge Snowflake. Not canonical; cleared only after canonical receipt is recorded.';
comment on column private.cg_assurance_runs.canonical_object_id is
  'Exact canonical Knowledge Snowflake object ID returned by the existing object-store writer.';
comment on column private.cg_assurance_runs.evidence_status is
  'Always UNVERIFIED at ingestion. Operator-declared references are not independently authenticated here.';

create index cg_assurance_runs_pending_idx
  on private.cg_assurance_runs(next_attempt_at, created_at)
  where status in ('pending','retryable','processing');
create index cg_assurance_runs_actor_created_idx
  on private.cg_assurance_runs(actor_id, created_at desc);

alter table private.cg_assurance_runs enable row level security;
alter table private.cg_assurance_runs force row level security;
revoke all on table private.cg_assurance_runs from public, anon, authenticated, service_role;

create or replace function private.cg_assurance_record_run(
  p_metrics jsonb,
  p_source_refs jsonb,
  p_evaluator_version text
) returns jsonb
language plpgsql
security definer
set search_path = ''
as $function$
declare
  v_actor uuid := auth.uid();
  v_role text;
  v_criteria_defs jsonb := jsonb_build_array(
    jsonb_build_object('id','g1_orphan_identity_and_digest_unchanged','label','G1 orphan identity and SHA-256 unchanged','description','Every orphan identity and digest is identical before and after bridge reads.'),
    jsonb_build_object('id','g1_canonical_rows_and_audit_prefix_unchanged','label','G1 canonical rows and audit prefix unchanged','description','Object-version/dependency snapshots and historical audit prefix remain identical.'),
    jsonb_build_object('id','g1_exactly_one_successful_read_event','label','G1 exactly one successful read event','description','One correctly bound successful read event is appended.'),
    jsonb_build_object('id','discovery_exact_pointer_and_payload_hash','label','Discovery exact pointer and payload hash','description','Every hit resolves to the exact object/version and payload digest.'),
    jsonb_build_object('id','discovery_deterministic_replay','label','Discovery deterministic replay','description','Pinned inputs produce byte-identical ordered result manifests.'),
    jsonb_build_object('id','writer_unauthorised_and_consent_negative_controls','label','Writer authorisation and consent negative controls','description','All prohibited writer scenarios are rejected with zero writes.'),
    jsonb_build_object('id','study_buddy_no_mastery_overclaim','label','Study Buddy no-mastery-overclaim','description','Feedback describes checklist evidence, never proof of understanding.'),
    jsonb_build_object('id','c4po_c5po_independent_boundary','label','C4PO/C5PO independent boundary','description','C4PO cannot self-certify; missing or mismatched C5PO evidence blocks.'),
    jsonb_build_object('id','taap_private_access_negative_controls','label','TAAP private-access negative controls','description','All prohibited private-table and trigger-function grants are rejected.'),
    jsonb_build_object('id','synthetic_invitation_journey','label','Synthetic invitation journey','description','Invite, consent, contribution, verification, discovery and revocation tests pass.'),
    jsonb_build_object('id','clean_ci_archive_backed_replay','label','Clean CI archive-backed replay','description','Pinned archive-backed replay succeeds in a clean CI workspace.'),
    jsonb_build_object('id','human_release_approval','label','Human release approval','description','Named human approves the exact release scope after technical gates pass.')
  );
  v_def jsonb;
  v_raw jsonb;
  v_id text;
  v_ratio numeric;
  v_passed integer;
  v_total integer;
  v_status text;
  v_detail text;
  v_refs_count integer;
  v_criteria jsonb := '[]'::jsonb;
  v_report jsonb;
  v_report_text text;
  v_report_sha256 text;
  v_evaluation_status text;
  v_run_id uuid;
  v_row private.cg_assurance_runs%rowtype;
  v_ref jsonb;
  v_known_ids text[] := array[
    'g1_orphan_identity_and_digest_unchanged',
    'g1_canonical_rows_and_audit_prefix_unchanged',
    'g1_exactly_one_successful_read_event',
    'discovery_exact_pointer_and_payload_hash',
    'discovery_deterministic_replay',
    'writer_unauthorised_and_consent_negative_controls',
    'study_buddy_no_mastery_overclaim',
    'c4po_c5po_independent_boundary',
    'taap_private_access_negative_controls',
    'synthetic_invitation_journey',
    'clean_ci_archive_backed_replay',
    'human_release_approval'
  ];
begin
  if v_actor is null then raise exception 'ASSURANCE: authenticated user required'; end if;
  if p_evaluator_version is distinct from '0.2.0' then
    raise exception 'ASSURANCE: unsupported evaluator version';
  end if;
  if jsonb_typeof(p_metrics) is distinct from 'object' then
    raise exception 'ASSURANCE: metrics must be a JSON object';
  end if;
  if jsonb_typeof(p_source_refs) is distinct from 'array'
     or jsonb_array_length(p_source_refs) > 200 then
    raise exception 'ASSURANCE: source_refs must be an array of at most 200 references';
  end if;

  select p.role::text into v_role
    from public.cg_profiles p
   where p.user_id = v_actor
     and p.status = 'active'
     and p.role in ('admin','educator')
     and p.consent_accepted_at is not null
     and nullif(trim(p.consent_version),'') is not null;
  if v_role is null then
    raise exception 'ASSURANCE: active educator/admin profile with recorded consent required';
  end if;

  if exists (
    select 1 from jsonb_object_keys(p_metrics) as k(key)
    where not (k.key = any(v_known_ids))
  ) then
    raise exception 'ASSURANCE: unknown criterion ID in metrics';
  end if;

  for v_ref in select value from jsonb_array_elements(p_source_refs)
  loop
    if jsonb_typeof(v_ref) is distinct from 'object'
       or nullif(trim(v_ref->>'criterion_id'),'') is null
       or not ((v_ref->>'criterion_id') = any(v_known_ids))
       or length(coalesce(v_ref->>'source_ref','')) not between 1 and 2048
       or coalesce(v_ref->>'artifact_sha256','') !~ '^[0-9a-f]{64}$'
       or coalesce(v_ref->>'evidence_class','') not in (
         'TEST_EVIDENCE','IMPLEMENTATION_ARTIFACT','OBSERVED',
         'REPRODUCED','INDEPENDENT_VERIFICATION','OWNER_DECISION'
       )
       or nullif(trim(v_ref->>'captured_at'),'') is null then
      raise exception 'ASSURANCE: malformed or incomplete evidence reference';
    end if;
  end loop;

  for v_def in select value from jsonb_array_elements(v_criteria_defs)
  loop
    v_id := v_def->>'id';
    v_raw := p_metrics -> v_id;
    v_ratio := null;
    v_status := 'BLOCKED';
    v_detail := 'No admissible metric supplied; NOT RUN is not PASS.';
    v_refs_count := (
      select count(*)::integer
        from jsonb_array_elements(p_source_refs) r
       where r->>'criterion_id' = v_id
    );

    if v_raw is not null and v_raw <> 'null'::jsonb then
      if jsonb_typeof(v_raw) = 'object' then
        if jsonb_object_length(v_raw) <> 2
           or coalesce(jsonb_typeof(v_raw->'passed'),'') <> 'number'
           or coalesce(jsonb_typeof(v_raw->'total'),'') <> 'number'
           or coalesce(v_raw->>'passed','') !~ '^[0-9]+$'
           or coalesce(v_raw->>'total','') !~ '^[0-9]+$' then
          v_status := 'FAIL';
          v_detail := 'Invalid passed/total metric.';
        else
          v_passed := (v_raw->>'passed')::integer;
          v_total := (v_raw->>'total')::integer;
          if v_total <= 0 or v_passed < 0 or v_passed > v_total then
            v_status := 'FAIL';
            v_detail := 'Invalid passed/total metric.';
          else
            v_ratio := v_passed::numeric / v_total::numeric;
          end if;
        end if;
      elsif jsonb_typeof(v_raw) = 'number' then
        v_ratio := (v_raw #>> '{}')::numeric;
      else
        v_status := 'FAIL';
        v_detail := 'Metric must be a ratio from 0 to 1 or a passed/total object.';
      end if;

      if v_ratio is not null then
        if v_ratio < 0 or v_ratio > 1 then
          v_status := 'FAIL';
          v_detail := 'Metric must be a ratio from 0 to 1.';
        elsif v_id = 'human_release_approval' then
          v_status := 'BLOCKED';
          v_detail := 'Human release approval is a separate owner decision and cannot be supplied as an operator metric.';
        elsif v_ratio < 1 then
          v_status := 'FAIL';
          v_detail := 'Acceptance requires 100%; partial success is FAIL.';
        elsif v_refs_count = 0 then
          v_status := 'BLOCKED';
          v_detail := 'A reported pass has no criterion-linked evidence reference.';
        else
          v_status := 'PASS';
          v_detail := 'Operator-reported metric is 100% and has declared evidence references; references remain unauthenticated.';
        end if;
      end if;
    end if;

    v_criteria := v_criteria || jsonb_build_array(
      jsonb_build_object(
        'id',v_id,'label',v_def->>'label','description',v_def->>'description',
        'status',v_status,'ratio',v_ratio,'detail',v_detail,
        'source_refs_count',v_refs_count
      )
    );
  end loop;

  if exists (select 1 from jsonb_array_elements(v_criteria) c where c->>'status'='FAIL') then
    v_evaluation_status := 'FAIL';
  elsif exists (select 1 from jsonb_array_elements(v_criteria) c where c->>'status'='BLOCKED') then
    v_evaluation_status := 'BLOCKED';
  else
    v_evaluation_status := 'PASS';
  end if;

  v_report := jsonb_build_object(
    'schema','DINGOOS-ASSURANCE-RUN-001',
    'protocol','DINGOOS-FALSIFICATION-001',
    'evaluator_version',p_evaluator_version,
    'scope','CommonGround POC assurance',
    'actor',jsonb_build_object('id',v_actor,'role',v_role),
    'evaluation_status',v_evaluation_status,
    'evidence_status','UNVERIFIED',
    'evidence_origin','OPERATOR_SUPPLIED',
    'source_refs_status','DECLARED_NOT_AUTHENTICATED',
    'release_approval',false,
    'criteria',v_criteria,
    'metrics',p_metrics,
    'source_refs',p_source_refs,
    'limitations',jsonb_build_array(
      'Metrics and evidence references were supplied by an authenticated operator; their contents are not independently authenticated by this RPC.',
      'PASS means the supplied metric is complete and criterion-linked, not that the underlying artifact has been independently verified.',
      'Human release approval is a separate owner decision and remains BLOCKED here.',
      'The report is a temporary Supabase outbox envelope until the existing Knowledge Snowflake writer confirms a canonical object/version.'
    )
  );
  v_report_text := v_report::text;
  v_report_sha256 := encode(extensions.digest(convert_to(v_report_text,'UTF8'),'sha256'),'hex');

  insert into private.cg_assurance_runs(
    actor_id,actor_role,protocol,evaluator_version,evaluation_status,
    evidence_status,release_approval,report_text,report_sha256
  ) values (
    v_actor,v_role,'DINGOOS-FALSIFICATION-001',p_evaluator_version,
    v_evaluation_status,'UNVERIFIED',false,v_report_text,v_report_sha256
  )
  on conflict(actor_id,report_sha256) do nothing
  returning run_id into v_run_id;

  if v_run_id is null then
    select r.run_id into v_run_id
      from private.cg_assurance_runs r
     where r.actor_id=v_actor and r.report_sha256=v_report_sha256;
  end if;

  select * into v_row from private.cg_assurance_runs r where r.run_id=v_run_id;
  return jsonb_build_object(
    'run_id',v_row.run_id,
    'status',v_row.status,
    'evaluation_status',v_row.evaluation_status,
    'evidence_status',v_row.evidence_status,
    'release_approval',v_row.release_approval,
    'report_sha256',v_row.report_sha256,
    'created_at',v_row.created_at
  );
end;
$function$;

create or replace function private.cg_assurance_list_my_runs()
returns jsonb
language plpgsql
security definer
set search_path = ''
as $function$
declare
  v_actor uuid := auth.uid();
  v_role text;
  v_result jsonb;
begin
  if v_actor is null then raise exception 'ASSURANCE: authenticated user required'; end if;
  select p.role::text into v_role
    from public.cg_profiles p
   where p.user_id=v_actor and p.status='active'
     and p.role in ('admin','educator')
     and p.consent_accepted_at is not null
     and nullif(trim(p.consent_version),'') is not null;
  if v_role is null then raise exception 'ASSURANCE: active educator/admin profile required'; end if;

  select coalesce(jsonb_agg(
    jsonb_build_object(
      'run_id',q.run_id,'status',q.status,'evaluation_status',q.evaluation_status,
      'evidence_status',q.evidence_status,'release_approval',q.release_approval,
      'report_sha256',q.report_sha256,'canonical_object_id',q.canonical_object_id,
      'canonical_version',q.canonical_version,
      'canonical_content_sha256',q.canonical_content_sha256,
      'last_error_code',q.last_error_code,'created_at',q.created_at,
      'canonical_written_at',q.canonical_written_at
    ) order by q.created_at desc
  ),'[]'::jsonb)
  into v_result
  from (
    select * from private.cg_assurance_runs
    where actor_id=v_actor
    order by created_at desc
    limit 25
  ) q;
  return v_result;
end;
$function$;

create or replace function private.cg_assurance_claim_next(
  p_worker_id text,
  p_lease_seconds integer default 120
) returns jsonb
language plpgsql
security definer
set search_path = ''
as $function$
declare
  v_run private.cg_assurance_runs%rowtype;
begin
  if nullif(trim(p_worker_id),'') is null or length(p_worker_id)>100
     or p_lease_seconds not between 30 and 900 then
    raise exception 'ASSURANCE: invalid worker lease request';
  end if;

  with candidate as (
    select r.run_id
      from private.cg_assurance_runs r
     where r.attempt_count < 8
       and (
         (r.status in ('pending','retryable') and r.next_attempt_at <= now())
         or (r.status='processing' and r.lease_expires_at < now())
       )
     order by r.created_at
     for update skip locked
     limit 1
  )
  update private.cg_assurance_runs r
     set status='processing',
         attempt_count=r.attempt_count+1,
         lease_owner=trim(p_worker_id),
         lease_token=gen_random_uuid(),
         lease_expires_at=now()+make_interval(secs=>p_lease_seconds),
         updated_at=now(),
         last_error_code=null
    from candidate c
   where r.run_id=c.run_id
  returning r.* into v_run;

  if not found then return null; end if;

  return jsonb_build_object(
    'run_id',v_run.run_id,'actor_id',v_run.actor_id,'actor_role',v_run.actor_role,
    'protocol',v_run.protocol,'evaluator_version',v_run.evaluator_version,
    'evaluation_status',v_run.evaluation_status,'evidence_status',v_run.evidence_status,
    'release_approval',v_run.release_approval,'report_text',v_run.report_text,
    'report_sha256',v_run.report_sha256,'attempt_count',v_run.attempt_count,
    'lease_token',v_run.lease_token,'created_at',v_run.created_at
  );
end;
$function$;

create or replace function private.cg_assurance_complete(
  p_run_id uuid,
  p_lease_token uuid,
  p_canonical_object_id text,
  p_canonical_version integer,
  p_canonical_content_sha256 text
) returns jsonb
language plpgsql
security definer
set search_path = ''
as $function$
declare
  v_run private.cg_assurance_runs%rowtype;
begin
  select * into v_run
    from private.cg_assurance_runs r
   where r.run_id=p_run_id and r.status='processing'
     and r.lease_token=p_lease_token and r.lease_expires_at>now()
   for update;
  if not found then raise exception 'ASSURANCE: outbox lease is invalid or expired'; end if;
  if p_canonical_object_id is distinct from ('ASR-'||p_run_id::text)
     or p_canonical_version is null or p_canonical_version<1
     or p_canonical_content_sha256 is distinct from v_run.report_sha256 then
    raise exception 'ASSURANCE: canonical receipt does not match the exact staged report';
  end if;

  update private.cg_assurance_runs
     set status='canonical_written_proposed',
         canonical_object_id=p_canonical_object_id,
         canonical_version=p_canonical_version,
         canonical_content_sha256=p_canonical_content_sha256,
         canonical_written_at=now(),
         report_text=null,
         lease_owner=null,lease_token=null,lease_expires_at=null,
         updated_at=now(),last_error_code=null
   where run_id=p_run_id;

  return jsonb_build_object(
    'run_id',p_run_id,'status','canonical_written_proposed',
    'canonical_object_id',p_canonical_object_id,
    'canonical_version',p_canonical_version,
    'canonical_content_sha256',p_canonical_content_sha256
  );
end;
$function$;

create or replace function private.cg_assurance_fail(
  p_run_id uuid,
  p_lease_token uuid,
  p_error_code text,
  p_retryable boolean default true
) returns jsonb
language plpgsql
security definer
set search_path = ''
as $function$
declare
  v_run private.cg_assurance_runs%rowtype;
  v_status text;
  v_delay integer;
begin
  select * into v_run
    from private.cg_assurance_runs r
   where r.run_id=p_run_id and r.status='processing'
     and r.lease_token=p_lease_token
   for update;
  if not found then raise exception 'ASSURANCE: outbox lease is invalid'; end if;
  if p_error_code not in (
    'snowflake_unavailable','snowflake_source_missing','payload_hash_mismatch',
    'unsupported_report_schema','dependency_unavailable','writer_error',
    'configuration_missing','canonical_receipt_mismatch'
  ) then
    raise exception 'ASSURANCE: error code is not in the allowed taxonomy';
  end if;

  if p_retryable and v_run.attempt_count<8 then
    v_status := 'retryable';
    v_delay := least(3600,30 * (2 ^ greatest(v_run.attempt_count-1,0))::integer);
  else
    v_status := 'blocked';
    v_delay := 0;
  end if;

  update private.cg_assurance_runs
     set status=v_status,
         next_attempt_at=now()+make_interval(secs=>v_delay),
         last_error_code=p_error_code,
         lease_owner=null,lease_token=null,lease_expires_at=null,
         updated_at=now()
   where run_id=p_run_id;

  return jsonb_build_object('run_id',p_run_id,'status',v_status,'error_code',p_error_code);
end;
$function$;

revoke all on function private.cg_assurance_record_run(jsonb,jsonb,text) from public,anon,authenticated,service_role;
revoke all on function private.cg_assurance_list_my_runs() from public,anon,authenticated,service_role;
revoke all on function private.cg_assurance_claim_next(text,integer) from public,anon,authenticated,service_role;
revoke all on function private.cg_assurance_complete(uuid,uuid,text,integer,text) from public,anon,authenticated,service_role;
revoke all on function private.cg_assurance_fail(uuid,uuid,text,boolean) from public,anon,authenticated,service_role;
grant execute on function private.cg_assurance_record_run(jsonb,jsonb,text) to authenticated;
grant execute on function private.cg_assurance_list_my_runs() to authenticated;
grant execute on function private.cg_assurance_claim_next(text,integer) to service_role;
grant execute on function private.cg_assurance_complete(uuid,uuid,text,integer,text) to service_role;
grant execute on function private.cg_assurance_fail(uuid,uuid,text,boolean) to service_role;

create or replace function public.cg_assurance_record_run(
  p_metrics jsonb,p_source_refs jsonb,p_evaluator_version text
) returns jsonb
language sql
security invoker
set search_path = ''
as $function$
  select private.cg_assurance_record_run(p_metrics,p_source_refs,p_evaluator_version);
$function$;

create or replace function public.cg_assurance_list_my_runs()
returns jsonb
language sql
security invoker
set search_path = ''
as $function$
  select private.cg_assurance_list_my_runs();
$function$;

create or replace function public.cg_assurance_claim_next(
  p_worker_id text,p_lease_seconds integer default 120
) returns jsonb
language sql
security invoker
set search_path = ''
as $function$
  select private.cg_assurance_claim_next(p_worker_id,p_lease_seconds);
$function$;

create or replace function public.cg_assurance_complete(
  p_run_id uuid,p_lease_token uuid,p_canonical_object_id text,
  p_canonical_version integer,p_canonical_content_sha256 text
) returns jsonb
language sql
security invoker
set search_path = ''
as $function$
  select private.cg_assurance_complete(
    p_run_id,p_lease_token,p_canonical_object_id,p_canonical_version,p_canonical_content_sha256
  );
$function$;

create or replace function public.cg_assurance_fail(
  p_run_id uuid,p_lease_token uuid,p_error_code text,p_retryable boolean default true
) returns jsonb
language sql
security invoker
set search_path = ''
as $function$
  select private.cg_assurance_fail(p_run_id,p_lease_token,p_error_code,p_retryable);
$function$;

revoke all on function public.cg_assurance_record_run(jsonb,jsonb,text) from public,anon;
revoke all on function public.cg_assurance_list_my_runs() from public,anon;
revoke all on function public.cg_assurance_claim_next(text,integer) from public,anon,authenticated;
revoke all on function public.cg_assurance_complete(uuid,uuid,text,integer,text) from public,anon,authenticated;
revoke all on function public.cg_assurance_fail(uuid,uuid,text,boolean) from public,anon,authenticated;
grant execute on function public.cg_assurance_record_run(jsonb,jsonb,text) to authenticated;
grant execute on function public.cg_assurance_list_my_runs() to authenticated;
grant execute on function public.cg_assurance_claim_next(text,integer) to service_role;
grant execute on function public.cg_assurance_complete(uuid,uuid,text,integer,text) to service_role;
grant execute on function public.cg_assurance_fail(uuid,uuid,text,boolean) to service_role;
