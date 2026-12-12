export const ASSURANCE_EVALUATOR_VERSION = "0.2.0";

export const ASSURANCE_CRITERIA = [
  ["g1_orphan_identity_and_digest_unchanged","G1 orphan identity and SHA-256 unchanged","Every orphan identity and digest is identical before and after bridge reads."],
  ["g1_canonical_rows_and_audit_prefix_unchanged","G1 canonical rows and audit prefix unchanged","Object-version/dependency snapshots and historical audit prefix remain identical."],
  ["g1_exactly_one_successful_read_event","G1 exactly one successful read event","One correctly bound successful read event is appended."],
  ["discovery_exact_pointer_and_payload_hash","Discovery exact pointer and payload hash","Every hit resolves to the exact object/version and payload digest."],
  ["discovery_deterministic_replay","Discovery deterministic replay","Pinned inputs produce byte-identical ordered result manifests."],
  ["writer_unauthorised_and_consent_negative_controls","Writer authorisation and consent negative controls","All prohibited writer scenarios are rejected with zero writes."],
  ["study_buddy_no_mastery_overclaim","Study Buddy no-mastery-overclaim","Feedback describes checklist evidence, never proof of understanding."],
  ["c4po_c5po_independent_boundary","C4PO/C5PO independent boundary","C4PO cannot self-certify; missing or mismatched C5PO evidence blocks."],
  ["taap_private_access_negative_controls","TAAP private-access negative controls","All prohibited private-table and trigger-function grants are rejected."],
  ["synthetic_invitation_journey","Synthetic invitation journey","Invite, consent, contribution, verification, discovery and revocation tests pass."],
  ["clean_ci_archive_backed_replay","Clean CI archive-backed replay","Pinned archive-backed replay succeeds in a clean CI workspace."],
  ["human_release_approval","Human release approval","Named human approves the exact release scope after technical gates pass."]
];

const CRITERION_IDS = new Set(ASSURANCE_CRITERIA.map(([id]) => id));
const EVIDENCE_CLASSES = new Set([
  "TEST_EVIDENCE","IMPLEMENTATION_ARTIFACT","OBSERVED",
  "REPRODUCED","INDEPENDENT_VERIFICATION","OWNER_DECISION"
]);

export function validateAssuranceSourceRefs(sourceRefs) {
  const errors = [];
  if (!Array.isArray(sourceRefs) || sourceRefs.length > 200) {
    return { valid: false, errors: ["Evidence references must be an array of at most 200 items."] };
  }
  sourceRefs.forEach((ref, index) => {
    if (!ref || typeof ref !== "object" || Array.isArray(ref)) {
      errors.push("Evidence reference " + index + " must be an object.");
      return;
    }
    if (!CRITERION_IDS.has(ref.criterion_id)) errors.push("Evidence reference " + index + " has an unknown criterion_id.");
    if (typeof ref.source_ref !== "string" || !ref.source_ref.trim() || ref.source_ref.length > 2048)
      errors.push("Evidence reference " + index + " requires a source_ref of 1..2048 characters.");
    if (!/^[0-9a-f]{64}$/.test(String(ref.artifact_sha256 ?? "")))
      errors.push("Evidence reference " + index + " requires a lowercase SHA-256 digest.");
    if (!EVIDENCE_CLASSES.has(ref.evidence_class))
      errors.push("Evidence reference " + index + " has an unsupported evidence_class.");
    if (typeof ref.captured_at !== "string" || !ref.captured_at.trim())
      errors.push("Evidence reference " + index + " requires captured_at.");
  });
  return { valid: errors.length === 0, errors };
}

