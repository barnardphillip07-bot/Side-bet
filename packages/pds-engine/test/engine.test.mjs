import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import path from "node:path";
import {fileURLToPath} from "node:url";
import {createWorkflow,transitionWorkflow,STAGES} from "../src/engine.mjs";
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),"../contracts");
const at="2026-12-08T04:00:00.000Z";
const step=(s,i,e,id="event-"+i)=>transitionWorkflow(s,{stage_index:i,evidence:e,event_id:id,actor_id:"owner-1",recorded_at:at});
test("fourteen canonical stages are fixed and ordered",()=>{assert.equal(STAGES.length,14);assert.equal(STAGES[0],"RECOVER_EXISTING_WORK");assert.equal(STAGES[13],"CONTROLLED_IMPROVEMENT");});
test("workflow requires identifiers and timestamp",()=>{assert.throws(()=>createWorkflow({request_id:"",project_id:"p",created_at:at}),TypeError);});
test("workflow rejects skipped stages and duplicate event IDs",()=>{const s=createWorkflow({request_id:"r",project_id:"p",created_at:at});assert.equal(step(s,1,{}).errors[0].code,"OUT_OF_ORDER");const a=step(s,0,{gaps_recorded:true},"same");assert.equal(a.ok,true);assert.equal(step(a.state,1,{request_schema_valid:true,requester_authority_verified:true},"same").errors[0].code,"DUPLICATE_EVENT_ID");});
test("analytics without consent is NOT_AVAILABLE and never blocks optional workflow",()=>{let s=createWorkflow({request_id:"r",project_id:"p",created_at:at});s=step(s,0,{source_inventory_complete:true}).state;s=step(s,1,{request_schema_valid:true,requester_authority_verified:true}).state;s=step(s,2,{risk_profile:{product_type:"education",jurisdiction:"AU",risk_tier:"high",youth_exposure:"intended",data_classes:["aggregate"]}}).state;s=step(s,3,{assessed_claim_count:1}).state;const a=step(s,4,{analytics_requested:true,analytics_consent:false,property_authorised:false});assert.equal(a.ok,true);assert.equal(a.state.analytics_status,"NOT_AVAILABLE");});
test("analytics requires property authorisation and aggregate-only data before eligibility",()=>{let s=createWorkflow({request_id:"r",project_id:"p",created_at:at});s=step(s,0,{source_inventory_complete:true}).state;s=step(s,1,{request_schema_valid:true,requester_authority_verified:true}).state;s=step(s,2,{risk_profile:{product_type:"software",jurisdiction:"AU",risk_tier:"low",youth_exposure:"none",data_classes:[]}}).state;s=step(s,3,{no_research_required_reason:"Local UI-only test."}).state;const a=step(s,4,{analytics_requested:true,analytics_consent:true,property_authorised:false,aggregate_only:true,contains_personal_data:false,metric_definitions_present:true});assert.equal(a.state.analytics_status,"NOT_AVAILABLE");});
test("prototype gate blocks without explicit approval and no external side effects",()=>{let s=createWorkflow({request_id:"r",project_id:"p",created_at:at});for(const [i,e] of [[0,{source_inventory_complete:true}],[1,{request_schema_valid:true,requester_authority_verified:true}],[2,{risk_profile:{product_type:"software",jurisdiction:"AU",risk_tier:"low",youth_exposure:"none",data_classes:[]}}],[3,{no_research_required_reason:"Local test."}],[4,{analytics_requested:false}],[5,{requirements:[{id:"REQ-1",testable:true,trace_ref:"brief#1"}]}],[6,{alternatives:[{id:"A"},{id:"B"}],selected_alternative_id:"A"}],[7,{governance:{safety_case_complete:true,privacy_review_complete:true,accessibility_review_complete:true,legal_scope_review_complete:true}}]]){const r=step(s,i,e);assert.equal(r.ok,true);s=r.state;}const blocked=step(s,8,{prototype_approval:false,approval_scope:"PROTOTYPE",external_side_effects:false});assert.equal(blocked.ok,false);assert.equal(blocked.errors[0].code,"PROTOTYPE_AUTHORITY_REQUIRED");});
test("schemas are valid JSON Schema drafts and reject unknown fields",async()=>{for(const name of ["request","authority-consent-event","research-claim-assessment","analytics-snapshot","reproduction-attempt","independent-verification","approval-event","workflow-event"]){const x=JSON.parse(await readFile(path.join(root,name+".schema.json"),"utf8"));assert.equal(x.$schema,"https://json-schema.org/draft/2020-12/schema");assert.equal(x.additionalProperties,false);assert.ok(x.required.length>0);}});

