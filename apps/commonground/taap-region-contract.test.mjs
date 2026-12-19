import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const clientSource = readFileSync(new URL("./supabase-client.js", import.meta.url), "utf8");
const appSource = readFileSync(new URL("./app.js", import.meta.url), "utf8");

test("the shared TAAP client pins invocations to the SDK Sydney region", () => {
  assert.match(clientSource, /FunctionRegion\?\.ApSoutheast2/);
  assert.match(clientSource, /functions\.invoke\("taap-user-gateway", \{ body: payload, region: functionRegion \}\)/);
  assert.match(clientSource, /x-sb-edge-region/);
});

test("administrator invitation uses the shared TAAP helper", () => {
  assert.match(appSource, /invokeTAAP\(\{action:"invite",email,assignedRole:role\}\)/);
  assert.doesNotMatch(appSource, /functions\.invoke\("taap-user-gateway"/);
});
