import {
  createHash,
  createPrivateKey,
  createPublicKey,
  sign,
  verify
} from "node:crypto";

const SCHEMA_VERSION = "dingoos-evidence-envelope-v1";

function canonicalize(value) {
  if (value === null || typeof value === "string" || typeof value === "boolean") {
    return JSON.stringify(value);
  }
  if (typeof value === "number") {
    if (!Number.isFinite(value)) throw new TypeError("Evidence cannot contain non-finite numbers.");
    return JSON.stringify(value);
  }
  if (Array.isArray(value)) {
    return "[" + value.map(canonicalize).join(",") + "]";
  }
  if (typeof value !== "object" || Object.getPrototypeOf(value) !== Object.prototype) {
    throw new TypeError("Evidence must contain only plain JSON objects, arrays and primitive values.");
  }
  const keys = Object.keys(value).sort();
  return "{" + keys.map(key => JSON.stringify(key) + ":" + canonicalize(value[key])).join(",") + "}";
}

function deepFreeze(value) {
  if (!value || typeof value !== "object" || Object.isFrozen(value)) return value;
  for (const child of Object.values(value)) deepFreeze(child);
  return Object.freeze(value);
}

function digestFor(envelopeBody) {
  return createHash("sha256").update(canonicalize(envelopeBody), "utf8").digest("hex");
}

/**
 * The issuer is a server-side capability. Its private key must come from a
 * secret manager/environment and must never be shipped to browser code.
 * A public SHA-256 digest alone is deliberately not accepted as authentication.
 */
export function createEvidenceIssuer({ evaluatorId, keyId, privateKey } = {}) {
  if (typeof evaluatorId !== "string" || !evaluatorId.trim()) {
    throw new TypeError("A non-empty evaluatorId is required.");
  }
  if (typeof keyId !== "string" || !keyId.trim()) {
    throw new TypeError("A non-empty keyId is required.");
  }
  if (!privateKey) throw new TypeError("A private signing key is required.");
  const signingKey = privateKey.type === "private" ? privateKey : createPrivateKey(privateKey);

  return Object.freeze({
    issue(payload, { timestamp = new Date().toISOString() } = {}) {
      if (!payload || typeof payload !== "object" || Array.isArray(payload)) {
        throw new TypeError("Evidence payload must be an object.");
      }
      if (!Number.isFinite(Date.parse(timestamp))) throw new TypeError("Evidence timestamp must be valid ISO-compatible time.");
      const body = {
        schemaVersion: SCHEMA_VERSION,
        evaluatorId,
        keyId,
        timestamp,
        payload: JSON.parse(canonicalize(payload))
      };
      const evidenceDigest = digestFor(body);
      const signature = sign(null, Buffer.from(evidenceDigest, "utf8"), signingKey).toString("base64");
      return deepFreeze({ ...body, evidenceDigest, signature });
    }
  });
}

/**
 * The verifier is configured only by trusted application bootstrap code.
 * Its trusted public-key map is not supplied as part of an assessment request.
 * Replay detection is process-local; distributed deployments must use a
 * shared durable nonce/digest store.
 */
export function createEvidenceVerifier({
  trustedKeys,
  maxAgeMs = 15 * 60 * 1000,
  futureSkewMs = 2 * 60 * 1000,
  now = () => Date.now(),
  rejectReplay = true
} = {}) {
  if (!trustedKeys || typeof trustedKeys !== "object" || Array.isArray(trustedKeys)) {
    throw new TypeError("A trusted evaluator key registry is required.");
  }
  if (!(maxAgeMs > 0) || !(futureSkewMs >= 0) || typeof now !== "function") {
    throw new TypeError("Invalid evidence time policy.");
  }

  const publicKeys = new Map();
  for (const [evaluatorId, keys] of Object.entries(trustedKeys)) {
    if (!keys || typeof keys !== "object" || Array.isArray(keys)) {
      throw new TypeError("Trusted keys for " + evaluatorId + " must be an object.");
    }
    for (const [keyId, keyMaterial] of Object.entries(keys)) {
      // A trusted public KeyObject is already parsed; createPublicKey() rejects
      // it because that API expects private key material. Accept public KeyObjects
      // directly and parse PEM/DER material normally.
      const publicKey =
        keyMaterial && typeof keyMaterial === "object" && keyMaterial.type === "public"
          ? keyMaterial
          : createPublicKey(keyMaterial);
      if (publicKey.type !== "public") {
        throw new TypeError("Trusted evaluator key must resolve to a public key.");
      }
      publicKeys.set(evaluatorId + ":" + keyId, publicKey);
    }
  }
  const consumed = new Set();

  return Object.freeze({
    verify(envelope, expectedEvaluatorId) {
      if (!envelope || typeof envelope !== "object" || Array.isArray(envelope) ||
          envelope.schemaVersion !== SCHEMA_VERSION ||
          typeof envelope.evidenceDigest !== "string" ||
          typeof envelope.signature !== "string" ||
          typeof envelope.timestamp !== "string" ||
          !envelope.payload || typeof envelope.payload !== "object" ||
          Array.isArray(envelope.payload)) {
        throw new Error("SECURITY VIOLATION: Missing or malformed signed evidence envelope.");
      }
      if (envelope.evaluatorId !== expectedEvaluatorId) {
        throw new Error("SECURITY VIOLATION: Unexpected evidence evaluator.");
      }
      const key = publicKeys.get(envelope.evaluatorId + ":" + envelope.keyId);
      if (!key) throw new Error("SECURITY VIOLATION: Evidence signer is not trusted.");

      const timestampMs = Date.parse(envelope.timestamp);
      const ageMs = now() - timestampMs;
      if (!Number.isFinite(timestampMs) || ageMs > maxAgeMs || ageMs < -futureSkewMs) {
        throw new Error("SECURITY VIOLATION: Evidence timestamp is outside the accepted window.");
      }

      const body = {
        schemaVersion: envelope.schemaVersion,
        evaluatorId: envelope.evaluatorId,
        keyId: envelope.keyId,
        timestamp: envelope.timestamp,
        payload: envelope.payload
      };
      const expectedDigest = digestFor(body);
      if (envelope.evidenceDigest !== expectedDigest) {
        throw new Error("SECURITY VIOLATION: Evidence digest mismatch.");
      }
      let validSignature = false;
      try {
        validSignature = verify(
          null,
          Buffer.from(expectedDigest, "utf8"),
          key,
          Buffer.from(envelope.signature, "base64")
        );
      } catch {
        validSignature = false;
      }
      if (!validSignature) throw new Error("SECURITY VIOLATION: Evidence signature is invalid.");
      if (rejectReplay && consumed.has(expectedDigest)) {
        throw new Error("SECURITY VIOLATION: Evidence envelope replay detected.");
      }
      if (rejectReplay) consumed.add(expectedDigest);
      return deepFreeze(JSON.parse(canonicalize(envelope.payload)));
    }
  });
}
