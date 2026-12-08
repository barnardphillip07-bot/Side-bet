/**
 * Restricted, deterministic linear-equation derivation checker.
 *
 * Scope: equations containing one variable (x), numeric constants, + and -,
 * and explicit learner-declared operations applied to both sides.
 * This is not a general-purpose CAS, semantic reasoner, or mastery assessor.
 * No eval(), Function(), or arbitrary expression execution is used.
 */

const EPSILON = 1e-9;

function parseLinearExpression(input) {
  if (typeof input !== "string" || !input.trim()) throw new Error("Expression must be a non-empty string.");
  const compact = input.replace(/\s+/g, "");
  const terms = compact.match(/[+-]?[^+-]+/g);
  if (!terms || terms.join("") !== compact) throw new Error("Unsupported expression syntax.");

  let coefficient = 0;
  let constant = 0;
  for (const rawTerm of terms) {
    const term = rawTerm.trim();
    if (/^[+-]?x$/i.test(term)) {
      coefficient += term.toLowerCase().startsWith("-") ? -1 : 1;
      continue;
    }
    const variable = term.match(/^([+-]?(?:\d+(?:\.\d*)?|\.\d+))\*?x$/i);
    if (variable) {
      coefficient += Number(variable[1]);
      continue;
    }
    if (/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(term)) {
      constant += Number(term);
      continue;
    }
    throw new Error("Unsupported term: " + term);
  }
  if (!Number.isFinite(coefficient) || !Number.isFinite(constant)) throw new Error("Expression contains a non-finite value.");
  return { coefficient, constant };
}

function parseEquation(equation) {
  if (typeof equation !== "string") throw new Error("Equation must be text.");
  const parts = equation.split("=");
  if (parts.length !== 2) throw new Error("Equation must contain exactly one equals sign.");
  return { left: parseLinearExpression(parts[0]), right: parseLinearExpression(parts[1]) };
}

function close(a, b) {
  return Math.abs(a - b) <= EPSILON * Math.max(1, Math.abs(a), Math.abs(b));
}

function sameExpression(actual, expected) {
  return close(actual.coefficient, expected.coefficient) && close(actual.constant, expected.constant);
}

function applyOperation(equation, operation, operand) {
  if (!Number.isFinite(operand)) throw new Error("Operation operand must be a finite number.");
  const transform = expression => {
    if (operation === "ADD_BOTH_SIDES") return { coefficient: expression.coefficient, constant: expression.constant + operand };
    if (operation === "SUBTRACT_BOTH_SIDES") return { coefficient: expression.coefficient, constant: expression.constant - operand };
    if (operation === "MULTIPLY_BOTH_SIDES") return { coefficient: expression.coefficient * operand, constant: expression.constant * operand };
    if (operation === "DIVIDE_BOTH_SIDES") {
      if (Math.abs(operand) <= EPSILON) throw new Error("Division by zero is not a valid equivalence-preserving step.");
      return { coefficient: expression.coefficient / operand, constant: expression.constant / operand };
    }
    throw new Error("Unsupported operation.");
  };
  return { left: transform(equation.left), right: transform(equation.right) };
}

function solutionOf(equation) {
  const coefficient = equation.left.coefficient - equation.right.coefficient;
  const constant = equation.right.constant - equation.left.constant;
  if (close(coefficient, 0)) return null;
  return constant / coefficient;
}

/**
 * @param {{initialEquation:string, steps:Array<{operation:string,operand:number,equation:string,source:string}>, expectedValue?:number}} input
 * @returns {object} First-failure report; never infers mastery.
 */
