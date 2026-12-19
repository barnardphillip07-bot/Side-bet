/**
 * Candidate-only adapter for the existing C4PO Study Buddy mentorship engine.
 *
 * It creates no network client, database, local store or fallback provider.
 * All runtime, protection, consent, provenance and verification services are
 * injected and independently checked. The learner UI does not import this
 * module until the runtime boundary is authenticated and separately approved.
 */

export const C4PO_ADAPTER_CONTRACT = "DINGOOS-SB-C4PO-ADAPTER-CONTRACT-001/0.1.0";

const ACTIONS = new Set(["ALLOW", "PAUSE", "HUMAN_SUPPORT", "BLOCK"]);
const TASK_CLASSES = new Set(["LEARNING_TASK", "RESEARCH", "ENGINEERING", "CODE_CHANGE"]);
const PRIOR_ART_CLASSES = new Set(["RESEARCH", "ENGINEERING", "CODE_CHANGE"]);
const SHA256 = /^[a-f0-9]{64}$/i;
const REQUIRED_EXCLUSIONS = [
  "raw_conversation_transcript",
  "diagnosis_labels",
  "sensitive_disclosures"
];
const FORBIDDEN_KEYS = new Set([
  "rawconversationtranscript", "conversationtranscript", "rawtranscript",
  "diagnosis", "diagnosislabel", "sensitivedisclosure",
  "behaviourscore", "behaviorscore", "engagementscore",
  "answerkey", "solutionkey", "rawmessage", "learnermessage", "rawanswer",
  "learneranswer", "rawresponse"
]);

const REQUIRED = {
  protection: ["screenInput", "screenOutput", "safeResponse"],
  learnerContinuity: ["loadApprovedContext", "appendApprovedLearningRecord"],
  c4poRuntime: ["analyseEphemeral"],
  teacher: ["composeEphemeral"],
  evidenceVerifier: ["verify"],
  provenanceVerifier: ["verifyContextReceipt", "verifyWriteReceipt", "verifyPriorArtReceipt"],
  consentVerifier: ["verifyConsent"],
  processingBoundaryVerifier: ["verifyEphemeralProcessing"],
  attestationVerifier: ["verifyEvidenceAttestation"]
};

function requireProvider(name, provider, methods) {
  if (!provider || methods.some(method => typeof provider[method] !== "function")) {
    throw new TypeError(name + " provider must implement: " + methods.join(", "));
  }
}

function requireText(value, name) {
  if (typeof value !== "string" || !value.trim()) {
    throw new TypeError(name + " must be a non-empty string.");
  }
  return value.trim();
}

function requireVerified(result, name) {
  if (!result || result.accepted !== true ||
      typeof result.verificationRef !== "string" || !result.verificationRef.trim() ||
      typeof result.verifierId !== "string" || !result.verifierId.trim()) {
    throw new Error(name + " did not return an independently verified receipt.");
  }
  return result;
}

function assertNoSensitiveFields(value, path = "record", seen = new WeakSet()) {
  if (!value || typeof value !== "object") return;
  if (seen.has(value)) throw new Error("Cyclic learner payload is not accepted.");
  seen.add(value);
  for (const [key, child] of Object.entries(value)) {
    const normalized = key.toLowerCase().replace(/[_-]/g, "");
    if (FORBIDDEN_KEYS.has(normalized)) {
      throw new Error("Sensitive learner field is prohibited: " + path + "." + key);
    }
    assertNoSensitiveFields(child, path + "." + key, seen);
  }
  seen.delete(value);
}

function assertEphemeralBoundary(receipt, providerRef, stage) {
  requireVerified(receipt, stage + " processing-boundary verifier");
  if (receipt.providerRef !== providerRef || receipt.rawInputPersistence !== "NONE") {
    throw new Error(stage + " provider is not verified for ephemeral-only input handling.");
  }
}

function assertAnalysis(analysis) {
  if (!analysis || !["PROPOSED", "UNVERIFIED"].includes(analysis.epistemicStatus) ||
      analysis.verified === true || analysis.certified === true) {
    throw new Error("C4PO analysis must remain PROPOSED or UNVERIFIED and cannot self-certify.");
  }
  for (const field of ["known", "assumptions", "inferences", "uncertainties", "unknowns", "evidenceRefs"]) {
    if (!Array.isArray(analysis[field])) {
      throw new TypeError("C4PO analysis must include an array for " + field + ".");
    }
  }
  if (analysis.known.length > 0 && analysis.evidenceRefs.length === 0) {
    throw new Error("Known claims require source-linked evidence references.");
  }
  for (const ref of analysis.evidenceRefs) {
    requireText(ref.sourceRef, "evidenceRefs.sourceRef");
    requireText(String(ref.version ?? ""), "evidenceRefs.version");
    if (typeof ref.sha256 !== "string" || !SHA256.test(ref.sha256)) {
      throw new Error("Every evidence reference requires a 64-character SHA-256 digest.");
    }
  }
  return analysis;
}

