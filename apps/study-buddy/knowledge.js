import { getActiveStudyBuddyContext } from "./session.js";
import { buildKnowledgeSearchParams, mapKnowledgeSearchRows } from "../commonground/knowledge-search.js";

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
