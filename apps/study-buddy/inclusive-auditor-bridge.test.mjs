import test from "node:test";
import assert from "node:assert/strict";
import {
  createSessionPreferences, normalizeAccessibleMathInput, auditAccessibleDerivation,
  buildDualAxisAssessmentRecord, verifyScaffoldNonLeakage
} from "./inclusive-auditor-bridge.mjs";
import { evaluatePR40ObjectiveKPIs } from "./pr40-kpi-gate.mjs";

const steps = [
  { rule: "PRODUCT_RULE", expression: "2*x*sin(x^3) + x^2*D(sin(x^3))" },
  { rule: "CHAIN_RULE", expression: "2*x*sin(x^3) + x^2*cos(x^3)*3*x^2" },
  { rule: "SIMPLIFY", expression: "2*x*sin(x^3) + 3*x^4*cos(x^3)" }
];

test("session preferences reject diagnosis keys and invalid values", () => {
  assert.throws(() => createSessionPreferences({ diagnosis: "dyslexia" }), /GOVERNANCE VIOLATION/);
  assert.throws(() => createSessionPreferences({ speechRate: 9 }), /speechRate/);
  assert.throws(() => createSessionPreferences({ stepChunking: "yes" }), /boolean/);
  assert.equal(createSessionPreferences({ stepChunking: true }).stepChunking, true);
});

test("normalisation preserves mathematical operators and does not invent omitted terms", () => {
  const spoken = normalizeAccessibleMathInput("2 times x times sine of x cubed", "speech-transcript");
  assert.equal(spoken.normalized, "2 * x * sin(x^3)");
  assert.equal(spoken.transcriptionAdjusted, true);
  assert.equal(normalizeAccessibleMathInput("x +", "typed").normalized, "x +");
});

test("typed, chunked and speech-transcript inputs use the same construct evaluator", () => {
  const typed = auditAccessibleDerivation({ submittedSteps: steps, modality: "typed" });
  const chunked = auditAccessibleDerivation({ submittedSteps: steps, modality: "step-select" });
  const speech = auditAccessibleDerivation({
    submittedSteps: steps.map(s => ({ ...s, expression: s.expression.replaceAll("*", " times ") })),
    modality: "speech-transcript"
  });
  assert.equal(typed.derivationCorrect, true);
  assert.equal(chunked.derivationCorrect, typed.derivationCorrect);
  assert.equal(speech.derivationCorrect, typed.derivationCorrect);
});

test("dual axes remain separate and correct derivation alone is not comprehension", () => {
  const prefs = createSessionPreferences({ stepChunking: true, responseModality: "typed" });
  const derivation = auditAccessibleDerivation({ submittedSteps: steps, modality: "typed" });
  const record = buildDualAxisAssessmentRecord({ constructId: "CALC-PRODUCT-CHAIN-01", sessionPrefs: prefs, derivationAuditResult: derivation });
  assert.equal(record.accessAxis.stepChunkingActive, true);
  assert.equal(record.constructAxis.derivationVerified, true);
  assert.equal(record.comprehensionStatus, "NOT_YET_DEMONSTRATED");
  const mastered = buildDualAxisAssessmentRecord({
    constructId: "CALC-PRODUCT-CHAIN-01", sessionPrefs: prefs, derivationAuditResult: derivation,
    transferAuditResult: { passed: true, unseenStructuralVariant: true }, rationaleValidated: true
  });
  assert.equal(mastered.comprehensionStatus, "COMPREHENSION_DEMONSTRATED");
});

test("transfer must be unseen and rationale must pass", () => {
  const prefs = createSessionPreferences();
  const derivation = auditAccessibleDerivation({ submittedSteps: steps });
  const record = buildDualAxisAssessmentRecord({
    constructId: "C1", sessionPrefs: prefs, derivationAuditResult: derivation,
    transferAuditResult: { passed: true, unseenStructuralVariant: false }, rationaleValidated: true
  });
  assert.equal(record.comprehensionStatus, "NOT_YET_DEMONSTRATED");
});

test("scaffold guard rejects empty forbidden set and literal target leakage", () => {
  assert.throws(() => verifyScaffoldNonLeakage("Think about the inner function", []), /forbidden-expression set/);
  assert.throws(() => verifyScaffoldNonLeakage("The next term is 3*x^2", ["3*x^2"]), /LEAKAGE/);
  assert.equal(verifyScaffoldNonLeakage("Identify the inner function first", ["3*x^2"]).passed, true);
});

test("KPI evaluator refuses empty evidence and requires transfer plus privacy gate", () => {
  assert.throws(() => evaluatePR40ObjectiveKPIs({}), /must contain at least one/);
  const result = evaluatePR40ObjectiveKPIs({
    adversarialInvalidDerivations: [{ comprehensionStatus: "NOT_YET_DEMONSTRATED" }],
    transcriptionVariantRecords: [{ constructEvidence: { derivationVerified: true } }],
    scaffoldHintsTested: [{ hint: "Identify the inner function", forbiddenExpressions: ["3*x^2"] }],
    transferTestRecords: [{ comprehensionStatus: "COMPREHENSION_DEMONSTRATED", transferVerified: true, rationaleVerified: true }],
    runtimeStateSamples: [{ readAloud: true }],
    logSamples: [],
    provenanceSamples: []
  });
  assert.equal(result.readyForIndependentReview, true);
  assert.equal(result.releaseGateCleared, false);
  const privacyFailure = evaluatePR40ObjectiveKPIs({
    adversarialInvalidDerivations: [{ comprehensionStatus: "NOT_YET_DEMONSTRATED" }],
    transcriptionVariantRecords: [{ constructEvidence: { derivationVerified: true } }],
    scaffoldHintsTested: [{ hint: "Identify the inner function", forbiddenExpressions: ["3*x^2"] }],
    transferTestRecords: [{ comprehensionStatus: "COMPREHENSION_DEMONSTRATED", transferVerified: true, rationaleVerified: true }],
    runtimeStateSamples: [{ learnerDiagnosis: "unknown" }]
  });
  assert.equal(privacyFailure.privacyGate.passed, false);
  assert.equal(privacyFailure.readyForIndependentReview, false);
});

test("invalid derivation cannot be upgraded by accessibility metadata", () => {
  const prefs = createSessionPreferences({ responseModality: "speech-transcript" });
  const invalid = auditAccessibleDerivation({ submittedSteps: [{ rule: "PRODUCT_RULE", expression: "2*x*sin(x^3)" }], modality: "speech-transcript" });
  const record = buildDualAxisAssessmentRecord({ constructId: "C1", sessionPrefs: prefs, derivationAuditResult: invalid, transferAuditResult: { passed: true, unseenStructuralVariant: true }, rationaleValidated: true });
  assert.equal(record.constructAxis.derivationVerified, false);
  assert.notEqual(record.comprehensionStatus, "COMPREHENSION_DEMONSTRATED");
});
