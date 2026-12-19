import { createRegionUnavailableResponse, isRequiredEdgeRegion } from "../_shared/region-policy.mjs";

const json = (value: Record<string, unknown>, status = 200) =>
  Response.json(value, { status, headers: { "Cache-Control": "no-store" } });

function constantTimeEqual(a: string, b: string): boolean {
  const aa = new TextEncoder().encode(a);
  const bb = new TextEncoder().encode(b);
  if (aa.length !== bb.length) return false;
  let diff = 0;
  for (let i = 0; i < aa.length; i++) diff |= aa[i] ^ bb[i];
  return diff === 0;
}

function secretApiKey(): string | null {
  const direct = Deno.env.get("SUPABASE_SECRET_KEY") ??
    Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  if (direct) return direct;
  try {
    const keys = JSON.parse(Deno.env.get("SUPABASE_SECRET_KEYS") ?? "{}");
    if (typeof keys.default === "string") return keys.default;
    const first = Object.values(keys).find((v) => typeof v === "string");
    return typeof first === "string" ? first : null;
  } catch {
    return null;
  }
}

async function sha256Hex(value: string): Promise<string> {
  const digest = await crypto.subtle.digest(
    "SHA-256",
    new TextEncoder().encode(value),
  );
  return Array.from(new Uint8Array(digest), (byte) =>
    byte.toString(16).padStart(2, "0")
  ).join("");
}

const UUID =
  /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const TYPES = new Set(["idea", "question", "discovery", "experiment", "design"]);
const CLASSIFICATIONS = new Set(["public", "community", "confidential", "restricted"]);

export default {
  async fetch(req: Request): Promise<Response> {
    if (!isRequiredEdgeRegion(Deno.env.get("SB_REGION"))) return createRegionUnavailableResponse();
    if (req.method !== "POST") return json({ error: "method_not_allowed" }, 405);

    const supplied = req.headers.get("x-c4po-service-token") ?? "";
    const expected = Deno.env.get("C4PO_SERVICE_TOKEN") ?? "";
    if (!expected || !constantTimeEqual(supplied, expected)) {
      return json({ error: "service_authentication_failed" }, 401);
    }

    const url = Deno.env.get("SUPABASE_URL");
    const key = secretApiKey();
    if (!url || !key) {
      return json({ error: "server_database_credentials_missing" }, 503);
    }

    let body: Record<string, unknown>;
    try {
      const raw: unknown = await req.json();
      if (typeof raw !== "object" || raw === null || Array.isArray(raw)) {
        return json({ error: "invalid_json_object" }, 400);
      }
      body = raw as Record<string, unknown>;
    } catch {
      return json({ error: "invalid_json" }, 400);
    }

    const ownerId = String(body.ownerId ?? "");
    const title = String(body.title ?? "").trim();
    const content = String(body.body ?? "").trim();
    const reason = String(body.reason ?? "").trim();
    const type = String(body.type ?? body.contributionType ?? "idea");
    const classification = CLASSIFICATIONS.has(String(body.classification))
      ? String(body.classification)
      : "community";
    const modelId = typeof body.modelId === "string" ? body.modelId.slice(0, 128) : null;
    const modelRunId = typeof body.modelRunId === "string"
      ? body.modelRunId.slice(0, 128)
      : null;

    if (!UUID.test(ownerId) || !title || title.length < 3 || title.length > 100 ||
        content.length < 10 || content.length > 4000 || reason.length < 5 ||
        reason.length > 500 || !TYPES.has(type)) {
      return json({ error: "invalid_c4po_proposal_fields" }, 400);
    }

    const contentSha256 = await sha256Hex(content);
    const briefJson = JSON.stringify({
      schema: "DINGOOS-C4PO-PROPOSAL-001",
      origin: "ai_proposal",
      status: "proposed",
      owner_id: ownerId,
      title,
      contribution_type: type,
      content_sha256: contentSha256,
      classification,
      reason,
      model_id: modelId,
      model_run_id: modelRunId,
      created_at: new Date().toISOString(),
    });
    const briefSha256 = await sha256Hex(briefJson);

    // Use the secret key in the apikey header only. New Supabase secret keys
    // are not JWTs and must not be placed in Authorization: Bearer.
    let rpcResponse: Response;
    try {
      rpcResponse = await fetch(
        url.replace(/\/+$/, "") + "/rest/v1/rpc/cg_create_c4po_emergent_proposal",
        {
          method: "POST",
          headers: {
            "apikey": key,
            "Content-Type": "application/json",
            "Accept": "application/json",
          },
          body: JSON.stringify({
            p_owner_id: ownerId,
            p_title: title,
            p_type: type,
            p_content: content,
            p_c4po_brief_json: briefJson,
            p_c4po_brief_sha256: briefSha256,
            p_reason: reason,
          }),
        },
      );
    } catch {
      return json({ error: "proposal_service_unavailable" }, 503);
    }

    const responseText = await rpcResponse.text();
    if (!rpcResponse.ok) {
      console.error("C4PO proposal RPC rejected", rpcResponse.status, responseText.slice(0, 1000));
      return json({ error: "proposal_rejected" }, 403);
    }

    let contributionId: unknown;
    try {
      contributionId = JSON.parse(responseText);
    } catch {
      return json({ error: "proposal_response_invalid" }, 502);
    }
    if (typeof contributionId !== "string" || !UUID.test(contributionId)) {
      return json({ error: "proposal_response_invalid" }, 502);
    }

    return json({
      ok: true,
      contributionId,
      status: "proposed",
      provenance: "ai_proposal",
      c4poBriefSha256: briefSha256,
    }, 201);
  },
};
