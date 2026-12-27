import { evaluateLinearDerivation, explainDerivationFailure } from "./derivation.js";
import { getSupabase } from "../commonground/supabase-client.js";
import { saveApprovedProgress, getApprovedProgressSessions, getApprovedProgressSession } from "./session.js";
import { searchPublishedKnowledge, searchRecoveredLocalSnowflake } from "./knowledge.js";
import { solveLinearEquation } from "./solver.js";
import { clearLocalCheckpoint, loadLocalCheckpoint, localResumeEnabled, saveLocalCheckpoint, setLocalResumeEnabled } from "./local-resume.js";
import { createDevelopmentActivity, developmentResponseRequirement, isDevelopmentResponseReady } from "./development-pathways.js";
const LOCAL_RECOVERED_SNOWFLAKE_MODE = typeof window !== "undefined" &&
  new URLSearchParams(window.location.search).get("knowledge_source") === "local-snowflake";

async function searchKnowledgeForCurrentMode(query) {
  if (LOCAL_RECOVERED_SNOWFLAKE_MODE) return searchRecoveredLocalSnowflake(query);
  const client = await getSupabase();
  return searchPublishedKnowledge(client, query);
}

export const LESSONS = {
  newton: {
    title: "Newton's second law", subject: "Physics",
    objective: "Calculate acceleration from net force and mass, and explain the relationship.",
    intro: {
      beginner: "A net force changes an object's motion. For a fixed mass, a larger net force produces greater acceleration; a larger mass produces less acceleration for the same force.",
      intermediate: "Newton's second law relates net force, mass and acceleration. Acceleration is proportional to net force and inversely proportional to mass.",
      advanced: "For constant mass in an inertial frame, net force relates to acceleration by F_net = m a. Keep vector direction and SI units consistent."
    },
    formula: "F_net = m × a  |  a = F_net ÷ m",
    example: "A 2 kg trolley experiences a net force of 6 N. Its acceleration is 6 ÷ 2 = 3 m/s².",
    questions: [
      { kind: "diagnostic", prompt: "A 2 kg trolley experiences a net force of 6 N. What is its acceleration?", hint: "Divide the net force by the mass: a = F_net ÷ m.", answer: 3, unit: "m/s²", aliases: ["m/s2", "m/s^2"], explanation: "a = 6 N ÷ 2 kg = 3 m/s². The net force and acceleration point in the same direction." },
      { kind: "practice", prompt: "A 4 kg cart experiences a net force of 20 N. What is its acceleration?", hint: "Use the same relationship with the new force and mass.", answer: 5, unit: "m/s²", aliases: ["m/s2", "m/s^2"], explanation: "a = 20 N ÷ 4 kg = 5 m/s²." }
    ]
  },
  algebra: {
    title: "Solving linear equations", subject: "Mathematics",
    objective: "Solve a one-variable linear equation while preserving equality on both sides.",
    intro: {
      beginner: "An equation is like a balanced scale. Whatever operation you apply to one side, apply to the other side too.",
      intermediate: "Use inverse operations to isolate the variable. Maintain equivalence by applying the same operation to both sides.",
      advanced: "Solve by reversible transformations on both sides; verify the candidate by substitution into the original expression."
    },
    formula: "If ax + b = c, then x = (c − b) ÷ a  (a ≠ 0)",
    example: "For 3x + 5 = 20, subtract 5 from both sides: 3x = 15. Divide by 3: x = 5.",
    questions: [
      { kind: "diagnostic", prompt: "Solve: 3x + 5 = 20. Enter the value of x.", hint: "Undo the +5 first, then divide by 3.", answer: 5, unit: "", aliases: [], explanation: "Subtract 5: 3x = 15. Divide by 3: x = 5. Substitution gives 3(5) + 5 = 20." },
      { kind: "practice", prompt: "Solve: 4x − 7 = 13. Enter the value of x.", hint: "Add 7 to both sides, then divide by 4.", answer: 5, unit: "", aliases: [], explanation: "Add 7: 4x = 20. Divide by 4: x = 5. Substitution gives 4(5) − 7 = 13." }
    ]
  },
  density: {
    title: "Density and measurement", subject: "Science",
    objective: "Calculate density from mass and volume, including the correct units.",
    intro: {
      beginner: "Density describes how much mass is packed into a given volume. The same mass in a smaller space has a greater density.",
      intermediate: "Density is mass divided by volume. Carry the measurement units through the calculation.",
      advanced: "For a uniform sample, density is ρ = m/V. Check that mass and volume units produce the requested density unit."
    },
    formula: "ρ = mass ÷ volume",
    example: "A sample has a mass of 200 g and a volume of 50 cm³. Its density is 200 ÷ 50 = 4 g/cm³.",
    questions: [
      { kind: "diagnostic", prompt: "A sample has a mass of 200 g and a volume of 50 cm³. What is its density?", hint: "Divide mass by volume. Keep g/cm³ as the unit.", answer: 4, unit: "g/cm³", aliases: ["g/cm3", "g/cm^3"], explanation: "ρ = 200 g ÷ 50 cm³ = 4 g/cm³." },
      { kind: "practice", prompt: "A sample has a mass of 360 g and a volume of 90 cm³. What is its density?", hint: "Use density = mass ÷ volume.", answer: 4, unit: "g/cm³", aliases: ["g/cm3", "g/cm^3"], explanation: "ρ = 360 g ÷ 90 cm³ = 4 g/cm³." }
    ]
  },
  resonance: {
    title: "SW-ZPE-01 cantilever resonance", subject: "Physics · Project model",
    objective: "Calculate the undamped single-mode natural frequency from effective stiffness and effective mass, with dimensional checks.",
    intro: {
      beginner: "A cantilever can vibrate near a natural frequency. In a simplified single-mode model, stiffness resists displacement and effective mass resists acceleration.",
      intermediate: "For a linear single-degree-of-freedom model, angular natural frequency is the square root of effective stiffness divided by effective mass. Divide by 2π to express frequency in hertz.",
      advanced: "For the undamped linear single-mode approximation, ω₀ = √(k_eff/m_eff) and f₀ = ω₀/(2π). This is a model calculation, not a measurement or evidence of energy extraction."
    },
    formula: "f₀ = (1 / 2π) × √(k_eff / m_eff)",
    example: "Using the displayed project inputs k_eff = 1190.210 N/m and m_eff = 0.001648643 kg gives approximately 135.229 Hz. A recorded FEM value of 135.243 Hz is retained separately pending input-precision and revision reconciliation.",
    teachingSteps: [
      { title: "Identify the model", body: "For a linear single-degree-of-freedom oscillator, the undamped natural angular frequency is ω₀ = √(k/m). Frequency in hertz is f₀ = ω₀/(2π).", formula: "f₀ = (1 / 2π)√(k_eff / m_eff)" },
      { title: "Check dimensions", body: "Stiffness has units N/m = kg/s². Dividing by mass (kg) gives s⁻². The square root has units s⁻¹; dividing by 2π gives hertz (Hz).", formula: "(N/m) / kg = s⁻²" },
      { title: "Use the project inputs", body: "The project baseline lists k_eff = 1190.210 N/m and m_eff = 1.648643 g = 0.001648643 kg. These are supplied model values, not independently re-measured by this lesson.", formula: "k_eff = 1190.210 N/m\nm_eff = 0.001648643 kg", evidence: "Project-supplied baseline inputs · provisional pending source-model and measurement-record reconciliation." },
      { title: "Calculate and interpret", body: "Using the displayed rounded inputs gives approximately 135.229 Hz. The separately recorded FEM result is 135.243 Hz. The small difference is disclosed, not silently rounded away; retained input precision and model revision must be checked.", formula: "f₀ ≈ 135.229 Hz" }
    ],
    questions: [
      { kind: "diagnostic", prompt: "Using k_eff = 1190.210 N/m and m_eff = 0.001648643 kg, calculate f₀ to the nearest 0.1 Hz.", hint: "Use f₀ = (1 / 2π)√(k_eff/m_eff). Keep mass in kilograms.", answer: 135.2, unit: "Hz", aliases: [], explanation: "f₀ = (1/2π)√(1190.210/0.001648643) ≈ 135.229 Hz, which rounds to 135.2 Hz." },
      { kind: "practice", prompt: "If effective mass doubles while stiffness remains unchanged, what is the frequency factor relative to the original frequency?", hint: "Frequency is proportional to 1/√m. Evaluate 1/√2.", answer: Math.sqrt(0.5), tolerance: 0.002, unit: "×", aliases: [], explanation: "Since f is proportional to 1/√m, doubling mass multiplies frequency by 1/√2 ≈ 0.707." }
    ]
  }
};

