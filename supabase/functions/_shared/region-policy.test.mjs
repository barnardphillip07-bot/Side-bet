import assert from "node:assert/strict";
import { test } from "node:test";
import { createRegionUnavailableResponse, isRequiredEdgeRegion, REQUIRED_EDGE_REGION } from "./region-policy.mjs";

test("accepts only the required Sydney execution region", () => {
  assert.equal(REQUIRED_EDGE_REGION, "ap-southeast-2");
  assert.equal(isRequiredEdgeRegion("ap-southeast-2"), true);
  for (const value of [undefined, null, "", "us-east-1", "ap-southeast-1", "ap-southeast-2 "]) {
    assert.equal(isRequiredEdgeRegion(value), false);
  }
});

test("returns a non-cacheable 503 when the required region is unavailable", async () => {
  const response = createRegionUnavailableResponse();
  assert.equal(response.status, 503);
  assert.equal(response.headers.get("cache-control"), "no-store");
  assert.deepEqual(await response.json(), { error: "required_execution_region_unavailable" });
});
