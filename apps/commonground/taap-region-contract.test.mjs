import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const clientSource = readFileSync(new URL("./supabase-client.js", import.meta.url), "utf8");
const appSource = readFileSync(new URL("./app.js", import.meta.url), "utf8");
const gatewaySource = readFileSync(new URL("../../supabase/functions/taap-user-gateway/index.ts", import.meta.url), "utf8");
const proposalSource = readFileSync(new URL("../../supabase/functions/taap-ai-proposal/index.ts", import.meta.url), "utf8");

test("the shared TAAP client pins invocations to the SDK Sydney region", () => {
  assert.match(clientSource, /FunctionRegion\?\.ApSoutheast2/);
  assert.match(clientSource, /functions\.invoke\("taap-user-gateway", \{ body: payload, region: functionRegion \}\)/);
  assert.match(clientSource, /x-sb-edge-region/);
});

test("both data-bearing TAAP functions fail closed outside Sydney before business work", () => {
  assert.match(gatewaySource, /fetch\(req: Request\)[\s\S]*?isRequiredEdgeRegion\(Deno\.env\.get\("SB_REGION"\)\)[\s\S]*?authenticatedHandler\(req\)/);
  assert.match(proposalSource, /async fetch\(req: Request\)[\s\S]*?isRequiredEdgeRegion\(Deno\.env\.get\("SB_REGION"\)\)[\s\S]*?req\.method/);
});

test("administrator invitation uses the shared TAAP helper", () => {
  assert.match(appSource, /invokeTAAP\(\{action:"invite",email,assignedRole:role\}\)/);
  assert.doesNotMatch(appSource, /functions\.invoke\("taap-user-gateway"/);
});