function normaliseUnit(value) {
  return String(value ?? "").trim().toLowerCase().replaceAll("³", "3").replaceAll("²", "2").replaceAll("^", "").replaceAll(" ", "");
}

export function evaluateAnswer(question, rawValue, rawUnit = "") {
  const valueText = String(rawValue ?? "").trim();
  if (!valueText) return { correct: false, invalid: true, feedback: "Enter a numerical answer so I can check the calculation." };
  if (!/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i.test(valueText)) {
    return { correct: false, invalid: true, feedback: "Please enter a valid finite decimal number." };
  }
  const value = Number(valueText);
  if (!Number.isFinite(value)) return { correct: false, invalid: true, feedback: "Please enter a valid finite number." };
  const numericTolerance = Number.isFinite(question.tolerance) ? question.tolerance : 1e-6;
  const numericCorrect = Math.abs(value - question.answer) <= numericTolerance;
  const expectedUnits = [question.unit, ...(question.aliases ?? [])].map(normaliseUnit).filter(Boolean);
  const actualUnit = normaliseUnit(rawUnit);
  const unitCorrect = expectedUnits.length === 0 ? actualUnit === "" : expectedUnits.includes(actualUnit);
  if (numericCorrect && unitCorrect) {
    return { correct: true, invalid: false, feedback: "Correct. Your numerical answer and units match this question.", explanation: question.explanation };
  }
  if (!numericCorrect && unitCorrect) return { correct: false, invalid: false, feedback: "Not quite. Recheck the operation and try again." };
  if (numericCorrect && !unitCorrect) return { correct: false, invalid: false, feedback: "The number is right, but check the unit. Expected: " + question.unit + "." };
  return { correct: false, invalid: false, feedback: "Not quite yet. Revisit the worked example or use a hint, then try again." };
}

export function createProgressRecord({ lessonId, level, answers, approved, timestamp = new Date().toISOString() }) {
  if (approved !== true) throw new Error("Explicit learner approval is required before export.");
  const lesson = LESSONS[lessonId];
  if (!lesson) throw new Error("Unknown lesson.");
  if (!["beginner", "intermediate", "advanced"].includes(level)) throw new Error("Unknown explanation level.");
  if (!Array.isArray(answers) || answers.length !== lesson.questions.length || answers.some(a =>
    typeof a.firstAttemptCorrect !== "boolean" || typeof a.solved !== "boolean" ||
    !Number.isInteger(a.attempts) || a.attempts < 1 || typeof a.hintUsed !== "boolean"
  )) throw new Error("A complete, valid result record is required for every lesson question.");
  return {
    schema: "DINGOOS-STUDY-BUDDY-POC-PROGRESS-001", status: "USER_APPROVED_EXPORT", created_at: timestamp,
    learner_data: "No name, email or sensitive personal data collected.",
    lesson: { id: lessonId, title: lesson.title, subject: lesson.subject, level },
    results: answers.map((a, index) => ({
      question_kind: lesson.questions[index].kind,
      first_attempt_correct: a.firstAttemptCorrect,
      eventually_correct: a.solved,
      solved_after_feedback: a.solved && !a.firstAttemptCorrect,
      worked_solution_shown: !a.solved,
      attempts: a.attempts,
      hint_used: a.hintUsed,
      resolution: a.resolution,
      final_answer_value: a.finalAnswerValue ?? null,
      final_answer_unit: a.finalAnswerUnit ?? null
    })),
    score_first_attempt: answers.filter(a => a.firstAttemptCorrect).length,
    eventually_correct: answers.filter(a => a.solved).length,
    solved_after_feedback: answers.filter(a => a.solved && !a.firstAttemptCorrect).length,
    worked_solutions_shown: answers.filter(a => !a.solved).length,
    total: answers.length,
    persistence: "LOCAL_DOWNLOAD_ONLY — NOT CONNECTED TO KNOWLEDGE SNOWFLAKE",
    limitations: [
      "This export is a user-controlled file, not a canonical Knowledge Snowflake write.",
      "The evaluator checks numeric answers and units for authored exercises; it does not certify general understanding or mastery.",
      "The teaching content is a small authored demonstration, not a complete curriculum."
    ]
  };
}

const $ = id => document.getElementById(id);
let developmentActivity = null;
let developmentStep = 0;
// Personal-development responses are deliberately held in memory only for this page session.
let developmentResponses = Object.create(null);
const state = {
  lessonId: "newton", level: "beginner", answers: [null, null], attempts: [0, 0],
  firstAttemptCorrect: [null, null], hintsUsed: [false, false], current: 0, completed: false, progressSaved: false, started: false,
  derivationStage: 0, derivationCompletedStages: [false, false, false]
};

