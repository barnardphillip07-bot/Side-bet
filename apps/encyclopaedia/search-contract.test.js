import test from "node:test";
import assert from "node:assert/strict";
import { buildEncyclopaediaSearchParams, nextSearchOffset, searchHasMore } from "./search-contract.js";

test("blank search becomes a latest-published query",()=>{
 assert.deepEqual(buildEncyclopaediaSearchParams("   "),{p_query:null,p_limit:20,p_offset:0});
});
test("search text is trimmed and pagination is stable",()=>{
 assert.deepEqual(buildEncyclopaediaSearchParams("  phase current  ",20,40),{p_query:"phase current",p_limit:20,p_offset:40});
});
test("limits are clamped to the server-supported range",()=>{
 assert.deepEqual(buildEncyclopaediaSearchParams("test",500,-9),{p_query:"test",p_limit:50,p_offset:0});
});
test("invalid pagination values use safe defaults",()=>{
 assert.deepEqual(buildEncyclopaediaSearchParams("test","bad",NaN),{p_query:"test",p_limit:20,p_offset:0});
});
test("next offset advances by returned rows",()=>{
 assert.equal(nextSearchOffset(20,[{},{}]),22);
});
test("a full page signals that another page may exist",()=>{
 assert.equal(searchHasMore(Array(20).fill({})),true);
 assert.equal(searchHasMore(Array(19).fill({})),false);
});

test("query and offset are bounded to server limits",()=>{
 const query="x".repeat(250);
 assert.equal(buildEncyclopaediaSearchParams(query,20,9000).p_query.length,200);
 assert.equal(buildEncyclopaediaSearchParams(query,20,9000).p_offset,5000);
});
