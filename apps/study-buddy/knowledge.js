import { getActiveStudyBuddyContext } from "./session.js";
import { buildKnowledgeSearchParams, mapKnowledgeSearchRows } from "../commonground/knowledge-search.js";

const SHA256_RE = /^[a-f0-9]{64}$/;
const LOOPBACK_HOSTS = new Set(["localhost", "127.0.0.1"]);

async function readJson(fetchImpl, url) {
  const response = await fetchImpl(url, {
    headers: { Accept: "application/json" },
    cache: "no-store"
  });
  let value;
  try {
    value = await response.json();
  } catch {
    throw new Error("Local Knowledge Snowflake service returned invalid JSON.");
  }
  if (!response.ok) {
    throw new Error(String(value?.error || "Local Knowledge Snowflake request failed (HTTP " + response.status + ")."));
  }
  return value;
}

export async function searchPublishedKnowledge(client, rawQuery) {
  const query = String(rawQuery ?? "").trim().slice(0, 200);
  if (!query) throw new Error("Enter a topic to search.");
  await getActiveStudyBuddyContext(client);
  const { data, error } = await client.rpc(
    "cg_encyclopaedia_search_snowflake",
    buildKnowledgeSearchParams(query, 20, 0)
  );
  if (error) throw new Error("Published knowledge search failed. " + (error.message || ""));
  const mapped = mapKnowledgeSearchRows(data);
  return {
    query,
    results: mapped.results,
    rejectedRows: mapped.rejected,
    source: "RLS_FILTERED_PUBLISHED_PROJECTION",
    canonicalBlobFetched: false
  };
}

/**
 * Read exact object-version records from the loopback-only recovered archive
 * browser. This is a temporary v0.11.0 archive copy, not a writable/live
 * runtime. The server refuses non-loopback binds and returns only unprotected
 * objects whose payload digest matches canonical metadata.
 */
export async function searchRecoveredLocalSnowflake(rawQuery, options = {}) {
  const query = String(rawQuery ?? "").trim().slice(0, 200);
  if (!query) throw new Error("Enter a topic to search.");

  const fetchImpl = options.fetchImpl ?? globalThis.fetch;
  const locationLike = options.locationLike ?? globalThis.location;
  const hostname = String(locationLike?.hostname ?? "").replace(/^\[|\]$/g, "").toLowerCase();
  if (!LOOPBACK_HOSTS.has(hostname)) {
    throw new Error("Local Snowflake mode is available only from localhost or 127.0.0.1.");
  }
  if (typeof fetchImpl !== "function") {
    throw new Error("Local Snowflake mode requires browser fetch support.");
  }

  const health = await readJson(fetchImpl, "/api/health");
  const scan = health?.storage_scan;
  if (
    health?.status !== "ok" ||
    health?.mode !== "LOCAL_READ_ONLY_ARCHIVE_COPY" ||
    health?.audit_chain?.passed !== true ||
    health?.dependency_integrity?.passed !== true ||
    scan?.passed !== true ||
    !Number.isInteger(scan?.missing_blobs) || scan.missing_blobs !== 0 ||
    !Number.isInteger(scan?.corrupt_blobs) || scan.corrupt_blobs !== 0 ||
    !Number.isInteger(scan?.unsafe_paths) || scan.unsafe_paths !== 0 ||
    !SHA256_RE.test(String(health.archive_sha256 ?? ""))
  ) {
    throw new Error("Local Snowflake archive integrity checks did not pass. Search failed closed.");
  }

  const params = new URLSearchParams({ q: query, offset: "0", limit: "20" });
  const payload = await readJson(fetchImpl, "/api/search?" + params.toString());
  if (!Array.isArray(payload?.results)) {
    throw new Error("Local Snowflake service returned an invalid search result set.");
  }

  let rejectedRows = 0;
  const results = [];
  for (const record of payload.results) {
    const valid =
      record &&
      typeof record.object_id === "string" && record.object_id.trim() &&
      Number.isInteger(record.version) && record.version > 0 &&
      SHA256_RE.test(String(record.plaintext_sha256 ?? "")) &&
      typeof record.classification === "string" &&
      typeof record.kind === "string" &&
      record.provenance && typeof record.provenance === "object" && !Array.isArray(record.provenance) &&
      Array.isArray(record.dependencies);
    if (!valid) {
      rejectedRows += 1;
      continue;
    }
    results.push({
      title: String(record.title || record.kind),
      body: String(record.preview || ""),
      classification: record.classification,
      origin: String(record.provenance.origin || record.kind),
      snowflakeObjectId: record.object_id,
      snowflakeObjectVersion: record.version,
      canonicalSha256: record.plaintext_sha256,
      dependencies: record.dependencies,
      provenance: record.provenance,
      score: Number.isFinite(record.score) ? record.score : null
    });
  }

  return {
    query,
    results,
    rejectedRows,
    source: "RECOVERED_V0_11_ARCHIVE_SNAPSHOT_READ_ONLY",
    canonicalBlobFetched: results.length > 0,
    archiveSha256: health.archive_sha256,
    orphanBlobsPreserved: scan.orphan_blobs
  };
}
