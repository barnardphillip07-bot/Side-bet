import test from "node:test";
import assert from "node:assert/strict";
import {
  buildLocalCheckpoint, validateLocalCheckpoint, saveLocalCheckpoint,
  loadLocalCheckpoint, clearLocalCheckpoint, localResumeEnabled,
  setLocalResumeEnabled, LOCAL_CHECKPOINT_STORAGE_KEY
} from "./local-resume.js";

function memoryStorage() {
  const values = new Map();
  return {
    getItem: key => values.has(key) ? values.get(key) : null,
    setItem: (key, value) => values.set(key, String(value)),
    removeItem: key => values.delete(key)
  };
}

const state = {
  lessonId: "newton", level: "intermediate", current: 1, completed: false,
  attempts: [2, 0], firstAttemptCorrect: [false, null], hintsUsed: [true, false],
  answers: [{
    firstAttemptCorrect: false, solved: true, attempts: 2, hintUsed: true,
    resolution: "CORRECT_ANSWER", finalAnswerValue: "3", finalAnswerUnit: "m/s²"
  }, null]
};

test("checkpoint is resumable and excludes typed answers and identifying data", () => {
  const checkpoint = buildLocalCheckpoint(state);
  assert.equal(validateLocalCheckpoint(checkpoint), true);
  assert.equal(checkpoint.lessonId, "newton");
  assert.equal(checkpoint.current, 1);
  assert.equal(checkpoint.answers[0].solved, true);
  assert.equal("finalAnswerValue" in checkpoint.answers[0], false);
  assert.equal("finalAnswerUnit" in checkpoint.answers[0], false);
  assert.equal("email" in checkpoint, false);
  assert.equal("name" in checkpoint, false);
});

test("checkpoint validation rejects malformed and unsupported state", () => {
  assert.equal(validateLocalCheckpoint({...buildLocalCheckpoint(state), lessonId:"unknown"}), false);
  assert.equal(validateLocalCheckpoint({...buildLocalCheckpoint(state), attempts:[-1,0]}), false);
  assert.equal(validateLocalCheckpoint({...buildLocalCheckpoint(state), answers:[{solved:true},null]}), false);
  assert.throws(() => buildLocalCheckpoint({...state, current:3}), /Invalid Study Buddy/);
});

test("local checkpoint requires explicit device opt-in and supports recovery and clearing", () => {
  const storage = memoryStorage();
  assert.equal(localResumeEnabled(storage), false);
  setLocalResumeEnabled(storage, true);
  assert.equal(localResumeEnabled(storage), true);
  const saved = saveLocalCheckpoint(storage, state);
  assert.equal(saved.schema, "DINGOOS-STUDY-BUDDY-LOCAL-CHECKPOINT-001");
  assert.deepEqual(loadLocalCheckpoint(storage).attempts, [2,0]);
  assert.ok(storage.getItem(LOCAL_CHECKPOINT_STORAGE_KEY));
  clearLocalCheckpoint(storage);
  assert.equal(loadLocalCheckpoint(storage), null);
  setLocalResumeEnabled(storage, false);
  assert.equal(localResumeEnabled(storage), false);
  assert.equal(storage.getItem(LOCAL_CHECKPOINT_STORAGE_KEY), null);
});

test("resonance teaching checkpoint validates and resumes its guided phase", () => {
  const resonanceState = {
    ...state, lessonId: "resonance", phase: "teaching", teachingStep: 2,
    current: 0, completed: false
  };
  const checkpoint = buildLocalCheckpoint(resonanceState);
  assert.equal(validateLocalCheckpoint(checkpoint), true);
  assert.equal(checkpoint.phase, "teaching");
  assert.equal(checkpoint.teachingStep, 2);
  assert.equal(validateLocalCheckpoint({...checkpoint, teachingStep: 9}), false);
});

test("algebra derivation phase resumes at a bounded stage without retaining free text", () => {
  const algebraState = {
    ...state, lessonId: "algebra", phase: "derivation", derivationStage: 2,
    reflectionText: "Do not persist this."
  };
  const checkpoint = buildLocalCheckpoint(algebraState);
  assert.equal(validateLocalCheckpoint(checkpoint), true);
  assert.equal(checkpoint.phase, "derivation");
  assert.equal(checkpoint.derivationStage, 2);
  assert.deepEqual(checkpoint.derivationCompletedStages, [false, false, false]);
  assert.equal("reflectionText" in checkpoint, false);
  assert.equal(validateLocalCheckpoint({ ...checkpoint, lessonId: "newton" }), false);
  assert.equal(validateLocalCheckpoint({ ...checkpoint, derivationStage: 3 }), false);
});

test("algebra checkpoint preserves bounded successful derivation stages", () => {
  const algebraState = {
    ...state, lessonId: "algebra", phase: "derivation", derivationStage: 1,
    derivationCompletedStages: [true, false, false]
  };
  const checkpoint = buildLocalCheckpoint(algebraState);
  assert.equal(validateLocalCheckpoint(checkpoint), true);
  assert.deepEqual(checkpoint.derivationCompletedStages, [true, false, false]);
  assert.equal(validateLocalCheckpoint({ ...checkpoint, derivationCompletedStages: [true, "yes", false] }), false);
  assert.equal(validateLocalCheckpoint({ ...checkpoint, derivationCompletedStages: [true, false] }), false);
});