function assertSpecification(specification) {
  if (!specification || !Array.isArray(specification.successCriteria) ||
      specification.successCriteria.length === 0 ||
      !Array.isArray(specification.constraints)) {
    throw new Error("Research/engineering tasks require a falsifiable specification with successCriteria and constraints.");
  }
  for (const criterion of specification.successCriteria) requireText(criterion, "success criterion");
}

function assertPriorArtReceipt(receipt) {
  if (!receipt || receipt.coverageComplete !== true ||
      typeof receipt.scope !== "string" || !receipt.scope.trim() ||
      !Array.isArray(receipt.sourcesInspected) || receipt.sourcesInspected.length === 0 ||
      typeof receipt.receiptRef !== "string" || !receipt.receiptRef.trim()) {
    throw new Error("Research/engineering tasks require a complete, scoped prior-art receipt.");
  }
}

function assertWriteReceipt(receipt) {
  if (!receipt || receipt.accepted !== true ||
      typeof receipt.recordRef !== "string" || !receipt.recordRef.trim() ||
      typeof receipt.objectRef !== "string" || !receipt.objectRef.trim() ||
      !Number.isInteger(receipt.version) || receipt.version < 1 ||
      typeof receipt.sha256 !== "string" || !SHA256.test(receipt.sha256) ||
      typeof receipt.receiptRef !== "string" || !receipt.receiptRef.trim()) {
    throw new Error("Learner continuity writer did not return an exact object/version/SHA-256 receipt.");
  }
}

function assertDistinct(providers) {
  const groups = [
    ["c4poRuntime", "evidenceVerifier"],
    ["c4poRuntime", "teacher"],
    ["c4poRuntime", "learnerContinuity"],
    ["evidenceVerifier", "attestationVerifier"],
    ["learnerContinuity", "provenanceVerifier"]
  ];
  for (const [left, right] of groups) {
    if (providers[left] === providers[right]) {
      throw new Error(left + " and " + right + " must remain separate trust boundaries.");
    }
  }
}

