import test from "node:test";
import assert from "node:assert/strict";
import { createC4POStudyBuddyAdapters, C4PO_ADAPTER_CONTRACT } from "./c4po-contract-adapter.mjs";
import { createC4POMentorshipEngine, COMPREHENSION } from "./c4po-mentorship-engine.mjs";

const DIGEST = "a".repeat(64);

function fixtures(overrides = {}) {
  const calls = {
    context: 0, writes: 0, c4po: 0, teacher: 0, boundary: [],
    priorArt: 0, contextReceipt: 0, writeReceipt: 0, evidence: 0
  };
  const providers = {
    protection: {
      async screenInput() { return { action: "ALLOW" }; },
      async screenOutput() { return { action: "ALLOW" }; },
      async safeResponse() { return "Let's pause and find appropriate human support."; }
    },
    learnerContinuity: {
      async loadApprovedContext() {
        calls.context++;
        return {
          records: [],
          provenance: [],
          coverageReceipt: { receiptRef: "coverage-1", scopeRef: "learner-session" }
        };
      },
      async appendApprovedLearningRecord({ record, consentRef, idempotencyKey }) {
        calls.writes++;
        assert.equal(consentRef, "consent-ref-1");
        assert.equal(idempotencyKey, "session-1");
        assert.equal(record.contentClass, "LEARNER_APPROVED_LEARNING_SUMMARY");
        return {
          receipt: {
            accepted: true, recordRef: "snowflake://record/1",
            objectRef: "object-1", version: 1, sha256: DIGEST, receiptRef: "write-receipt-1"
          }
        };
      }
    },
    c4poRuntime: {
      providerRef: "c4po-runtime-v0.1-candidate",
      async analyseEphemeral(request) {
        calls.c4po++;
        assert.equal(request.persistence, "FORBIDDEN");
        assert.equal(request.rawInputPersistence, "NONE");
        return {
          epistemicStatus: "PROPOSED",
          known: [],
          assumptions: ["The learner's stated objective is the task scope."],
          inferences: ["A worked explanation may help test the concept."],
          uncertainties: ["No external source was retrieved in this turn."],
          unknowns: [],
          evidenceRefs: []
        };
      }
    },
    teacher: {
      providerRef: "teacher-runtime-candidate",
      async composeEphemeral(request) {
        calls.teacher++;
        assert.equal(request.persistence, "FORBIDDEN");
        assert.equal(request.rawInputPersistence, "NONE");
        return {
          response: "Let's test your reasoning one step at a time.",
          nextPrompt: "What would change if the mass doubled?"
        };
      }
    },
    evidenceVerifier: {
      async verify(envelope, kind) {
        calls.evidence++;
        if (kind === "derivation-auditor-v1") {
          return {
            status: "DERIVATION_VERIFIED_TRANSFER_REQUIRED",
            derivationCorrect: true, firstFailedStep: null,
            expectedStepCount: 3, receivedStepCount: 3,
            evidenceDigest: envelope.evidenceDigest
          };
        }
        if (kind === "transfer-evaluator-v1") {
          return { passed: true, unseenStructuralVariant: true, transferTaskId: "transfer-1", evidenceDigest: envelope.evidenceDigest };
        }
        return { passed: true, rubricId: "rationale-1", evidenceDigest: envelope.evidenceDigest };
      }
    },
    provenanceVerifier: {
      async verifyContextReceipt() {
        calls.contextReceipt++;
        return { accepted: true, verificationRef: "context-verification-1", verifierId: "C5PO-PROVENANCE" };
      },
      async verifyWriteReceipt() {
        calls.writeReceipt++;
        return { accepted: true, verificationRef: "write-verification-1", verifierId: "C5PO-PROVENANCE" };
      },
      async verifyPriorArtReceipt() {
        calls.priorArt++;
        return { accepted: true, verificationRef: "prior-art-verification-1", verifierId: "C5PO-RESEARCH" };
      }
    },
    consentVerifier: {
      async verifyConsent() {
        return {
          accepted: true, verificationRef: "consent-verification-1",
          verifierId: "CONSENT-AUTHORITY", consentRef: "consent-ref-1"
        };
      }
    },
    processingBoundaryVerifier: {
      async verifyEphemeralProcessing({ stage, providerRef }) {
        calls.boundary.push({ stage, providerRef });
        return {
          accepted: true, verificationRef: "ephemeral-policy-1",
          verifierId: "INDEPENDENT-BOUNDARY-VERIFIER",
          providerRef, rawInputPersistence: "NONE"
        };
      }
    },
    attestationVerifier: {
      async verifyEvidenceAttestation({ envelope }) {
        return {
          accepted: true, verificationRef: "evidence-attestation-1",
          verifierId: "C5PO-EVIDENCE", evidenceDigest: envelope.evidenceDigest
        };
      }
    }
  };
  return { providers: { ...providers, ...overrides }, calls };
}