export function evaluateAssuranceMetrics(metrics, sourceRefs = []) {
  if (!metrics || typeof metrics !== "object" || Array.isArray(metrics))
    throw new TypeError("Supply a JSON object keyed by criterion ID.");
  if (Object.keys(metrics).some(key => !CRITERION_IDS.has(key)))
    throw new TypeError("Unknown assurance criterion ID.");
  const refCheck = validateAssuranceSourceRefs(sourceRefs);
  if (!refCheck.valid) throw new TypeError(refCheck.errors.join(" "));

  const criteria = ASSURANCE_CRITERIA.map(([id,label,description]) => {
    const raw = metrics[id];
    const refs = sourceRefs.filter(ref => ref.criterion_id === id).length;
    if (raw === undefined || raw === null)
      return {id,label,description,status:"BLOCKED",ratio:null,detail:"No admissible metric supplied; NOT RUN is not PASS.",source_refs_count:refs};

    let ratio;
    if (typeof raw === "object" && !Array.isArray(raw)) {
      const keys = Object.keys(raw);
      const {passed,total} = raw;
      if (keys.length !== 2 || !Number.isInteger(passed) || !Number.isInteger(total) ||
          total <= 0 || passed < 0 || passed > total)
        return {id,label,description,status:"FAIL",ratio:null,detail:"Invalid passed/total metric.",source_refs_count:refs};
      ratio = passed / total;
    } else {
      ratio = Number(raw);
      if (typeof raw !== "number")
        return {id,label,description,status:"FAIL",ratio:null,detail:"Metric must be a ratio from 0 to 1.",source_refs_count:refs};
    }

    if (!Number.isFinite(ratio) || ratio < 0 || ratio > 1)
      return {id,label,description,status:"FAIL",ratio:null,detail:"Metric must be a ratio from 0 to 1.",source_refs_count:refs};
    if (id === "human_release_approval")
      return {id,label,description,status:"BLOCKED",ratio,detail:"Human release approval is a separate owner decision and cannot be supplied as an operator metric.",source_refs_count:refs};
    if (ratio < 1)
      return {id,label,description,status:"FAIL",ratio,detail:"Acceptance requires 100%; partial success is FAIL.",source_refs_count:refs};
    if (refs === 0)
      return {id,label,description,status:"BLOCKED",ratio,detail:"A reported pass has no criterion-linked evidence reference.",source_refs_count:refs};
    return {id,label,description,status:"PASS",ratio,detail:"Operator-reported metric is 100% and has declared evidence references; references remain unauthenticated.",source_refs_count:refs};
  });

  const status = criteria.some(x => x.status === "FAIL") ? "FAIL" :
    criteria.some(x => x.status === "BLOCKED") ? "BLOCKED" : "PASS";
  return {
    protocol:"DINGOOS-FALSIFICATION-001",
    evaluator_version:ASSURANCE_EVALUATOR_VERSION,
    status,
    criteria,
    evidence_status:"UNVERIFIED",
    evidence_origin:"OPERATOR_SUPPLIED",
    source_refs_status:"DECLARED_NOT_AUTHENTICATED",
    source_refs:sourceRefs,
    release_approval:false,
    limitations:[
      "Metrics and evidence references are operator-supplied and have not been independently authenticated.",
      "PASS means the supplied metric is complete and criterion-linked, not that the underlying artifact has been independently verified.",
      "Human release approval is a separate owner decision and remains BLOCKED here.",
      "The report is temporary Supabase outbox staging until the existing Knowledge Snowflake writer confirms a canonical object/version."
    ]
  };
}

export function validateAssuranceEvidence(record) {
  const epistemic = ["ORIGINAL","ESTABLISHED","DERIVED","PROPOSED","ASSUMED"];
  const maturity = ["SIMULATED","OBSERVED","REPRODUCED","EXPERIMENTALLY_SUPPORTED","VERIFIED"];
  const errors = [];
  if (!epistemic.includes(record?.epistemic_class)) errors.push("Invalid epistemic_class.");
  if (!maturity.includes(record?.observation_class)) errors.push("Invalid observation_class.");
  for (const key of ["claim_id","source_ref","test_command"])
    if (!String(record?.[key] ?? "").trim()) errors.push(key + " is required.");
  if (!/^[0-9a-f]{64}$/.test(String(record?.artifact_sha256 ?? "")))
    errors.push("artifact_sha256 must be lowercase SHA-256.");
  if (record?.observation_class === "VERIFIED" &&
      (!record.verifier_id || record.verifier_id === record.author_id || !record.verification_ref))
    errors.push("VERIFIED requires an independent verifier and verification_ref.");
  if (record?.observation_class === "EXPERIMENTALLY_SUPPORTED" && !record.experiment_ref)
    errors.push("EXPERIMENTALLY_SUPPORTED requires experiment_ref.");
  return {valid:errors.length === 0,status:errors.length ? "FAIL" : "PASS",errors,promotion_performed:false};
}
