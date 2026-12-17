import { readFileSync } from "node:fs";
import test from "node:test";
import assert from "node:assert/strict";
import { LESSONS, evaluateAnswer, createProgressRecord } from "./app.js";

test("all lessons include objectives, three explanation levels and two ordered questions", () => {
  for (const lesson of Object.values(LESSONS)) {
    assert.ok(lesson.objective);
    assert.deepEqual(Object.keys(lesson.intro).sort(), ["advanced", "beginner", "intermediate"]);
    assert.equal(lesson.questions.length, 2);
    assert.equal(lesson.questions[0].kind, "diagnostic");
    assert.equal(lesson.questions[1].kind, "practice");
  }
});

test("Newton accepts correct value and equivalent SI unit spellings", () => {
  const q = LESSONS.newton.questions[0];
  for (const unit of ["m/s²", "m/s^2", "m/s2"]) assert.equal(evaluateAnswer(q, "3", unit).correct, true);
});

test("numeric correctness does not hide missing or incorrect units", () => {
  const q = LESSONS.newton.questions[0];
  assert.match(evaluateAnswer(q, "3", "").feedback, /Expected: m\/s²/);
  assert.equal(evaluateAnswer(q, "3", "kg").correct, false);
  assert.equal(evaluateAnswer(q, "2", "m/s²").correct, false);
});

test("density accepts equivalent volume-unit spellings", () => {
  const q = LESSONS.density.questions[0];
  for (const unit of ["g/cm³", "g/cm3", "g/cm^3"]) assert.equal(evaluateAnswer(q, "4", unit).correct, true);
});

test("incorrect answers give actionable feedback without revealing the answer", () => {
  const q = LESSONS.algebra.questions[0];
  const result = evaluateAnswer(q, "4", "");
  assert.equal(result.correct, false);
  assert.match(result.feedback, /try again/i);
  assert.equal(result.explanation, undefined);
});

test("unitless algebra requires no unit", () => {
  const q = LESSONS.algebra.questions[0];
  assert.equal(evaluateAnswer(q, "5", "").correct, true);
  assert.equal(evaluateAnswer(q, "5", "m").correct, false);
});

test("invalid, empty and non-finite answers are rejected", () => {
  const q = LESSONS.density.questions[0];
  for (const value of ["", "NaN", "Infinity", "0x10", "1,000"]) assert.equal(evaluateAnswer(q, value, "g/cm³").invalid, true);
});

const completeAnswers = [
  { firstAttemptCorrect: false, solved: true, attempts: 2, hintUsed: true, resolution: "CORRECT_ANSWER", finalAnswerValue: "3", finalAnswerUnit: "m/s²" },
  { firstAttemptCorrect: false, solved: false, attempts: 1, hintUsed: false, resolution: "WORKED_SOLUTION_SHOWN" }
];

test("progress export requires explicit approval, complete valid results and a known level", () => {
  assert.throws(() => createProgressRecord({ lessonId: "newton", level: "beginner", answers: completeAnswers, approved: false }), /approval/);
  assert.throws(() => createProgressRecord({ lessonId: "newton", level: "beginner", answers: completeAnswers.slice(0, 1), approved: true }), /complete/);
  assert.throws(() => createProgressRecord({ lessonId: "newton", level: "unknown", answers: completeAnswers, approved: true }), /level/);
  const record = createProgressRecord({ lessonId: "newton", level: "beginner", answers: completeAnswers, approved: true, timestamp: "2026-12-02T00:00:00.000Z" });
  assert.equal(record.score_first_attempt, 0);
  assert.equal(record.eventually_correct, 1);
  assert.equal(record.solved_after_feedback, 1);
  assert.equal(record.worked_solutions_shown, 1);
  assert.equal(record.total, 2);
  assert.equal(record.results[0].attempts, 2);
  assert.match(record.persistence, /NOT CONNECTED TO KNOWLEDGE SNOWFLAKE/);
});

test("browser Study Buddy exposes and wires the restricted derivation evaluator",()=>{const html=readFileSync(new URL("./index.html",import.meta.url),"utf8");const app=readFileSync(new URL("./app.js",import.meta.url),"utf8");assert.match(html,/id="derivation-check-button"/);assert.match(app,/import \{ evaluateLinearDerivation, explainDerivationFailure \}/);assert.match(app,/addEventListener\("click", checkDerivation\)/);assert.match(app,/Mastery is NOT ASSESSED/);});

