/**
 * DINGOOS-AI-VERIFICATION-OBSERVATORY-001
 * Browser-side evidence artifact hashing and structural validation.
 *
 * This module does not authenticate identities, verify claims, certify AI,
 * persist evidence, or authorize release. It hashes user-selected artifacts
 * locally and records their declared provenance for later independent review.
 */
const EPISTEMIC_CLASSES = new Set(["ORIGINAL", "ESTABLISHED", "DERIVED", "PROPOSED", "ASSUMED"]);
const OBSERVATION_CLASSES = new Set(["SIMULATED", "OBSERVED", "REPRODUCED", "EXPERIMENTALLY_SUPPORTED", "VERIFIED"]);
const SHA256_RE = /^[0-9a-f]{64}$/;
const COMMIT_RE = /^[0-9a-f]{40}$/;

export async function sha256Hex(input, cryptoApi = globalThis.crypto) {
  if (!cryptoApi?.subtle?.digest) throw new Error("Web Crypto SHA-256 is unavailable in this context.");
  let bytes;
  if (input instanceof Uint8Array) bytes = input;
  else if (input instanceof ArrayBuffer) bytes = new Uint8Array(input);
  else if (typeof input === "string") bytes = new TextEncoder().encode(input);
  else if (input && typeof input.arrayBuffer === "function") bytes = new Uint8Array(await input.arrayBuffer());
  else throw new TypeError("Supply a File, Blob, ArrayBuffer, Uint8Array or string.");
  const digest = await cryptoApi.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(digest), value => value.toString(16).padStart(2, "0")).join("");
}

export function validateEvidenceRecord(record) {
  const errors = [];
  if (!record || typeof record !== "object" || Array.isArray(record)) {
    return { valid: false, status: "INVALID", errors: ["Evidence record must be an object."],
      promotion_performed: false, authenticity: "NOT_AUTHENTICATED" };
  }
  if (record.schema !== "DINGOOS-AI-EVIDENCE-RECORD-001") errors.push("Unsupported evidence-record schema.");
  for (const field of ["claim_id", "source_ref", "test_command", "artifact_name", "author_id"]) {
    if (typeof record[field] !== "string" || !record[field].trim()) errors.push(field + " is required.");
  }
  if (!COMMIT_RE.test(String(record.source_commit ?? ""))) errors.push("source_commit must be a full 40-character lowercase Git commit SHA.");
  if (!SHA256_RE.test(String(record.artifact_sha256 ?? ""))) errors.push("artifact_sha256 must be a lowercase SHA-256 digest.");
  if (!EPISTEMIC_CLASSES.has(record.epistemic_class)) errors.push("Invalid epistemic_class.");
  if (!OBSERVATION_CLASSES.has(record.observation_class)) errors.push("Invalid observation_class.");
  if (record.observation_class === "VERIFIED") {
    if (!String(record.verifier_id ?? "").trim() || record.verifier_id === record.author_id) {
      errors.push("VERIFIED requires a separately identified verifier, not the author.");
    }
    if (!String(record.verification_ref ?? "").trim()) errors.push("VERIFIED requires a reproducible verification_ref.");
  }
  if (record.observation_class === "EXPERIMENTALLY_SUPPORTED" && !String(record.experiment_ref ?? "").trim()) {
    errors.push("EXPERIMENTALLY_SUPPORTED requires an experiment_ref.");
  }
  return {
    valid: errors.length === 0,
    status: errors.length === 0 ? "STRUCTURALLY_VALID" : "INVALID",
    errors,
    promotion_performed: false,
    authenticity: "NOT_AUTHENTICATED",
    limitation: "Structural validation does not authenticate the author/verifier, independently reproduce the test, or establish that the claim is true."
  };
}

export async function createEvidenceRecord(input, cryptoApi = globalThis.crypto) {
  if (!input?.artifact) throw new Error("Select an evidence artifact before registering a record.");
  const record = {
    schema: "DINGOOS-AI-EVIDENCE-RECORD-001",
    claim_id: String(input.claim_id ?? "").trim(),
    epistemic_class: input.epistemic_class,
    observation_class: input.observation_class,
    source_ref: String(input.source_ref ?? "").trim(),
    source_commit: String(input.source_commit ?? "").trim(),
    test_command: String(input.test_command ?? "").trim(),
    artifact_name: String(input.artifact.name ?? "evidence-artifact"),
    artifact_size_bytes: Number(input.artifact.size ?? 0),
    artifact_sha256: await sha256Hex(input.artifact, cryptoApi),
    author_id: String(input.author_id ?? "").trim(),
    verifier_id: String(input.verifier_id ?? "").trim(),
    verification_ref: String(input.verification_ref ?? "").trim(),
    experiment_ref: String(input.experiment_ref ?? "").trim(),
    recorded_at: new Date().toISOString()
  };
  return { record, validation: validateEvidenceRecord(record) };
}

export async function verifyArtifactIntegrity(record, artifact, cryptoApi = globalThis.crypto) {
  const actual = await sha256Hex(artifact, cryptoApi);
  const expected = String(record?.artifact_sha256 ?? "");
  return {
    status: SHA256_RE.test(expected) && actual === expected ? "MATCH" : "MISMATCH",
    matches: SHA256_RE.test(expected) && actual === expected,
    expected_sha256: expected,
    actual_sha256: actual,
    promotion_performed: false
  };
}
