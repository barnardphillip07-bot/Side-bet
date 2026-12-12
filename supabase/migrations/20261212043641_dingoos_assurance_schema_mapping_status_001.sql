-- Keep the assurance envelope and its proposed object-kind mapping explicitly unadopted.
CREATE OR REPLACE FUNCTION private.cg_assurance_record_run(p_metrics jsonb, p_source_refs jsonb, p_evaluator_version text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
 v_actor uuid := auth.uid(); v_role text; v_defs jsonb := jsonb_build_array(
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
 v_known text[] := array['g1_orphan_identity_and_digest_unchanged','g1_canonical_rows_and_audit_prefix_unchanged','g1_exactly_one_successful_read_event','discovery_exact_pointer_and_payload_hash','discovery_deterministic_replay','writer_unauthorised_and_consent_negative_controls','study_buddy_no_mastery_overclaim','c4po_c5po_independent_boundary','taap_private_access_negative_controls','synthetic_invitation_journey','clean_ci_archive_backed_replay','human_release_approval'];
 v_def jsonb; v_raw jsonb; v_ref jsonb; v_id text; v_ratio numeric; v_passed integer; v_total integer; v_status text; v_detail text; v_refs integer; v_criteria jsonb := '[]'::jsonb; v_report jsonb; v_text text; v_hash text; v_eval text; v_run uuid; v_row private.cg_assurance_runs%rowtype;
begin
 if v_actor is null then raise exception 'ASSURANCE: authenticated user required'; end if;
 if p_evaluator_version is distinct from '0.2.0' then raise exception 'ASSURANCE: unsupported evaluator version'; end if;
 if jsonb_typeof(p_metrics) is distinct from 'object' then raise exception 'ASSURANCE: metrics must be a JSON object'; end if;
 if jsonb_typeof(p_source_refs) is distinct from 'array' then raise exception 'ASSURANCE: source_refs must be an array'; end if;
 if jsonb_array_length(p_source_refs)>200 then raise exception 'ASSURANCE: too many source references'; end if;
 select p.role::text into v_role from public.cg_profiles p where p.user_id=v_actor and p.status='active' and p.role in ('admin','educator') and p.consent_accepted_at is not null and nullif(trim(p.consent_version),'') is not null;
 if v_role is null then raise exception 'ASSURANCE: active educator/admin profile with recorded consent required'; end if;
 if exists(select 1 from jsonb_object_keys(p_metrics) as k(key) where not (k.key = any(v_known))) then raise exception 'ASSURANCE: unknown criterion ID in metrics'; end if;
 for v_ref in select value from jsonb_array_elements(p_source_refs) loop
  if jsonb_typeof(v_ref) is distinct from 'object'
    or nullif(trim(v_ref->>'criterion_id'),'') is null
    or not ((v_ref->>'criterion_id') = any(v_known))
    or length(coalesce(v_ref->>'source_ref','')) not between 1 and 2048
    or coalesce(v_ref->>'artifact_sha256','') !~ '^[0-9a-f]{64}$'
    or coalesce(v_ref->>'evidence_class','') not in ('TEST_EVIDENCE','IMPLEMENTATION_ARTIFACT','OBSERVED','REPRODUCED','INDEPENDENT_VERIFICATION','OWNER_DECISION')
    or nullif(trim(v_ref->>'captured_at'),'') is null then
    raise exception 'ASSURANCE: malformed or incomplete evidence reference';
  end if;
 end loop;
 for v_def in select value from jsonb_array_elements(v_defs) loop
  v_id:=v_def->>'id'; v_raw:=p_metrics->v_id; v_ratio:=null; v_status:='BLOCKED'; v_detail:='No admissible metric supplied; NOT RUN is not PASS.';
  select count(*)::integer into v_refs from jsonb_array_elements(p_source_refs) r where r->>'criterion_id'=v_id;
  if v_raw is not null and v_raw<>'null'::jsonb then
   if jsonb_typeof(v_raw)='object' then
    if (select count(*) from jsonb_object_keys(v_raw))<>2 or coalesce(jsonb_typeof(v_raw->'passed'),'')<>'number' or coalesce(jsonb_typeof(v_raw->'total'),'')<>'number' or coalesce(v_raw->>'passed','') !~ '^[0-9]+$' or coalesce(v_raw->>'total','') !~ '^[0-9]+$' then
     v_status:='FAIL'; v_detail:='Invalid passed/total metric.';
    else
     v_passed:=(v_raw->>'passed')::integer; v_total:=(v_raw->>'total')::integer;
     if v_total<=0 or v_passed<0 or v_passed>v_total then v_status:='FAIL'; v_detail:='Invalid passed/total metric.';
     else v_ratio:=v_passed::numeric/v_total::numeric; end if;
    end if;
   elsif jsonb_typeof(v_raw)='number' then v_ratio:=(v_raw #>> '{}')::numeric;
   else v_status:='FAIL'; v_detail:='Metric must be a ratio from 0 to 1 or a passed/total object.';
   end if;
   if v_ratio is not null then
    if v_ratio<0 or v_ratio>1 then v_status:='FAIL'; v_detail:='Metric must be a ratio from 0 to 1.';
    elsif v_id='human_release_approval' then v_status:='BLOCKED'; v_detail:='Human release approval is a separate owner decision and cannot be supplied as an operator metric.';
    elsif v_ratio<1 then v_status:='FAIL'; v_detail:='Acceptance requires 100%; partial success is FAIL.';
    elsif v_refs=0 then v_status:='BLOCKED'; v_detail:='A reported pass has no criterion-linked evidence reference.';
    else v_status:='PASS'; v_detail:='Operator-reported metric is 100% and has declared evidence references; references remain unauthenticated.';
    end if;
   end if;
  end if;
  v_criteria:=v_criteria||jsonb_build_array(jsonb_build_object('id',v_id,'label',v_def->>'label','description',v_def->>'description','status',v_status,'ratio',v_ratio,'detail',v_detail,'source_refs_count',v_refs));
 end loop;
 if exists(select 1 from jsonb_array_elements(v_criteria) c where c->>'status'='FAIL') then v_eval:='FAIL';
 elsif exists(select 1 from jsonb_array_elements(v_criteria) c where c->>'status'='BLOCKED') then v_eval:='BLOCKED';
 else v_eval:='PASS'; end if;
 v_report:=jsonb_build_object('schema','DINGOOS-ASSURANCE-RUN-001','schema_status','PROPOSED_UNADOPTED','canonical_evidence_mapping','UNRETRIEVED','protocol','DINGOOS-FALSIFICATION-001','evaluator_version',p_evaluator_version,'scope','CommonGround POC assurance','actor',jsonb_build_object('id',v_actor,'role',v_role),'evaluation_status',v_eval,'evidence_status','UNVERIFIED','evidence_origin','OPERATOR_SUPPLIED','source_refs_status','DECLARED_NOT_AUTHENTICATED','release_approval',false,'criteria',v_criteria,'metrics',p_metrics,'source_refs',p_source_refs,'limitations',jsonb_build_array('Metrics and evidence references were supplied by an authenticated operator; their contents are not independently authenticated by this RPC.','PASS means the supplied metric is complete and criterion-linked, not that the underlying artifact has been independently verified.','Human release approval is a separate owner decision and remains BLOCKED here.','The report is a temporary Supabase outbox envelope until the existing Knowledge Snowflake writer confirms a canonical object/version.'));
 v_text:=v_report::text; v_hash:=encode(extensions.digest(convert_to(v_text,'UTF8'),'sha256'),'hex');
 insert into private.cg_assurance_runs(actor_id,actor_role,protocol,evaluator_version,evaluation_status,evidence_status,release_approval,report_text,report_sha256)
 values(v_actor,v_role,'DINGOOS-FALSIFICATION-001',p_evaluator_version,v_eval,'UNVERIFIED',false,v_text,v_hash)
 on conflict(actor_id,report_sha256) do nothing returning run_id into v_run;
 if v_run is null then select r.run_id into v_run from private.cg_assurance_runs r where r.actor_id=v_actor and r.report_sha256=v_hash; end if;
 select * into v_row from private.cg_assurance_runs r where r.run_id=v_run;
 return jsonb_build_object('run_id',v_row.run_id,'status',v_row.status,'evaluation_status',v_row.evaluation_status,'evidence_status',v_row.evidence_status,'release_approval',v_row.release_approval,'report_sha256',v_row.report_sha256,'created_at',v_row.created_at);
end;
$function$
;
