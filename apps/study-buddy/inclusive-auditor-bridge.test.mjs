import test from "node:test";
import assert from "node:assert/strict";
import { generateKeyPairSync } from "node:crypto";
import {
  createEvidenceIssuer,
  createEvidenceVerifier
} from "./evidence-attestation.mjs";
import {
  createSessionPreferences, normalizeAccessibleMathInput, auditAccessibleDerivation,
  createDualAxisAssessmentBridge, verifyScaffoldNonLeakage
} from "./inclusive-auditor-bridge.mjs";
import { evaluatePR40ObjectiveKPIs } from "./pr40-kpi-gate.mjs";

const steps = [
  { rule: "PRODUCT_RULE", expression: "2*x*sin(x^3) + x^2*D(sin(x^3))" },
  { rule: "CHAIN_RULE", expression: "2*x*sin(x^3) + x^2*cos(x^3)*3*x^2" },
  { rule: "SIMPLIFY", expression: "2*x*sin(x^3) + 3*x^4*cos(x^3)" }
];

function keyPair() {
  const pair = generateKeyPairSync("ed25519");
  return { privateKey: pair.privateKey, publicKey: pair.publicKey };
}

function trustBundle() {
  const derivation = keyPair();
  const transfer = keyPair();
  const rationale = keyPair();
  const issuers = {
    derivation: createEvidenceIssuer({
      evaluatorId: "derivation-auditor-v1", keyId: "test-derivation", privateKey: derivation.privateKey
    }),
    transfer: createEvidenceIssuer({
      evaluatorId: "transfer-evaluator-v1", keyId: "test-transfer", privateKey: transfer.privateKey
    }),
    rationale: createEvidenceIssuer({
      evaluatorId: "rationale-evaluator-v1", keyId: "test-rationale", privateKey: rationale.privateKey
    })
  };
  const verifier = createEvidenceVerifier({
    trustedKeys: {
      "derivation-auditor-v1": { "test-derivation": derivation.publicKey },
      "transfer-evaluator-v1": { "test-transfer": transfer.publicKey },
      "rationale-evaluator-v1": { "test-rationale": rationale.publicKey }
    }
  });
  return { issuers, verifier };
}

function completePrivacySamples() {
  return {
    runtimeStateSamples: [{ eventType: "SESSION_PREFERENCE_SAMPLE", readAloud: true, reducedMotion: true }],
    logSamples: [{ eventType: "ASSESSMENT_COMPLETED", result: "PASS" }],
    provenanceSamples: [{ artifactId: "KPI-TEST-1", sha256: "a".repeat(64), status: "PASS" }]
  };
}

function completeKpiFixtures(extra = {}) {
  return {
    adversarialInvalidDerivations: [{ comprehensionStatus: "NOT_YET_DEMONSTRATED" }],
    transcriptionVariantRecords: [{ constructEvidence: { derivationVerified: true } }],
    scaffoldHintsTested: [{
      hint: "Identify the inner function",
      forbiddenExpressions: ["3*x^2"]
    }],
    transferTestRecords: [{
      comprehensionStatus: "COMPREHENSION_DEMONSTRATED",
      transferVerified: true,
      rationaleVerified: true
    }],
    ...completePrivacySamples(),
    ...extra
  };
}

test("evidence verifier accepts public KeyObjects and SPKI PEM trust anchors", () => {
  const objectPair = keyPair();
  const pemPair = keyPair();
  const objectIssuer = createEvidenceIssuer({
    evaluatorId: "object-key-evaluator", keyId: "object-key",
    privateKey: objectPair.privateKey
  });
  const pemIssuer = createEvidenceIssuer({
    evaluatorId: "pem-key-evaluator", keyId: "pem-key",
    privateKey: pemPair.privateKey
  });
  const verifier = createEvidenceVerifier({
    trustedKeys: {
      "object-key-evaluator": { "object-key": objectPair.publicKey },
      "pem-key-evaluator": {
        "pem-key": pemPair.publicKey.export({ type: "spki", format: "pem" })
      }
    }
  });
  assert.deepEqual(
    verifier.verify(objectIssuer.issue({ verified: true }), "object-key-evaluator"),
    { verified: true }
  );
  assert.deepEqual(
    verifier.verify(pemIssuer.issue({ verified: true }), "pem-key-evaluator"),
    { verified: true }
  );
});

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

