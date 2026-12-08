export const STAGES = Object.freeze(["RECOVER_EXISTING_WORK","INTAKE_AUTHORITY","RISK_CLASSIFICATION","RESEARCH_EVIDENCE","ANALYTICS_OPTIONAL","REQUIREMENTS","ALTERNATIVES_DESIGN","GOVERNANCE_SAFETY","PROTOTYPE_BUILD","REPRODUCIBILITY_TESTING","INDEPENDENT_VERIFICATION","CUSTOMER_ACCEPTANCE","PILOT_RELEASE","CONTROLLED_IMPROVEMENT"]);
const text = v => typeof v === "string" && v.trim().length > 0;
const digest = v => typeof v === "string" && /^(?:[a-f0-9]{40}|[a-f0-9]{64})$/i.test(v);
const dateTime = v => typeof v === "string" && !Number.isNaN(Date.parse(v));
function evidenceSummary(stage, e) {
 const refs=Array.isArray(e.evidence_refs)?e.evidence_refs.filter(text).slice(0,100):[];
 const pick=(keys)=>Object.fromEntries(keys.filter(k=>e[k]!==undefined).map(k=>[k,e[k]]));
 const summaries=[
  ["source_inventory_complete","gaps_recorded"],
  ["request_schema_valid","requester_authority_verified"],
  [],
  ["assessed_claim_count"],
  ["analytics_requested"],
  [],
  ["selected_alternative_id"],
  [],
  ["prototype_approval","approval_scope","external_side_effects"],
  ["test_status","source_revision","environment_recorded","raw_outputs_retained"],
  [],
  ["customer_acceptance","accepted_revision","acceptance_scope"],
  [],
  ["outcome_review_complete","next_revision","change_history_recorded"]
 ];
 const out=pick(summaries[stage]||[]);
 if(stage===2){const r=e.risk_profile||{};out.risk_profile={product_type:r.product_type,jurisdiction:r.jurisdiction,risk_tier:r.risk_tier,youth_exposure:r.youth_exposure,data_classes:r.data_classes};}
 if(stage===3)out.research_not_required=Boolean(e.no_research_required_reason);
 if(stage===4)out.analytics_status=e.analytics_status||"NOT_AVAILABLE";
 if(stage===5){out.requirement_count=Array.isArray(e.requirements)?e.requirements.length:0;out.requirement_ids=(e.requirements||[]).map(x=>x.id).filter(text);}
 if(stage===6)out.alternative_ids=(e.alternatives||[]).map(x=>x.id).filter(text);
 if(stage===7){const g=e.governance||{};out.governance={safety_case_complete:g.safety_case_complete===true,privacy_review_complete:g.privacy_review_complete===true,accessibility_review_complete:g.accessibility_review_complete===true,legal_scope_review_complete:g.legal_scope_review_complete===true,ypl_controls_reviewed:g.ypl_controls_reviewed===true};}
 if(stage===10){const v=e.verifier||{};out.verifier={artifact_revision:v.artifact_revision,verifier_id:v.verifier_id,verifier_authenticated:v.verifier_authenticated===true,conflict_check:v.conflict_check,independent_replay:v.independent_replay,evidence_ref:v.evidence_ref};}
 if(stage===12){const a=e.release_authority||{};out.release_authority={scope:a.scope,rollback_plan:a.rollback_plan===true,monitoring_plan:a.monitoring_plan===true,stop_conditions:a.stop_conditions===true,legal_instruments_verified:a.legal_instruments_verified===true,current_future_commencement_distinguished:a.current_future_commencement_distinguished===true,children_privacy_code_registration_verified:a.children_privacy_code_registration_verified===true};}
 out.evidence_refs=refs;
 return out;
}
function check(stage, e, state) {
 const errors=[]; const need=(ok,code,message)=>{if(!ok)errors.push({code,message});};
 switch(stage){
 case 0: need(e.source_inventory_complete===true||e.gaps_recorded===true,"SOURCE_RECOVERY_INCOMPLETE","Recover prior work or record retrieval gaps."); break;
 case 1: need(e.request_schema_valid===true&&e.requester_authority_verified===true,"INTAKE_AUTHORITY_REQUIRED","A valid request and verified requester authority are required."); break;
 case 2:{const r=e.risk_profile||{};const valid=text(r.product_type)&&text(r.jurisdiction)&&text(r.risk_tier)&&["none","possible","intended","unknown"].includes(r.youth_exposure)&&Array.isArray(r.data_classes);need(valid,"RISK_PROFILE_INCOMPLETE","Product, jurisdiction, risk tier, youth exposure and data classes are required.");if(valid)state.youth_exposure=r.youth_exposure;break;}
 case 3: need((Number.isInteger(e.assessed_claim_count)&&e.assessed_claim_count>0)||text(e.no_research_required_reason),"RESEARCH_EVIDENCE_REQUIRED","Provide assessed claims or document why research is not required.");break;
 case 4:{const requested=e.analytics_requested===true;const authorised=e.analytics_consent===true&&e.property_authorised===true&&e.aggregate_only===true&&e.contains_personal_data===false&&e.metric_definitions_present===true;state.analytics_status=!requested?"NOT_REQUESTED":authorised?"AUTHORISED_AGGREGATE":"NOT_AVAILABLE";break;}
 case 5: need(Array.isArray(e.requirements)&&e.requirements.length>0&&e.requirements.every(r=>text(r.id)&&r.testable===true&&text(r.trace_ref)),"TESTABLE_REQUIREMENTS_REQUIRED","Every requirement must be testable and traceable.");break;
 case 6: need(Array.isArray(e.alternatives)&&e.alternatives.length>=2&&text(e.selected_alternative_id)&&e.alternatives.some(a=>a.id===e.selected_alternative_id),"DESIGN_ALTERNATIVES_REQUIRED","Provide at least two alternatives and identify the selected option.");break;
 case 7:{const g=e.governance||{};need(g.safety_case_complete===true&&g.privacy_review_complete===true&&g.accessibility_review_complete===true&&g.legal_scope_review_complete===true,"GOVERNANCE_REVIEW_INCOMPLETE","Safety, privacy, accessibility and legal-scope reviews must be complete.");if(["possible","intended","unknown"].includes(state.youth_exposure))need(g.ypl_controls_reviewed===true,"YPL_REVIEW_REQUIRED","Youth exposure requires reviewed Youth Protection Layer controls.");break;}
 case 8: need(e.prototype_approval===true&&e.approval_scope==="PROTOTYPE"&&e.external_side_effects===false,"PROTOTYPE_AUTHORITY_REQUIRED","Explicit prototype approval is required; external side effects must remain disabled.");break;
 case 9: need(e.test_status==="PASSED"&&digest(e.source_revision)&&e.environment_recorded===true&&e.raw_outputs_retained===true,"REPRODUCTION_EVIDENCE_INCOMPLETE","A passing run, exact source revision, environment and retained outputs are required.");break;
 case 10:{const v=e.verifier||{};const testedRevision=state.events.find(x=>x.stage_id==="REPRODUCIBILITY_TESTING")?.evidence?.source_revision;need(text(v.verifier_id)&&v.verifier_authenticated===true&&text(v.author_id)&&v.verifier_id!==v.author_id&&text(v.implementer_id)&&v.verifier_id!==v.implementer_id&&v.conflict_check==="CLEAR"&&text(v.competence_evidence_ref)&&v.independent_replay==="PASSED"&&text(v.evidence_ref)&&digest(v.artifact_revision)&&v.artifact_revision===testedRevision,"INDEPENDENT_VERIFICATION_REQUIRED","Require an authenticated, qualified, conflict-checked independent verifier replaying the exact tested revision, with retained evidence.");break;}
 case 11:{const testedRevision=state.events.find(x=>x.stage_id==="REPRODUCIBILITY_TESTING")?.evidence?.source_revision;need(e.customer_acceptance===true&&digest(e.accepted_revision)&&e.accepted_revision===testedRevision&&e.acceptance_scope==="CUSTOMER_ACCEPTANCE","CUSTOMER_ACCEPTANCE_REQUIRED","Explicit customer acceptance of the exact fully tested revision is required.");break;}
 case 12:{const a=e.release_authority||{};need(a.approved===true&&["PILOT","PRODUCTION_RELEASE"].includes(a.scope)&&a.rollback_plan===true&&a.monitoring_plan===true&&a.stop_conditions===true,"RELEASE_GATE_INCOMPLETE","Scoped human release approval, rollback, monitoring and stop conditions are required.");need(a.legal_instruments_verified===true&&a.current_future_commencement_distinguished===true,"LEGAL_REGISTER_NOT_VERIFIED","Verify legal instruments and distinguish commenced from future obligations.");if(["possible","intended","unknown"].includes(state.youth_exposure))need(a.children_privacy_code_registration_verified===true,"CHILDREN_CODE_NOT_VERIFIED","Youth-facing release requires verification of the registered Children’s Online Privacy Code and commencement.");break;}
 case 13: need(e.outcome_review_complete===true&&text(e.next_revision)&&e.change_history_recorded===true,"CONTROLLED_IMPROVEMENT_REQUIRED","Complete outcome review and record a versioned next revision and change history.");break;
 default: errors.push({code:"UNKNOWN_STAGE",message:"Unknown workflow stage."});
 }
 return errors;
}
export function createWorkflow({request_id,project_id,created_at}){
 if(!text(request_id)||!text(project_id)||!dateTime(created_at))throw new TypeError("request_id, project_id and valid created_at are required.");
 return Object.freeze({contract_version:"1.0.0",request_id,project_id,current_stage:0,status:"IN_PROGRESS",analytics_status:null,created_at,events:Object.freeze([])});
}
export function transitionWorkflow(state,input){
 if(!state||!Array.isArray(state.events)||!Number.isInteger(state.current_stage))return{ok:false,errors:[{code:"INVALID_STATE",message:"Invalid workflow state."}]};
 if(state.status!=="IN_PROGRESS"||state.current_stage>=STAGES.length)return{ok:false,errors:[{code:"WORKFLOW_CLOSED",message:"Workflow is complete or closed."}]};
 const stage=state.current_stage;
 if(input?.stage_index!==stage)return{ok:false,errors:[{code:"OUT_OF_ORDER",message:"Stages must be completed in canonical order."}]};
 if(!text(input?.event_id)||!text(input?.actor_id)||!dateTime(input?.recorded_at))return{ok:false,errors:[{code:"EVENT_METADATA_REQUIRED",message:"Unique event id, actor id and valid timestamp are required."}]};
 if(state.events.some(x=>x.event_id===input.event_id))return{ok:false,errors:[{code:"DUPLICATE_EVENT_ID",message:"Event ids must be unique."}]};
 const evidence=input.evidence&&typeof input.evidence==="object"?input.evidence:{};
 const candidate={...state}; const errors=check(stage,evidence,candidate);
 if(errors.length)return{ok:false,errors};
 const event=Object.freeze({contract_version:"1.0.0",event_id:input.event_id,request_id:state.request_id,from_stage:stage,to_stage:stage+1,stage_id:STAGES[stage],actor_id:input.actor_id,recorded_at:input.recorded_at,analytics_status:candidate.analytics_status||"NOT_REQUESTED",evidence:Object.freeze(evidenceSummary(stage,evidence)),evidence_refs:Object.freeze(Array.isArray(input.evidence_refs)?input.evidence_refs.filter(text).slice(0,100):[])});
 const events=Object.freeze([...state.events,event]);
 const next=Object.freeze({...candidate,current_stage:stage+1,status:stage===STAGES.length-1?"COMPLETE":"IN_PROGRESS",events});
 return{ok:true,state:next,event};
}
