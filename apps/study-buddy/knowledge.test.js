import test from "node:test";
import assert from "node:assert/strict";
import { searchPublishedKnowledge, searchRecoveredLocalSnowflake } from "./knowledge.js";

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

const archiveHash="b".repeat(64);
function localFetchFixture({records=[],healthOverrides={}}={}) {
  const calls=[];
  const health={
    status:"ok",
    mode:"LOCAL_READ_ONLY_ARCHIVE_COPY",
    archive_sha256:archiveHash,
    audit_chain:{passed:true},
    dependency_integrity:{passed:true},
    storage_scan:{passed:true,missing_blobs:0,corrupt_blobs:0,unsafe_paths:0,orphan_blobs:21},
    ...healthOverrides
  };
  const fetchImpl=async(url,options)=>{
    calls.push({url,options});
    const value=url==="/api/health"?health:{results:records,total:records.length,has_more:false};
    return {ok:true,status:200,async json(){return value;}};
  };
  return {calls,fetchImpl};
}
const validLocalRecord={
  object_id:"object-1",version:2,kind:"PHYSICS_REFERENCE",classification:"ESTABLISHED",
  plaintext_sha256:"a".repeat(64),title:"Newton's second law",preview:"Net force equals mass times acceleration.",
  score:1.25,provenance:{origin:"RECOVERED_SOURCE",source_ref:"https://example.invalid/source"},
  dependencies:[]
};
const loopback={hostname:"127.0.0.1"};

test("local mode verifies archive integrity and maps exact canonical object/version digests",async()=>{
  const fixture=localFetchFixture({records:[validLocalRecord]});
  const result=await searchRecoveredLocalSnowflake(" Newton's second law ",{fetchImpl:fixture.fetchImpl,locationLike:loopback});
  assert.equal(fixture.calls.length,2);
  assert.equal(fixture.calls[0].url,"/api/health");
  assert.match(fixture.calls[1].url,/\/api\/search\?q=Newton%27s\+second\+law/);
  assert.equal(result.source,"RECOVERED_V0_11_ARCHIVE_SNAPSHOT_READ_ONLY");
  assert.equal(result.canonicalBlobFetched,true);
  assert.equal(result.archiveSha256,archiveHash);
  assert.equal(result.results[0].snowflakeObjectId,"object-1");
  assert.equal(result.results[0].snowflakeObjectVersion,2);
  assert.equal(result.results[0].canonicalSha256,"a".repeat(64));
  assert.equal(result.orphanBlobsPreserved,21);
});
test("local mode is restricted to loopback and makes no request from a remote origin",async()=>{
  const fixture=localFetchFixture({records:[validLocalRecord]});
  await assert.rejects(
    ()=>searchRecoveredLocalSnowflake("Newton",{fetchImpl:fixture.fetchImpl,locationLike:{hostname:"example.com"}}),
    /only from localhost/
  );
  assert.equal(fixture.calls.length,0);
});
test("local mode fails closed when archive integrity checks fail",async()=>{
  const fixture=localFetchFixture({records:[validLocalRecord],healthOverrides:{audit_chain:{passed:false}}});
  await assert.rejects(
    ()=>searchRecoveredLocalSnowflake("Newton",{fetchImpl:fixture.fetchImpl,locationLike:loopback}),
    /integrity checks did not pass/
  );
  assert.equal(fixture.calls.length,1);
});
test("local mode rejects malformed object pointers and payload digests",async()=>{
  const fixture=localFetchFixture({records:[validLocalRecord,{...validLocalRecord,object_id:"",plaintext_sha256:"bad"}]});
  const result=await searchRecoveredLocalSnowflake("Newton",{fetchImpl:fixture.fetchImpl,locationLike:loopback});
  assert.equal(result.results.length,1);
  assert.equal(result.rejectedRows,1);
});
test("local mode rejects empty query without contacting the local service",async()=>{
  const fixture=localFetchFixture({records:[validLocalRecord]});
  await assert.rejects(()=>searchRecoveredLocalSnowflake(" ",{fetchImpl:fixture.fetchImpl,locationLike:loopback}),/Enter a topic/);
  assert.equal(fixture.calls.length,0);
});