test("youth exposure is retained from risk classification and cannot be bypassed at governance or release",()=>{let s=createWorkflow({request_id:"youth-r",project_id:"p",created_at:at});for(const [i,e] of [[0,{source_inventory_complete:true}],[1,{request_schema_valid:true,requester_authority_verified:true}],[2,{risk_profile:{product_type:"education",jurisdiction:"AU",risk_tier:"high",youth_exposure:"intended",data_classes:["learner-data"]}}],[3,{assessed_claim_count:1}],[4,{analytics_requested:false}],[5,{requirements:[{id:"REQ-1",testable:true,trace_ref:"brief#1"}]}],[6,{alternatives:[{id:"A"},{id:"B"}],selected_alternative_id:"A"}]]){const r=step(s,i,e);assert.equal(r.ok,true);s=r.state;}const noYpl=step(s,7,{governance:{safety_case_complete:true,privacy_review_complete:true,accessibility_review_complete:true,legal_scope_review_complete:true,youth_exposure:"none"}});assert.equal(noYpl.ok,false);assert.equal(noYpl.errors[0].code,"YPL_REVIEW_REQUIRED");});
test("reproduction, independent replay and customer acceptance bind to one full candidate SHA",()=>{
 const candidateSha="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
 const otherSha="bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb";
 let s=createWorkflow({request_id:"verify-r",project_id:"p",created_at:at});
 const stages=[
  [0,{source_inventory_complete:true}],
  [1,{request_schema_valid:true,requester_authority_verified:true}],
  [2,{risk_profile:{product_type:"software",jurisdiction:"AU",risk_tier:"low",youth_exposure:"none",data_classes:[]}}],
  [3,{no_research_required_reason:"test"}],
  [4,{analytics_requested:false}],
  [5,{requirements:[{id:"R",testable:true,trace_ref:"brief"}]}],
  [6,{alternatives:[{id:"A"},{id:"B"}],selected_alternative_id:"A"}],
  [7,{governance:{safety_case_complete:true,privacy_review_complete:true,accessibility_review_complete:true,legal_scope_review_complete:true}}],
  [8,{prototype_approval:true,approval_scope:"PROTOTYPE",external_side_effects:false}]
 ];
 for(const [i,e] of stages){const r=step(s,i,e);assert.equal(r.ok,true,JSON.stringify(r.errors));s=r.state;}
 const abbreviated=step(s,9,{test_status:"PASSED",source_revision:"abcdef0123",environment_recorded:true,raw_outputs_retained:true});
 assert.equal(abbreviated.ok,false);
 assert.equal(abbreviated.errors[0].code,"REPRODUCTION_EVIDENCE_INCOMPLETE");
 const tested=step(s,9,{test_status:"PASSED",source_revision:candidateSha,environment_recorded:true,raw_outputs_retained:true});
 assert.equal(tested.ok,true);
 s=tested.state;
 const verifier={verifier_id:"independent-reviewer",artifact_revision:candidateSha,verifier_authenticated:true,author_id:"author",implementer_id:"builder",conflict_check:"CLEAR",competence_evidence_ref:"qualification",independent_replay:"PASSED",evidence_ref:"replay"};
 const self=step(s,10,{verifier:{...verifier,verifier_id:"author"}});
 assert.equal(self.ok,false);
 assert.equal(self.errors[0].code,"INDEPENDENT_VERIFICATION_REQUIRED");
 const wrongReplay=step(s,10,{verifier:{...verifier,artifact_revision:otherSha}});
 assert.equal(wrongReplay.ok,false);
 assert.equal(wrongReplay.errors[0].code,"INDEPENDENT_VERIFICATION_REQUIRED");
 const reviewed=step(s,10,{verifier});
 assert.equal(reviewed.ok,true);
 const wrongAcceptance=step(reviewed.state,11,{customer_acceptance:true,accepted_revision:otherSha,acceptance_scope:"CUSTOMER_ACCEPTANCE"});
 assert.equal(wrongAcceptance.ok,false);
 assert.equal(wrongAcceptance.errors[0].code,"CUSTOMER_ACCEPTANCE_REQUIRED");
 const accepted=step(reviewed.state,11,{customer_acceptance:true,accepted_revision:candidateSha,acceptance_scope:"CUSTOMER_ACCEPTANCE"});
 assert.equal(accepted.ok,true);
});

