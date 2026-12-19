export const REQUIRED_EDGE_REGION = "ap-southeast-2";

export function isRequiredEdgeRegion(region) {
  return region === REQUIRED_EDGE_REGION;
}

export function createRegionUnavailableResponse() {
  return Response.json(
    { error: "required_execution_region_unavailable" },
    { status: 503, headers: { "Cache-Control": "no-store" } },
  );
}
