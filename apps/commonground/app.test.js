import test from "node:test";
import assert from "node:assert/strict";
import {CONSENT_VERSION,normaliseTopic,findTopicMatches,makeC4POBrief,createSessionState} from "./app.js";
test("topic normalisation ignores case and repeated whitespace",()=>assert.equal(normaliseTopic("  Linear   Algebra "),"linear algebra"));
test("matching requires exact topic and different participants",()=>{const m=findTopicMatches([{id:"o",kind:"offer",owner:"Mentor",topic:"Physics"},{id:"r",kind:"request",owner:"Learner",topic:" physics "},{id:"r2",kind:"request",owner:"Learner2",topic:"chemistry"}]);assert.equal(m.length,1);});
test("a participant is not matched to their own request",()=>assert.equal(findTopicMatches([{id:"o",kind:"offer",owner:"A",topic:"maths"},{id:"r",kind:"request",owner:"A",topic:"maths"}]).length,0));
test("C4PO handoff includes invitation decision, metrics and falsification",()=>{const b=makeC4POBrief(createSessionState());assert.equal(b.status,"DESIGN_BRIEF_FOR_REVIEW_NOT_EXECUTED");assert.equal(b.deployment.participation,"invitation");assert.ok(b.falsification_tests.length>=3);});
test("consent version is explicitly draft pending legal approval",()=>{assert.equal(CONSENT_VERSION,"CG-PRIVACY-DRAFT-0.1");assert.equal(createSessionState().entries.length,4);});
test("session state starts without completed exchanges or notes",()=>{const s=createSessionState();assert.equal(s.exchanges.length,0);assert.equal(s.notes.length,0);});
