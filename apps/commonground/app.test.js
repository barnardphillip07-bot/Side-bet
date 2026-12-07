import { buildKnowledgeSearchParams, mapKnowledgeSearchRows, nextSearchOffset, searchHasMore } from "./knowledge-search.js";
import {readFileSync} from "node:fs";
import test from "node:test";
import assert from "node:assert/strict";
import {CONSENT_VERSION,normaliseTopic,findTopicMatches,makeC4POBrief,makeC4POHandoffPayload,createSessionState,ASSURANCE_CRITERIA,evaluateAssuranceMetrics,validateAssuranceEvidence} from "./app.js";
import {sha256Hex,createEvidenceRecord,validateEvidenceRecord,verifyArtifactIntegrity} from "./verification-observatory.js";
test("topic normalisation ignores case and repeated whitespace",()=>assert.equal(normaliseTopic("  Linear   Algebra "),"linear algebra"));
test("matching requires exact topic and different participants",()=>{const m=findTopicMatches([{id:"o",kind:"offer",owner:"Mentor",topic:"Physics"},{id:"r",kind:"request",owner:"Learner",topic:" physics "},{id:"r2",kind:"request",owner:"Learner2",topic:"chemistry"}]);assert.equal(m.length,1);assert.equal(m[0].offerOwnerId,"Mentor");});
test("a participant is not matched to their own request",()=>assert.equal(findTopicMatches([{id:"o",kind:"offer",owner:"A",topic:"maths"},{id:"r",kind:"request",owner:"A",topic:"maths"}]).length,0));
test("C4PO handoff includes invitation decision, metrics and falsification",()=>{const b=makeC4POBrief(createSessionState());assert.equal(b.status,"DESIGN_BRIEF_FOR_REVIEW_NOT_EXECUTED");assert.equal(b.deployment.participation,"invitation");assert.ok(b.falsification_tests.length>=3);});
test("consent version is explicitly draft pending legal approval",()=>{assert.equal(CONSENT_VERSION,"CG-PRIVACY-DRAFT-0.1");assert.equal(createSessionState().entries.length,4);});
test("session state starts without completed exchanges or notes",()=>{const s=createSessionState();assert.equal(s.exchanges.length,0);assert.equal(s.notes.length,0);});

test("live entries use immutable user ids for ownership matching",()=>{const m=findTopicMatches([{id:"o",kind:"offer",ownerId:"u1",topic:"Physics"},{id:"r",kind:"request",ownerId:"u2",topic:"physics"}]);assert.equal(m.length,1);assert.equal(m[0].offerOwnerId,"u1");});
test("same account cannot match its own entries",()=>assert.equal(findTopicMatches([{id:"o",kind:"offer",ownerId:"u1",topic:"physics"},{id:"r",kind:"request",ownerId:"u1",topic:"physics"}]).length,0));

test("C4PO handoff pins the pending human contribution and intended version",()=>{
 const state=createSessionState();
 const pending={contribution_id:"test-contribution",title:"Phase-current experiment",type:"experiment",version:2,content:"A controlled phase reversal test.",change_note:"Adds a reversal condition."};
 const payload=makeC4POHandoffPayload(state,pending);
 assert.equal(payload.pending_contribution.contribution_id,pending.contribution_id);
 assert.equal(payload.pending_contribution.version,2);
 assert.equal(payload.pending_contribution.content,pending.content);
 assert.equal(payload.status,"DESIGN_BRIEF_FOR_REVIEW_NOT_EXECUTED");
});
test("C4PO handoff preserves source records and labels generated snapshot as unexecuted",()=>{
 const state={...createSessionState(),emergent:[{contribution_id:"c1",title:"Original",contribution_type:"idea",status:"developing",current_version:1}],emergentVersions:[{contribution_id:"c1",version_number:1,content:"Original wording",content_sha256:"a".repeat(64)}]};
 const payload=makeC4POHandoffPayload(state,{contribution_id:"c1",version:2,content:"Derived wording"});
 assert.equal(payload.emergent_development.records[0].versions[0].content,"Original wording");
 assert.equal(payload.pending_contribution.version,2);
 assert.equal(payload.status,"DESIGN_BRIEF_FOR_REVIEW_NOT_EXECUTED");
});

