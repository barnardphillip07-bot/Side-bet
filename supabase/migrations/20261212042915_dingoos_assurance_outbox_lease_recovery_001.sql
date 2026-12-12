-- Recover expired exhausted leases and reject stale worker failure acknowledgements.
CREATE OR REPLACE FUNCTION private.cg_assurance_claim_next(p_worker_id text, p_lease_seconds integer DEFAULT 120)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare v_run private.cg_assurance_runs%rowtype;
begin
 update private.cg_assurance_runs
    set status='blocked',lease_owner=null,lease_token=null,lease_expires_at=null,
        last_error_code='writer_error',updated_at=now()
  where status='processing' and lease_expires_at<=now() and attempt_count>=8;
 if nullif(trim(p_worker_id),'') is null or length(p_worker_id)>100 or p_lease_seconds not between 30 and 900 then raise exception 'ASSURANCE: invalid worker lease request'; end if;
 with candidate as (
  select r.run_id from private.cg_assurance_runs r
  where r.attempt_count<8 and ((r.status in ('pending','retryable') and r.next_attempt_at<=now()) or (r.status='processing' and r.lease_expires_at<now()))
  order by r.created_at for update skip locked limit 1
 )
 update private.cg_assurance_runs r
 set status='processing',attempt_count=r.attempt_count+1,lease_owner=trim(p_worker_id),lease_token=gen_random_uuid(),lease_expires_at=now()+make_interval(secs=>p_lease_seconds),updated_at=now(),last_error_code=null
 from candidate c where r.run_id=c.run_id returning r.* into v_run;
 if not found then return null; end if;
 return jsonb_build_object('run_id',v_run.run_id,'actor_id',v_run.actor_id,'actor_role',v_run.actor_role,'protocol',v_run.protocol,'evaluator_version',v_run.evaluator_version,'evaluation_status',v_run.evaluation_status,'evidence_status',v_run.evidence_status,'release_approval',v_run.release_approval,'report_text',v_run.report_text,'report_sha256',v_run.report_sha256,'attempt_count',v_run.attempt_count,'lease_token',v_run.lease_token,'created_at',v_run.created_at);
end;
$function$
;
CREATE OR REPLACE FUNCTION private.cg_assurance_fail(p_run_id uuid, p_lease_token uuid, p_error_code text, p_retryable boolean DEFAULT true)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare v_run private.cg_assurance_runs%rowtype; v_status text; v_delay integer;
begin
 select * into v_run from private.cg_assurance_runs r where r.run_id=p_run_id and r.status='processing' and r.lease_token=p_lease_token and r.lease_expires_at>now() for update;
 if not found then raise exception 'ASSURANCE: outbox lease is invalid'; end if;
 if p_error_code not in ('snowflake_unavailable','snowflake_source_missing','payload_hash_mismatch','unsupported_report_schema','dependency_unavailable','writer_error','configuration_missing','canonical_receipt_mismatch') then raise exception 'ASSURANCE: error code is not in the allowed taxonomy'; end if;
 if p_retryable and v_run.attempt_count<8 then
  v_status:='retryable'; v_delay:=least(3600,30*(2^greatest(v_run.attempt_count-1,0))::integer);
 else v_status:='blocked'; v_delay:=0; end if;
 update private.cg_assurance_runs set status=v_status,next_attempt_at=now()+make_interval(secs=>v_delay),last_error_code=p_error_code,lease_owner=null,lease_token=null,lease_expires_at=null,updated_at=now() where run_id=p_run_id;
 return jsonb_build_object('run_id',p_run_id,'status',v_status,'error_code',p_error_code);
end;
$function$
;
