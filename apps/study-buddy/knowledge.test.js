import test from "node:test";
import assert from "node:assert/strict";
import { searchPublishedKnowledge } from "./knowledge.js";

function clientFixture({session=true,profile={user_id:"user-1",role:"participant",status:"active",consent_accepted_at:"2026-12-05T00:00:00Z",consent_version:"CG-CONSENT-001"},rows=[]}={}) {
  const calls=[];
  return {calls,auth:{async getSession(){return {data:{session:session?{user:{id:"user-1"}}:null},error:null};}},
    from(){return {select(){return this;},eq(){return this;},async maybeSingle(){return {data:profile,error:null};}}},
    async rpc(name,params){calls.push({name,params});return {data:rows,error:null};}};
}
test("search requires an active CommonGround session and uses the existing RLS RPC",async()=>{
  const client=clientFixture({rows:[{item_id:"item-1",title:"Newton",body:"Force and mass",classification:"public",origin:"human_approved",version_num:2,content_sha256:"a".repeat(64),snowflake_object_id:"object-1",snowflake_object_version:1}]});
  const result=await searchPublishedKnowledge(client," Newton ");
  assert.equal(client.calls[0].name,"cg_encyclopaedia_search_snowflake");
  assert.deepEqual(client.calls[0].params,{p_query:"Newton",p_limit:20,p_offset:0});
  assert.equal(result.results.length,1);
  assert.equal(result.results[0].snowflakeObjectId,"object-1");
  assert.equal(result.results[0].projectionSha256,"a".repeat(64));
  assert.equal(result.canonicalBlobFetched,false);
});
test("search fails closed without an active session",async()=>{
  const client=clientFixture({session:false});
  await assert.rejects(()=>searchPublishedKnowledge(client,"Newton"),/Sign in/);
  assert.equal(client.calls.length,0);
});
test("search rejects malformed provenance rows",async()=>{
  const client=clientFixture({rows:[{item_id:"bad",title:"Unlinked",version_num:1,content_sha256:"bad"}]});
  const result=await searchPublishedKnowledge(client,"Newton");
  assert.equal(result.results.length,0);
  assert.equal(result.rejectedRows,1);
});
test("search rejects empty query before network access",async()=>{
  const client=clientFixture();
  await assert.rejects(()=>searchPublishedKnowledge(client,"   "),/Enter a topic/);
  assert.equal(client.calls.length,0);
});
