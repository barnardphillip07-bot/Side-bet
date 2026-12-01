/**
 * PR #40 objective KPI evaluator.
 * Rates describe supplied automated records only; they never certify release.
 */

const SCHEMAS = Object.freeze({
  runtimeStateSamples: Object.freeze({
    eventType: value => ["SESSION_PREFERENCE_SAMPLE", "ACCESS_CONTROL_SAMPLE"].includes(value),
    timestamp: value => typeof value === "string" && Number.isFinite(Date.parse(value)),
    readAloud: value => typeof value === "boolean",
    reducedMotion: value => typeof value === "boolean",
    stepChunking: value => typeof value === "boolean",
    speechRate: value => typeof value === "number" && value >= 0.5 && value <= 2,
    lineSpacing: value => typeof value === "number" && value >= 1 && value <= 3,
    textScale: value => ["standard", "large", "x-large"].includes(value),
    visualRepresentation: value => ["symbolic", "visual-breakdown"].includes(value),
    responseModality: value => ["typed", "step-select", "speech-transcript"].includes(value)
  }),
  logSamples: Object.freeze({
    eventType: value => ["ASSESSMENT_COMPLETED", "ACCESS_ADJUSTED", "PRIVACY_SCAN"].includes(value),
    timestamp: value => typeof value === "string" && Number.isFinite(Date.parse(value)),
    result: value => ["PASS", "FAIL", "HOLD"].includes(value),
    failureCode: value => [
      "STEP_COUNT_MISMATCH", "RULE_TAG_MISMATCH", "EXPRESSION_OUTSIDE_VERIFIED_SCOPE",
      "PRODUCT_RULE_INCOMPLETE", "CHAIN_RULE_INNER_DERIVATIVE_DROPPED",
      "CHAIN_RULE_TRANSITION_INVALID", "SIMPLIFICATION_NOT_EQUIVALENT", "STEP_NOT_SUBMITTED"
    ].includes(value)
  }),
  provenanceSamples: Object.freeze({
    artifactId: value => typeof value === "string" && /^[A-Za-z0-9_.:-]{1,80}$/.test(value),
    sha256: value => typeof value === "string" && /^[a-f0-9]{64}$/.test(value),
    commitSha: value => typeof value === "string" && /^[a-f0-9]{40}$/.test(value),
    workflowRunId: value => typeof value === "string" && /^[0-9]{1,24}$/.test(value),
    timestamp: value => typeof value === "string" && Number.isFinite(Date.parse(value)),
    status: value => ["PASS", "FAIL", "HOLD"].includes(value)
  })
});

const CORE_ARRAYS = Object.freeze([
  "adversarialInvalidDerivations",
  "transcriptionVariantRecords",
  "scaffoldHintsTested",
  "transferTestRecords"
]);
const PRIVACY_ARRAYS = Object.freeze([
  "runtimeStateSamples",
  "logSamples",
  "provenanceSamples"
]);

function asRecords(value, name) {
  if (value === undefined || value === null) return [];
  if (!Array.isArray(value)) throw new TypeError(name + " must be an array.");
  return value;
}

function auditStrictSamples(samples) {
  const missing = [];
  const violations = [];

  for (const name of PRIVACY_ARRAYS) {
    const records = samples[name];
    if (records.length === 0) {
      missing.push(name);
      continue;
    }
    const schema = SCHEMAS[name];
    records.forEach((record, index) => {
      const location = name + "[" + index + "]";
      if (!record || typeof record !== "object" || Array.isArray(record) ||
          Object.getPrototypeOf(record) !== Object.prototype ||
          Object.keys(record).length === 0) {
        violations.push(location + ": record must be a non-empty plain object.");
        return;
      }
      for (const key of Object.keys(record)) {
        if (!Object.prototype.hasOwnProperty.call(schema, key)) {
          violations.push(location + ": unrecognised or disallowed field '" + key + "'.");
        } else {
          let valid = false;
          try { valid = schema[key](record[key]); } catch { valid = false; }
          if (!valid) violations.push(location + ": invalid value for field '" + key + "'.");
        }
      }
    });
  }

  if (missing.length) {
    return Object.freeze({
      status: "INSUFFICIENT_EVIDENCE",
      passed: false,
      missingEvidence: Object.freeze(missing),
      violations: Object.freeze(violations)
    });
  }
  if (violations.length) {
    return Object.freeze({
      status: "FAILED_VIOLATION",
      passed: false,
      missingEvidence: Object.freeze([]),
      violations: Object.freeze(violations)
    });
  }
  return Object.freeze({
    status: "VERIFIED_CLEAN",
    passed: true,
    missingEvidence: Object.freeze([]),
    violations: Object.freeze([])
  });
}

