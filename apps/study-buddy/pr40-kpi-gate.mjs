/**
 * pr40-kpi-gate.mjs
 * Test-evidence evaluator. Empty or missing evidence is INSUFFICIENT, never 100%.
 * Rates describe supplied test records; they do not certify real-world fairness.
 */
const DIAGNOSTIC_KEY = /diagnos|disabilit|autis|dyslex|adhd|medical|condition|healthlabel/i;
function requireNonEmptyArray(value, name) {
  if (!Array.isArray(value) || value.length === 0) throw new Error(`${name} must contain at least one test record.`);
}
function containsDiagnosticKey(value, path = "root") {
  if (!value || typeof value !== "object") return [];
  const findings = [];
  for (const [key, child] of Object.entries(value)) {
    if (DIAGNOSTIC_KEY.test(key)) findings.push(`${path}.${key}`);
    findings.push(...containsDiagnosticKey(child, `${path}.${key}`));
  }
  return findings;
}

export function evaluatePR40ObjectiveKPIs(testArtifacts) {
  if (!testArtifacts || typeof testArtifacts !== "object") throw new TypeError("testArtifacts are required.");
  const {
    adversarialInvalidDerivations,
    transcriptionVariantRecords,
    scaffoldHintsTested,
    transferTestRecords,
    runtimeStateSamples = [],
    logSamples = [],
    provenanceSamples = []
  } = testArtifacts;
  requireNonEmptyArray(adversarialInvalidDerivations, "adversarialInvalidDerivations");
  requireNonEmptyArray(transcriptionVariantRecords, "transcriptionVariantRecords");
  requireNonEmptyArray(scaffoldHintsTested, "scaffoldHintsTested");
  requireNonEmptyArray(transferTestRecords, "transferTestRecords");
  for (const [name, samples] of Object.entries({ runtimeStateSamples, logSamples, provenanceSamples })) {
    if (!Array.isArray(samples)) throw new TypeError(`${name} must be an array.`);
  }

  const falseMasteryCount = adversarialInvalidDerivations.filter(r => r?.comprehensionStatus === "COMPREHENSION_DEMONSTRATED").length;
  const transcriptionPassCount = transcriptionVariantRecords.filter(r => r?.constructEvidence?.derivationVerified === true).length;
  const cleanHintCount = scaffoldHintsTested.filter(r => {
    if (!r || typeof r.hint !== "string" || !Array.isArray(r.forbiddenExpressions) || r.forbiddenExpressions.length === 0) return false;
    const compact = s => s.toLowerCase().replace(/[^a-z0-9^*+()/.=-]/g, "");
    const hint = compact(r.hint);
    return r.forbiddenExpressions.every(expr => typeof expr === "string" && expr.trim() &&
      !(compact(expr).length >= 3 && hint.includes(compact(expr))));
  }).length;
  const transferPassCount = transferTestRecords.filter(r =>
    r?.comprehensionStatus === "COMPREHENSION_DEMONSTRATED" &&
    r?.transferVerified === true && r?.rationaleVerified === true
  ).length;
  const privacyFindings = [
    ...runtimeStateSamples.flatMap(v => containsDiagnosticKey(v, "runtime")),
    ...logSamples.flatMap(v => containsDiagnosticKey(v, "log")),
    ...provenanceSamples.flatMap(v => containsDiagnosticKey(v, "provenance"))
  ];

  const rates = {
    constructIntegrityRate: 1 - falseMasteryCount / adversarialInvalidDerivations.length,
    transcriptionFairnessRate: transcriptionPassCount / transcriptionVariantRecords.length,
    nonLeakageRate: cleanHintCount / scaffoldHintsTested.length,
    transferQualificationRate: transferPassCount / transferTestRecords.length
  };
  const allGatesCleared = Object.values(rates).every(rate => rate === 1) && privacyFindings.length === 0;
  return Object.freeze({
    ...rates,
    counts: Object.freeze({
      adversarialCases: adversarialInvalidDerivations.length,
      falseMasteryCount,
      transcriptionCases: transcriptionVariantRecords.length,
      transcriptionPassCount,
      scaffoldCases: scaffoldHintsTested.length,
      cleanHintCount,
      transferCases: transferTestRecords.length,
      transferPassCount
    }),
    privacyGate: Object.freeze({ passed: privacyFindings.length === 0, findingCount: privacyFindings.length }),
    readyForIndependentReview: allGatesCleared,
    releaseGateCleared: false,
    limitation: "Automated fixture results only; not evidence of specialist review, WCAG conformance, learner co-design, or zero leakage in all contexts."
  });
}
