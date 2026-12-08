const SUPPORTED = new Set([
  "$schema", "$id", "title", "description", "type", "additionalProperties",
  "required", "properties", "const", "enum", "minLength", "maxLength",
  "pattern", "format", "minItems", "items", "minimum", "maximum"
]);

const isObject = value => value !== null && typeof value === "object" && !Array.isArray(value);
const equal = (a, b) => JSON.stringify(a) === JSON.stringify(b);

function schemaProblems(schema, path = "$schema") {
  const problems = [];
  if (!isObject(schema)) return [{ path, keyword: "schema", message: "Schema must be an object." }];
  for (const key of Object.keys(schema)) {
    if (!SUPPORTED.has(key)) problems.push({ path, keyword: key, message: "Unsupported schema keyword; refusing to ignore it." });
  }
  if (schema.type !== undefined && !["object","array","string","integer","number","boolean","null"].includes(schema.type)) problems.push({ path, keyword: "type", message: "Unsupported or invalid schema type." });
  if (schema.format !== undefined && !["date","date-time"].includes(schema.format)) problems.push({ path, keyword: "format", message: "Unsupported format; refusing to ignore it." });
  if (schema.pattern !== undefined) { try { new RegExp(schema.pattern); } catch { problems.push({ path, keyword: "pattern", message: "Invalid regular expression in schema." }); } }
  if (schema.required !== undefined && (!Array.isArray(schema.required) || !schema.required.every(x => typeof x === "string"))) problems.push({ path, keyword: "required", message: "required must be an array of strings." });
  if (schema.enum !== undefined && !Array.isArray(schema.enum)) problems.push({ path, keyword: "enum", message: "enum must be an array." });
  if (schema.additionalProperties !== undefined && typeof schema.additionalProperties !== "boolean" && !isObject(schema.additionalProperties)) problems.push({ path, keyword: "additionalProperties", message: "additionalProperties must be boolean or a schema." });
  if (schema.properties !== undefined) {
    if (!isObject(schema.properties)) problems.push({ path, keyword: "properties", message: "properties must be an object." });
    else for (const [key, child] of Object.entries(schema.properties)) problems.push(...schemaProblems(child, path + ".properties." + key));
  }
  if (schema.items !== undefined) problems.push(...schemaProblems(schema.items, path + ".items"));
  if (isObject(schema.additionalProperties)) problems.push(...schemaProblems(schema.additionalProperties, path + ".additionalProperties"));
  return problems;
}

function validDate(value) {
  if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
  const d = new Date(value + "T00:00:00Z");
  return !Number.isNaN(d.valueOf()) && d.toISOString().slice(0, 10) === value;
}

function validDateTime(value) {
  if (typeof value !== "string" ||
      !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\\.\d+)?(?:Z|[+-]\d{2}:\d{2})$/.test(value)) return false;
  return !Number.isNaN(Date.parse(value));
}

function typeMatches(value, type) {
  switch (type) {
    case "object": return isObject(value);
    case "array": return Array.isArray(value);
    case "string": return typeof value === "string";
    case "integer": return Number.isInteger(value);
    case "number": return typeof value === "number" && Number.isFinite(value);
    case "boolean": return typeof value === "boolean";
    case "null": return value === null;
    default: return false;
  }
}

export function validateSchemaInstance(instance, schema) {
  const unsupported = schemaProblems(schema);
  if (unsupported.length) return unsupported;
  const errors = [];
  const visit = (value, rule, path) => {
    if (rule.const !== undefined && !equal(value, rule.const)) {
      errors.push({ path, keyword: "const", message: "Value does not match const." });
      return;
    }
    if (rule.enum && !rule.enum.some(item => equal(value, item))) {
      errors.push({ path, keyword: "enum", message: "Value is not an allowed enum member." });
      return;
    }
    if (rule.type && !typeMatches(value, rule.type)) {
      errors.push({ path, keyword: "type", message: "Expected " + rule.type + "." });
      return;
    }
    if (typeof value === "string") {
      if (rule.minLength !== undefined && [...value].length < rule.minLength) errors.push({ path, keyword: "minLength", message: "String is too short." });
      if (rule.maxLength !== undefined && [...value].length > rule.maxLength) errors.push({ path, keyword: "maxLength", message: "String is too long." });
      if (rule.pattern !== undefined) {
        let regex;
        try { regex = new RegExp(rule.pattern); }
        catch { errors.push({ path, keyword: "pattern", message: "Schema contains an invalid regular expression." }); return; }
        if (!regex.test(value)) errors.push({ path, keyword: "pattern", message: "String does not match the required pattern." });
      }
      if (rule.format === "date" && !validDate(value)) errors.push({ path, keyword: "format", message: "Expected a valid calendar date (YYYY-MM-DD)." });
      if (rule.format === "date-time" && !validDateTime(value)) errors.push({ path, keyword: "format", message: "Expected an RFC 3339 date-time with timezone." });
      if (rule.format !== undefined && !["date", "date-time"].includes(rule.format)) errors.push({ path, keyword: "format", message: "Unsupported format; refusing to ignore it." });
    }
    if (typeof value === "number") {
      if (rule.minimum !== undefined && value < rule.minimum) errors.push({ path, keyword: "minimum", message: "Number is below minimum." });
      if (rule.maximum !== undefined && value > rule.maximum) errors.push({ path, keyword: "maximum", message: "Number is above maximum." });
    }
    if (Array.isArray(value)) {
      if (rule.minItems !== undefined && value.length < rule.minItems) errors.push({ path, keyword: "minItems", message: "Array has too few items." });
      if (rule.items) value.forEach((item, index) => visit(item, rule.items, path + "[" + index + "]"));
    }
    if (isObject(value)) {
      for (const key of rule.required || []) {
        if (!Object.prototype.hasOwnProperty.call(value, key)) errors.push({ path, keyword: "required", message: "Missing required property: " + key });
      }
      for (const [key, item] of Object.entries(value)) {
        if (rule.properties && Object.prototype.hasOwnProperty.call(rule.properties, key)) {
          visit(item, rule.properties[key], path + "." + key);
        } else if (rule.additionalProperties === false) {
          errors.push({ path: path + "." + key, keyword: "additionalProperties", message: "Undeclared property is not allowed." });
        } else if (isObject(rule.additionalProperties)) {
          visit(item, rule.additionalProperties, path + "." + key);
        }
      }
    }
  };
  visit(instance, schema, "$");
  return errors;
}

export function assertSupportedSchema(schema) {
  const problems = schemaProblems(schema);
  if (problems.length) {
    const error = new Error("Schema uses unsupported or invalid keywords: " + problems.map(x => x.path + " (" + x.keyword + ")").join(", "));
    error.problems = problems;
    throw error;
  }
  return true;
}
