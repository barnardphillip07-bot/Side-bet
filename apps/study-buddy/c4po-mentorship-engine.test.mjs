import test from "node:test";
import assert from "node:assert/strict";
import { createC4POMentorshipEngine, COMPREHENSION } from "./c4po-mentorship-engine.mjs";

function fixtures(overrides = {}) {
  const calls = { loaded: 0, appended: 0, inputScreened: 0, outputScreened: 0 };
  const adapters = {
    protection: {
      async screenInput() { calls.inputScreened++; return { action: "ALLOW" }; },
      async screenOutput() { calls.outputScreened++; return { action: "ALLOW" }; },
      async safeResponse() { return "Let's pause and involve an appropriate trusted person."; }
    },
    continuity: {
      async loadApprovedContext() { calls.loaded++; return { records: [], provenance: [] }; },
      async appendApprovedLearningRecord({ record }) {
        calls.appended++;
        assert.equal(record.excludedByDefault.includes("raw_conversation_transcript"), true);
        return { accepted: true, recordRef: "snowflake://record/123", provenance: ["source:session-summary"] };
      }
    },
    reasoner: {
      async analyse() {
        return { known: ["The objective is stated."], assumptions: [], inferences: [], uncertainties: [], unknowns: [], evidenceRefs: [] };
      }
    },
    teacher: {
      async compose() {
        return { response: "Explain how you approached the problem. You can disagree with my explanation.", nextPrompt: "What evidence supports your answer?" };
      }
    },
    evidenceVerifier: {
      async verify(envelope, kind) {
        if (!envelope || envelope.valid !== true) throw new Error("Invalid evidence envelope.");
        if (kind === "derivation-auditor-v1") return { status: "DERIVATION_VERIFIED_TRANSFER_REQUIRED", derivationCorrect: true, firstFailedStep: null, expectedStepCount: 3, receivedStepCount: 3 };
        if (kind === "transfer-evaluator-v1") return { passed: true, unseenStructuralVariant: true, transferTaskId: "transfer-02" };
        return { passed: true, rubricId: "rationale-rubric-01" };
      }
    },
    ...overrides
  };
  return { engine: createC4POMentorshipEngine({ ...adapters, clock: () => "2026-12-03T00:00:00.000Z" }), calls };
}

test("constructs only with explicit governed adapters", () => {
  assert.throws(() => createC4POMentorshipEngine(), /adapter must implement/);
});

test("runs a turn with approved memory context and transparent uncertainty fields", async () => {
  const { engine, calls } = fixtures();
  const result = await engine.beginSession({ learnerRef: "learner-ref", sessionId: "session-1", objective: "Understand force", message: "Why does mass matter?" });
  assert.equal(result.status, "TURN_READY");
  assert.equal(result.autonomy.learnerCanDisagree, true);
  assert.equal(result.memory.persisted, false);
  assert.equal(calls.loaded, 1);
  assert.equal(calls.appended, 0);
});

test("protection stop prevents memory retrieval and teaching", async () => {
  const { engine, calls } = fixtures({ protection: {
    async screenInput() { return { action: "HUMAN_SUPPORT", reasonCode: "SAFEGUARDING_REVIEW" }; },
    async screenOutput() { return { action: "ALLOW" }; },
    async safeResponse() { return "Please speak with a trusted adult or appropriate support person."; }
  }});
  const result = await engine.beginSession({ learnerRef: "l", sessionId: "s", objective: "Study", message: "I need help" });
  assert.equal(result.status, "SAFE_STOP");
  assert.equal(result.action, "HUMAN_SUPPORT");
  assert.equal(calls.loaded, 0);
});

test("does not persist a learning summary without explicit consent token", async () => {
  const { engine, calls } = fixtures();
  const result = await engine.preserveLearningSummary({ learnerRef: "l", sessionId: "s", summary: "Understands force as a vector." });
  assert.equal(result.persisted, false);
  assert.equal(calls.appended, 0);
});

test("persists only an approved summary through the continuity adapter", async () => {
  const { engine, calls } = fixtures();
  const result = await engine.preserveLearningSummary({ learnerRef: "l", sessionId: "s", summary: "Can explain net force.", consentToken: "approved-token" });
  assert.equal(result.persisted, true);
  assert.equal(result.recordRef, "snowflake://record/123");
  assert.equal(calls.appended, 1);
});

test("comprehension requires verified derivation, unseen transfer and rationale", async () => {
  const { engine } = fixtures();
  const full = { valid: true, evidenceDigest: "sha256:example" };
  const result = await engine.verifyComprehension({ derivationEnvelope: full, transferEnvelope: full, rationaleEnvelope: full });
  assert.equal(result.status, COMPREHENSION.DEMONSTRATED);
  const partial = await engine.verifyComprehension({ derivationEnvelope: full, transferEnvelope: full });
  assert.equal(partial.status, COMPREHENSION.INSUFFICIENT_EVIDENCE);
});

test("does not call absent evidence a failed learner performance", async () => {
  const { engine } = fixtures();
  const result = await engine.verifyComprehension({});
  assert.equal(result.status, COMPREHENSION.INSUFFICIENT_EVIDENCE);
});
