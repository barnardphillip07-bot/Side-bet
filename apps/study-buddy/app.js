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
  const numericCorrect = Math.abs(value - question.answer) <= 1e-6;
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


export const DEVICE_PROGRESS_SCHEMA = "DINGOOS-STUDY-BUDDY-DEVICE-PROGRESS-001";

export function createDeviceProgressRecord(snapshot, approved, savedAt = new Date().toISOString()) {
  if (approved !== true) throw new Error("Explicit learner approval is required before saving progress.");
  const { lessonId, level, answers, attempts, firstAttemptCorrect, hintsUsed, current, completed } = snapshot ?? {};
  if (!LESSONS[lessonId] || !["beginner", "intermediate", "advanced"].includes(level)) {
    throw new Error("A known lesson and explanation level are required.");
  }
  const count = LESSONS[lessonId].questions.length;
  if (!Array.isArray(answers) || answers.length !== count ||
      !Array.isArray(attempts) || attempts.length !== count ||
      !Array.isArray(firstAttemptCorrect) || firstAttemptCorrect.length !== count ||
      !Array.isArray(hintsUsed) || hintsUsed.length !== count ||
      !Number.isInteger(current) || current < 0 || current >= count ||
      typeof completed !== "boolean") {
    throw new Error("Progress snapshot is incomplete or malformed.");
  }
  for (let i = 0; i < count; i++) {
    const answer = answers[i];
    if (!Number.isInteger(attempts[i]) || attempts[i] < 0 ||
        !(firstAttemptCorrect[i] === null || typeof firstAttemptCorrect[i] === "boolean") ||
        typeof hintsUsed[i] !== "boolean") throw new Error("Invalid attempt metadata.");
    if (answer !== null && (typeof answer !== "object" ||
        typeof answer.firstAttemptCorrect !== "boolean" ||
        typeof answer.solved !== "boolean" ||
        !Number.isInteger(answer.attempts) || answer.attempts < 1 ||
        typeof answer.hintUsed !== "boolean" ||
        !["CORRECT_ANSWER", "WORKED_SOLUTION_SHOWN"].includes(answer.resolution))) {
      throw new Error("Invalid saved answer outcome.");
    }
  }
  if (completed && answers.some(answer => answer === null)) {
    throw new Error("A completed session must contain an outcome for every question.");
  }
  return {
    schema: DEVICE_PROGRESS_SCHEMA,
    status: "LEARNER_APPROVED_DEVICE_SAVE",
    learner_approved: true,
    saved_at: savedAt,
    storage: "LOCAL_BROWSER_DEVICE_ONLY",
    lessonId, level,
    answers: answers.map(answer => answer ? { ...answer } : null),
    attempts: [...attempts],
    firstAttemptCorrect: [...firstAttemptCorrect],
    hintsUsed: [...hintsUsed],
    current,
    completed
  };
}

export function restoreDeviceProgressRecord(record) {
  if (!record || record.schema !== DEVICE_PROGRESS_SCHEMA ||
      record.status !== "LEARNER_APPROVED_DEVICE_SAVE" || record.learner_approved !== true) {
    throw new Error("No learner-approved device progress record is available.");
  }
  const validated = createDeviceProgressRecord(record, true, record.saved_at);
  return {
    lessonId: validated.lessonId, level: validated.level,
    answers: validated.answers, attempts: validated.attempts,
    firstAttemptCorrect: validated.firstAttemptCorrect,
    hintsUsed: validated.hintsUsed, current: validated.current,
    completed: validated.completed
  };
}

const $ = id => document.getElementById(id);
const state = {
  lessonId: "newton", level: "beginner", answers: [null, null], attempts: [0, 0],
  firstAttemptCorrect: [null, null], hintsUsed: [false, false], current: 0, completed: false, started: false
};

function updateProgress() {
  const resolved = state.answers.filter(Boolean).length;
  $("progress-count").textContent = resolved + "/2 questions resolved";
  $("progress-fill").style.width = (resolved * 50) + "%";
  document.querySelector('[role="progressbar"]').setAttribute("aria-valuenow", String(resolved));
}