test("workflow events retain bounded evidence summaries, not arbitrary submitted payloads",()=>{const s=createWorkflow({request_id:"privacy-r",project_id:"p",created_at:at});const r=step(s,0,{source_inventory_complete:true,student_answer:"private answer",raw_prompt:"sensitive text"});assert.equal(r.ok,true);assert.equal(r.event.evidence.source_inventory_complete,true);assert.equal("student_answer" in r.event.evidence,false);assert.equal("raw_prompt" in r.event.evidence,false);});
test("youth release requires verified registration of the Children’s Online Privacy Code",()=>{let s=createWorkflow({request_id:"legal-r",project_id:"p",created_at:at});const stages=[[0,{source_inventory_complete:true}],[1,{request_schema_valid:true,requester_authority_verified:true}],[2,{risk_profile:{product_type:"education",jurisdiction:"AU",risk_tier:"high",youth_exposure:"intended",data_classes:["learner-data"]}}],[3,{assessed_claim_count:1}],[4,{analytics_requested:false}],[5,{requirements:[{id:"R",testable:true,trace_ref:"brief"}]}],[6,{alternatives:[{id:"A"},{id:"B"}],selected_alternative_id:"A"}],[7,{governance:{safety_case_complete:true,privacy_review_complete:true,accessibility_review_complete:true,legal_scope_review_complete:true,ypl_controls_reviewed:true}}],[8,{prototype_approval:true,approval_scope:"PROTOTYPE",external_side_effects:false}],[9,{test_status:"PASSED",source_revision:"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",environment_recorded:true,raw_outputs_retained:true}],[10,{verifier:{verifier_id:"reviewer",artifact_revision:"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",verifier_authenticated:true,author_id:"author",implementer_id:"builder",conflict_check:"CLEAR",competence_evidence_ref:"qualification",independent_replay:"PASSED",evidence_ref:"replay"}}],[11,{customer_acceptance:true,accepted_revision:"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",acceptance_scope:"CUSTOMER_ACCEPTANCE"}]];for(const [i,e] of stages){const r=step(s,i,e);assert.equal(r.ok,true,JSON.stringify(r.errors));s=r.state;}const approval={approved:true,scope:"PILOT",rollback_plan:true,monitoring_plan:true,stop_conditions:true,legal_instruments_verified:true,current_future_commencement_distinguished:true,children_privacy_code_registration_verified:false};const blocked=step(s,12,{release_authority:approval});assert.equal(blocked.ok,false);assert.equal(blocked.errors.some(x=>x.code==="CHILDREN_CODE_NOT_VERIFIED"),true);approval.children_privacy_code_registration_verified=true;const allowed=step(s,12,{release_authority:approval});assert.equal(allowed.ok,true);});


import {validateSchemaInstance, assertSupportedSchema} from "../src/schema-validator.mjs";

function validInstance(schema) {
  if (Object.prototype.hasOwnProperty.call(schema, "const")) return schema.const;
  if (Array.isArray(schema.enum)) return schema.enum[0];
  switch (schema.type) {
    case "object": {
      const out = {};
      for (const key of schema.required || []) out[key] = validInstance(schema.properties[key]);
      return out;
    }
    case "array": return Array.from({length: schema.minItems || 0}, () => validInstance(schema.items || {}));
    case "string":
      if (schema.format === "date") return "2026-12-08";
      if (schema.format === "date-time") return "2026-12-08T12:00:00Z";
      if (schema.pattern && schema.pattern.includes("a-f0-9")) return "a".repeat(schema.pattern.includes("{64}") ? 64 : 40);
      return "x".repeat(schema.minLength || 1);
    case "integer": return schema.minimum ?? 1;
    case "number": return schema.minimum ?? 1;
    case "boolean": return false;
    default: throw new Error("No fixture generator for schema type: " + schema.type);
  }
}

test("all eight contract schemas validate representative instances and reject malformed payloads", async () => {
  const names = ["request","authority-consent-event","research-claim-assessment","analytics-snapshot","reproduction-attempt","independent-verification","approval-event","workflow-event"];
  for (const name of names) {
    const schema = JSON.parse(await readFile(path.join(root,name+".schema.json"),"utf8"));
    assert.equal(assertSupportedSchema(schema), true, name + " schema must use supported keywords only");
    const valid = validInstance(schema);
    assert.deepEqual(validateSchemaInstance(valid,schema), [], name + " valid instance");
    assert.ok(validateSchemaInstance({...valid,unexpected_field:true},schema).some(x=>x.keyword==="additionalProperties"),name + " must reject unknown top-level fields");
    const required = schema.required[0];
    const missing = {...valid}; delete missing[required];
    assert.ok(validateSchemaInstance(missing,schema).some(x=>x.keyword==="required"),name + " must reject missing required fields");
  }
});

test("schema validator rejects unsupported keywords instead of silently skipping them", () => {
  assert.throws(() => assertSupportedSchema({type:"object", patternProperties:{".*":{type:"string"}}}), /unsupported or invalid keywords/i);
});

test("schema validator enforces strict date and date-time formats", () => {
  const date = {type:"string",format:"date"};
  const dateTime = {type:"string",format:"date-time"};
  assert.deepEqual(validateSchemaInstance("2026-02-30",date).map(x=>x.keyword),["format"]);
  assert.deepEqual(validateSchemaInstance("2026-12-08",date),[]);
  assert.deepEqual(validateSchemaInstance("2026-12-08T12:00:00",dateTime).map(x=>x.keyword),["format"]);
  assert.deepEqual(validateSchemaInstance("2026-12-08T12:00:00+11:00",dateTime),[]);
});