// Cloud persistence is opt-in per deployed environment. Default remains disabled.
// An isolated acceptance build may set this global after injecting its own Supabase config.
const STUDY_BUDDY_CLOUD_PERSISTENCE_ENABLED = globalThis.STUDY_BUDDY_CLOUD_PERSISTENCE_ENABLED === true || (typeof document !== "undefined" && document.querySelector('meta[name="study-buddy-cloud-persistence"]')?.content === "enabled");
const CLOUD_SAVE_UNAVAILABLE_MESSAGE = "Cloud save not configured for this build. Cloud saving remains disabled. Use the approved JSON export or optional device-only recovery.";

let resumeOptIn = false;
function localStorageOrNull() {
  try { return globalThis.localStorage; } catch { return null; }
}
function setCloudSaveUnavailable() {
  if (!STUDY_BUDDY_CLOUD_PERSISTENCE_ENABLED) {
    $("cloud-save-button").disabled = true;
    $("cloud-save-status").textContent = CLOUD_SAVE_UNAVAILABLE_MESSAGE;
    $("commonground-signin-link").hidden = true;
    return;
  }
  const approved = state.completed && $("approve-export").checked && !state.progressSaved;
  $("cloud-save-button").disabled = !approved || !globalThis.__studyBuddyAuthenticated;
  $("cloud-save-status").textContent = state.progressSaved
    ? "Progress saved privately to your CommonGround account."
    : globalThis.__studyBuddyAuthenticated
      ? (approved ? "Ready to save your approved session privately to your CommonGround account." : "Complete the lesson and approve saving before using cloud save.")
      : "Cloud saving is enabled for this isolated environment. Sign in to CommonGround first; no progress is saved until you approve it.";
  $("commonground-signin-link").hidden = !!globalThis.__studyBuddyAuthenticated;
}

async function refreshCloudAuthStatus() {
  if (!STUDY_BUDDY_CLOUD_PERSISTENCE_ENABLED) return setCloudSaveUnavailable();
  try {
    const client = await getSupabase();
    const { data, error } = await client.auth.getSession();
    globalThis.__studyBuddyAuthenticated = !error && !!data?.session?.user?.id;
    if (error) $("cloud-save-status").textContent = "Could not verify the CommonGround session. " + error.message;
  } catch (error) {
    globalThis.__studyBuddyAuthenticated = false;
    $("cloud-save-status").textContent = "CommonGround authentication unavailable: " + String(error?.message || error);
  }
  setCloudSaveUnavailable();
}

function updateResumeControls() {
  const checkpoint = loadLocalCheckpoint(localStorageOrNull());
  $("resume-button").hidden = !checkpoint;
  $("clear-local-checkpoint-button").hidden = !checkpoint;
  $("local-resume-status").textContent = checkpoint
    ? "A saved " + LESSONS[checkpoint.lessonId].title + " session is available on this device."
    : (resumeOptIn ? "Device-only resume is enabled. Your next lesson progress will be saved here." : "Local resume is off. No lesson progress is stored on this device.");
}
function persistLocalCheckpoint() {
  if (!resumeOptIn || !state.started) return;
  try {
    saveLocalCheckpoint(localStorageOrNull(), state);
    updateResumeControls();
  } catch (error) {
    $("local-resume-status").textContent = "Local checkpoint unavailable: " + String(error?.message || "storage error");
  }
}
function resumeLocalCheckpoint() {
  const checkpoint = loadLocalCheckpoint(localStorageOrNull());
  if (!checkpoint) {
    $("local-resume-status").textContent = "No valid saved session is available.";
    updateResumeControls();
    return;
  }
  state.lessonId = checkpoint.lessonId;
  state.level = checkpoint.level;
  state.current = checkpoint.current;
  state.completed = checkpoint.completed;
  state.attempts = [...checkpoint.attempts];
  state.firstAttemptCorrect = [...checkpoint.firstAttemptCorrect];
  state.hintsUsed = [...checkpoint.hintsUsed];
  state.answers = checkpoint.answers.map(item => item ? { ...item } : null);
  state.phase = checkpoint.phase;
  state.teachingStep = checkpoint.teachingStep;
  state.derivationStage = checkpoint.derivationStage ?? 0;
  state.derivationCompletedStages = Array.isArray(checkpoint.derivationCompletedStages) ? [...checkpoint.derivationCompletedStages] : [false, false, false];
  state.progressSaved = false;
  state.started = true;
  $("topic").value = state.lessonId;
  $("level").value = state.level;
  const lesson = LESSONS[state.lessonId];
  $("welcome").hidden = true;
  $("lesson-title").textContent = lesson.title;
  $("lesson-subject").textContent = lesson.subject;
  $("objective").textContent = lesson.objective;
  $("lesson-intro").textContent = lesson.intro[state.level];
  updateLearnerScaffold();
  $("formula").textContent = lesson.formula;
  $("worked-example").textContent = lesson.example;
  $("lesson-panel").hidden = false;
  $("approve-export").checked = false;
  $("export-button").disabled = true;
  $("cloud-save-button").disabled = true;
  $("export-status").textContent = "Approval is reset after recovery. Review the session and approve any new save explicitly.";
  setCloudSaveUnavailable();
  updateProgress();
  if (state.completed || state.phase === "result") {
    finishSession();
  } else if (state.phase === "teaching" && lesson.teachingSteps) {
    renderTeachingStep();
  } else if (state.phase === "derivation" && state.lessonId === "algebra") {
    $("guided-model-panel").hidden = true;
    $("question-panel").hidden = true;
    $("result-panel").hidden = true;
    $("export-panel").hidden = true;
    $("derivation-panel").hidden = false;
    $("reflection-panel").hidden = true;
    renderDerivationStage();
  } else {
    $("guided-model-panel").hidden = true;
    $("derivation-panel").hidden = true;
    $("reflection-panel").hidden = true;
    $("question-panel").hidden = false;
    $("result-panel").hidden = true;
    $("export-panel").hidden = true;
    showQuestion();
  }
  $("local-resume-status").textContent = "Session recovered on this device. Cloud saving still requires separate approval.";
  updateResumeControls();
}

function updateProgress() {
  const resolved = state.answers.filter(Boolean).length;
  $("progress-count").textContent = resolved + "/2 questions resolved";
  $("progress-fill").style.width = (resolved * 50) + "%";
  document.querySelector('[role="progressbar"]').setAttribute("aria-valuenow", String(resolved));
}

function showQuestion() {
  state.phase = "practice";
  $("guided-model-panel").hidden = true;
  $("question-panel").hidden = false;
  $("derivation-panel").hidden = true;
  $("reflection-panel").hidden = true;
  const question = LESSONS[state.lessonId].questions[state.current];
  $("step-label").textContent = "Step " + (state.current + 1) + " of 2 · " + (question.kind === "diagnostic" ? "Diagnostic" : "Guided practice");
  $("question-kind").textContent = question.kind.toUpperCase();
  $("question-text").textContent = question.prompt;
  $("hint").textContent = "";
  $("answer").value = "";
  $("unit").value = "";
  $("answer-feedback").textContent = "";
  $("answer-feedback").className = "feedback";
  $("check-button").textContent = "Check my answer";
  $("check-button").hidden = false;
  $("continue-button").hidden = true;
  $("solution-button").hidden = true;
  $("answer").focus();
}

