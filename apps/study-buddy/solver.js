/**
 * Deterministic exact-rational solver for a deliberately narrow Year 10 equation scope.
 * Supports a*x + b = c or c = a*x + b, with finite decimal literals.
 * It is not a CAS, natural-language parser, AI tutor or mastery assessor.
 */
function absBigInt(value) {
  return value < 0n ? -value : value;
}

function gcd(a, b) {
  a = absBigInt(a);
  b = absBigInt(b);
  while (b !== 0n) {
    const next = a % b;
    a = b;
    b = next;
  }
  return a === 0n ? 1n : a;
}

function rational(numerator, denominator = 1n) {
  if (denominator === 0n) throw new Error("Division by zero.");
  let n = numerator;
  let d = denominator;
  if (d < 0n) { n = -n; d = -d; }
  const divisor = gcd(n, d);
  return { n: n / divisor, d: d / divisor };
}

function parseDecimal(value) {
  if (typeof value !== "string" || !/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(value)) {
    throw new Error("Only integer and finite-decimal literals are supported.");
  }
  const negative = value.startsWith("-");
  const unsigned = value.replace(/^[+-]/, "");
  const parts = unsigned.split(".");
  const whole = parts[0] || "0";
  const fraction = parts[1] || "";
  const denominator = 10n ** BigInt(fraction.length);
  const numerator = BigInt(whole) * denominator + BigInt(fraction || "0");
  return rational(negative ? -numerator : numerator, denominator);
}

function add(a, b) {
  return rational(a.n * b.d + b.n * a.d, a.d * b.d);
}
function subtract(a, b) {
  return rational(a.n * b.d - b.n * a.d, a.d * b.d);
}
function multiply(a, b) {
  return rational(a.n * b.n, a.d * b.d);
}
function divide(a, b) {
  if (b.n === 0n) throw new Error("Division by zero.");
  return rational(a.n * b.d, a.d * b.n);
}
function equal(a, b) {
  return a.n === b.n && a.d === b.d;
}
function isZero(value) {
  return value.n === 0n;
}
function isOne(value) {
  return value.n === 1n && value.d === 1n;
}
function rationalText(value) {
  return value.d === 1n ? String(value.n) : String(value.n) + "/" + String(value.d);
}
function positive(value) {
  return value.n >= 0n;
}
function absolute(value) {
  return rational(absBigInt(value.n), value.d);
}

function parseLinearExpression(input) {
  if (typeof input !== "string" || !input.trim()) throw new Error("Expression must be non-empty text.");
  const compact = input.replace(/\s+/g, "");
  const terms = compact.match(/[+-]?[^+-]+/g);
  if (!terms || terms.join("") !== compact) throw new Error("Unsupported expression syntax.");
  let coefficient = rational(0n);
  let constant = rational(0n);
  for (const term of terms) {
    if (/^[+-]?x$/i.test(term)) {
      coefficient = add(coefficient, rational(term.startsWith("-") ? -1n : 1n));
      continue;
    }
    const variable = term.match(/^([+-]?(?:\d+(?:\.\d*)?|\.\d+))\*?x$/i);
    if (variable) {
      coefficient = add(coefficient, parseDecimal(variable[1]));
      continue;
    }
    if (/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(term)) {
      constant = add(constant, parseDecimal(term));
      continue;
    }
    throw new Error("Unsupported term: " + term);
  }
  return { coefficient, constant };
}

function formatLinear(coefficient, constant) {
  let variable;
  if (equal(coefficient, rational(1n))) variable = "x";
  else if (equal(coefficient, rational(-1n))) variable = "-x";
  else variable = rationalText(coefficient) + "x";
  if (isZero(constant)) return variable;
  if (positive(constant)) return variable + " + " + rationalText(constant);
  return variable + " - " + rationalText(absolute(constant));
}

function formatEquation(coefficient, constant, right) {
  return formatLinear(coefficient, constant) + " = " + rationalText(right);
}

/**
 * @param {string} inputEquation
 * @returns {{supported:true,solution:string,normalizedEquation:string,steps:Array,verification:object,limitations:string[]}}
 */
export function solveLinearEquation(inputEquation) {
  if (typeof inputEquation !== "string") throw new Error("Enter an equation as text.");
  const parts = inputEquation.split("=");
  if (parts.length !== 2) throw new Error("Enter exactly one equals sign.");
  const left = parseLinearExpression(parts[0]);
  const right = parseLinearExpression(parts[1]);

  let coefficient;
  let constant;
  let target;
  if (!isZero(left.coefficient) && isZero(right.coefficient)) {
    coefficient = left.coefficient;
    constant = left.constant;
    target = right.constant;
  } else if (isZero(left.coefficient) && !isZero(right.coefficient)) {
    coefficient = left.coefficient;
    constant = left.constant;
    target = right.constant;
  } else if (isZero(left.coefficient) && !isZero(right.coefficient)) {
    coefficient = right.coefficient;
    constant = right.constant;
    target = left.constant;
  } else {
    throw new Error("Supported equations must have x on exactly one side and a constant on the other.");
  }

  if (isZero(coefficient)) throw new Error("The coefficient of x must be non-zero.");
  const normalizedEquation = formatEquation(coefficient, constant, target);
  const steps = [];
  let currentConstant = constant;
  let currentRight = target;

  if (!isZero(currentConstant)) {
    const operand = absolute(currentConstant);
    const operation = positive(currentConstant) ? "SUBTRACT_BOTH_SIDES" : "ADD_BOTH_SIDES";
    currentRight = subtract(currentRight, currentConstant);
    steps.push({
      operation,
      operand: rationalText(operand),
      before: normalizedEquation,
      after: formatEquation(coefficient, rational(0n), currentRight),
      explanation: (positive(currentConstant) ? "Subtract " : "Add ") +
        rationalText(operand) + " on both sides."
    });
  }

  const solution = divide(currentRight, coefficient);
  if (!isOne(coefficient)) {
    const before = formatEquation(coefficient, rational(0n), currentRight);
    steps.push({
      operation: "DIVIDE_BOTH_SIDES",
      operand: rationalText(coefficient),
      before,
      after: "x = " + rationalText(solution),
      explanation: "Divide both sides by " + rationalText(coefficient) + "."
    });
  }

  const substitutedLeft = add(multiply(coefficient, solution), constant);
  const verified = equal(substitutedLeft, target);
  if (!verified) throw new Error("Internal verification failed; no answer was returned.");

  return {
    supported: true,
    inputEquation,
    normalizedEquation,
    solution: rationalText(solution),
    steps,
    verification: {
      method: "EXACT_RATIONAL_SUBSTITUTION",
      left: rationalText(substitutedLeft),
      right: rationalText(target),
      equal: true
    },
    limitations: [
      "Only a*x + b = c or c = a*x + b is supported.",
      "No natural-language parsing, multiple variables or general symbolic algebra.",
      "A correct solution does not measure learner comprehension or mastery."
    ]
  };
}