function showQuestion() {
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

function renderLesson() {
  const lesson = LESSONS[state.lessonId];
  state.started = true;
  $("welcome").hidden = true;
  $("lesson-title").textContent = lesson.title;
  $("lesson-subject").textContent = lesson.subject;
  $("objective").textContent = lesson.objective;
  $("lesson-intro").textContent = lesson.intro[state.level];
  $("formula").textContent = lesson.formula;
  $("worked-example").textContent = lesson.example;
  $("lesson-panel").hidden = false;
  $("question-panel").hidden = false;
  $("result-panel").hidden = true;
  $("export-panel").hidden = true;
  state.answers = [null, null];
  state.attempts = [0, 0];
  state.firstAttemptCorrect = [null, null];
  state.hintsUsed = [false, false];
  state.current = 0;
  state.completed = false;
  $("approve-export").checked = false;
  $("approve-device-save").checked = false;
  $("export-button").disabled = true;
  updateDeviceSaveControls();
  $("export-status").textContent = "Export is optional and requires your approval.";
  $("final-feedback").textContent = "";
  updateProgress();
  showQuestion();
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
  $("continue-button").textContent = state.current === 0 ? "Continue to practice" : "Finish session";
  $("continue-button").hidden = false;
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
  $("continue-button").textContent = state.current === 0 ? "Continue to practice" : "Finish session";
  $("continue-button").hidden = false;
  updateProgress();
}

function finishSession() {
  state.completed = true;
  updateDeviceSaveControls();
  $("question-panel").hidden = true;
  $("result-panel").hidden = false;
  $("export-panel").hidden = false;
  const firstTry = state.answers.filter(a => a?.firstAttemptCorrect).length;
  const solved = state.answers.filter(a => a?.solved).length;
  const solvedAfterFeedback = state.answers.filter(a => a?.solved && !a.firstAttemptCorrect).length;
  $("final-score").textContent = firstTry + " / 2 first-try checks";
  $("final-feedback").textContent = solved + " of 2 questions were eventually solved correctly; " + (2 - solved) + " were completed after viewing a worked solution. " + solvedAfterFeedback + " were solved after an incorrect first attempt. This is a practice summary, not a mastery rating.";
  $("final-next").textContent = "Next step: explain the method in your own words, then revisit a varied problem after a delay. This prototype does not schedule or track a later review.";
}

function advanceQuestion() {
  if (state.current === 0) {
    state.current = 1;
    showQuestion();
  } else {
    finishSession();
  }
}


const DEVICE_PROGRESS_KEY = "dingoos-study-buddy-approved-progress-v1";

function readDeviceProgress() {
  try { return window.localStorage.getItem(DEVICE_PROGRESS_KEY); }
  catch { return null; }
}

function updateDeviceSaveControls() {
  const save = $("save-progress-button"), resume = $("resume-progress-button");
  if (save) save.disabled = !state.started || !$("approve-device-save").checked;
  if (resume) resume.disabled = !readDeviceProgress();
}

function saveDeviceProgress() {
  if (!$("approve-device-save").checked || !state.started) {
    $("device-save-status").textContent = "Start a lesson and approve device-only saving first.";
    return;
  }
  try {
    const record = createDeviceProgressRecord(state, true);
    window.localStorage.setItem(DEVICE_PROGRESS_KEY, JSON.stringify(record));
    $("device-save-status").textContent = "Progress saved on this browser only. It was not uploaded or written to Knowledge Snowflake.";
    updateDeviceSaveControls();
  } catch (error) {
    $("device-save-status").textContent = "Progress was not saved: " + error.message;
  }
}

function resumeDeviceProgress() {
  try {
    const raw = readDeviceProgress();
    if (!raw) throw new Error("No saved progress exists on this browser.");
    const saved = restoreDeviceProgressRecord(JSON.parse(raw));
    state.lessonId = saved.lessonId;
    state.level = saved.level;
    $("topic").value = saved.lessonId;
    $("level").value = saved.level;
    renderLesson();
    Object.assign(state, saved, { started: true });
    updateProgress();
    if (state.completed) {
      finishSession();
    } else {
      showQuestion();
      const outcome = state.answers[state.current];
      if (outcome) {
        $("check-button").hidden = true;
        $("solution-button").hidden = true;
        $("continue-button").textContent = state.current === 0 ? "Continue to practice" : "Finish session";
        $("continue-button").hidden = false;
        $("answer-feedback").textContent = outcome.solved
          ? "Restored saved result: correct answer recorded."
          : "Restored saved result: worked solution shown; this is not counted as a solved answer.";
      }
    }
    $("device-save-status").textContent = "Saved session resumed from this browser. This is device-local progress, not a cloud or Knowledge Snowflake record.";
    updateDeviceSaveControls();
  } catch (error) {
    $("device-save-status").textContent = "Unable to resume saved progress: " + error.message;
  }
}

function clearDeviceProgress() {
  try {
    window.localStorage.removeItem(DEVICE_PROGRESS_KEY);
    $("device-save-status").textContent = "Saved device progress cleared from this browser.";
  } catch {
    $("device-save-status").textContent = "The browser did not allow saved progress to be cleared.";
  }
  updateDeviceSaveControls();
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

function init() {
  $("start-button").addEventListener("click", () => {
    state.lessonId = $("topic").value;
    state.level = $("level").value;
    renderLesson();
  });
  $("check-button").addEventListener("click", submitAnswer);
  $("continue-button").addEventListener("click", advanceQuestion);
  $("solution-button").addEventListener("click", revealSolution);
  $("hint-button").addEventListener("click", () => {
    state.hintsUsed[state.current] = true;
    $("hint").textContent = LESSONS[state.lessonId].questions[state.current].hint;
  });
  $("restart-button").addEventListener("click", renderLesson);
  $("approve-device-save").addEventListener("change", updateDeviceSaveControls);
  $("save-progress-button").addEventListener("click", saveDeviceProgress);
  $("resume-progress-button").addEventListener("click", resumeDeviceProgress);
  $("clear-saved-progress-button").addEventListener("click", clearDeviceProgress);
  $("export-button").addEventListener("click", downloadProgress);
  $("approve-export").addEventListener("change", () => {
    $("export-button").disabled = !$("approve-export").checked;
  });
  $("answer").addEventListener("keydown", event => {
    if (event.key === "Enter" && !$("check-button").hidden) submitAnswer();
  });
  $("export-button").disabled = true;
  updateDeviceSaveControls();
  const commonGroundLink = $("commonground-link");
  if (commonGroundLink && window.location.pathname.includes("/commonground-app/study-buddy")) commonGroundLink.href = "../";
}

if (typeof document !== "undefined") init();
