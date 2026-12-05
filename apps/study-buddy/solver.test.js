import test from "node:test";
import assert from "node:assert/strict";
import { solveLinearEquation } from "./solver.js";

test("solves a standard Year 10 linear equation with explicit inverse operations", () => {
  const result = solveLinearEquation("3x + 5 = 20");
  assert.equal(result.solution, "5");
  assert.equal(result.verification.equal, true);
  assert.deepEqual(result.steps.map(step => step.operation), ["SUBTRACT_BOTH_SIDES", "DIVIDE_BOTH_SIDES"]);
  assert.equal(result.steps[0].after, "3x = 15");
  assert.equal(result.steps[1].after, "x = 5");
});

test("solves equations with negative coefficients and fractional solutions exactly", () => {
  const result = solveLinearEquation("-2x + 3 = 0");
  assert.equal(result.solution, "3/2");
  assert.equal(result.verification.left, "0");
  assert.equal(result.verification.right, "0");
});

test("parses finite decimals exactly and supports the variable on the right", () => {
  assert.equal(solveLinearEquation("0.5x + 0.25 = 1").solution, "3/2");
  assert.equal(solveLinearEquation("20 = 3x + 5").solution, "5");
});

test("handles negative constants and zero constant terms", () => {
  assert.equal(solveLinearEquation("4x - 7 = 13").solution, "5");
  assert.equal(solveLinearEquation("-3x = 6").solution, "-2");
});

test("rejects unsupported equations rather than guessing", () => {
  assert.throws(() => solveLinearEquation("2x + 3 = x + 5"), /exactly one side/);
  assert.throws(() => solveLinearEquation("x^2 + 1 = 5"), /Unsupported term/);
  assert.throws(() => solveLinearEquation("2x + 3"), /exactly one equals sign/);
  assert.throws(() => solveLinearEquation("0x + 3 = 5"), /exactly one side|non-zero/);
  assert.throws(() => solveLinearEquation("2x + 3 = 5 = 7"), /exactly one equals sign/);
});

test("runs a frozen 100-case synthetic benchmark with exact rational expected answers", () => {
  for (let i = 0; i < 100; i += 1) {
    const denominator = BigInt((i % 7) + 1);
    const quotient = BigInt((i % 2 === 0 ? 1 : -1) * ((i * 5) % 9 + 1));
    const coefficient = BigInt((i % 2 === 0 ? 1 : -1)) * denominator * BigInt((i % 5) + 1);
    const solutionNumerator = BigInt((i * 17) % 31 - 15);
    const solutionDenominator = denominator;
    const constant = BigInt((i * 13) % 41 - 20);
    const right = (coefficient / denominator) * solutionNumerator + constant;
    const coeffText = String(coefficient);
    const constText = constant < 0n ? " - " + String(-constant) : " + " + String(constant);
    const equation = coeffText + "x" + (constant === 0n ? "" : constText) + " = " + String(right);
    const expectedNumerator = (coefficient / denominator) * solutionNumerator;
    const expected = expectedNumerator === 0n
      ? "0"
      : (expectedNumerator % denominator === 0n
        ? String(expectedNumerator / denominator)
        : String(expectedNumerator / gcdForTest(expectedNumerator, denominator)) + "/" + String(denominator / gcdForTest(expectedNumerator, denominator)));
    const result = solveLinearEquation(equation);
    assert.equal(result.solution, expected, "benchmark case " + i + ": " + equation);
    assert.equal(result.verification.equal, true, "substitution case " + i);
  }
});

function gcdForTest(a, b) {
  a = a < 0n ? -a : a;
  while (b !== 0n) { const next = a % b; a = b; b = next; }
  return a;
}
