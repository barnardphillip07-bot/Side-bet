import { createClient } from "npm:@supabase/supabase-js@2.120.0";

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

export default {
  async fetch(req: Request): Promise<Response> {
    if (req.method !== "POST") return json({ error: "method_not_allowed" }, 405);
    const supplied = req.headers.get("x-c4po-service-token") ?? "";
    const expected = Deno.env.get("C4PO_SERVICE_TOKEN") ?? "";
    if (!expected || !constantTimeEqual(supplied, expected)) {
      return json({ error: "service_authentication_failed" }, 401);
    }
    const url = Deno.env.get("SUPABASE_URL");
    const key = secretApiKey();
    if (!url || !key) return json({ error: "server_database_credentials_missing" }, 503);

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
    const classification = ["public", "community", "confidential", "restricted"].includes(
      String(body.classification),
    ) ? String(body.classification) : "community";
    if (!ownerId || !title || !content || !reason || title.length > 180 ||
        content.length > 20000 || reason.length > 1000) {
      return json({ error: "owner_title_body_and_reason_required" }, 400);
    }

    const admin = createClient(url, key, {
      auth: { persistSession: false, autoRefreshToken: false },
    });
    const { data, error } = await admin.rpc("cg_taap_apply_action", {
      p_actor_id: null,
      p_action: "ai_propose",
      p_item_id: null,
      p_owner_id: ownerId,
      p_title: title,
      p_body: content,
      p_classification: classification,
      p_is_orig_dingoos_principle: false,
      p_reason: reason,
      p_mfa_verified: false,
    });
    if (error) return json({ error: "proposal_rejected", detail: error.message }, 403);
    return json({ ok: true, itemId: data, provenance: "ai_proposal", status: "submitted" }, 201);
  },
};
