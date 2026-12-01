import { derivative, parse, simplify } from "mathjs";

export const DERIVATION_LESSONS = {
  productChain: {
    id: "productChain",
    title: "Differentiate a product containing a composite function",
    variable: "x",
    sourceExpression: "x^2 * sin(x^3)",
    steps: [
      {
        index: 1,
        rule: "PRODUCT_RULE",
        expected: "2*x*sin(x^3) + x^2*D(sin(x^3))",
        misconception: "PRODUCT_RULE_INCOMPLETE",
        scaffold: "Identify u and v. Write u'v + uv'. Keep the derivative of the second factor visible; do not omit either product term.",
        why: "The product rule differentiates both factors in separate terms."
      },
      {
        index: 2,
        rule: "CHAIN_RULE",
        expectedFromPrevious: true,
        misconception: "CHAIN_RULE_INNER_DERIVATIVE_DROPPED",
        scaffold: "For sin(g(x)), write cos(g(x)) multiplied by g'(x). What is the derivative of the inner function x^3?",
        why: "The chain rule requires the derivative of the inner function as a multiplicative factor."
      },
      {
        index: 3,
        rule: "SIMPLIFY",
        expectedFromPrevious: true,
        misconception: "ALGEBRAIC_SIMPLIFICATION",
        scaffold: "Collect numerical coefficients and powers of x in each product. Keep the two product-rule terms separate.",
        why: "Simplification must preserve the expression's value for every allowed x."
      }
    ]
  }
};

const ALLOWED_SYMBOLS = new Set(["x", "pi", "e"]);
const ALLOWED_OPERATORS = new Set(["+", "-", "*", "/", "^"]);
const ALLOWED_FUNCTIONS = new Set(["sin", "cos", "exp", "log", "sqrt", "D"]);
const ALLOWED_NODE_TYPES = new Set([
  "OperatorNode",
  "SymbolNode",
  "ConstantNode",
  "ParenthesisNode",
  "FunctionNode"
]);
const MAX_AST_DEPTH = 12;
const MAX_AST_NODES = 64;

function parseRestricted(expression) {
  if (typeof expression !== "string" || !expression.trim() || expression.length > 500) {
    throw new Error("Enter a non-empty expression of at most 500 characters.");
  }

  const root = parse(expression);
  let nodeCount = 0;

  function visit(node, depth, parent = null) {
    nodeCount += 1;
    if (nodeCount > MAX_AST_NODES) {
      throw new Error("Expression exceeds the 64-node symbolic complexity limit.");
    }
    if (depth > MAX_AST_DEPTH) {
      throw new Error("Expression exceeds the 12-level symbolic depth limit.");
    }
    if (!ALLOWED_NODE_TYPES.has(node.type)) {
      throw new Error("Unsupported syntax node: " + node.type + ".");
    }

    if (node.type === "SymbolNode") {
      const isFunctionIdentifier =
        parent?.type === "FunctionNode" && parent.fn === node;
      if (!isFunctionIdentifier && !ALLOWED_SYMBOLS.has(node.name)) {
        throw new Error("Only the variable x and numeric constants are allowed in this exercise.");
      }
    }

    if (node.type === "OperatorNode" && !ALLOWED_OPERATORS.has(node.op)) {
      throw new Error("That operator is outside this exercise's verified scope.");
    }

    if (node.type === "FunctionNode") {
      const functionName = node.fn?.name;
      if (node.fn?.type !== "SymbolNode" || !ALLOWED_FUNCTIONS.has(functionName)) {
        throw new Error("That function is outside this exercise's verified scope.");
      }
      if (!Array.isArray(node.args) || node.args.length !== 1) {
        throw new Error("Function " + functionName + " must have exactly one argument.");
      }
    }

    node.forEach(child => visit(child, depth + 1, node));
  }

  visit(root, 1);
  return root;
}

function equivalent(left, right) {
  const a = parseRestricted(left);
  const b = parseRestricted(right);
  const difference = simplify(parse("(" + a.toString() + ") - (" + b.toString() + ")"));
  if (difference.isConstantNode && Number(difference.value) === 0) return true;
  return difference.toString() === "0";
}

function derivativeOfInnerFunction() {
  return derivative(parseRestricted("sin(x^3)"), "x").toString();
}

function expectedStepExpression(lesson, index) {
  if (index === 0) return lesson.steps[0].expected;
  if (index === 1) {
    const inner = derivativeOfInnerFunction();
    return "2*x*sin(x^3) + x^2*(" + inner + ")";
  }
  if (index === 2) {
    const chainExpanded = expectedStepExpression(lesson, 1);
    return simplify(parseRestricted(chainExpanded)).toString();
  }
  throw new Error("Unknown derivation step.");
}

function diagnoseFailure(lesson, index, expression) {
  if (index === 0) {
    return {
      code: "PRODUCT_RULE_INCOMPLETE",
      feedback: "The first transition does not yet preserve both product-rule contributions.",
      scaffold: lesson.steps[index].scaffold,
      why: lesson.steps[index].why
    };
  }
  if (index === 1) {
    const missingInner = "2*x*sin(x^3) + x^2*cos(x^3)";
    try {
      if (equivalent(expression, missingInner)) {
        return {
          code: "CHAIN_RULE_INNER_DERIVATIVE_DROPPED",
          feedback: "You differentiated the outer sine function but omitted the derivative of its inner function.",
          scaffold: lesson.steps[index].scaffold,
          why: lesson.steps[index].why
        };
      }
    } catch {}
    return {
      code: "CHAIN_RULE_TRANSITION_INVALID",
      feedback: "The chain-rule transition is not symbolically equivalent to the required derivative of the inner function.",
      scaffold: lesson.steps[index].scaffold,
      why: lesson.steps[index].why
    };
  }
  return {
    code: "SIMPLIFICATION_NOT_EQUIVALENT",
    feedback: "This simplification changes the symbolic expression or is not in the accepted equivalent form.",
    scaffold: lesson.steps[index].scaffold,
    why: lesson.steps[index].why
  };
}

