import {readFileSync} from "node:fs";
import test from "node:test";
import assert from "node:assert/strict";
import {CONSENT_VERSION,normaliseTopic,findTopicMatches,makeC4POBrief,makeC4POHandoffPayload,createSessionState} from "./app.js";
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