function selectedLearnerContext() {
  return document.querySelector('input[name="learner-context"]:checked')?.value || "school";
}

function updateLearnerScaffold() {
  const guidance = {
    school: "Work through one idea at a time. Explain what each quantity means, show the steps, then check your reasoning against the worked example.",
    university: "Make assumptions explicit, connect the model to its notation, and identify where the explanation's scope or evidence ends.",
    adult: "Connect the concept to a goal or familiar situation. Identify what you already know, then practise the next useful step."
  };
  $("learner-scaffold-text").textContent = guidance[selectedLearnerContext()];
}

function updateDevelopmentResponseStatus() {
  const requirement = developmentResponseRequirement(developmentStep);
  const response = developmentResponses[developmentStep] || "";
  const ready = isDevelopmentResponseReady(developmentStep, response);
  $("development-response-status").textContent = requirement
    ? (ready
      ? "Response captured in this page session. It is not graded, uploaded or saved."
      : "Add at least " + requirement.minLength + " characters to make your thinking visible before continuing.")
    : "Reflection is optional. Your text remains in this page session only.";
  $("development-next-button").disabled = !ready;
}

function renderDevelopmentStep() {
  if (!developmentActivity) return;
  const stage = developmentActivity.stages[developmentStep];
  $("development-stage-count").textContent = "Step " + (developmentStep + 1) + " of " + developmentActivity.stages.length + " · " + stage.label;
  $("development-stage-title").textContent = stage.label;
  $("development-stage-content").textContent = stage.content;
  const responseStage = developmentStep >= 3;
  $("development-response-panel").hidden = !responseStage;
  $("development-response-label").textContent = developmentStep === 3
    ? "Demonstrate your thinking"
    : developmentStep === 4 ? "Reflection (optional)" : "Transfer: apply the capability in a new situation";
  $("development-response").value = developmentResponses[developmentStep] || "";
  $("development-response").placeholder = developmentStep === 3
    ? "Describe what you would do, why, and the evidence or considerations behind your choice…"
    : developmentStep === 4 ? "What worked? What would you change next time?"
    : "Explain how you would use this capability in a different situation…";
  $("development-previous-button").disabled = developmentStep === 0;
  $("development-next-button").textContent = developmentStep === developmentActivity.stages.length - 1 ? "Finish activity" : "Next step";
  updateDevelopmentResponseStatus();
}

