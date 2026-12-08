import test from "node:test";
import assert from "node:assert/strict";
import { evaluateLinearDerivation, explainDerivationFailure } from "./derivation.js";

const correct = {
  initialEquation: "3x + 5 = 20",
  expectedValue: 5,
  steps: [
    { operation: "SUBTRACT_BOTH_SIDES", operand: 5, equation: "3x = 15", source: "LEARNER" },
    { operation: "DIVIDE_BOTH_SIDES", operand: 3, equation: "x = 5", source: "LEARNER" }
  ]
};

test("accepts a correctly ordered, source-labelled linear derivation", () => {
  const result = evaluateLinearDerivation(correct);
  assert.equal(result.valid, true);
  assert.equal(result.solution, 5);
  assert.equal(result.checkedSteps, 2);
  assert.equal(result.mastery, "NOT_ASSESSED");
});

test("identifies the first invalid transformation", () => {
  const result = evaluateLinearDerivation({
    ...correct,
    steps: [
      { operation: "SUBTRACT_BOTH_SIDES", operand: 5, equation: "3x = 20", source: "LEARNER" },
      correct.steps[1]
    ]
  });
  assert.equal(result.valid, false);
  assert.equal(result.firstFailedStep, 1);
  assert.equal(result.checkedSteps, 0);
});

test("does not accept a correct next equation paired with a false declared operation", () => {
  const result = evaluateLinearDerivation({
    initialEquation: "3x + 5 = 20",
    steps: [{ operation: "ADD_BOTH_SIDES", operand: 5, equation: "3x = 15", source: "LEARNER" }]
  });
  assert.equal(result.valid, false);
  assert.equal(result.firstFailedStep, 1);
});

test("requires source labels for every step", () => {
  const result = evaluateLinearDerivation({
    initialEquation: "x + 2 = 4",
    steps: [{ operation: "SUBTRACT_BOTH_SIDES", operand: 2, equation: "x = 2", source: "" }]
  });
  assert.equal(result.valid, false);
  assert.match(result.reason, /source label/);
});

test("rejects division by zero and unsupported operations", () => {
  const zero = evaluateLinearDerivation({
    initialEquation: "x = 2",
    steps: [{ operation: "DIVIDE_BOTH_SIDES", operand: 0, equation: "x = 2", source: "LEARNER" }]
  });
  assert.match(zero.reason, /Division by zero/);
  const unsupported = evaluateLinearDerivation({
    initialEquation: "x = 2",
    steps: [{ operation: "SQUARE_BOTH_SIDES", operand: 2, equation: "x = 4", source: "LEARNER" }]
  });
  assert.match(unsupported.reason, /Unsupported operation/);
});

test("rejects unsupported syntax instead of evaluating arbitrary expressions", () => {
  const result = evaluateLinearDerivation({
    initialEquation: "x + (2 * 3) = 8",
    steps: [{ operation: "SUBTRACT_BOTH_SIDES", operand: 6, equation: "x = 2", source: "LEARNER" }]
  });
  assert.equal(result.valid, false);
  assert.equal(result.firstFailedStep, 0);
});

test("checks the expected final value but never promotes mastery", () => {
  const result = evaluateLinearDerivation({ ...correct, expectedValue: 6 });
  assert.equal(result.valid, false);
  assert.equal(result.firstFailedStep, 3);
  assert.equal(result.mastery, "NOT_ASSESSED");
});

test("requires at least one explicit step", () => {
  const result = evaluateLinearDerivation({ initialEquation: "x = 5", steps: [] });
  assert.equal(result.valid, false);
  assert.equal(result.firstFailedStep, 1);
});


test("provides a targeted next action for an incorrect equivalence transformation", () => {
  const result = evaluateLinearDerivation({
    initialEquation: "3x + 5 = 20",
    expectedValue: 5,
    steps: [
      { operation: "SUBTRACT_BOTH_SIDES", operand: 5, equation: "3x = 20", source: "LEARNER" },
      { operation: "DIVIDE_BOTH_SIDES", operand: 3, equation: "x = 5", source: "LEARNER" }
    ]
  });
  assert.equal(result.firstFailedStep, 1);
  assert.match(explainDerivationFailure(result), /same operation to the left and right sides/i);
  assert.match(explainDerivationFailure(result), /calculate both new sides/i);
});

test("explains that an equivalent but unfinished equation still needs x isolated", () => {
  const result = evaluateLinearDerivation({
    initialEquation: "3x + 5 = 20",
    steps: [{ operation: "SUBTRACT_BOTH_SIDES", operand: 5, equation: "3x = 15", source: "LEARNER" }]
  });
  assert.equal(result.firstFailedStep, 2);
  assert.match(explainDerivationFailure(result), /x has not been left by itself/i);
});

test("unsupported starting notation receives bounded-scope feedback", () => {
  const result = evaluateLinearDerivation({
    initialEquation: "x + (2 * 3) = 8",
    steps: [{ operation: "SUBTRACT_BOTH_SIDES", operand: 6, equation: "x = 2", source: "LEARNER" }]
  });
  assert.equal(result.firstFailedStep, 0);
  assert.match(explainDerivationFailure(result), /not guessed/i);
});
