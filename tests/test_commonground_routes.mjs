import test from "node:test";
import assert from "node:assert/strict";
import { resolveCommonGroundAssetPath } from "../supabase/functions/commonground-app/route-resolver.js";

test("function root redirects to a trailing slash for relative asset resolution",()=>{
  assert.deepEqual(resolveCommonGroundAssetPath("/functions/v1/commonground-app"),{
    redirectTo:"/functions/v1/commonground-app/",assetPath:null
  });
});
test("function root resolves to the CommonGround index route",()=>{
  assert.deepEqual(resolveCommonGroundAssetPath("/functions/v1/commonground-app/"),{
    redirectTo:null,assetPath:"/"
  });
});
test("Study Buddy and Encyclopaedia directory routes resolve to index documents",()=>{
  assert.equal(resolveCommonGroundAssetPath("/functions/v1/commonground-app/study-buddy/").assetPath,"/study-buddy/index.html");
  assert.equal(resolveCommonGroundAssetPath("/functions/v1/commonground-app/encyclopaedia/").assetPath,"/encyclopaedia/index.html");
});
test("nested module routes resolve to exact bundled keys",()=>{
  assert.equal(resolveCommonGroundAssetPath("/functions/v1/commonground-app/study-buddy/derivation.js").assetPath,"/study-buddy/derivation.js");
  assert.equal(resolveCommonGroundAssetPath("/functions/v1/commonground-app/encyclopaedia/app.js").assetPath,"/encyclopaedia/app.js");
  assert.equal(resolveCommonGroundAssetPath("/functions/v1/commonground-app/commonground/knowledge-search.js").assetPath,"/commonground/knowledge-search.js");
});

test("local archive page and client script resolve to exact bundled routes",()=>{
  assert.equal(resolveCommonGroundAssetPath("/functions/v1/commonground-app/encyclopaedia/local-archive.html").assetPath,"/encyclopaedia/local-archive.html");
  assert.equal(resolveCommonGroundAssetPath("/functions/v1/commonground-app/encyclopaedia/local-archive.js").assetPath,"/encyclopaedia/local-archive.js");
});