test("raw caller booleans are rejected by the dual-axis bridge", () => {
  const { verifier } = trustBundle();
  const bridge = createDualAxisAssessmentBridge({ evidenceVerifier: verifier });
  assert.throws(() => bridge.buildDualAxisAssessmentRecord({
    constructId: "C1",
    sessionPrefs: createSessionPreferences(),
    derivationAuditResult: { derivationCorrect: true, firstFailedStep: null },
    transferAuditResult: { passed: true, unseenStructuralVariant: true },
    rationaleValidated: true
  }), /Missing or malformed signed evidence envelope/);
});

test("derivation-only evidence cannot demonstrate comprehension", () => {
  const { issuers, verifier } = trustBundle();
  const bridge = createDualAxisAssessmentBridge({ evidenceVerifier: verifier });
  const prefs = createSessionPreferences({ stepChunking: true });
  const derivation = auditAccessibleDerivation({ submittedSteps: steps });
  const record = bridge.buildDualAxisAssessmentRecord({
    constructId: "CALC-PRODUCT-CHAIN-01",
    sessionPrefs: prefs,
    derivationEnvelope: issuers.derivation.issue(derivation)
  });
  assert.equal(record.accessAxis.stepChunkingActive, true);
  assert.equal(record.constructAxis.derivationVerified, true);
  assert.equal(record.comprehensionStatus, "INSUFFICIENT_EVIDENCE");
});

test("signed derivation, unseen transfer and rationale are all required", () => {
  const { issuers, verifier } = trustBundle();
  const bridge = createDualAxisAssessmentBridge({ evidenceVerifier: verifier });
  const record = bridge.buildDualAxisAssessmentRecord({
    constructId: "CALC-PRODUCT-CHAIN-01",
    sessionPrefs: createSessionPreferences(),
    derivationEnvelope: issuers.derivation.issue(auditAccessibleDerivation({ submittedSteps: steps })),
    transferEnvelope: issuers.transfer.issue({
      passed: true, unseenStructuralVariant: true, transferTaskId: "TRANSFER-TEST-01"
    }),
    rationaleEnvelope: issuers.rationale.issue({ passed: true, rubricId: "RATIONALE-RUBRIC-01" })
  });
  assert.equal(record.comprehensionStatus, "COMPREHENSION_DEMONSTRATED");
});

test("tampered, untrusted and replayed evidence is rejected", () => {
  const { issuers, verifier } = trustBundle();
  const bridge = createDualAxisAssessmentBridge({ evidenceVerifier: verifier });
  const prefs = createSessionPreferences();
  const valid = issuers.derivation.issue(auditAccessibleDerivation({ submittedSteps: steps }));
  assert.throws(() => bridge.buildDualAxisAssessmentRecord({
    constructId: "C1", sessionPrefs: prefs,
    derivationEnvelope: { ...valid, payload: { ...valid.payload, derivationCorrect: false } }
  }), /digest mismatch/);
  assert.throws(() => bridge.buildDualAxisAssessmentRecord({
    constructId: "C1", sessionPrefs: prefs,
    derivationEnvelope: { ...valid, evaluatorId: "attacker-controlled-evaluator" }
  }), /Unexpected evidence evaluator/);

  const oneUse = issuers.derivation.issue(auditAccessibleDerivation({ submittedSteps: steps }));
  bridge.buildDualAxisAssessmentRecord({ constructId: "C1", sessionPrefs: prefs, derivationEnvelope: oneUse });
  assert.throws(() => bridge.buildDualAxisAssessmentRecord({
    constructId: "C1", sessionPrefs: prefs, derivationEnvelope: oneUse
  }), /replay detected/);
});

