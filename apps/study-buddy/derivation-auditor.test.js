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

test("missing and trailing steps are rejected before expression evaluation", () => {
  const missing = auditDerivation({ submittedSteps: [correct[0]] });
  assert.equal(missing.firstFailedStep, 2);
  assert.equal(missing.failureCode, "STEP_COUNT_MISMATCH");
  const trailing = auditDerivation({ submittedSteps: [...correct, { rule: "EXTRA", expression: "x" }] });
  assert.equal(trailing.firstFailedStep, 4);
  assert.equal(trailing.failureCode, "STEP_COUNT_MISMATCH");
  assert.equal(trailing.receivedStepCount, 4);
});

test("positive AST allowlist rejects unsupported nodes and symbols", () => {
  for (const expression of [
    "2*y*sin(x^3)",
    "x=3",
    "foo(x)",
    "x[0]",
    "tan(x)",
    "sqrt(x, 2)",
    "D(x, 2)",
    "[x, x]",
    "{a: x}"
  ]) {
    const result = auditDerivation({
      submittedSteps: [{ rule: "PRODUCT_RULE", expression }, correct[1], correct[2]]
    });
    assert.equal(result.derivationCorrect, false, expression);
    assert.equal(result.firstFailedStep, 1, expression);
  }
});

test("AST depth and node limits are enforced", () => {
  const tooDeep = "sin(".repeat(13) + "x" + ")".repeat(13);
  const tooManyNodes = Array.from({ length: 33 }, () => "x").join("+");
  for (const expression of [tooDeep, tooManyNodes]) {
    const result = auditDerivation({
      submittedSteps: [{ rule: "PRODUCT_RULE", expression }, correct[1], correct[2]]
    });
    assert.equal(result.derivationCorrect, false);
    assert.equal(result.failureCode, "EXPRESSION_OUTSIDE_VERIFIED_SCOPE");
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
