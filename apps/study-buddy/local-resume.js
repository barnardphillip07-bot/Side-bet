const STORAGE_KEY = "dingoos.study-buddy.checkpoint.v1";
const CONSENT_KEY = "dingoos.study-buddy.local-resume-enabled.v1";
const LESSON_IDS = new Set(["newton", "algebra", "density", "resonance"]);
const LEVELS = new Set(["beginner", "intermediate", "advanced"]);

function validOutcome(item) {
  if (item === null) return true;
  return Boolean(item && typeof item.firstAttemptCorrect === "boolean" &&
    typeof item.solved === "boolean" && Number.isInteger(item.attempts) &&
    item.attempts >= 1 && item.attempts <= 100 &&
    typeof item.hintUsed === "boolean" &&
    ["CORRECT_ANSWER", "WORKED_SOLUTION_SHOWN"].includes(item.resolution) &&
    ((item.resolution === "CORRECT_ANSWER") === item.solved));
}

export function buildLocalCheckpoint(state) {
  if (!state || !LESSON_IDS.has(state.lessonId) || !LEVELS.has(state.level) ||
      !Number.isInteger(state.current) || state.current < 0 || state.current > 1 ||
      (state.phase !== undefined && !["teaching", "practice", "derivation", "result"].includes(state.phase)) ||
      (state.phase === "derivation" && state.lessonId !== "algebra") ||
      (state.derivationStage !== undefined && (!Number.isInteger(state.derivationStage) || state.derivationStage < 0 || state.derivationStage > 2)) ||
      (state.derivationCompletedStages !== undefined && (!Array.isArray(state.derivationCompletedStages) || state.derivationCompletedStages.length !== 3 || state.derivationCompletedStages.some(value => typeof value !== "boolean"))) ||
      (state.teachingStep !== undefined && (!Number.isInteger(state.teachingStep) || state.teachingStep < 0 || state.teachingStep > 3)) ||
      !Array.isArray(state.answers) || state.answers.length !== 2 ||
      !Array.isArray(state.attempts) || state.attempts.length !== 2 ||
      !Array.isArray(state.firstAttemptCorrect) || state.firstAttemptCorrect.length !== 2 ||
      !Array.isArray(state.hintsUsed) || state.hintsUsed.length !== 2) {
    throw new Error("Invalid Study Buddy session state.");
  }
  const checkpoint = {
    schema: "DINGOOS-STUDY-BUDDY-LOCAL-CHECKPOINT-001",
    savedAt: new Date().toISOString(),
    lessonId: state.lessonId,
    level: state.level,
    current: state.current,
    phase: state.phase ?? (state.completed === true ? "result" : "practice"),
    teachingStep: state.teachingStep ?? 0,
    derivationStage: state.derivationStage ?? 0,
    derivationCompletedStages: Array.isArray(state.derivationCompletedStages) ? [...state.derivationCompletedStages] : [false, false, false],
    completed: state.completed === true,
    attempts: state.attempts.map(value => {
      if (!Number.isInteger(value) || value < 0 || value > 100) throw new Error("Invalid attempt count.");
      return value;
    }),
    firstAttemptCorrect: state.firstAttemptCorrect.map(value => {
      if (value !== null && typeof value !== "boolean") throw new Error("Invalid first-attempt outcome.");
      return value;
    }),
    hintsUsed: state.hintsUsed.map(value => {
      if (typeof value !== "boolean") throw new Error("Invalid hint outcome.");
      return value;
    }),
    answers: state.answers.map(value => {
      if (!validOutcome(value)) throw new Error("Invalid saved question outcome.");
      return value === null ? null : {
        firstAttemptCorrect: value.firstAttemptCorrect,
        solved: value.solved,
        attempts: value.attempts,
        hintUsed: value.hintUsed,
        resolution: value.resolution
      };
    })
  };
  if (checkpoint.answers.some((item, index) => item && item.attempts !== checkpoint.attempts[index])) {
    throw new Error("Checkpoint attempt counts do not match resolved outcomes.");
  }
  return checkpoint;
}

export function validateLocalCheckpoint(value) {
  try {
    if (!value || value.schema !== "DINGOOS-STUDY-BUDDY-LOCAL-CHECKPOINT-001") return false;
    const rebuilt = buildLocalCheckpoint(value);
    return rebuilt.answers.every((item, index) =>
      item === null || (item.firstAttemptCorrect === rebuilt.firstAttemptCorrect[index] &&
        item.hintUsed === rebuilt.hintsUsed[index]));
  } catch {
    return false;
  }
}

export function saveLocalCheckpoint(storage, state) {
  if (!storage || typeof storage.setItem !== "function") throw new Error("Local browser storage is unavailable.");
  const checkpoint = buildLocalCheckpoint(state);
  storage.setItem(STORAGE_KEY, JSON.stringify(checkpoint));
  return checkpoint;
}

export function loadLocalCheckpoint(storage) {
  if (!storage || typeof storage.getItem !== "function") return null;
  try {
    const raw = storage.getItem(STORAGE_KEY);
    if (!raw) return null;
    const value = JSON.parse(raw);
    return validateLocalCheckpoint(value) ? value : null;
  } catch {
    return null;
  }
}

export function clearLocalCheckpoint(storage) {
  storage?.removeItem?.(STORAGE_KEY);
}

export function localResumeEnabled(storage) {
  try { return storage?.getItem?.(CONSENT_KEY) === "true"; }
  catch { return false; }
}

export function setLocalResumeEnabled(storage, enabled) {
  if (!storage || typeof storage.setItem !== "function") throw new Error("Local browser storage is unavailable.");
  if (enabled === true) storage.setItem(CONSENT_KEY, "true");
  else {
    storage.removeItem(CONSENT_KEY);
    clearLocalCheckpoint(storage);
  }
}

export const LOCAL_CHECKPOINT_STORAGE_KEY = STORAGE_KEY;
