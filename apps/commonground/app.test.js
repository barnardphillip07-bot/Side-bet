import {readFileSync} from "node:fs";
import test from "node:test";
import assert from "node:assert/strict";
import {CONSENT_VERSION,normaliseTopic,findTopicMatches,makeC4POBrief,makeC4POHandoffPayload,createSessionState,ASSURANCE_CRITERIA,evaluateAssuranceMetrics,validateAssuranceEvidence} from "./app.js";
import {buildKnowledgeSearchParams,mapKnowledgeSearchRows,nextSearchOffset,searchHasMore} from "./knowledge-search.js";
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

test("knowledge search bounds query and pagination through the existing Encyclopaedia contract",()=>{
 assert.deepEqual(buildKnowledgeSearchParams("  Newton law  ",20,40),{p_query:"Newton law",p_limit:20,p_offset:40});
 assert.equal(buildKnowledgeSearchParams("x".repeat(250)).p_query.length,200);
 assert.equal(buildKnowledgeSearchParams("x",500,9000).p_offset,5000);
});
test("knowledge search accepts only exact Snowflake pointers and valid projection digests",()=>{
 const valid={item_id:"item-1",title:"Newton's second law",body:"Net force...",classification:"public",origin:"human",version_num:2,content_sha256:"a".repeat(64),created_at:"2026-12-03T00:00:00Z",snowflake_object_id:"snowflake-123",snowflake_object_version:4};
 const mapped=mapKnowledgeSearchRows([valid,{...valid,snowflake_object_id:null},{...valid,content_sha256:"not-a-digest"}]);
 assert.equal(mapped.results.length,1);
 assert.equal(mapped.rejected,2);
 assert.equal(mapped.results[0].snowflakeObjectId,"snowflake-123");
 assert.equal(mapped.results[0].snowflakeObjectVersion,4);
 assert.equal(mapped.results[0].projectionSha256,"a".repeat(64));
});
test("knowledge search does not relabel the projection digest as the canonical Snowflake digest",()=>{
 const row={item_id:"i",title:"t",body:"b",classification:"public",origin:"human",version_num:1,content_sha256:"b".repeat(64),snowflake_object_id:"o",snowflake_object_version:1};
 const result=mapKnowledgeSearchRows([row]).results[0];
 assert.equal(result.projectionSha256,"b".repeat(64));
 assert.equal(Object.hasOwn(result,"canonicalSha256"),false);
});
test("knowledge search pagination advances by raw RPC rows",()=>{
 assert.equal(nextSearchOffset(20,[{},{}]),22);
 assert.equal(searchHasMore(Array(20).fill({})),true);
 assert.equal(searchHasMore(Array(19).fill({})),false);
});
test("CommonGround search uses the canonical-pointer RPC and describes the provenance boundary",()=>{
 assert.match(APP_SOURCE,/cg_encyclopaedia_search_snowflake/);
 assert.match(APP_SOURCE,/not asserted to be the canonical Snowflake blob digest/);
 assert.match(APP_SOURCE,/provenance-complete result/);
});

test("synthetic demo workspace is explicitly separate from live and canonical records",()=>{
 const demo=createDemoSessionState();
 assert.ok(demo.entries.length>0);
 assert.ok(demo.entries.every(x=>x.demo===true));
 assert.equal(demo.entries.find(x=>x.owner==="Learner A").ownerId,"demo-learner");
 assert.equal(demo.exchanges.length,0);
 assert.equal(demo.notes.length,0);
 assert.equal(demo.emergent.length,0);
 assert.ok(demo.entries.every(x=>!Object.hasOwn(x,"source_snowflake_object_id")));
});
test("synthetic demo mode is labelled and prevents live Encyclopaedia search",()=>{
 assert.match(APP_SOURCE,/DEMO MODE/);
 assert.match(APP_SOURCE,/No Supabase reads or writes occur/);
 assert.match(APP_SOURCE,/live Encyclopaedia search is disabled/);
});