export function evaluateLinearDerivation(input) {
  if (!input || typeof input !== "object") throw new Error("A derivation input object is required.");
  if (!Array.isArray(input.steps) || input.steps.length === 0) {
    return { valid: false, firstFailedStep: 1, reason: "At least one explicit derivation step is required.", checkedSteps: 0, mastery: "NOT_ASSESSED" };
  }

  let current;
  try {
    current = parseEquation(input.initialEquation);
  } catch (error) {
    return { valid: false, firstFailedStep: 0, reason: "Initial equation: " + error.message, checkedSteps: 0, mastery: "NOT_ASSESSED" };
  }

  for (let index = 0; index < input.steps.length; index += 1) {
    const step = input.steps[index];
    const stepNumber = index + 1;
    if (!step || typeof step.source !== "string" || !step.source.trim()) {
      return { valid: false, firstFailedStep: stepNumber, reason: "Each step needs a non-empty source label (for example, LEARNER).", checkedSteps: index, mastery: "NOT_ASSESSED" };
    }
    let expected;
    let claimed;
    try {
      expected = applyOperation(current, step.operation, step.operand);
      claimed = parseEquation(step.equation);
    } catch (error) {
      return { valid: false, firstFailedStep: stepNumber, reason: error.message, checkedSteps: index, source: step.source, mastery: "NOT_ASSESSED" };
    }
    if (!sameExpression(claimed.left, expected.left) || !sameExpression(claimed.right, expected.right)) {
      return {
        valid: false, firstFailedStep: stepNumber,
        reason: "The stated next equation does not match the declared operation applied to both sides.",
        expectedNextEquation: null,
        checkedSteps: index, source: step.source, mastery: "NOT_ASSESSED"
      };
    }
    current = claimed;
  }

  const solution = solutionOf(current);
  if (solution === null) {
    return { valid: false, firstFailedStep: input.steps.length + 1, reason: "The final equation does not isolate a unique value for x.", checkedSteps: input.steps.length, solution: null, mastery: "NOT_ASSESSED" };
  }
  const xIsolatedOnLeft =
    close(current.left.coefficient, 1) && close(current.left.constant, 0) && close(current.right.coefficient, 0);
  const xIsolatedOnRight =
    close(current.right.coefficient, 1) && close(current.right.constant, 0) && close(current.left.coefficient, 0);
  if (!xIsolatedOnLeft && !xIsolatedOnRight) {
    return {
      valid: false, firstFailedStep: input.steps.length + 1,
      reason: "The final equation is equivalent but does not isolate x as a standalone variable.",
      checkedSteps: input.steps.length, solution, mastery: "NOT_ASSESSED"
    };
  }
  if (Number.isFinite(input.expectedValue) && !close(solution, input.expectedValue)) {
    return { valid: false, firstFailedStep: input.steps.length + 1, reason: "The derivation is internally consistent but its solution does not match the expected value.", checkedSteps: input.steps.length, solution, mastery: "NOT_ASSESSED" };
  }
  return {
    valid: true, firstFailedStep: null, reason: "All submitted transformations preserve the equation under the declared operations.",
    checkedSteps: input.steps.length, solution, mastery: "NOT_ASSESSED",
    limitation: "A valid derivation is evidence about this restricted exercise only; learner comprehension and transfer remain unassessed."
  };
}


/**
 * Turns a restricted checker failure into a practical next action.
 * It does not infer learner intent or assess mastery.
 */
export function explainDerivationFailure(result) {
  if (!result || result.valid) return "";
  const reason = String(result.reason ?? "");
  if (result.firstFailedStep === 0) {
    return "Check the starting equation first. This checker supports one variable (x), finite decimal constants, + or - terms, and exactly one equals sign; unsupported notation is not guessed.";
  }
  if (/does not match the declared operation/i.test(reason)) {
    return "For this step, apply the same operation to the left and right sides, then calculate both new sides before writing the next equation.";
  }
  if (/division by zero/i.test(reason)) {
    return "Division by zero is not a valid reversible step. Check that the coefficient you are dividing by is non-zero.";
  }
  if (/unsupported operation/i.test(reason)) {
    return "Choose one of the supported operations: add, subtract, multiply or divide both sides by the same finite number.";
  }
  if (/does not isolate a unique value|does not isolate x as a standalone variable/i.test(reason)) {
    return "The equation remains equivalent, but x has not been left by itself. Continue with the inverse operation on both sides until the final line is x = a value.";
  }
  if (/does not match the expected value/i.test(reason)) {
    return "The transformations preserve equality, but the final value differs from the target. Recheck the arithmetic in each step and the expected value.";
  }
  if (/source label/i.test(reason)) {
    return "Each transformation needs a source label. In this learner exercise, label the operation you chose as your own step.";
  }
  if (/at least one explicit derivation step/i.test(reason)) {
    return "Show at least one transformation instead of jumping straight to the answer. State the operation and the resulting equation.";
  }
  if (/unsupported term|unsupported expression syntax|exactly one equals sign/i.test(reason)) {
    return "Rewrite the equation using the supported form: one variable (x), finite decimal constants, + or - terms, and exactly one equals sign.";
  }
  return "Compare the operation you selected with the equation you entered. Make one correction, then check the derivation again.";
}
