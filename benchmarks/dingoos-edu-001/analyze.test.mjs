import test from "node:test";
import assert from "node:assert/strict";
import { analyze, validateRows } from "./analyze.mjs";

const make=(id,arm,time,score,synthetic=true)=>({participant_code:id,arm,timepoint:time,form:"A",item_id:"A1",score,max_score:10,assessor_code:"R1",blinded_score:true,synthetic});
test("validates schema and rejects personal/non-random participant identifiers",()=>{
 assert.deepEqual(validateRows([make("P-ABC123","study_buddy","pre",5)]),[]);
 assert.match(validateRows([make("Phillip","study_buddy","pre",5)])[0],/random P-/);
});
test("rejects scores outside rubric bounds and duplicate rows",()=>{
 const bad=make("P-ABC123","study_buddy","pre",11);
 assert.match(validateRows([bad])[0],/between 0 and max_score/);
 assert.match(validateRows([make("P-ABC123","study_buddy","pre",5),make("P-ABC123","study_buddy","pre",5)])[0],/duplicate/);
});
test("computes participant-level change and arm difference without mixing synthetic and real",()=>{
 const rows=[
 make("P-AAAAAA","study_buddy","pre",4),make("P-AAAAAA","study_buddy","day7",8),
 make("P-BBBBBB","study_buddy","pre",6),make("P-BBBBBB","study_buddy","day7",10),
 make("P-CCCCCC","active_control","pre",4),make("P-CCCCCC","active_control","day7",6),
 make("P-DDDDDD","active_control","pre",6),make("P-DDDDDD","active_control","day7",8)
 ];
 const result=analyze(rows), day7=result.outcomes.find(x=>x.endpoint==="day7");
 assert.equal(result.participants,4);
 assert.equal(day7.difference_in_change_percentage_points,20);
 assert.equal(day7.study_buddy.mean,40);
 assert.equal(day7.active_control.mean,20);
 assert.equal(result.synthetic_only,true);
});
test("requires blinded assessor metadata and exposes missing blinding",()=>{
 const row=make("P-ABC123","study_buddy","pre",5);row.blinded_score=false;
 assert.equal(analyze([row]).all_constructed_response_scores_blinded,false);
});
test("does not silently pool participant records assigned to different arms",()=>{
 assert.throws(()=>analyze([make("P-ABC123","study_buddy","pre",5),make("P-ABC123","active_control","day7",7)]),/arm\/synthetic flag changed/);
});
