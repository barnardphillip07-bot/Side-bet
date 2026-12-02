import test from "node:test";
import assert from "node:assert/strict";
import { canInvite, isAllowedTaapAction } from "./action-policy.mjs";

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

test("administrators can invite educators or participants only with AAL2",()=>{
 assert.equal(canInvite("admin","educator",true),true);
 assert.equal(canInvite("admin","participant",true),true);
 assert.equal(canInvite("admin","participant",false),false);
});
test("educators can invite participants but cannot elevate roles",()=>{
 assert.equal(canInvite("educator","participant",false),true);
 assert.equal(canInvite("educator","educator",true),false);
});
test("participants and unknown roles cannot invite",()=>{
 assert.equal(canInvite("participant","participant",true),false);
 assert.equal(canInvite("unknown","participant",true),false);
});
