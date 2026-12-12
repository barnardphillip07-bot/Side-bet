import test from "node:test";
import assert from "node:assert/strict";
import {
  ASSURANCE_CRITERIA,
  evaluateAssuranceMetrics,
  validateAssuranceSourceRefs
} from "./assurance.js";

const first = ASSURANCE_CRITERIA[0][0];
const ref = {
  criterion_id:first,
  source_ref:"https://github.com/example/repo/actions/runs/1",
  artifact_sha256:"a".repeat(64),
  evidence_class:"TEST_EVIDENCE",
  captured_at:"2026-12-12T00:00:00Z"
};

test("reported pass requires a criterion-linked source reference", () => {
  const result = evaluateAssuranceMetrics({[first]:{passed:10,total:10}},[]);
  assert.equal(result.criteria[0].status,"BLOCKED");
  assert.equal(result.status,"BLOCKED");
  assert.equal(result.evidence_status,"UNVERIFIED");
});

test("reported pass with declared reference is still unverified", () => {
  const result = evaluateAssuranceMetrics({[first]:{passed:10,total:10}},[ref]);
  assert.equal(result.criteria[0].status,"PASS");
  assert.equal(result.criteria[0].source_refs_count,1);
  assert.equal(result.evidence_status,"UNVERIFIED");
  assert.equal(result.release_approval,false);
});

test("human release approval cannot be supplied as a metric", () => {
  const id = "human_release_approval";
  const result = evaluateAssuranceMetrics({[id]:1},[{...ref,criterion_id:id}]);
  assert.equal(result.criteria.at(-1).status,"BLOCKED");
  assert.equal(result.release_approval,false);
});

test("partial pass remains FAIL even when evidence is referenced", () => {
  const result = evaluateAssuranceMetrics({[first]:{passed:9,total:10}},[ref]);
  assert.equal(result.criteria[0].status,"FAIL");
});

test("unknown criterion and malformed source references are rejected", () => {
  assert.throws(() => evaluateAssuranceMetrics({not_a_criterion:1},[]),/Unknown assurance criterion/);
  assert.equal(validateAssuranceSourceRefs([{...ref,artifact_sha256:"bad"}]).valid,false);
});