export function createC4POStudyBuddyAdapters(providers = {}) {
  for (const [name, methods] of Object.entries(REQUIRED)) {
    requireProvider(name, providers[name], methods);
  }
  assertDistinct(providers);

  const {
    protection, learnerContinuity, c4poRuntime, teacher, evidenceVerifier,
    provenanceVerifier, consentVerifier, processingBoundaryVerifier,
    attestationVerifier
  } = providers;

  const protectionAdapter = Object.freeze({
    async screenInput(request) {
      const result = await protection.screenInput(request);
      if (!result || !ACTIONS.has(result.action)) throw new Error("Invalid input-protection decision.");
      return result;
    },
    async screenOutput(request) {
      const result = await protection.screenOutput(request);
      if (!result || !ACTIONS.has(result.action)) throw new Error("Invalid output-protection decision.");
      return result;
    },
    async safeResponse(request) {
      return requireText(await protection.safeResponse(request), "safe protection response");
    }
  });

  const continuityAdapter = Object.freeze({
    async loadApprovedContext(request) {
      if (request?.approvedOnly !== true) throw new Error("Approved-only context retrieval is mandatory.");
      const memory = await learnerContinuity.loadApprovedContext({ ...request, approvedOnly: true });
      if (!memory || !Array.isArray(memory.records) || !Array.isArray(memory.provenance)) {
        throw new Error("Learner continuity provider returned an invalid context envelope.");
      }
      if (!memory.coverageReceipt) throw new Error("Context coverage receipt is required.");
      assertNoSensitiveFields(memory.records, "approvedContext.records");
      assertNoSensitiveFields(memory.provenance, "approvedContext.provenance");
      requireVerified(
        await provenanceVerifier.verifyContextReceipt({
          receipt: memory.coverageReceipt, records: memory.records, provenance: memory.provenance
        }),
        "Knowledge Snowflake context coverage"
      );
      return {
        records: memory.records,
        provenance: memory.provenance,
        coverageReceipt: memory.coverageReceipt
      };
    },

    async appendApprovedLearningRecord({ record, consentToken, idempotencyKey } = {}) {
      requireText(consentToken, "consentToken");
      requireText(idempotencyKey, "idempotencyKey");
      if (!record || record.contentClass !== "LEARNER_APPROVED_LEARNING_SUMMARY") {
        throw new Error("Only a learner-approved minimal learning summary may be persisted.");
      }
      for (const exclusion of REQUIRED_EXCLUSIONS) {
        if (!Array.isArray(record.excludedByDefault) || !record.excludedByDefault.includes(exclusion)) {
          throw new Error("Learning summary must explicitly exclude " + exclusion + ".");
        }
      }
      requireText(record.summary, "learning summary");
      requireText(record.learnerRef, "learning summary learnerRef");
      requireText(record.sessionId, "learning summary sessionId");
      assertNoSensitiveFields(record, "learningSummary");
      const consent = requireVerified(
        await consentVerifier.verifyConsent({
          token: consentToken,
          learnerRef: record.learnerRef,
          sessionId: record.sessionId,
          purpose: "LEARNER_APPROVED_LEARNING_SUMMARY"
        }),
        "learner consent verifier"
      );
      if (typeof consent.consentRef !== "string" || !consent.consentRef.trim()) {
        throw new Error("Consent verifier must return a reference; raw consent tokens are not persistence metadata.");
      }
      const write = await learnerContinuity.appendApprovedLearningRecord({
        record,
        consentRef: consent.consentRef,
        idempotencyKey
      });
      const receipt = write?.receipt ?? write;
      assertWriteReceipt(receipt);
      const verification = requireVerified(
        await provenanceVerifier.verifyWriteReceipt({ receipt, record, idempotencyKey }),
        "Knowledge Snowflake write receipt"
      );
      return {
        accepted: true,
        recordRef: receipt.recordRef,
        provenance: [receipt.receiptRef, verification.verificationRef]
      };
    }
  });

  const reasonerAdapter = Object.freeze({
    async analyse(request) {
      requireText(request?.objective, "objective");
      requireText(request?.message, "message");
      if (!request.approvedContext || !Array.isArray(request.approvedContext.records)) {
        throw new Error("Approved, provenance-bearing context is required before C4PO reasoning.");
      }
      const taskClass = request.taskClass ?? "LEARNING_TASK";
      if (!TASK_CLASSES.has(taskClass)) throw new Error("Unsupported task class.");
      if (request.authorityScope !== "LEARNING_ONLY") {
        throw new Error("C4PO Study Buddy adapter is restricted to learning-only authority.");
      }
      if (PRIOR_ART_CLASSES.has(taskClass)) {
        assertSpecification(request.specification);
        assertPriorArtReceipt(request.priorArtReceipt);
        requireVerified(
          await provenanceVerifier.verifyPriorArtReceipt(request.priorArtReceipt),
          "prior-art reconciliation"
        );
      }
      const boundary = await processingBoundaryVerifier.verifyEphemeralProcessing({
        stage: "C4PO_ANALYSIS",
        providerRef: requireText(c4poRuntime.providerRef, "C4PO runtime providerRef"),
        policy: "RAW_LEARNER_INPUT_EPHEMERAL_ONLY"
      });
      assertEphemeralBoundary(boundary, c4poRuntime.providerRef, "C4PO analysis");
      const analysis = await c4poRuntime.analyseEphemeral({
        ...request,
        persistence: "FORBIDDEN",
        rawInputPersistence: "NONE"
      });
      return assertAnalysis(analysis);
    }
  });

  const teacherAdapter = Object.freeze({
    async compose(request) {
      const boundary = await processingBoundaryVerifier.verifyEphemeralProcessing({
        stage: "C4PO_TEACHING",
        providerRef: requireText(teacher.providerRef, "teacher providerRef"),
        policy: "RAW_LEARNER_INPUT_EPHEMERAL_ONLY"
      });
      assertEphemeralBoundary(boundary, teacher.providerRef, "Teaching");
      const teaching = await teacher.composeEphemeral({
        ...request,
        persistence: "FORBIDDEN",
        rawInputPersistence: "NONE"
      });
      if (!teaching || typeof teaching.response !== "string" || !teaching.response.trim()) {
        throw new Error("Teacher provider must return a non-empty response.");
      }
      return teaching;
    }
  });

  const evidenceVerifierAdapter = Object.freeze({
    async verify(envelope, kind) {
      const result = await evidenceVerifier.verify(envelope, kind);
      if (!result || typeof result !== "object") throw new Error("Evidence verifier returned no result.");
      const attestation = requireVerified(
        await attestationVerifier.verifyEvidenceAttestation({ envelope, result, kind }),
        "independent evidence attestation"
      );
      if (envelope?.evidenceDigest && attestation.evidenceDigest !== envelope.evidenceDigest) {
        throw new Error("Evidence attestation digest does not match the submitted envelope.");
      }
      return { ...result, attestation };
    }
  });

  return Object.freeze({
    contractVersion: C4PO_ADAPTER_CONTRACT,
    status: "CANDIDATE_ONLY_NOT_AUTHENTICATED",
    protection: protectionAdapter,
    continuity: continuityAdapter,
    reasoner: reasonerAdapter,
    teacher: teacherAdapter,
    evidenceVerifier: evidenceVerifierAdapter
  });
}
