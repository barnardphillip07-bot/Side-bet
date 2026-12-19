/**
 * C4PO Study Buddy mentorship orchestration boundary.
 *
 * This module is a deterministic orchestration shell. It does not contain an
 * LLM, canonical C4PO implementation, safety classifier, proof checker, or
 * Knowledge Snowflake adapter. Those are injected, independently governed
 * dependencies. No learner record is persisted by default.
 */

const REQUIRED = {
  protection: ["screenInput", "screenOutput", "safeResponse"],
  continuity: ["loadApprovedContext", "appendApprovedLearningRecord"],
  reasoner: ["analyse"],
  teacher: ["compose"],
  evidenceVerifier: ["verify"]
};

const ACTIONS = new Set(["ALLOW", "PAUSE", "HUMAN_SUPPORT", "BLOCK"]);
const COMPREHENSION = Object.freeze({
  INSUFFICIENT_EVIDENCE: "INSUFFICIENT_EVIDENCE",
  NOT_YET_DEMONSTRATED: "NOT_YET_DEMONSTRATED",
  DEMONSTRATED: "COMPREHENSION_DEMONSTRATED"
});

function requireAdapter(name, adapter, methods) {
  if (!adapter || methods.some(method => typeof adapter[method] !== "function")) {
    throw new TypeError(name + " adapter must implement: " + methods.join(", "));
  }
}

function requireText(value, name) {
  if (typeof value !== "string" || !value.trim()) {
    throw new TypeError(name + " must be a non-empty string.");
  }
  return value.trim();
}

function freeze(value) {
  if (value && typeof value === "object" && !Object.isFrozen(value)) {
    Object.freeze(value);
    for (const child of Object.values(value)) freeze(child);
  }
  return value;
}

function validateScreen(result, stage) {
  if (!result || !ACTIONS.has(result.action)) {
    throw new Error("Protection adapter returned an invalid " + stage + " decision.");
  }
  return result;
}

function comprehensionFromVerifiedEvidence({ derivation, transfer, rationale }) {
  if (!derivation || !transfer || !rationale) {
    return COMPREHENSION.INSUFFICIENT_EVIDENCE;
  }
  const derivationValid =
    derivation.status === "DERIVATION_VERIFIED_TRANSFER_REQUIRED" &&
    derivation.derivationCorrect === true &&
    derivation.firstFailedStep === null &&
    Number.isInteger(derivation.expectedStepCount) &&
    derivation.expectedStepCount === derivation.receivedStepCount;
  const transferValid =
    transfer.passed === true &&
    transfer.unseenStructuralVariant === true &&
    typeof transfer.transferTaskId === "string" &&
    Boolean(transfer.transferTaskId.trim());
  const rationaleValid =
    rationale.passed === true &&
    typeof rationale.rubricId === "string" &&
    Boolean(rationale.rubricId.trim());

  return derivationValid && transferValid && rationaleValid
    ? COMPREHENSION.DEMONSTRATED
    : COMPREHENSION.NOT_YET_DEMONSTRATED;
}

