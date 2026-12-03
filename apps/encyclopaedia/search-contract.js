export function buildEncyclopaediaSearchParams(query, limit = 20, offset = 0) {
  const trimmed = String(query ?? "").trim().slice(0, 200);
  const safeLimit = Math.min(50, Math.max(1, Math.floor(Number(limit) || 20)));
  const safeOffset = Math.min(5000, Math.max(0, Math.floor(Number(offset) || 0)));
  return {
    p_query: trimmed || null,
    p_limit: safeLimit,
    p_offset: safeOffset
  };
}
export function nextSearchOffset(currentOffset, rows) {
  return Math.max(0, Math.floor(Number(currentOffset) || 0)) + rows.length;
}
export function searchHasMore(rows, pageSize = 20) {
  return rows.length === pageSize;
}