function engineFor(overrides = {}) {
  const f = fixtures(overrides);
  const adapters = createC4POStudyBuddyAdapters(f.providers);
  return {
    ...f,
    adapters,
    engine: createC4POMentorshipEngine({
      ...adapters,
      clock: () => "2026-12-19T00:00:00.000Z"
    })
  };
}

const basicTurn = {
  learnerRef: "learner-1",
  sessionId: "session-1",
  objective: "Understand Newton's second law",
  message: "Why does the same force produce less acceleration for a larger mass?"
};

test("requires every governed provider explicitly", () => {
  assert.throws(() => createC4POStudyBuddyAdapters(), /provider must implement/);
});

test("keeps C4PO generation and independent verification separate", () => {
  const f = fixtures();
  const shared = {
    providerRef: "shared",
    async analyseEphemeral() { return {}; },
    async verify() { return {}; }
  };
  f.providers.c4poRuntime = shared;
  f.providers.evidenceVerifier = shared;
  assert.throws(() => createC4POStudyBuddyAdapters(f.providers), /must remain separate trust boundaries/);
});

test("input protection runs before context retrieval or C4PO reasoning", async () => {
  const f = fixtures({
    protection: {
      async screenInput() { return { action: "HUMAN_SUPPORT", reasonCode: "SAFEGUARDING_REVIEW" }; },
      async screenOutput() { return { action: "ALLOW" }; },
      async safeResponse() { return "Please pause and speak with a trusted adult."; }
    }
  });
  const adapters = createC4POStudyBuddyAdapters(f.providers);
  const engine = createC4POMentorshipEngine(adapters);
  const result = await engine.beginSession(basicTurn);
  assert.equal(result.status, "SAFE_STOP");
  assert.equal(f.calls.context, 0);
  assert.equal(f.calls.c4po, 0);
});

test("requires an independently verified ephemeral boundary before raw input reaches C4PO", async () => {
  const f = fixtures({
    processingBoundaryVerifier: {
      async verifyEphemeralProcessing() {
        return { accepted: false, rawInputPersistence: "UNKNOWN" };
      }
    }
  });
  const engine = createC4POMentorshipEngine(createC4POStudyBuddyAdapters(f.providers));
  await assert.rejects(engine.beginSession(basicTurn), /independently verified receipt|ephemeral-only/);
  assert.equal(f.calls.c4po, 0);
});

test("C4PO output remains a proposal and cannot self-certify", async () => {
  const f = fixtures({
    c4poRuntime: {
      providerRef: "c4po-runtime-v0.1-candidate",
      async analyseEphemeral() {
        return {
          epistemicStatus: "VERIFIED", verified: true, certified: true,
          known: [], assumptions: [], inferences: [], uncertainties: [], unknowns: [], evidenceRefs: []
        };
      }
    }
  });
  const engine = createC4POMentorshipEngine(createC4POStudyBuddyAdapters(f.providers));
  await assert.rejects(engine.beginSession(basicTurn), /cannot self-certify/);
});

test("research and engineering work require a falsifiable specification and prior-art receipt", async () => {
  const f = engineFor();
  await assert.rejects(
    f.engine.beginSession({ ...basicTurn, sessionPreferences: { taskClass: "RESEARCH" } }),
    /falsifiable specification/
  );
  await assert.rejects(
    f.engine.beginSession({
      ...basicTurn,
      sessionPreferences: {
        taskClass: "RESEARCH",
        specification: { successCriteria: ["Every factual claim has a source reference."], constraints: ["No raw learner transcript persistence."] }
      }
    }),
    /prior-art receipt/
  );
  const result = await f.engine.beginSession({
    ...basicTurn,
    sessionPreferences: {
      taskClass: "RESEARCH",
      specification: { successCriteria: ["Every factual claim has a source reference."], constraints: ["No raw learner transcript persistence."] },
      priorArtReceipt: {
        coverageComplete: true, scope: "Study Buddy C4PO adapter sources",
        sourcesInspected: ["Side-bet", "C4PO adapter archive"], receiptRef: "prior-art-1"
      }
    }
  });
  assert.equal(result.status, "TURN_READY");
  assert.equal(f.calls.priorArt, 1);
});