test("SW-ZPE-01 resonance lesson preserves provisional status and checks both calculations", () => {
  const lesson = LESSONS.resonance;
  assert.equal(lesson.teachingSteps.length, 4);
  assert.match(lesson.teachingSteps[2].evidence, /provisional/i);
  assert.match(lesson.example, /135\.229 Hz/);
  assert.equal(evaluateAnswer(lesson.questions[0], "135.2", "Hz").correct, true);
  assert.equal(evaluateAnswer(lesson.questions[1], "0.707", "×").correct, true);
});


test("cloud persistence is clearly disabled until its Supabase table and RLS path are accepted", () => {
  const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
  const app = readFileSync(new URL("./app.js", import.meta.url), "utf8");
  assert.ok(app.includes('meta[name="study-buddy-cloud-persistence"]'));
  assert.ok(app.includes("async function refreshCloudAuthStatus()"));
  assert.ok(app.includes("async function refreshCloudAuthStatus()"));
  assert.ok(app.includes("globalThis.__studyBuddyAuthenticated"));
  assert.match(app, /function setCloudSaveUnavailable/);
  assert.match(html, /Save privately to CommonGround/);
  assert.match(html, /disabled in this build until an isolated Supabase environment is explicitly configured/);
  assert.match(html, /device-only recovery/);
});
test("isolated Supabase configuration is runtime-injectable while production defaults remain", () => {
  const client = readFileSync(new URL("../commonground/supabase-client.js", import.meta.url), "utf8");
  assert.ok(client.includes("globalThis.COMMONGROUND_SUPABASE_CONFIG"));
  assert.ok(client.includes('meta[name="commonground-supabase-url"]'));
  assert.ok(client.includes('meta[name="commonground-supabase-publishable-key"]'));
  assert.ok(client.includes("https://aoddewfkyzpmljxhzzca.supabase.co"));
  assert.match(client, /sb_publishable_ioMC45eGNEUEMxDc6XQSuQ_cLQxBr8k/);
});

test("derivation practice offers a fresh near-transfer item without claiming mastery", () => {
  const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
  const app = readFileSync(new URL("./app.js", import.meta.url), "utf8");
  assert.match(html, /id="derivation-transfer-button"/);
  assert.match(app, /function loadDerivationTransfer/);
  assert.match(app, /Transfer 2/);
  assert.match(app, /learner understanding and mastery remain NOT ASSESSED/);
});

test("algebra derivation and optional reflection are part of the lesson sequence", () => {
  const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
  const app = readFileSync(new URL("./app.js", import.meta.url), "utf8");
  assert.match(app, /startAlgebraDerivationJourney/);
  assert.match(app, /Transfer 2/);
  assert.match(app, /state.phase === "derivation"/);
  assert.match(html, /id="reflection-panel"/);
  assert.match(html, /not scored, saved in local recovery, included in exports or sent to CommonGround/);
  assert.match(html, /id="derivation-panel" hidden/);
});

test("UI labels the current experience as a guided POC, not a live C4PO mentor", () => {
  const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
  assert.match(html, /GUIDED LEARNING · POC/);
  assert.doesNotMatch(html, /C4PO · STUDY MENTOR ROLE/);
  assert.match(html, /No canonical C4PO runtime/);
});


test("development activities cover both age cohorts across boys, girls and shared pathways", async () => {
  const { createDevelopmentActivity, DEVELOPMENT_PATHWAYS, DEVELOPMENT_AGE_BANDS, DEVELOPMENT_FOCI } =
    await import("./development-pathways.js");
  let combinations = 0;
  for (const pathway of Object.keys(DEVELOPMENT_PATHWAYS)) {
    for (const ageBand of DEVELOPMENT_AGE_BANDS) {
      for (const focus of DEVELOPMENT_FOCI) {
        const activity = createDevelopmentActivity({ pathway, ageBand, focus: focus.id });
        assert.equal(activity.pathway, pathway);
        assert.equal(activity.ageBand, ageBand);
        assert.equal(activity.stages.length, 6);
        assert.ok(activity.title && activity.objective && activity.model && activity.practise &&
          activity.demonstrate && activity.reflect && activity.transfer);
        combinations += 1;
      }
    }
  }
  assert.equal(combinations, 42);
});

test("pathway framing differs without changing shared activity outcomes", async () => {
  const { createDevelopmentActivity } = await import("./development-pathways.js");
  const boys = createDevelopmentActivity({ pathway: "boys", ageBand: "14-15", focus: "leadership-and-contribution" });
  const girls = createDevelopmentActivity({ pathway: "girls", ageBand: "14-15", focus: "leadership-and-contribution" });
  const shared = createDevelopmentActivity({ pathway: "shared", ageBand: "14-15", focus: "leadership-and-contribution" });
  assert.notEqual(boys.pathwayFraming, girls.pathwayFraming);
  assert.equal(boys.objective, girls.objective);
  assert.equal(girls.objective, shared.objective);
  assert.match(boys.pathwayFraming, /not dominance/i);
  assert.match(girls.pathwayFraming, /no activity assumes/i);
});

