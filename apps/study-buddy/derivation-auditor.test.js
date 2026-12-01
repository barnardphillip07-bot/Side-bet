import test from "node:test";
import assert from "node:assert/strict";
import { auditDerivation } from "./derivation-auditor.js";

const correct = [
  { rule: "PRODUCT_RULE", expression: "2*x*sin(x^3) + x^2*D(sin(x^3))" },
  { rule: "CHAIN_RULE", expression: "2*x*sin(x^3) + x^2*cos(x^3)*3*x^2" },
  { rule: "SIMPLIFY", expression: "2*x*sin(x^3) + 3*x^4*cos(x^3)" }
];

test("valid product-rule and chain-rule derivation passes but does not claim comprehension", () => {
  const result = auditDerivation({ submittedSteps: correct });
  assert.equal(result.derivationCorrect, true);
  assert.equal(result.comprehensionDemonstrated, false);
  assert.equal(result.status, "DERIVATION_VERIFIED_TRANSFER_REQUIRED");
  assert.equal(result.passedSteps.length, 3);
});

test("right-looking endpoint cannot bypass an incorrect first transition", () => {
  const result = auditDerivation({
    submittedSteps: [
      { rule: "PRODUCT_RULE", expression: "2*x*sin(x^3)" },
      correct[1],
      correct[2]
    ]
  });
  assert.equal(result.derivationCorrect, false);
  assert.equal(result.firstFailedStep, 1);
  assert.equal(result.comprehensionDemonstrated, false);
});

test("diagnoses a dropped inner derivative at the chain-rule step", () => {
  const result = auditDerivation({
    submittedSteps: [correct[0], {
      rule: "CHAIN_RULE",
      expression: "2*x*sin(x^3) + x^2*cos(x^3)"
    }, correct[2]]
  });
  assert.equal(result.firstFailedStep, 2);
  assert.equal(result.failureCode, "CHAIN_RULE_INNER_DERIVATIVE_DROPPED");
  assert.match(result.scaffold, /inner function/);
  assert.doesNotMatch(result.feedback, /3\*x\^2/);
});

test("equivalent expression with an incorrect rule tag is not accepted as a valid derivation", () => {
  const result = auditDerivation({
    submittedSteps: [{ ...correct[0], rule: "CHAIN_RULE" }, correct[1], correct[2]]
  });
  assert.equal(result.firstFailedStep, 1);
  assert.equal(result.failureCode, "RULE_TAG_MISMATCH");
});

test("missing step is diagnosed at the first absent transition", () => {
  const result = auditDerivation({ submittedSteps: [correct[0]] });
  assert.equal(result.firstFailedStep, 2);
  assert.equal(result.failureCode, "STEP_NOT_SUBMITTED");
});

test("unsupported symbols and executable-style expressions are rejected safely", () => {
  for (const expression of ["2*y*sin(x^3)", "x=3", "foo(x)", "x[0]"]) {
    const result = auditDerivation({
      submittedSteps: [{ rule: "PRODUCT_RULE", expression }, correct[1], correct[2]]
    });
    assert.equal(result.derivationCorrect, false);
    assert.equal(result.firstFailedStep, 1);
  }
});

test("rule feedback does not expose the expected final derivative", () => {
  const result = auditDerivation({
    submittedSteps: [correct[0], {
      rule: "CHAIN_RULE",
      expression: "2*x*sin(x^3) + x^2*cos(x^3)"
    }, correct[2]]
  });
  assert.doesNotMatch(result.feedback + result.scaffold, /3\*x\^4/);
});