function startDevelopmentActivity() {
  try {
    developmentActivity = createDevelopmentActivity({
      pathway: $("development-pathway").value,
      ageBand: $("development-age-band").value,
      focus: $("development-focus").value
    });
    developmentStep = 0;
    developmentResponses = Object.create(null);
    $("development-activity-title").textContent = developmentActivity.title;
    $("development-pathway-framing").textContent = developmentActivity.pathwayLabel + " · " + developmentActivity.ageBand + " learning cohort. " + developmentActivity.pathwayFraming;
    $("development-assessment-boundary").textContent = developmentActivity.assessmentBoundary;
    $("development-activity").hidden = false;
    $("development-pathway-status").textContent = "Activity selected for this page session only. No learner response or progress is recorded or saved.";
    renderDevelopmentStep();
    $("development-activity").scrollIntoView({ behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
    $("development-activity-title").focus();
  } catch (error) {
    $("development-pathway-status").textContent = String(error?.message || "The selected activity could not be opened.");
  }
}

function moveDevelopmentStep(direction) {
  if (!developmentActivity) return;
  const nextStep = developmentStep + direction;
  if (nextStep < 0) return;
  if (nextStep >= developmentActivity.stages.length) {
    const demonstrated = !!(developmentResponses[3] || "").trim();
    const transferred = !!(developmentResponses[5] || "").trim();
    developmentActivity = null;
    developmentStep = 0;
    developmentResponses = Object.create(null);
    $("development-activity").hidden = true;
    $("development-pathway-status").textContent = "Activity finished. Demonstration response: " + (demonstrated ? "submitted in this page session" : "not submitted") + "; transfer attempt: " + (transferred ? "submitted in this page session" : "not submitted") + ". No response was graded, uploaded or saved.";
    $("start-development-activity").focus();
    return;
  }
  developmentStep = nextStep;
  renderDevelopmentStep();
  $("development-stage-title").focus();
}

function renderLesson() {
  const lesson = LESSONS[state.lessonId];
  $("welcome").hidden = true;
  $("lesson-title").textContent = lesson.title;
  $("lesson-subject").textContent = lesson.subject;
  $("objective").textContent = lesson.objective;
  $("lesson-intro").textContent = lesson.intro[state.level];
  updateLearnerScaffold();
  $("formula").textContent = lesson.formula;
  $("worked-example").textContent = lesson.example;
  $("lesson-panel").hidden = false;
  $("question-panel").hidden = false;
  $("result-panel").hidden = true;
  $("export-panel").hidden = true;
  $("derivation-panel").hidden = true;
  $("reflection-panel").hidden = true;
  $("reflection-input").value = "";
  state.answers = [null, null];
  state.attempts = [0, 0];
  state.firstAttemptCorrect = [null, null];
  state.hintsUsed = [false, false];
  state.current = 0;
  state.completed = false;
  state.progressSaved = false;
  state.started = true;
  state.teachingStep = 0;
  state.derivationStage = 0;
  state.derivationCompletedStages = [false, false, false];
  state.phase = lesson.teachingSteps ? "teaching" : "practice";
  $("guided-model-panel").hidden = !lesson.teachingSteps;
  $("approve-export").checked = false;
  $("export-button").disabled = true;
  $("export-status").textContent = "Export or private save is optional and requires your approval.";
  setCloudSaveUnavailable();
  $("final-feedback").textContent = "";
  updateProgress();
  if (lesson.teachingSteps) renderTeachingStep();
  else showQuestion();
  persistLocalCheckpoint();
}

function renderTeachingStep() {
  const lesson = LESSONS[state.lessonId];
  const step = lesson?.teachingSteps?.[state.teachingStep];
  if (!step) return;
  $("guided-model-panel").hidden = false;
  $("question-panel").hidden = true;
  $("result-panel").hidden = true;
  $("guided-step-count").textContent = "Teaching · " + (state.teachingStep + 1) + " of " + lesson.teachingSteps.length;
  $("guided-step-title").textContent = step.title;
  $("guided-step-body").textContent = step.body;
  $("guided-step-formula").textContent = step.formula;
  $("guided-step-evidence").hidden = !step.evidence;
  $("guided-step-evidence").textContent = step.evidence || "";
  $("guided-back-button").disabled = state.teachingStep === 0;
  $("guided-next-button").textContent = state.teachingStep === lesson.teachingSteps.length - 1 ? "Start practice" : "Continue";
  persistLocalCheckpoint();
}

function advanceTeachingStep() {
  const lesson = LESSONS[state.lessonId];
  if (state.teachingStep < lesson.teachingSteps.length - 1) {
    state.teachingStep += 1;
    renderTeachingStep();
  } else {
    state.phase = "practice";
    $("guided-model-panel").hidden = true;
    showQuestion();
    persistLocalCheckpoint();
  }
}

function goBackTeachingStep() {
  if (state.teachingStep > 0) {
    state.teachingStep -= 1;
    renderTeachingStep();
  }
}

function submitAnswer() {
  const question = LESSONS[state.lessonId].questions[state.current];
  const result = evaluateAnswer(question, $("answer").value, $("unit").value);
  $("answer-feedback").textContent = result.feedback + (result.explanation ? " " + result.explanation : "");
  $("answer-feedback").className = result.correct ? "feedback success" : "feedback";
  if (result.invalid) return;

  state.attempts[state.current] += 1;
  if (state.firstAttemptCorrect[state.current] === null) state.firstAttemptCorrect[state.current] = result.correct;
  if (!result.correct) {
    $("check-button").textContent = "Try again";
    $("solution-button").hidden = false;
    persistLocalCheckpoint();
    return;
  }

  state.answers[state.current] = {
    firstAttemptCorrect: state.firstAttemptCorrect[state.current], solved: true,
    attempts: state.attempts[state.current], hintUsed: state.hintsUsed[state.current],
    resolution: "CORRECT_ANSWER", finalAnswerValue: $("answer").value.trim(), finalAnswerUnit: $("unit").value.trim()
  };
  updateProgress();
  $("check-button").hidden = true;
  $("solution-button").hidden = true;
  $("continue-button").textContent = state.current === 0 ? "Continue to practice" : (state.lessonId === "algebra" ? "Continue to derivation practice" : "Finish session");
  $("continue-button").hidden = false;
  persistLocalCheckpoint();
}

function revealSolution() {
  const question = LESSONS[state.lessonId].questions[state.current];
  state.answers[state.current] = {
    firstAttemptCorrect: state.firstAttemptCorrect[state.current] ?? false, solved: false,
    attempts: state.attempts[state.current], hintUsed: state.hintsUsed[state.current],
    resolution: "WORKED_SOLUTION_SHOWN", finalAnswerValue: null, finalAnswerUnit: null
  };
  $("answer-feedback").textContent = "Worked solution: " + question.explanation;
  $("answer-feedback").className = "feedback";
  $("check-button").hidden = true;
  $("solution-button").hidden = true;
  $("continue-button").textContent = state.current === 0 ? "Continue to practice" : (state.lessonId === "algebra" ? "Continue to derivation practice" : "Finish session");
  $("continue-button").hidden = false;
  updateProgress();
  persistLocalCheckpoint();
}

function finishSession() {
  state.completed = true;
  state.phase = "result";
  $("guided-model-panel").hidden = true;
  $("question-panel").hidden = true;
  $("result-panel").hidden = false;
  $("export-panel").hidden = false;
  $("derivation-panel").hidden = true;
  $("reflection-panel").hidden = true;
  $("reflection-input").value = "";
  const firstTry = state.answers.filter(a => a?.firstAttemptCorrect).length;
  const solved = state.answers.filter(a => a?.solved).length;
  const solvedAfterFeedback = state.answers.filter(a => a?.solved && !a.firstAttemptCorrect).length;
  const derivationsVerified = state.derivationCompletedStages.filter(Boolean).length;
  $("final-score").textContent = firstTry + " / 2 first-try checks";
  $("final-feedback").textContent = solved + " of 2 questions were eventually solved correctly; " + (2 - solved) + " were completed after viewing a worked solution. " + solvedAfterFeedback + " were solved after an incorrect first attempt. " + (state.lessonId === "algebra" ? derivationsVerified + " of 3 algebra derivation stages were checked successfully. " : "") + "This is a practice summary, not a mastery rating.";
  $("final-next").textContent = "Next step: explain the method in your own words, then revisit a varied problem after a delay. This prototype does not schedule or track a later review.";
  persistLocalCheckpoint();
  setCloudSaveUnavailable();
}

function advanceQuestion() {
  if (state.current === 0) {
    state.current = 1;
    showQuestion();
    persistLocalCheckpoint();
  } else if (state.lessonId === "algebra") {
    startAlgebraDerivationJourney();
  } else {
    finishSession();
  }
}

function downloadProgress() {
  if (!state.completed || !$("approve-export").checked) {
    $("export-status").textContent = "Complete the lesson and tick the approval box before exporting.";
    return;
  }
  const record = createProgressRecord({ lessonId: state.lessonId, level: state.level, answers: state.answers, approved: true });
  const blob = new Blob([JSON.stringify(record, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "study-buddy-progress-" + state.lessonId + "-" + new Date().toISOString().slice(0, 10) + ".json";
  document.body.append(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
  $("export-status").textContent = "Your approved progress export was prepared as a local file. It has not been written to Knowledge Snowflake.";
}

async function saveProgressToCommonGround() {
  if (!STUDY_BUDDY_CLOUD_PERSISTENCE_ENABLED) {
    setCloudSaveUnavailable();
    return;
  }
  if (!state.completed || !$("approve-export").checked) {
    $("cloud-save-status").textContent = "Complete the lesson and approve saving before continuing.";
    return;
  }
  $("cloud-save-button").disabled = true;
  $("cloud-save-status").textContent = "Verifying your CommonGround session and active learner profile…";
  try {
    const client = await getSupabase();
    const record = createProgressRecord({ lessonId: state.lessonId, level: state.level, answers: state.answers, approved: true });
    const saved = await saveApprovedProgress(client, record, true);
    state.progressSaved = true;
    $("cloud-save-status").textContent = "Saved privately to your CommonGround account (" + saved.sessionId + "). Only your account can read this record; mentor access is not enabled.";
  } catch (error) {
    $("cloud-save-status").textContent = String(error?.message || "Progress was not saved.");
  } finally {
    $("cloud-save-button").disabled = state.progressSaved || !$("approve-export").checked;
  }
}

async function loadCloudSessionHistory() {
  const status = $("cloud-session-history-status");
  const list = $("cloud-session-history-list");
  const detail = $("cloud-session-history-detail");
  list.replaceChildren();
  detail.replaceChildren();
  if (!STUDY_BUDDY_CLOUD_PERSISTENCE_ENABLED) {
    status.textContent = "Cloud session history is not enabled in this preview. Existing local device recovery remains available when opted in.";
    return;
  }
  $("cloud-session-history-refresh").disabled = true;
  status.textContent = "Checking your signed-in learner account and consent…";
  try {
    const client = await getSupabase();
    const sessions = await getApprovedProgressSessions(client, 20);
    if (!sessions.length) {
      status.textContent = "No completed Study Buddy sessions are currently available for this account.";
      return;
    }
    status.textContent = "Loaded " + sessions.length + " completed session" + (sessions.length === 1 ? "" : "s") + ". Select one to review.";
    for (const session of sessions) {
      const item = document.createElement("div");
      item.className = "epistemic";
      const heading = document.createElement("p");
      const lesson = LESSONS[session.lessonId]?.title || session.lessonId;
      const when = Number.isNaN(Date.parse(session.createdAt)) ? "Saved session" : new Date(session.createdAt).toLocaleString();
      heading.textContent = lesson + " · " + session.level + " · " + when;
      const summary = document.createElement("p");
      summary.className = "note";
      summary.textContent = session.firstTryCorrect + "/" + session.questionCount + " correct on first attempt; " + session.eventuallyCorrect + "/" + session.questionCount + " eventually resolved. This is activity evidence, not a mastery assessment.";
      const button = document.createElement("button");
      button.type = "button";
      button.className = "secondary";
      button.textContent = "Review saved session";
      button.addEventListener("click", () => void reviewCloudSession(session.sessionId));
      item.append(heading, summary, button);
      list.append(item);
    }
  } catch (error) {
    status.textContent = String(error?.message || "Saved session history could not be loaded.");
  } finally {
    $("cloud-session-history-refresh").disabled = false;
  }
}

async function reviewCloudSession(sessionId) {
  const detail = $("cloud-session-history-detail");
  detail.replaceChildren();
  detail.textContent = "Reopening the selected saved record…";
  try {
    const client = await getSupabase();
    const session = await getApprovedProgressSession(client, sessionId);
    const heading = document.createElement("h4");
    heading.textContent = (LESSONS[session.lessonId]?.title || session.lessonId) + " · " + session.level;
    const date = document.createElement("p");
    date.textContent = "Saved " + new Date(session.createdAt).toLocaleString();
    const summary = document.createElement("p");
    summary.textContent = session.firstTryCorrect + "/" + session.questionCount + " first-attempt correct; " + session.eventuallyCorrect + "/" + session.questionCount + " eventually resolved.";
    const outcomes = document.createElement("ol");
    for (const outcome of session.results) {
      const li = document.createElement("li");
      li.textContent = outcome.question_kind + ": " +
        (outcome.first_attempt_correct ? "correct on first attempt" : "not correct on first attempt") +
        "; " + (outcome.eventually_correct ? "eventually resolved" : "worked solution shown") +
        "; " + outcome.attempts + " attempt(s)" + (outcome.hint_used ? "; hint used" : "; no hint used") + ".";
      outcomes.append(li);
    }
    const note = document.createElement("p");
    note.className = "note";
    note.textContent = "Read-only review of the completed record. This does not restore an unfinished lesson or establish mastery.";
    detail.replaceChildren(heading, date, summary, outcomes, note);
  } catch (error) {
    detail.textContent = String(error?.message || "This saved session could not be reopened.");
  }
}

function submitProblemToLocalSolver() {
  const query = $("problem-intake-input").value.trim();
  const status = $("problem-intake-status");
  if (!query) {
    status.textContent = "Enter a maths or science problem first. Nothing was sent or solved.";
    return;
  }
  $("math-equation").value = query;
  status.textContent = "Checking locally with the restricted linear-equation solver. This action does not send your text to CommonGround.";
  $("math-solver-form").requestSubmit();
}

function submitProblemToPublishedSearch() {
  const query = $("problem-intake-input").value.trim();
  const status = $("problem-intake-status");
  if (!query) {
    status.textContent = "Enter a topic or problem first. Nothing was sent.";
    return;
  }
  $("study-knowledge-query").value = query;
  status.textContent = "Sending this query to CommonGround for published-source search, as described above.";
  $("study-knowledge-search").requestSubmit();
}

function updateKnowledgeSourceDisclosure() {
  if (!LOCAL_RECOVERED_SNOWFLAKE_MODE) return;
  const note = $("study-knowledge-privacy-note");
  if (note) {
    note.textContent = "LOCAL-ONLY: your search text is sent only to the read-only archive service running on this device (localhost/127.0.0.1). It is not sent to Supabase, CommonGround or an external search service. Reads may append access events to the temporary archive copy; the original archive ZIP remains unchanged. Do not enter personal or sensitive information.";
  }
  const status = $("study-knowledge-status");
  if (status) {
    status.textContent = "Local recovered Knowledge Snowflake mode selected. Search remains on this device and requires the local archive reader to be running.";
  }
  const section = $("study-knowledge-search")?.closest("section");
  const tag = section?.querySelector(".tag");
  if (tag) tag.textContent = "LOCAL KNOWLEDGE SNOWFLAKE · READ ONLY";
}

async function runKnowledgeSearch(event) {
  event.preventDefault();
  const query = $("study-knowledge-query").value;
  const status = $("study-knowledge-status");
  const resultsNode = $("study-knowledge-results");
  const button = $("study-knowledge-search-button");
  button.disabled = true;
  status.textContent = LOCAL_RECOVERED_SNOWFLAKE_MODE
    ? "Checking the local recovered Knowledge Snowflake archive (read-only)…"
    : "Checking your CommonGround session and searching published knowledge…";
  resultsNode.replaceChildren();
  try {
    const result = await searchKnowledgeForCurrentMode(query);
    if (!result.results.length) {
      status.textContent = result.rejectedRows
        ? "No admissible results. " + result.rejectedRows + " row(s) lacked required provenance and were excluded."
        : LOCAL_RECOVERED_SNOWFLAKE_MODE
          ? "No matching records in the recovered v0.11.0 archive snapshot."
          : "No published results were found for this query.";
      return;
    }
    status.textContent = LOCAL_RECOVERED_SNOWFLAKE_MODE
      ? result.results.length + " recovered archive record(s). Exact payload digests were checked against Snowflake metadata. This is a read-only snapshot, not a publication or scientific-verification decision."
      : result.results.length + " published result(s). Source pointers are provenance metadata; canonical Snowflake blobs have not been fetched or independently verified.";
    for (const item of result.results) {
      const card = document.createElement("article");
      card.className = "card";
      card.style.marginTop = "12px";
      const title = document.createElement("h3");
      title.textContent = item.title;
      const body = document.createElement("p");
      body.textContent = item.body;
      const classification = document.createElement("p");
      classification.className = "small muted";
      classification.textContent = "Classification: " + item.classification + " · Origin: " + item.origin;
      const pointer = document.createElement("p");
      pointer.className = "small muted";
      pointer.textContent = LOCAL_RECOVERED_SNOWFLAKE_MODE
        ? "Recovered Snowflake object/version: " + item.snowflakeObjectId + "@" + item.snowflakeObjectVersion +
          " · Verified payload SHA-256: " + item.canonicalSha256 + " · Archive SHA-256: " + result.archiveSha256
        : "Snowflake pointer: " + item.snowflakeObjectId + "@" + item.snowflakeObjectVersion +
          " · Projection version: " + item.projectionVersion + " · Projection SHA-256: " + item.projectionSha256 +
          " (not the canonical blob digest)";
      card.append(title, body, classification, pointer);
      resultsNode.append(card);
    }
  } catch (error) {
    status.textContent = String(error?.message || "Published knowledge search is unavailable.");
  } finally {
    button.disabled = false;
  }
}

async function solveMathQuestion(event) {
  event.preventDefault();
  const input = $("math-equation").value;
  const button = $("math-solve-button");
  const answerNode = $("math-solver-answer");
  const stepsNode = $("math-solver-steps");
  const sourceNode = $("math-source-status");
  const sourcesNode = $("math-solver-sources");
  button.disabled = true;
  answerNode.replaceChildren();
  stepsNode.replaceChildren();
  sourcesNode.replaceChildren();
  sourceNode.textContent = LOCAL_RECOVERED_SNOWFLAKE_MODE
    ? "The solution is checked locally. Searching the recovered Knowledge Snowflake snapshot…"
    : "The solution is checked locally. Looking for an admissible published source…";
  try {
    const result = solveLinearEquation(input);
    const answer = document.createElement("p");
    answer.className = "result-score";
    answer.textContent = "Solution: x = " + result.solution;
    const verification = document.createElement("p");
    verification.className = "small muted";
    verification.textContent = "Exact rational substitution: " + result.verification.left + " = " +
      result.verification.right + " · verified";
    answerNode.append(answer, verification);
    for (const step of result.steps) {
      const item = document.createElement("li");
      item.textContent = step.explanation + " Result: " + step.after;
      stepsNode.append(item);
    }
    if (!result.steps.length) {
      const item = document.createElement("li");
      item.textContent = "The equation already isolates x.";
      stepsNode.append(item);
    }
    try {
      const found = await searchKnowledgeForCurrentMode("one-variable linear equations inverse operations");
      const admissible = found.results.filter(item =>
        /linear|equation|algebra|inverse operation/i.test(item.title + " " + item.body)
      );
      if (!admissible.length) {
        sourceNode.textContent = LOCAL_RECOVERED_SNOWFLAKE_MODE
          ? "No matching record was found in the recovered archive snapshot. The mathematical solution is verified locally; no source citation is attached."
          : "No admissible published source was found. The mathematical solution is verified, but no source citation is attached.";
      } else {
        sourceNode.textContent = LOCAL_RECOVERED_SNOWFLAKE_MODE
          ? "Recovered archive snapshot source(s) found. Exact payload bytes and metadata digests were checked; this read-only snapshot does not imply publication or scientific validation."
          : "Published projection source(s) found. Their canonical Snowflake blobs have not been fetched or independently verified.";
        for (const item of admissible) {
          const card = document.createElement("article");
          card.className = "card";
          card.style.marginTop = "10px";
          const title = document.createElement("h3");
          title.textContent = item.title;
          const body = document.createElement("p");
          body.textContent = item.body;
          const pointer = document.createElement("p");
          pointer.className = "small muted";
          pointer.textContent = LOCAL_RECOVERED_SNOWFLAKE_MODE
            ? "Recovered Snowflake object/version: " + item.snowflakeObjectId + "@" + item.snowflakeObjectVersion +
              " · Verified payload SHA-256: " + item.canonicalSha256 + " · Archive SHA-256: " + found.archiveSha256
            : "Snowflake pointer: " + item.snowflakeObjectId + "@" + item.snowflakeObjectVersion +
              " · Projection SHA-256: " + item.projectionSha256 + " (not the canonical blob digest)";
          card.append(title, body, pointer);
          sourcesNode.append(card);
        }
      }
    } catch (sourceError) {
      sourceNode.textContent = "No source citation attached: " + String(sourceError?.message || "published source lookup is unavailable.") +
        " The deterministic calculation and exact substitution check are separate from source verification.";
    }
  } catch (error) {
    answerNode.textContent = "Equation not solved: " + String(error?.message || "Unsupported input.");
    sourceNode.textContent = "No answer or citation was produced for unsupported input.";
  } finally {
    button.disabled = false;
  }
}

function readDerivationNumber(id) {
  const raw = $(id).value.trim();
  if (!/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i.test(raw)) return null;
  const value = Number(raw);
  return Number.isFinite(value) ? value : null;
}

const ALGEBRA_DERIVATION_STAGES = [
  { equation: "3x + 5 = 20", expected: "5", label: "Guided reasoning · lesson equation" },
  { equation: "2x - 4 = 10", expected: "7", label: "Transfer 1 · changed coefficient and sign" },
  { equation: "4x - 9 = 11", expected: "5", label: "Transfer 2 · new coefficient and offset" }
];

function renderDerivationStage() {
  const stage = ALGEBRA_DERIVATION_STAGES[state.derivationStage];
  if (!stage) return;
  const previouslyVerified = state.derivationCompletedStages?.[state.derivationStage] === true;
  $("derivation-stage-label").textContent = stage.label + " · " + (state.derivationStage + 1) + " of " + ALGEBRA_DERIVATION_STAGES.length + (previouslyVerified ? " · previously verified" : "");
  $("derivation-initial").value = stage.equation;
  $("derivation-expected").value = stage.expected;
  for (const id of ["derivation-op-1", "derivation-operand-1", "derivation-equation-1",
    "derivation-op-2", "derivation-operand-2", "derivation-equation-2"]) $(id).value = "";
  $("derivation-feedback").className = "feedback";
  $("derivation-feedback").textContent = previouslyVerified
    ? "This derivation stage was previously checked on this device. You may review it or continue; this does not assess understanding or mastery."
    : "Show both operations and the resulting equations. This checker evaluates the declared steps only; it does not assess understanding or mastery.";
  const canContinue = previouslyVerified && state.derivationStage < ALGEBRA_DERIVATION_STAGES.length - 1;
  $("derivation-transfer-button").hidden = !canContinue;
  if (canContinue) $("derivation-transfer-button").textContent = "Continue to next equation";
  const finalStagePreviouslyVerified = previouslyVerified && state.derivationStage === ALGEBRA_DERIVATION_STAGES.length - 1;
  $("reflection-panel").hidden = !finalStagePreviouslyVerified;
}

function startAlgebraDerivationJourney() {
  state.phase = "derivation";
  state.derivationStage = 0;
  $("question-panel").hidden = true;
  $("guided-model-panel").hidden = true;
  $("result-panel").hidden = true;
  $("export-panel").hidden = true;
  $("derivation-panel").hidden = false;
  $("reflection-panel").hidden = true;
  $("reflection-input").value = "";
  renderDerivationStage();
  $("derivation-initial").focus();
  persistLocalCheckpoint();
}

function checkDerivation() {
  const expectedValue = readDerivationNumber("derivation-expected");
  const operand1 = readDerivationNumber("derivation-operand-1");
  const operand2 = readDerivationNumber("derivation-operand-2");
  if (expectedValue === null || operand1 === null || operand2 === null) {
    $("derivation-feedback").className = "feedback";
    $("derivation-feedback").textContent = "Enter a finite expected solution and a finite operand for each step. No derivation was evaluated. Mastery is NOT ASSESSED.";
    $("derivation-transfer-button").hidden = true;
    return;
  }
  const result = evaluateLinearDerivation({
    initialEquation: $("derivation-initial").value,
    expectedValue,
    steps: [
      { operation: $("derivation-op-1").value, operand: operand1, equation: $("derivation-equation-1").value, source: "LEARNER" },
      { operation: $("derivation-op-2").value, operand: operand2, equation: $("derivation-equation-2").value, source: "LEARNER" }
    ]
  });
  const feedback = $("derivation-feedback");
  if (result.valid) {
    state.derivationCompletedStages[state.derivationStage] = true;
    persistLocalCheckpoint();
    feedback.className = "feedback success";
    feedback.textContent = "The submitted transformations preserve equality and give x = " + result.solution +
      ". This is evidence about the declared steps only; learner understanding and mastery remain NOT ASSESSED.";
    if (state.derivationStage < ALGEBRA_DERIVATION_STAGES.length - 1) {
      $("derivation-transfer-button").hidden = false;
      $("derivation-transfer-button").textContent = "Continue to next equation";
    } else {
      $("derivation-transfer-button").hidden = true;
      $("reflection-panel").hidden = false;
      $("reflection-input").focus();
    }
  } else {
    feedback.className = "feedback";
    feedback.textContent = "First issue at step " + result.firstFailedStep + ": " + result.reason + " " +
      explainDerivationFailure(result) + " Mastery is NOT ASSESSED.";
    $("derivation-transfer-button").hidden = true;
  }
}

function loadDerivationTransfer() {
  if (state.derivationStage >= ALGEBRA_DERIVATION_STAGES.length - 1) return;
  state.derivationStage += 1;
  renderDerivationStage();
  $("derivation-initial").focus();
  persistLocalCheckpoint();
}

function init() {
  updateKnowledgeSourceDisclosure();
  document.querySelectorAll("[data-start-lesson]").forEach(button => {
    button.addEventListener("click", () => {
      $("topic").value = button.dataset.startLesson;
      $("start-button").click();
      $("lesson-panel").scrollIntoView({ behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
    });
  });
  document.querySelectorAll('input[name="learner-context"]').forEach(input => {
    input.addEventListener("change", () => {
      const labels = { school: "School", university: "University", adult: "Adult / lifelong learning" };
      $("learner-context-note").textContent = labels[input.value] + " context selected. This changes instructional prompts only; lesson facts, questions, scoring and saved progress remain unchanged. The choice is session-only and does not verify age or identity.";
      updateLearnerScaffold();
    });
  });
  $("start-development-activity").addEventListener("click", startDevelopmentActivity);
  $("development-previous-button").addEventListener("click", () => moveDevelopmentStep(-1));
  $("development-next-button").addEventListener("click", () => moveDevelopmentStep(1));
  $("development-response").addEventListener("input", () => {
    developmentResponses[developmentStep] = $("development-response").value;
    updateDevelopmentResponseStatus();
  });
  $("study-knowledge-search").addEventListener("submit", runKnowledgeSearch);
  $("problem-intake-solve").addEventListener("click", submitProblemToLocalSolver);
  $("problem-intake-search").addEventListener("click", submitProblemToPublishedSearch);
  $("math-solver-form").addEventListener("submit", solveMathQuestion);
  $("derivation-check-button").addEventListener("click", checkDerivation);
  $("derivation-transfer-button").addEventListener("click", loadDerivationTransfer);
  $("reflection-finish-button").addEventListener("click", () => {
    $("reflection-input").value = "";
    finishSession();
  });
  $("start-button").addEventListener("click", () => {
    state.lessonId = $("topic").value;
    state.level = $("level").value;
    renderLesson();
  });
  $("guided-next-button").addEventListener("click", advanceTeachingStep);
  $("guided-back-button").addEventListener("click", goBackTeachingStep);
  $("check-button").addEventListener("click", submitAnswer);
  $("continue-button").addEventListener("click", advanceQuestion);
  $("solution-button").addEventListener("click", revealSolution);
  $("hint-button").addEventListener("click", () => {
    state.hintsUsed[state.current] = true;
    $("hint").textContent = LESSONS[state.lessonId].questions[state.current].hint;
    persistLocalCheckpoint();
  });
  $("restart-button").addEventListener("click", renderLesson);
  resumeOptIn = localResumeEnabled(localStorageOrNull());
  $("enable-local-resume").checked = resumeOptIn;
  $("enable-local-resume").addEventListener("change", () => {
    resumeOptIn = $("enable-local-resume").checked;
    try {
      setLocalResumeEnabled(localStorageOrNull(), resumeOptIn);
      if (resumeOptIn) persistLocalCheckpoint();
      else $("local-resume-status").textContent = "Local resume disabled and this device's saved checkpoint cleared.";
    } catch (error) {
      resumeOptIn = false; $("enable-local-resume").checked = false;
      $("local-resume-status").textContent = String(error?.message || "Local storage unavailable.");
    }
    updateResumeControls();
  });
  $("resume-button").addEventListener("click", resumeLocalCheckpoint);
  $("clear-local-checkpoint-button").addEventListener("click", () => {
    clearLocalCheckpoint(localStorageOrNull());
    $("local-resume-status").textContent = "Saved checkpoint cleared from this device.";
    updateResumeControls();
  });
  $("export-button").addEventListener("click", downloadProgress);
  $("cloud-save-button").addEventListener("click", saveProgressToCommonGround);
  $("cloud-session-history-refresh").addEventListener("click", loadCloudSessionHistory);
  $("approve-export").addEventListener("change", () => {
    $("export-button").disabled = !$("approve-export").checked;
    setCloudSaveUnavailable();
  });
  $("answer").addEventListener("keydown", event => {
    if (event.key === "Enter" && !$("check-button").hidden) submitAnswer();
  });
  $("export-button").disabled = true;
  setCloudSaveUnavailable();
  $("derivation-panel").hidden = true;
  $("reflection-panel").hidden = true;
  $("derivation-transfer-button").hidden = true;
  updateResumeControls();
  void refreshCloudAuthStatus();
}

if (typeof document !== "undefined") init();