test("development activity choices reject unsupported pathway, age or focus", async () => {
  const { createDevelopmentActivity } = await import("./development-pathways.js");
  assert.throws(() => createDevelopmentActivity({ pathway: "unknown", ageBand: "12-13", focus: "practical-independence" }), /pathway/);
  assert.throws(() => createDevelopmentActivity({ pathway: "boys", ageBand: "11-12", focus: "practical-independence" }), /12–13 or 14–15/);
  assert.throws(() => createDevelopmentActivity({ pathway: "girls", ageBand: "14-15", focus: "unknown" }), /focus/);
});

test("development workflow is goal-to-transfer and does not record learner responses", async () => {
  const { createDevelopmentActivity } = await import("./development-pathways.js");
  const activity = createDevelopmentActivity({ pathway: "shared", ageBand: "12-13", focus: "resilience-and-help-seeking" });
  assert.deepEqual(activity.stages.map(stage => stage.label), ["Goal", "Learn and model", "Practise", "Demonstrate", "Reflect", "Transfer"]);
  assert.match(activity.assessmentBoundary, /not a score.*mastery assessment/i);
  assert.match(activity.assessmentBoundary, /No response is recorded or saved/);
  const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
  const app = readFileSync(new URL("./app.js", import.meta.url), "utf8");
  assert.match(html, /id="development-pathway"/);
  assert.match(html, /id="development-activity"/);
  assert.match(app, /startDevelopmentActivity/);
  assert.match(app, /moveDevelopmentStep/);
  assert.doesNotMatch(app.slice(app.indexOf("function startDevelopmentActivity"), app.indexOf("function renderLesson")), /localStorage|sessionStorage|saveApprovedProgress/);
});


test("development demonstration and transfer stages require a substantive learner response", async () => {
  const { developmentResponseRequirement, isDevelopmentResponseReady } = await import("./development-pathways.js");
  assert.deepEqual(developmentResponseRequirement(3), { minLength: 30, purpose: "demonstration" });
  assert.deepEqual(developmentResponseRequirement(5), { minLength: 30, purpose: "transfer" });
  assert.equal(isDevelopmentResponseReady(3, "Too short"), false);
  assert.equal(isDevelopmentResponseReady(3, "I would pause, check the evidence and ask a trusted adult for help."), true);
  assert.equal(isDevelopmentResponseReady(5, "I would use the same method in a different situation and explain why."), true);
  assert.equal(isDevelopmentResponseReady(4, ""), true);
});

test("development activity responses are explicitly page-session-only and not graded", () => {
  const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
  const app = readFileSync(new URL("./app.js", import.meta.url), "utf8");
  assert.match(html, /id="development-response"/);
  assert.ok(app.includes("developmentResponses = Object.create(null)"));
  assert.match(app, /not graded, uploaded or saved/i);
  assert.ok(app.includes('$("development-response").addEventListener("input"'));
});


test("PR81/PR89 authenticated acceptance remains explicitly opt-in on the preserved learner candidate", () => {
  const workflow = readFileSync(new URL("../../.github/workflows/study-buddy-app.yml", import.meta.url), "utf8");
  const authenticatedTest = readFileSync(new URL("./test_authenticated_browser.py", import.meta.url), "utf8");

  assert.match(workflow, /workflow_dispatch:[\s\S]*authenticated_acceptance:[\s\S]*default: false[\s\S]*type: boolean/);
  assert.ok(workflow.includes("inputs.authenticated_acceptance == true && '1' || '0'"));
  assert.doesNotMatch(workflow, /STUDY_BUDDY_AUTHENTICATED_ACCEPTANCE:\s*[\"']1[\"']/);
  assert.ok(workflow.includes("group: study-buddy-authenticated-" + "${{" + " github.ref }}"));
  assert.ok(workflow.includes("if: github.event_name == 'workflow_dispatch'"));

  assert.ok(authenticatedTest.includes('os.environ.get("STUDY_BUDDY_AUTHENTICATED_ACCEPTANCE") == "1"'));
  for (const name of [
    "STUDY_BUDDY_LEARNER_A_EMAIL",
    "STUDY_BUDDY_LEARNER_A_PASSWORD",
    "STUDY_BUDDY_LEARNER_B_EMAIL",
    "STUDY_BUDDY_LEARNER_B_PASSWORD",
    "STUDY_BUDDY_EDUCATOR_EMAIL",
    "STUDY_BUDDY_EDUCATOR_PASSWORD",
  ]) assert.ok(authenticatedTest.includes(name), "Missing authenticated fixture guard: " + name);
});