const APP_SOURCE=readFileSync(new URL("./app.js",import.meta.url),"utf8");
test("Encyclopaedia release stays disabled until canonical Snowflake path is deployed",()=>{
 assert.match(APP_SOURCE,/Canonical release is disabled in this POC build/);
 assert.doesNotMatch(APP_SOURCE,/cg_stage_emergent_for_publication/);
 assert.doesNotMatch(APP_SOURCE,/cg_finalize_emergent_publication/);
 assert.doesNotMatch(APP_SOURCE,/async function publishEmergentToEncyclopaedia/);
});

test("Assurance Engine exposes all twelve POC acceptance criteria",()=>{
 assert.equal(ASSURANCE_CRITERIA.length,12);
 assert.equal(new Set(ASSURANCE_CRITERIA.map(x=>x[0])).size,12);
});
test("Assurance Engine blocks every criterion when evidence is absent",()=>{
 const result=evaluateAssuranceMetrics({});
 assert.equal(result.status,"BLOCKED");
 assert.equal(result.criteria.filter(x=>x.status==="BLOCKED").length,12);
 assert.equal(result.release_approval,false);
});
test("Assurance Engine fails partial metrics and malformed counts closed",()=>{
 const partial=evaluateAssuranceMetrics({g1_orphan_identity_and_digest_unchanged:{passed:9,total:10}});
 assert.equal(partial.criteria[0].status,"FAIL");
 const malformed=evaluateAssuranceMetrics({g1_orphan_identity_and_digest_unchanged:{passed:2,total:0}});
 assert.equal(malformed.criteria[0].status,"FAIL");
});
test("Assurance Engine passes only exact complete metric ratios and never grants release",()=>{
 const metrics=Object.fromEntries(ASSURANCE_CRITERIA.map(([id])=>[id,{passed:5,total:5}]));
 const result=evaluateAssuranceMetrics(metrics);
 assert.equal(result.status,"PASS");
 assert.equal(result.criteria.filter(x=>x.status==="PASS").length,12);
 assert.equal(result.release_approval,false);
});
test("Evidence validator refuses self-certified VERIFIED and unsupported experiment labels",()=>{
 const base={claim_id:"c1",source_ref:"fixture",test_command:"test",artifact_sha256:"a".repeat(64),
  epistemic_class:"DERIVED",observation_class:"VERIFIED",author_id:"same",verifier_id:"same",verification_ref:""};
 assert.equal(validateAssuranceEvidence(base).status,"FAIL");
 assert.equal(validateAssuranceEvidence({...base,observation_class:"EXPERIMENTALLY_SUPPORTED"}).status,"FAIL");
});
test("Assurance evidence labels preserve ASSUMED and SIMULATED without promotion",()=>{
 const result=validateAssuranceEvidence({claim_id:"c2",source_ref:"fixture",test_command:"simulate",
  artifact_sha256:"b".repeat(64),epistemic_class:"ASSUMED",observation_class:"SIMULATED"});
 assert.equal(result.status,"PASS");
 assert.equal(result.promotion_performed,false);
});
test("Assurance UI is an authenticated workspace tab and states local-only evidence handling",()=>{
 const html=readFileSync(new URL("./index.html",import.meta.url),"utf8");
 assert.match(html,/data-tab="assurance"/);
 assert.match(html,/assurance-metrics/);
 assert.match(html,/assurance-record-validate-button/);
 assert.match(html,/data-tab="assurance"/);
 assert.match(html,/does not persist evidence to Supabase or Knowledge Snowflake/);
});