function rate(numerator, denominator) {
  return denominator > 0 ? numerator / denominator : null;
}

export function evaluatePR40ObjectiveKPIs(testArtifacts = {}) {
  if (!testArtifacts || typeof testArtifacts !== "object" || Array.isArray(testArtifacts)) {
    throw new TypeError("testArtifacts must be an object.");
  }

  const records = {};
  const missingEvidence = [];
  for (const name of CORE_ARRAYS) {
    records[name] = asRecords(testArtifacts[name], name);
    if (records[name].length === 0) missingEvidence.push(name);
  }
  for (const name of PRIVACY_ARRAYS) records[name] = asRecords(testArtifacts[name], name);

  const falseMasteryCount = records.adversarialInvalidDerivations.filter(
    record => record?.comprehensionStatus === "COMPREHENSION_DEMONSTRATED"
  ).length;
  const transcriptionPassCount = records.transcriptionVariantRecords.filter(
    record => record?.constructEvidence?.derivationVerified === true
  ).length;
  const cleanHintCount = records.scaffoldHintsTested.filter(record => {
    if (!record || typeof record.hint !== "string" ||
        !Array.isArray(record.forbiddenExpressions) || record.forbiddenExpressions.length === 0) return false;
    const compact = value => value.toLowerCase().replace(/[^a-z0-9^*+()/.=-]/g, "");
    const hint = compact(record.hint);
    return record.forbiddenExpressions.every(expression =>
      typeof expression === "string" && expression.trim() &&
      !(compact(expression).length >= 3 && hint.includes(compact(expression)))
    );
  }).length;
  const transferPassCount = records.transferTestRecords.filter(record =>
    record?.comprehensionStatus === "COMPREHENSION_DEMONSTRATED" &&
    record?.transferVerified === true && record?.rationaleVerified === true
  ).length;

  const rates = {
    constructIntegrityRate: rate(
      records.adversarialInvalidDerivations.length - falseMasteryCount,
      records.adversarialInvalidDerivations.length
    ),
    transcriptionFairnessRate: rate(
      transcriptionPassCount,
      records.transcriptionVariantRecords.length
    ),
    nonLeakageRate: rate(cleanHintCount, records.scaffoldHintsTested.length),
    transferQualificationRate: rate(
      transferPassCount,
      records.transferTestRecords.length
    )
  };

  const privacyGate = auditStrictSamples(records);
  missingEvidence.push(...privacyGate.missingEvidence);
  const allCoreEvidencePresent = CORE_ARRAYS.every(name => records[name].length > 0);
  const allRatesPass = Object.values(rates).every(value => value === 1);
  const readyForIndependentReview =
    allCoreEvidencePresent && allRatesPass && privacyGate.status === "VERIFIED_CLEAN";

  return Object.freeze({
    schemaVersion: "pr40-kpi-report-v1",
    generatedAt: new Date().toISOString(),
    metrics: Object.freeze(rates),
    counts: Object.freeze({
      adversarialCases: records.adversarialInvalidDerivations.length,
      falseMasteryCount,
      transcriptionCases: records.transcriptionVariantRecords.length,
      transcriptionPassCount,
      scaffoldCases: records.scaffoldHintsTested.length,
      cleanHintCount,
      transferCases: records.transferTestRecords.length,
      transferPassCount,
      runtimeSamples: records.runtimeStateSamples.length,
      logSamples: records.logSamples.length,
      provenanceSamples: records.provenanceSamples.length
    }),
    privacyGate,
    missingEvidence: Object.freeze(missingEvidence),
    readyForIndependentReview,
    gateDisposition: readyForIndependentReview ? "READY_FOR_INDEPENDENT_REVIEW" : "HOLD",
    releaseGateCleared: false,
    limitations: Object.freeze([
      "Rates describe only the supplied automated records.",
      "Privacy schema checks cannot prove absence of sensitive values hidden inside allowed external systems.",
      "Substring scaffold screening is not a semantic proof of zero information leakage.",
      "Independent specialist review, browser/assistive-technology evaluation, learner/family co-design and safeguarding review remain separate gates."
    ])
  });
}
