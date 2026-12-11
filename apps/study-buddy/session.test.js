import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { buildPrivateProgressRow, getActiveStudyBuddyContext, saveApprovedProgress } from "./session.js";

const record = {
  status: "USER_APPROVED_EXPORT", lesson: { id: "algebra", level: "beginner" },
  results: [
    { question_kind: "diagnostic", first_attempt_correct: true, eventually_correct: true, attempts: 1, hint_used: false, resolution: "CORRECT_ANSWER" },
    { question_kind: "practice", first_attempt_correct: false, eventually_correct: false, attempts: 2, hint_used: true, resolution: "WORKED_SOLUTION_SHOWN" }
  ], score_first_attempt: 1, eventually_correct: 1, total: 2
};
const consented = { consent_accepted_at: "2026-12-05T00:00:00Z", consent_version: "CG-CONSENT-001" };
function clientFixture({session=true, profile={user_id:"user-1",role:"participant",status:"active",...consented}, insertError=null}={}) {
  const calls=[];
  return {calls, auth:{async getSession(){return {data:{session:session?{user:{id:"user-1"}}:null},error:null};}},
    from(table){return {select(){return this;},eq(){return this;},async maybeSingle(){return {data:profile,error:null};},
      insert(row){calls.push({table,row});return {select(){return this;},async single(){return insertError?{data:null,error:insertError}:{data:{session_id:"session-1",created_at:"2026-12-05T00:00:00Z"},error:null};}};}};}};}
test("progress row contains only bounded learning outcomes",()=>{
  const row=buildPrivateProgressRow(record);
  assert.equal(row.lesson_id,"algebra"); assert.equal(row.question_count,2);
  assert.equal("final_answer_value" in row.results[0],false);
});
test("rejects progress without explicit approval",async()=>{
  await assert.rejects(()=>saveApprovedProgress(clientFixture(),record,false),/approval/);
});
test("requires an active profile matching the authenticated user",async()=>{
  await assert.rejects(()=>getActiveStudyBuddyContext(clientFixture({profile:{user_id:"user-2",role:"participant",status:"active",...consented}})),/active CommonGround/);
  await assert.rejects(()=>getActiveStudyBuddyContext(clientFixture({profile:{user_id:"user-1",role:"participant",status:"pending",...consented}})),/active CommonGround/);
});
test("rejects educator and admin profiles from learner progress storage", async () => {
  for (const role of ["educator", "admin"]) {
    await assert.rejects(
      () => getActiveStudyBuddyContext(clientFixture({ profile: { user_id: "user-1", role, status: "active", ...consented } })),
      /active CommonGround learner/
    );
  }
});
test("requires recorded consent before persistence", async () => {
  await assert.rejects(()=>getActiveStudyBuddyContext(clientFixture({profile:{user_id:"user-1",role:"participant",status:"active",consent_accepted_at:null,consent_version:null}})),/consent/);
  await assert.rejects(()=>getActiveStudyBuddyContext(clientFixture({profile:{user_id:"user-1",role:"participant",status:"active",consent_accepted_at:consented.consent_accepted_at,consent_version:" "}})),/consent/);
});
test("saves only after verified session, active profile and consent",async()=>{
  const client=clientFixture(); const saved=await saveApprovedProgress(client,record,true);
  assert.equal(saved.sessionId,"session-1"); assert.equal(client.calls.length,1);
  assert.equal(client.calls[0].table,"cg_study_buddy_sessions");
  assert.equal(client.calls[0].row.user_id,"user-1");
  assert.equal(client.calls[0].row.consent_version,consented.consent_version);
});
test("does not report success when persistence fails",async()=>{
  await assert.rejects(()=>saveApprovedProgress(clientFixture({insertError:{message:"denied"}}),record,true),/not saved/);
});
test("rejects malformed result counts, extra learner data and inconsistent outcomes",()=>{
  assert.throws(()=>buildPrivateProgressRow({...record,results:record.results.slice(0,1)}),/complete two-question/);
  assert.throws(()=>buildPrivateProgressRow({...record,lesson:{id:"unknown",level:"beginner"}}),/Unsupported/);
  const withPii={...record,results:record.results.map((x,i)=>i===0?{...x,learner_name:"not allowed"}:x)};
  assert.equal("learner_name" in buildPrivateProgressRow(withPii).results[0],false);
  const inconsistent={...record,results:record.results.map((x,i)=>i===0?{...x,first_attempt_correct:true,eventually_correct:false}:x)};
  assert.throws(()=>buildPrivateProgressRow(inconsistent),/must remain eventually correct/);
});


test("migration enforces learner-only RLS reads and account-erasure cascade", () => {
  const sql = readFileSync(new URL("../../supabase/migrations/20261205120000_commonground_study_buddy_progress_001.sql", import.meta.url), "utf8");
  const selectStart = sql.indexOf("create policy cg_study_buddy_owner_read");
  const insertStart = sql.indexOf("create policy cg_study_buddy_owner_insert");
  assert.ok(selectStart >= 0 && insertStart > selectStart, "both owner policies must exist in order");
  const selectPolicy = sql.slice(selectStart, insertStart);
  const insertPolicy = sql.slice(insertStart);
  assert.ok(selectPolicy.includes("p.role = 'participant'"), "SELECT must require the learner role");
  assert.ok(selectPolicy.includes("p.status = 'active'"), "SELECT must require an active profile");
  assert.ok(selectPolicy.includes("p.consent_accepted_at is not null"), "SELECT must require recorded consent");
  assert.ok(insertPolicy.includes("p.role = 'participant'"), "INSERT must require the learner role");
  assert.ok(sql.includes("references auth.users(id) on delete cascade"), "account deletion must erase linked progress");
  assert.ok(sql.includes("grant select, insert on public.cg_study_buddy_sessions to authenticated"));
  assert.ok(!sql.includes("grant update on public.cg_study_buddy_sessions"));
  assert.ok(!sql.includes("grant delete on public.cg_study_buddy_sessions"));
});


test("resonance lesson is accepted by the bounded private-progress contract and source migration", () => {
  const resonanceRecord = { ...record, lesson: { id: "resonance", level: "intermediate" } };
  const row = buildPrivateProgressRow(resonanceRecord);
  assert.equal(row.lesson_id, "resonance");
  const sql = readFileSync(new URL("../../supabase/migrations/20261205120000_commonground_study_buddy_progress_001.sql", import.meta.url), "utf8");
  assert.match(sql, /lesson_id in \\('newton','algebra','density','resonance'\\)/);
});