test("expired evidence timestamps are rejected", () => {
  const pair = keyPair();
  const issuer = createEvidenceIssuer({
    evaluatorId: "derivation-auditor-v1", keyId: "stale-key", privateKey: pair.privateKey
  });
  const verifier = createEvidenceVerifier({
    trustedKeys: { "derivation-auditor-v1": { "stale-key": pair.publicKey } },
    maxAgeMs: 1,
    now: () => Date.now()
  });
  const stale = issuer.issue({ derivationCorrect: true }, { timestamp: "2020-01-01T00:00:00.000Z" });
  assert.throws(() => verifier.verify(stale, "derivation-auditor-v1"), /timestamp/);
});

test("scaffold guard rejects empty forbidden set and literal target leakage", () => {
  assert.throws(() => verifyScaffoldNonLeakage("Think about the inner function", []), /forbidden-expression set/);
  assert.throws(() => verifyScaffoldNonLeakage("The next term is 3*x^2", ["3*x^2"]), /CONSTRUCT INTEGRITY FAILURE/);
  assert.equal(verifyScaffoldNonLeakage("Identify the inner function first", ["3*x^2"]).passed, true);
});

test("privacy KPI returns INSUFFICIENT_EVIDENCE when any privacy sample is empty", () => {
  const result = evaluatePR40ObjectiveKPIs(completeKpiFixtures({
    logSamples: [],
    provenanceSamples: []
  }));
  assert.equal(result.privacyGate.status, "INSUFFICIENT_EVIDENCE");
  assert.equal(result.readyForIndependentReview, false);
  assert.equal(result.gateDisposition, "HOLD");
  assert.deepEqual(result.missingEvidence, ["logSamples", "provenanceSamples"]);
});

test("privacy KPI rejects unknown and disallowed properties", () => {
  const result = evaluatePR40ObjectiveKPIs(completeKpiFixtures({
    runtimeStateSamples: [{ eventType: "SESSION_PREFERENCE_SAMPLE", learnerDiagnosis: "unknown" }]
  }));
  assert.equal(result.privacyGate.status, "FAILED_VIOLATION");
  assert.equal(result.privacyGate.passed, false);
  assert.equal(result.readyForIndependentReview, false);
});

test("KPI evaluator calculates rates only from complete, non-empty evidence", () => {
  const result = evaluatePR40ObjectiveKPIs(completeKpiFixtures());
  assert.equal(result.metrics.constructIntegrityRate, 1);
  assert.equal(result.metrics.transcriptionFairnessRate, 1);
  assert.equal(result.metrics.nonLeakageRate, 1);
  assert.equal(result.metrics.transferQualificationRate, 1);
  assert.equal(result.readyForIndependentReview, true);
  assert.equal(result.releaseGateCleared, false);
  assert.deepEqual(result.missingEvidence, []);
});

test("missing KPI test arrays are recorded as HOLD with null rates", () => {
  const result = evaluatePR40ObjectiveKPIs({});
  assert.equal(result.metrics.constructIntegrityRate, null);
  assert.equal(result.readyForIndependentReview, false);
  assert.equal(result.gateDisposition, "HOLD");
  assert.ok(result.missingEvidence.includes("adversarialInvalidDerivations"));
});

test("invalid derivation cannot be upgraded by accessibility metadata", () => {
  const { issuers, verifier } = trustBundle();
  const bridge = createDualAxisAssessmentBridge({ evidenceVerifier: verifier });
  const invalid = auditAccessibleDerivation({
    submittedSteps: [{ rule: "PRODUCT_RULE", expression: "2*x*sin(x^3)" }],
    modality: "speech-transcript"
  });
  const record = bridge.buildDualAxisAssessmentRecord({
    constructId: "C1",
    sessionPrefs: createSessionPreferences({ responseModality: "speech-transcript" }),
    derivationEnvelope: issuers.derivation.issue(invalid),
    transferEnvelope: issuers.transfer.issue({
      passed: true, unseenStructuralVariant: true, transferTaskId: "TRANSFER-TEST-02"
    }),
    rationaleEnvelope: issuers.rationale.issue({ passed: true, rubricId: "RATIONALE-RUBRIC-01" })
  });
  assert.equal(record.constructAxis.derivationVerified, false);
  assert.notEqual(record.comprehensionStatus, "COMPREHENSION_DEMONSTRATED");
});
