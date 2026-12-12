import { buildEncyclopaediaSearchParams, nextSearchOffset, searchHasMore } from "../../encyclopaedia/search-contract.js";

const SHA256_RE = /^[0-9a-f]{64}$/i;

export function buildKnowledgeSearchParams(query, limit = 20, offset = 0) {
  return buildEncyclopaediaSearchParams(query, limit, offset);
}

/**
 * Accept only rows that retain an exact Snowflake object/version pointer and
 * a valid digest for the TAAP search projection. The projection digest is
 * deliberately not represented as the canonical Snowflake blob digest.
 */
export function mapKnowledgeSearchRows(rows) {
  const results = [];
  let rejected = 0;
  for (const row of Array.isArray(rows) ? rows : []) {
    const itemId = String(row?.item_id ?? "").trim();
    const objectId = String(row?.snowflake_object_id ?? "").trim();
    const objectVersion = Number(row?.snowflake_object_version);
    const projectionSha256 = String(row?.content_sha256 ?? "").toLowerCase();
    const projectionVersion = Number(row?.version_num);
    if (!itemId || !objectId || !Number.isInteger(objectVersion) || objectVersion < 1 ||
        !Number.isInteger(projectionVersion) || projectionVersion < 1 ||
        !SHA256_RE.test(projectionSha256)) {
      rejected += 1;
      continue;
    }
    results.push({
      itemId,
      title: String(row.title ?? "Untitled knowledge record"),
      body: String(row.body ?? ""),
      classification: String(row.classification ?? "unknown"),
      origin: String(row.origin ?? "unknown"),
      projectionVersion,
      projectionSha256,
      createdAt: row.created_at ?? null,
      snowflakeObjectId: objectId,
      snowflakeObjectVersion: objectVersion
    });
  }
  return { results, rejected };
}

export { nextSearchOffset, searchHasMore };
