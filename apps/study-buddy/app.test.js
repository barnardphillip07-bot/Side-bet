import test from "node:test";
import assert from "node:assert/strict";
import { LESSONS, evaluateAnswer, createProgressRecord, createDeviceProgressRecord, restoreDeviceProgressRecord } from "./app.js";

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

test("device progress requires explicit approval and validates complete session state", () => {
  const snapshot = { lessonId:"newton", level:"beginner", answers:[null,null], attempts:[0,0],
    firstAttemptCorrect:[null,null], hintsUsed:[false,false], current:0, completed:false };
  assert.throws(() => createDeviceProgressRecord(snapshot, false), /approval/);
  const saved = createDeviceProgressRecord(snapshot, true, "2026-12-03T00:00:00.000Z");
  assert.equal(saved.status, "LEARNER_APPROVED_DEVICE_SAVE");
  assert.equal(saved.storage, "LOCAL_BROWSER_DEVICE_ONLY");
  assert.deepEqual(restoreDeviceProgressRecord(saved), snapshot);
});
test("device progress refuses unapproved, malformed and incomplete completed records", () => {
  const snapshot = { lessonId:"newton", level:"beginner", answers:[null,null], attempts:[0,0],
    firstAttemptCorrect:[null,null], hintsUsed:[false,false], current:0, completed:false };
  const saved = createDeviceProgressRecord(snapshot, true);
  assert.throws(() => restoreDeviceProgressRecord({...saved, learner_approved:false}), /approved/);
  assert.throws(() => createDeviceProgressRecord({...snapshot, completed:true}, true), /completed session/);
  assert.throws(() => createDeviceProgressRecord({...snapshot, attempts:[-1,0]}, true), /attempt metadata/);
});