export function createC4POMentorshipEngine({
  protection, continuity, reasoner, teacher, evidenceVerifier,
  clock = () => new Date().toISOString()
} = {}) {
  for (const [name, methods] of Object.entries(REQUIRED)) {
    requireAdapter(name, { protection, continuity, reasoner, teacher, evidenceVerifier }[name], methods);
  }
  if (typeof clock !== "function") throw new TypeError("clock must be a function.");

  async function beginSession({ learnerRef, sessionId, objective, message, sessionPreferences = {} } = {}) {
    const taskClass = sessionPreferences.taskClass ?? "LEARNING_TASK";
    const authorityScope = sessionPreferences.authorityScope ?? "LEARNING_ONLY";
    if (!["LEARNING_TASK", "RESEARCH", "ENGINEERING", "CODE_CHANGE"].includes(taskClass)) {
      throw new TypeError("Unsupported taskClass.");
    }
    if (authorityScope !== "LEARNING_ONLY") {
      throw new Error("This adapter boundary is restricted to LEARNING_ONLY authority.");
    }
    learnerRef = requireText(learnerRef, "learnerRef");
    sessionId = requireText(sessionId, "sessionId");
    objective = requireText(objective, "objective");
    message = requireText(message, "message");

    const inputDecision = validateScreen(
      await protection.screenInput({ learnerRef, sessionId, objective, message }),
      "input"
    );
    if (inputDecision.action !== "ALLOW") {
      return freeze({
        status: "SAFE_STOP",
        action: inputDecision.action,
        reasonCode: inputDecision.reasonCode ?? "PROTECTION_REVIEW",
        response: await protection.safeResponse({ decision: inputDecision, stage: "input" }),
        persistence: "NONE"
      });
    }

    // Only approved, provenance-bearing context may enter the reasoning step.
    const memory = await continuity.loadApprovedContext({
      learnerRef, sessionId, objective, approvedOnly: true
    });
    if (!memory || !Array.isArray(memory.records)) {
      throw new Error("Continuity adapter must return a records array.");
    }
    const context = freeze({
      records: memory.records,
      provenance: memory.provenance ?? [],
      memoryUse: "RETRIEVED_CONTEXT_NOT_GROUND_TRUTH"
    });

    const analysis = await reasoner.analyse({
      objective, message, approvedContext: context,
      requiredSeparations: ["known", "assumed", "inferred", "uncertain", "unknown"],
      taskClass,
      specification: sessionPreferences.specification ?? null,
      priorArtReceipt: sessionPreferences.priorArtReceipt ?? null,
      authorityScope,
      instruction: "Do not treat retrieved memory as proof; identify evidence and uncertainty."
    });
    const teaching = await teacher.compose({
      objective, learnerMessage: message, analysis, sessionPreferences,
      principles: [
        "warmth_without_flattery",
        "challenge_without_hostility",
        "memory_without_intrusion",
        "support_without_dependency",
        "learner_may_disagree",
        "scaffold_toward_independence"
      ]
    });
    if (!teaching || typeof teaching.response !== "string" || !teaching.response.trim()) {
      throw new Error("Teacher adapter must return a non-empty response.");
    }

    const outputDecision = validateScreen(
      await protection.screenOutput({ learnerRef, sessionId, response: teaching.response }),
      "output"
    );
    if (outputDecision.action !== "ALLOW") {
      return freeze({
        status: "SAFE_STOP",
        action: outputDecision.action,
        reasonCode: outputDecision.reasonCode ?? "OUTPUT_REVIEW",
        response: await protection.safeResponse({ decision: outputDecision, stage: "output" }),
        persistence: "NONE"
      });
    }

    return freeze({
      status: "TURN_READY",
      sessionId,
      response: teaching.response,
      nextPrompt: teaching.nextPrompt ?? null,
      reasoning: {
        known: analysis.known ?? [],
        assumptions: analysis.assumptions ?? [],
        inferences: analysis.inferences ?? [],
        uncertainties: analysis.uncertainties ?? [],
        unknowns: analysis.unknowns ?? [],
        evidenceRefs: analysis.evidenceRefs ?? []
      },
      memory: {
        recordsConsulted: context.records.length,
        provenance: context.provenance,
        persisted: false
      },
      autonomy: {
        learnerCanDisagree: true,
        learnerCanPauseOrStop: true,
        noMasteryClaim: true
      },
      createdAt: clock()
    });
  }

  async function verifyComprehension({ derivationEnvelope, transferEnvelope, rationaleEnvelope } = {}) {
    const derivation = derivationEnvelope
      ? await evidenceVerifier.verify(derivationEnvelope, "derivation-auditor-v1") : null;
    const transfer = transferEnvelope
      ? await evidenceVerifier.verify(transferEnvelope, "transfer-evaluator-v1") : null;
    const rationale = rationaleEnvelope
      ? await evidenceVerifier.verify(rationaleEnvelope, "rationale-evaluator-v1") : null;

    return freeze({
      status: comprehensionFromVerifiedEvidence({ derivation, transfer, rationale }),
      evidence: {
        derivationVerified: Boolean(derivation),
        transferVerified: Boolean(transfer),
        rationaleVerified: Boolean(rationale),
        derivationDigest: derivationEnvelope?.evidenceDigest ?? null,
        transferDigest: transferEnvelope?.evidenceDigest ?? null,
        rationaleDigest: rationaleEnvelope?.evidenceDigest ?? null
      },
      limitation: "This is evidence sufficiency for one construct, not a durable mastery or learner-intelligence rating."
    });
  }

  async function preserveLearningSummary({
    learnerRef, sessionId, summary, consentToken, evidenceRefs = []
  } = {}) {
    learnerRef = requireText(learnerRef, "learnerRef");
    sessionId = requireText(sessionId, "sessionId");
    summary = requireText(summary, "summary");
    if (typeof consentToken !== "string" || !consentToken.trim()) {
      return freeze({ persisted: false, reason: "EXPLICIT_LEARNER_APPROVAL_REQUIRED" });
    }

    const record = freeze({
      schema: "DINGOOS-STUDY-BUDDY-C4PO-LEARNING-SUMMARY-001",
      learnerRef, sessionId, summary, evidenceRefs,
      createdAt: clock(),
      contentClass: "LEARNER_APPROVED_LEARNING_SUMMARY",
      excludedByDefault: ["raw_conversation_transcript", "diagnosis_labels", "sensitive_disclosures"],
      provenanceRequired: true
    });
    const receipt = await continuity.appendApprovedLearningRecord({
      record, consentToken, idempotencyKey: sessionId
    });
    if (!receipt || receipt.accepted !== true || !receipt.recordRef) {
      throw new Error("Knowledge continuity adapter did not return an accepted provenance receipt.");
    }
    return freeze({ persisted: true, recordRef: receipt.recordRef, provenance: receipt.provenance ?? null });
  }

  return Object.freeze({ beginSession, verifyComprehension, preserveLearningSummary });
}

export { COMPREHENSION };
