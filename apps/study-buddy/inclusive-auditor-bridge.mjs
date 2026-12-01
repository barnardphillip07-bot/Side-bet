/**
 * inclusive-auditor-bridge.mjs
 * SB-INCLUSIVE-LEARNING-001 / Dual-Axis Assessment Bridge.
 * Prototype only: no diagnostic inference, persistent learner profile, or release-gate claim.
 */
import { auditDerivation } from "./derivation-auditor.js";

const PREFERENCE_DEFAULTS = Object.freeze({
  readAloud: false,
  speechRate: 1,
  lineSpacing: 1.5,
  textScale: "standard",
  reducedMotion: true,
  stepChunking: false,
  visualRepresentation: "symbolic",
  responseModality: "typed"
});
const MODALITIES = new Set(["typed", "step-select", "speech-transcript"]);
const TEXT_SCALES = new Set(["standard", "large", "x-large"]);
const VISUAL_MODES = new Set(["symbolic", "visual-breakdown"]);
const FRICTION_CODES = new Set(["none", "input-correction", "audio-unavailable", "display-adjustment", "user-paused"]);

function assertBoolean(value, key) {
  if (typeof value !== "boolean") throw new TypeError(`Preference '${key}' must be boolean.`);
}
function freezeRecord(value) {
  return Object.freeze(value);
}

export function createSessionPreferences(overrides = {}) {
  if (!overrides || typeof overrides !== "object" || Array.isArray(overrides)) {
    throw new TypeError("Session preferences must be a plain object.");
  }
  const allowed = new Set(Object.keys(PREFERENCE_DEFAULTS));
  const state = { ...PREFERENCE_DEFAULTS };
  for (const [key, value] of Object.entries(overrides)) {
    if (!allowed.has(key)) throw new Error(`GOVERNANCE VIOLATION: Disallowed preference key '${key}'.`);
    state[key] = value;
  }
  for (const key of ["readAloud", "reducedMotion", "stepChunking"]) assertBoolean(state[key], key);
  if (!Number.isFinite(state.speechRate) || state.speechRate < 0.5 || state.speechRate > 2) {
    throw new RangeError("speechRate must be between 0.5 and 2.");
  }
  if (!Number.isFinite(state.lineSpacing) || state.lineSpacing < 1 || state.lineSpacing > 3) {
    throw new RangeError("lineSpacing must be between 1 and 3.");
  }
  if (!TEXT_SCALES.has(state.textScale)) throw new Error("Unsupported textScale.");
  if (!VISUAL_MODES.has(state.visualRepresentation)) throw new Error("Unsupported visualRepresentation.");
  if (!MODALITIES.has(state.responseModality)) throw new Error("Unsupported responseModality.");
  return freezeRecord(state);
}

/**
 * Conservative speech/transcription normalisation.
 * It changes only explicitly recognised operator/notation phrases; it does not
 * infer omitted coefficients, variables, exponents, brackets, or derivative terms.
 * The Math.js restricted parser remains the final syntax/scope authority.
 */
