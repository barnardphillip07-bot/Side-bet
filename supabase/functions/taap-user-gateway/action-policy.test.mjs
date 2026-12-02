import test from "node:test";
import assert from "node:assert/strict";
import { isAllowedTaapAction } from "./action-policy.mjs";

test("invitation action is explicitly reachable through the gateway allowlist",()=>{
 assert.equal(isAllowedTaapAction("invite"),true);
});
test("known TAAP actions remain allowed",()=>{
 for(const action of ["submit","approve","verify","publish","soft_delete","restore","suspend_ai","resume_ai","audit_verify"])
  assert.equal(isAllowedTaapAction(action),true,action);
});
test("unknown, blank and non-string actions fail closed",()=>{
 for(const action of ["",null,undefined,"delete_everything","Invite",{},[]])
  assert.equal(isAllowedTaapAction(action),false,String(action));
});