test("search parameters are bounded and preserve empty-query semantics",()=>{assert.deepEqual(buildKnowledgeSearchParams("  ",20,0),{p_query:null,p_limit:20,p_offset:0});assert.equal(buildKnowledgeSearchParams("x".repeat(300),80,9000).p_query.length,200);assert.equal(buildKnowledgeSearchParams("x",80,9000).p_limit,50);assert.equal(buildKnowledgeSearchParams("x",20,9000).p_offset,5000);});
test("search rows require exact Snowflake pointers and a valid projection digest",()=>{const good={item_id:"item-1",snowflake_object_id:"obj-1",snowflake_object_version:2,content_sha256:"a".repeat(64),version_num:3,title:"Newton",classification:"ESTABLISHED",origin:"PUBLIC",body:"F=ma"};const mapped=mapKnowledgeSearchRows([good,{...good,snowflake_object_id:""},{...good,content_sha256:"bad"}]);assert.equal(mapped.results.length,1);assert.equal(mapped.rejected,2);assert.equal(mapped.results[0].snowflakeObjectVersion,2);});
test("search pagination advances deterministically",()=>{assert.equal(nextSearchOffset(20,[{},{}]),22);assert.equal(searchHasMore(new Array(20),20),true);assert.equal(searchHasMore(new Array(19),20),false);});


const TEST_COMMIT="1".repeat(40);
function evidenceInput(overrides={}) {
 return {claim_id:"claim-001",epistemic_class:"DERIVED",observation_class:"REPRODUCED",
  source_ref:"tests/fixture",source_commit:TEST_COMMIT,test_command:"node --test",
  author_id:"author-team",artifact:new Blob(["abc"],{type:"text/plain"}),...overrides};
}
test("Verification Observatory hashes artifact bytes with standard SHA-256",async()=>{
 assert.equal(await sha256Hex("abc"),"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
});
test("Verification Observatory creates a provenance-bound evidence record without uploading bytes",async()=>{
 const {record,validation}=await createEvidenceRecord(evidenceInput());
 assert.equal(record.artifact_sha256,"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
 assert.equal(record.source_commit,TEST_COMMIT);
 assert.equal(record.artifact_name,"evidence-artifact");
 assert.equal(validation.status,"STRUCTURALLY_VALID");
 assert.equal(validation.authenticity,"NOT_AUTHENTICATED");
 assert.equal("artifact_bytes" in record,false);
});
test("Verification Observatory rejects abbreviated or malformed source commit",async()=>{
 const {record}=await createEvidenceRecord(evidenceInput({source_commit:"abc123"}));
 assert.equal(validateEvidenceRecord(record).valid,false);
});
test("Verification Observatory refuses self-certified VERIFIED records",async()=>{
 const {record}=await createEvidenceRecord(evidenceInput({observation_class:"VERIFIED",verifier_id:"author-team",verification_ref:"review-1"}));
 assert.ok(validateEvidenceRecord(record).errors.some(x=>x.includes("separately identified verifier")));
});
test("Verification Observatory keeps VERIFIED structural validation distinct from authenticity",async()=>{
 const {record}=await createEvidenceRecord(evidenceInput({observation_class:"VERIFIED",verifier_id:"independent-reviewer",verification_ref:"audit-report-17"}));
 const result=validateEvidenceRecord(record);
 assert.equal(result.status,"STRUCTURALLY_VALID");
 assert.equal(result.authenticity,"NOT_AUTHENTICATED");
 assert.equal(result.promotion_performed,false);
});
test("Verification Observatory requires experiment reference for experimental support",async()=>{
 const {record}=await createEvidenceRecord(evidenceInput({observation_class:"EXPERIMENTALLY_SUPPORTED"}));
 assert.ok(validateEvidenceRecord(record).errors.some(x=>x.includes("experiment_ref")));
});
test("Verification Observatory detects an artifact changed after registration",async()=>{
 const {record}=await createEvidenceRecord(evidenceInput());
 const result=await verifyArtifactIntegrity(record,new Blob(["abd"]));
 assert.equal(result.status,"MISMATCH");
 assert.equal(result.promotion_performed,false);
});
test("Verification Observatory HTML is integrated and explicitly local-only",()=>{
 const html=readFileSync(new URL("./index.html",import.meta.url),"utf8");
 assert.match(html,/DingoOS AI Verification Observatory/);
 assert.match(html,/assurance-add-evidence-button/);
 assert.match(html,/artifact is not uploaded/i);
});