/**
 * Bounded, authored differentiation pathway only.
 * The evaluator returns mathematical transition evidence, not proof of comprehension.
 */
export function auditDerivation({ lessonId = "productChain", submittedSteps = [] } = {}) {
  const lesson = DERIVATION_LESSONS[lessonId];
  if (!lesson) throw new Error("Unknown derivation lesson.");
  if (!Array.isArray(submittedSteps)) throw new Error("submittedSteps must be an array.");

  const expectedStepCount = lesson.steps.length;
  if (submittedSteps.length !== expectedStepCount) {
    const firstMismatch = Math.min(submittedSteps.length, expectedStepCount) + 1;
    return {
      status: "FIRST_FAILED_STEP_FOUND",
      derivationCorrect: false,
      comprehensionDemonstrated: false,
      passedSteps: [],
      firstFailedStep: firstMismatch,
      failureCode: "STEP_COUNT_MISMATCH",
      expectedStepCount,
      receivedStepCount: submittedSteps.length,
      feedback: submittedSteps.length > expectedStepCount
        ? "The submission contains extra derivation steps. Remove trailing steps and submit exactly the authored three transitions."
        : "The submission does not contain every required transition. Supply exactly the authored three transitions.",
      scaffold: "Complete one product-rule transition, one chain-rule transition and one simplification transition."
    };
  }

  const audit = [];
  for (let index = 0; index < lesson.steps.length; index += 1) {
    const expectedStep = lesson.steps[index];
    const submitted = submittedSteps[index];
    if (!submitted || typeof submitted.expression !== "string") {
      const diagnosis = diagnoseFailure(lesson, index, "");
      return {
        status: "FIRST_FAILED_STEP_FOUND",
        derivationCorrect: false,
        comprehensionDemonstrated: false,
        passedSteps: audit,
        firstFailedStep: index + 1,
        failureCode: "STEP_NOT_SUBMITTED",
        expectedStepCount,
        receivedStepCount: submittedSteps.length,
        feedback: "This step has not been supplied yet. " + diagnosis.feedback,
        scaffold: diagnosis.scaffold,
        explanation: diagnosis.why
      };
    }

    let expressionValid = false;
    try {
      parseRestricted(submitted.expression);
      expressionValid = equivalent(
        submitted.expression,
        expectedStepExpression(lesson, index)
      );
    } catch (error) {
      return {
        status: "FIRST_FAILED_STEP_FOUND",
        derivationCorrect: false,
        comprehensionDemonstrated: false,
        passedSteps: audit,
        firstFailedStep: index + 1,
        failureCode: "EXPRESSION_OUTSIDE_VERIFIED_SCOPE",
        expectedStepCount,
        receivedStepCount: submittedSteps.length,
        feedback: "I cannot safely assess this expression in the current symbolic grammar: " + error.message,
        scaffold: expectedStep.scaffold,
        explanation: "The evaluator refuses unsupported syntax rather than guessing."
      };
    }

    if (submitted.rule !== expectedStep.rule) {
      return {
        status: "FIRST_FAILED_STEP_FOUND",
        derivationCorrect: false,
        comprehensionDemonstrated: false,
        passedSteps: audit,
        firstFailedStep: index + 1,
        failureCode: "RULE_TAG_MISMATCH",
        expectedStepCount,
        receivedStepCount: submittedSteps.length,
        feedback: "The expression may be equivalent, but the rule label does not match the operation being assessed. Select the rule that justifies this transition.",
        scaffold: expectedStep.scaffold,
        explanation: expectedStep.why
      };
    }

    if (!expressionValid) {
      const diagnosis = diagnoseFailure(lesson, index, submitted.expression);
      return {
        status: "FIRST_FAILED_STEP_FOUND",
        derivationCorrect: false,
        comprehensionDemonstrated: false,
        passedSteps: audit,
        firstFailedStep: index + 1,
        failureCode: diagnosis.code,
        expectedStepCount,
        receivedStepCount: submittedSteps.length,
        feedback: diagnosis.feedback,
        scaffold: diagnosis.scaffold,
        explanation: diagnosis.why
      };
    }

    audit.push({
      step: index + 1,
      rule: expectedStep.rule,
      symbolicTransitionVerified: true
    });
  }

  return {
    status: "DERIVATION_VERIFIED_TRANSFER_REQUIRED",
    derivationCorrect: true,
    comprehensionDemonstrated: false,
    passedSteps: audit,
    firstFailedStep: null,
    expectedStepCount,
    receivedStepCount: submittedSteps.length,
    feedback: "Each submitted transition passed this exercise's symbolic and rule-tag checks. Understanding has not yet been demonstrated; a fresh transfer task and learner rationale are still required."
  };
}

/**
 * Called only in a trusted server-side evaluator process with an issuer whose
 * private key is held outside the repository. Browser code must never receive it.
 */
export function createAttestedDerivationAuditor({ issuer } = {}) {
  if (!issuer || typeof issuer.issue !== "function") {
    throw new TypeError("A configured derivation evidence issuer is required.");
  }
  return Object.freeze({
    audit(input = {}) {
      return issuer.issue(auditDerivation(input));
    }
  });
}