export function normalizeAccessibleMathInput(rawInput, modality = "typed") {
  if (typeof rawInput !== "string" || rawInput.trim().length === 0) {
    return freezeRecord({ normalized: "", transcriptionAdjusted: false, modality });
  }
  if (!MODALITIES.has(modality)) throw new Error("Unsupported response modality.");
  if (rawInput.length > 500) throw new RangeError("Input exceeds the 500-character assessment limit.");
  const original = rawInput;
  let expr = rawInput.normalize("NFKC").trim().toLowerCase();
  expr = expr
    .replace(/²/g, "^2").replace(/³/g, "^3")
    .replace(/×/g, "*").replace(/÷/g, "/")
    .replace(/\bto the power of\s*(\d+)\b/g, "^$1")
    .replace(/\bsquared\b/g, "^2")
    .replace(/\bcubed\b/g, "^3")
    .replace(/\btimes\b/g, "*")
    .replace(/\bmultiplied by\b/g, "*")
    .replace(/\bplus\b/g, "+")
    .replace(/\bminus\b/g, "-")
    .replace(/\bsine\s+of\s+([a-z][a-z0-9]*(?:\s*(?:\^\s*\d+))?)/g, "sin($1)")
    .replace(/\bcosine\s+of\s+([a-z][a-z0-9]*(?:\s*(?:\^\s*\d+))?)/g, "cos($1)")
    .replace(/\s+/g, " ")
    .replace(/\bd\s*\(/g, "D("); // Preserve the authored deferred-derivative marker.
  return freezeRecord({
    normalized: expr,
    transcriptionAdjusted: expr !== original,
    modality
  });
}

export function auditAccessibleDerivation({ lessonId = "productChain", submittedSteps = [], modality = "typed" } = {}) {
  if (!MODALITIES.has(modality)) throw new Error("Unsupported response modality.");
  if (!Array.isArray(submittedSteps)) throw new TypeError("submittedSteps must be an array.");
  let adjusted = false;
  const normalizedSteps = submittedSteps.map(step => {
    if (!step || typeof step.expression !== "string") return step;
    const result = normalizeAccessibleMathInput(step.expression, modality);
    adjusted ||= result.transcriptionAdjusted;
    return { ...step, expression: result.normalized };
  });
  const derivation = auditDerivation({ lessonId, submittedSteps: normalizedSteps });
  return freezeRecord({
    ...derivation,
    modalityUsed: modality,
    transcriptionNormalized: adjusted
  });
}

export function verifyScaffoldNonLeakage(hintText, forbiddenExpressions = []) {
  if (typeof hintText !== "string" || !hintText.trim()) throw new TypeError("A non-empty scaffold hint is required.");
  if (!Array.isArray(forbiddenExpressions) || forbiddenExpressions.length === 0 ||
      forbiddenExpressions.some(value => typeof value !== "string" || !value.trim())) {
    throw new Error("A non-empty, explicit forbidden-expression set is required; an empty set cannot establish non-leakage.");
  }
  const compact = value => value.toLowerCase().replace(/[^a-z0-9^*+()/.=-]/g, "");
  const hint = compact(hintText);
  const leaks = forbiddenExpressions.filter(expression => {
    const target = compact(expression);
    return target.length >= 3 && hint.includes(target);
  });
  if (leaks.length) {
    throw new Error("CONSTRUCT INTEGRITY FAILURE: Scaffold contains a forbidden target expression or fragment.");
  }
  return freezeRecord({ passed: true, method: "conservative-normalized-substring-screen", limitations: "Not a semantic proof of zero leakage; human review and adversarial tests remain required." });
}

export function buildDualAxisAssessmentRecord({
  constructId,
  sessionPrefs,
  derivationAuditResult,
  transferAuditResult = null,
  rationaleValidated = false,
  accessFrictionCode = "none"
} = {}) {
  if (typeof constructId !== "string" || !constructId.trim()) throw new TypeError("constructId is required.");
  if (!sessionPrefs || !MODALITIES.has(sessionPrefs.responseModality)) throw new TypeError("Validated sessionPrefs are required.");
  if (!FRICTION_CODES.has(accessFrictionCode)) throw new Error("accessFrictionCode must be a permitted non-diagnostic code.");
  const derivationValid = derivationAuditResult?.derivationCorrect === true &&
    derivationAuditResult?.firstFailedStep === null;
  const transferValid = transferAuditResult?.passed === true &&
    transferAuditResult?.unseenStructuralVariant === true;
  const rationaleValid = rationaleValidated === true;

  let comprehensionStatus = "NOT_YET_DEMONSTRATED";
  if (!derivationAuditResult) comprehensionStatus = "INSUFFICIENT_EVIDENCE";
  if (derivationValid && transferValid && rationaleValid) comprehensionStatus = "COMPREHENSION_DEMONSTRATED";

  return freezeRecord({
    constructId,
    accessAxis: freezeRecord({
      modalityUsed: derivationAuditResult?.modalityUsed ?? sessionPrefs.responseModality,
      transcriptionNormalized: derivationAuditResult?.transcriptionNormalized === true,
      stepChunkingActive: sessionPrefs.stepChunking,
      readAloudActive: sessionPrefs.readAloud,
      visualRepresentation: sessionPrefs.visualRepresentation,
      accessFrictionCode
    }),
    constructAxis: freezeRecord({
      derivationVerified: derivationValid,
      firstFailedStep: derivationAuditResult?.firstFailedStep ?? null,
      failureCode: derivationAuditResult?.failureCode ?? null,
      transferVerified: transferValid,
      rationaleVerified: rationaleValid
    }),
    comprehensionStatus
  });
}