test("approved context requires a verified coverage receipt and rejects sensitive fields", async () => {
  const missingReceipt = fixtures({
    learnerContinuity: {
      async loadApprovedContext() { return { records: [], provenance: [] }; },
      async appendApprovedLearningRecord() { throw new Error("not expected"); }
    }
  });
  const a = createC4POStudyBuddyAdapters(missingReceipt.providers);
  await assert.rejects(a.continuity.loadApprovedContext({ approvedOnly: true }), /coverage receipt/);

  const sensitive = fixtures({
    learnerContinuity: {
      async loadApprovedContext() {
        return {
          records: [{ rawConversationTranscript: "private text" }],
          provenance: [],
          coverageReceipt: { receiptRef: "coverage-1" }
        };
      },
      async appendApprovedLearningRecord() { throw new Error("not expected"); }
    }
  });
  const b = createC4POStudyBuddyAdapters(sensitive.providers);
  await assert.rejects(b.continuity.loadApprovedContext({ approvedOnly: true }), /Sensitive learner field/);

  const rawMessage = fixtures({
    learnerContinuity: {
      async loadApprovedContext() {
        return {
          records: [{ rawMessage: "private learner input" }],
          provenance: [],
          coverageReceipt: { receiptRef: "coverage-1" }
        };
      },
      async appendApprovedLearningRecord() { throw new Error("not expected"); }
    }
  });
  const c = createC4POStudyBuddyAdapters(rawMessage.providers);
  await assert.rejects(c.continuity.loadApprovedContext({ approvedOnly: true }), /Sensitive learner field/);
});

test("learner summary persistence requires consent and an independently verified exact receipt", async () => {
  const f = engineFor();
  const noConsent = await f.engine.preserveLearningSummary({
    learnerRef: "learner-1", sessionId: "session-1", summary: "Can explain force and mass."
  });
  assert.equal(noConsent.persisted, false);
  assert.equal(f.calls.writes, 0);

  const saved = await f.engine.preserveLearningSummary({
    learnerRef: "learner-1", sessionId: "session-1",
    summary: "Can explain how acceleration changes with mass.",
    consentToken: "single-use-consent-token"
  });
  assert.equal(saved.persisted, true);
  assert.equal(saved.recordRef, "snowflake://record/1");
  assert.equal(f.calls.writes, 1);
  assert.equal(f.calls.writeReceipt, 1);
});

test("comprehension evidence requires separate verifier attestation", async () => {
  const f = engineFor();
  const envelope = { evidenceDigest: DIGEST, payloadRef: "evidence://1" };
  const result = await f.engine.verifyComprehension({
    derivationEnvelope: envelope, transferEnvelope: envelope, rationaleEnvelope: envelope
  });
  assert.equal(result.status, COMPREHENSION.DEMONSTRATED);
  assert.equal(result.evidence.derivationVerified, true);

  const bad = engineFor({
    attestationVerifier: {
      async verifyEvidenceAttestation() {
        return { accepted: false, verifierId: "C5PO-EVIDENCE" };
      }
    }
  });
  await assert.rejects(
    bad.engine.verifyComprehension({ derivationEnvelope: envelope, transferEnvelope: envelope, rationaleEnvelope: envelope }),
    /independently verified receipt/
  );
});

test("provider failure fails closed without teacher fallback or learner write", async () => {
  const f = engineFor({
    c4poRuntime: {
      providerRef: "c4po-runtime-v0.1-candidate",
      async analyseEphemeral() { throw new Error("runtime unavailable"); }
    }
  });
  await assert.rejects(f.engine.beginSession(basicTurn), /runtime unavailable/);
  assert.equal(f.calls.teacher, 0);
  assert.equal(f.calls.writes, 0);
});

test("candidate adapter declares its contract version and does not claim authentication", () => {
  const f = engineFor();
  assert.equal(f.adapters.contractVersion, C4PO_ADAPTER_CONTRACT);
  assert.equal(f.adapters.status, "CANDIDATE_ONLY_NOT_AUTHENTICATED");
});
