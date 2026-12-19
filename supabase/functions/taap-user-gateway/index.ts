import { withSupabase } from "@supabase/server";
import { canInvite, isAllowedTaapAction } from "./action-policy.mjs";
import { createRegionUnavailableResponse, isRequiredEdgeRegion } from "../_shared/region-policy.mjs";

type Json = Record<string, unknown>;
const json = (value: Json, status = 200) =>
  Response.json(value, { status, headers: { "Cache-Control": "no-store" } });

async function sha256Hex(value: string): Promise<string> {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(value));
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

function randomToken(): string {
  const bytes = crypto.getRandomValues(new Uint8Array(32));
  return btoa(String.fromCharCode(...bytes)).replaceAll("+", "-").replaceAll("/", "_").replaceAll("=", "");
}

function isObject(value: unknown): value is Json {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

const authenticatedHandler = withSupabase({ auth: "user" }, async (req, ctx) => {
    if (req.method !== "POST") return json({ error: "method_not_allowed" }, 405);
    const contentLength = Number(req.headers.get("content-length") ?? "0");
    if (contentLength > 30_000) return json({ error: "request_too_large" }, 413);

    let body: Json;
    try {
      const value: unknown = await req.json();
      if (!isObject(value)) return json({ error: "invalid_json_object" }, 400);
      body = value;
    } catch {
      return json({ error: "invalid_json" }, 400);
    }

    const userId = ctx.userClaims?.id;
    if (!userId) return json({ error: "unauthenticated" }, 401);
    const aal2 = ctx.jwtClaims?.aal === "aal2";

    const { data: authData, error: authError } = await ctx.supabase.auth.getUser();
    if (authError || !authData.user || authData.user.id !== userId) {
      return json({ error: "identity_verification_failed" }, 401);
    }

    const { data: profile, error: profileError } = await ctx.supabase
      .from("cg_profiles")
      .select("role,status")
      .eq("user_id", userId)
      .maybeSingle();

    if (profileError || !profile) return json({ error: "profile_unavailable" }, 403);

    const action = String(body.action ?? "");
    const adminOnly = new Set(["suspend_ai", "resume_ai", "audit_verify"]);
    const educatorOrAdmin = new Set(["approve", "publish", "invite"]);
    if (action !== "redeem_invitation" && profile.status !== "active") {
      return json({ error: "invitation_activation_required" }, 403);
    }
    if ((adminOnly.has(action) || (profile.role === "admin" && action === "invite")) &&
        profile.role !== "admin") {
      return json({ error: "insufficient_role" }, 403);
    }
    if (profile.role === "admin" && (adminOnly.has(action) || action === "invite") && !aal2) {
      return json({ error: "administrator_mfa_required" }, 403);
    }
    if (educatorOrAdmin.has(action) && !["admin", "educator"].includes(profile.role)) {
      return json({ error: "insufficient_role" }, 403);
    }

    if (action === "invite") {
      const email = String(body.email ?? "").trim().toLowerCase();
      const assignedRole = String(body.assignedRole ?? "participant");
      if (!email || email.length > 254 || !email.includes("@")) {
        return json({ error: "valid_email_required" }, 400);
      }
      if (!["educator", "participant"].includes(assignedRole)) {
        return json({ error: "role_not_invitable" }, 400);
      }
      if (!canInvite(profile.role, assignedRole, aal2)) {
        return json({ error: "invitation_role_policy_rejected" }, 403);
      }

      const token = randomToken();
      const tokenHash = await sha256Hex(token);
      const expiresAt = new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString();
      const { data: inviteId, error: inviteError } = await ctx.supabaseAdmin.rpc(
        "cg_taap_invite",
        {
          p_inviter_id: userId,
          p_email: email,
          p_assigned_role: assignedRole,
          p_token_sha256: tokenHash,
          p_expires_at: expiresAt,
          p_mfa_verified: aal2,
        },
      );
      if (inviteError || !inviteId) {
        return json({ error: "invitation_creation_failed", detail: inviteError?.message ?? "unknown" }, 400);
      }

      const appOrigin = Deno.env.get("DINGOOS_APP_ORIGIN");
      if (!appOrigin) {
        await ctx.supabaseAdmin.rpc("cg_taap_revoke_invitation", {
          p_inviter_id: userId,
          p_invite_id: inviteId,
          p_reason: "Delivery blocked: DINGOOS_APP_ORIGIN not configured",
          p_mfa_verified: aal2,
        });
        return json({ error: "app_origin_not_configured" }, 503);
      }
      const redirect = new URL(appOrigin);
      redirect.searchParams.set("cg_invite", token);
      const { error: deliveryError } = await ctx.supabaseAdmin.auth.admin.inviteUserByEmail(
        email,
        { redirectTo: redirect.toString() },
      );
      if (deliveryError) {
        await ctx.supabaseAdmin.rpc("cg_taap_revoke_invitation", {
          p_inviter_id: userId,
          p_invite_id: inviteId,
          p_reason: "Invitation email delivery failed",
          p_mfa_verified: aal2,
        });
        return json({ error: "invitation_delivery_failed" }, 502);
      }
      return json({ ok: true, inviteId, expiresAt, message: "Invitation email sent." }, 202);
    }

    if (action === "redeem_invitation") {
      const token = String(body.token ?? "");
      const consentVersion = String(body.consentVersion ?? "").trim();
      if (token.length < 32 || token.length > 128 || !consentVersion || consentVersion.length > 40) {
        return json({ error: "invitation_token_and_consent_version_required" }, 400);
      }
      const approvedConsentVersion = Deno.env.get("CG_PRIVACY_NOTICE_VERSION");
      if (!approvedConsentVersion || consentVersion !== approvedConsentVersion) {
        return json({ error: "privacy_notice_not_approved_or_version_mismatch" }, 503);
      }
      const user = authData.user;
      if (!user.email || !user.email_confirmed_at) {
        return json({ error: "confirmed_invited_email_required" }, 403);
      }
      const { data: redeemedRole, error: redeemError } = await ctx.supabaseAdmin.rpc(
        "cg_taap_redeem_invitation",
        {
          p_user_id: userId,
          p_email: user.email,
          p_token_sha256: await sha256Hex(token),
          p_consent_version: consentVersion,
          p_consent: body.consent === true,
        },
      );
      if (redeemError) return json({ error: "invitation_redemption_failed", detail: redeemError.message }, 403);
      return json({ ok: true, role: redeemedRole, status: "active" });
    }

    if (action === "audit_verify") {
      if (profile.role !== "admin" || !aal2) return json({ error: "admin_mfa_required" }, 403);
      const { data, error } = await ctx.supabaseAdmin.rpc("cg_taap_audit_verify");
      if (error) return json({ error: "audit_verification_failed" }, 500);
      return json({ ok: true, audit: data });
    }

    if (!isAllowedTaapAction(action)) return json({ error: "unsupported_action" }, 400);
    const reason = String(body.reason ?? "").trim();
    if (!reason || reason.length > 1000) return json({ error: "auditable_reason_required" }, 400);

    const classification = ["public", "community", "confidential", "restricted"].includes(
      String(body.classification),
    ) ? String(body.classification) : "community";

    const { data: result, error: actionError } = await ctx.supabaseAdmin.rpc(
      "cg_taap_apply_action",
      {
        p_actor_id: userId,
        p_action: action,
        p_item_id: typeof body.itemId === "string" ? body.itemId : null,
        p_owner_id: action === "submit" ? userId : null,
        p_title: typeof body.title === "string" ? body.title : null,
        p_body: typeof body.body === "string" ? body.body : null,
        p_classification: classification,
        p_is_orig_dingoos_principle: body.isOriginalDingoOSPrinciple === true,
        p_reason: reason,
        p_mfa_verified: aal2,
      },
    );
    if (actionError) return json({ error: "taap_action_rejected", detail: actionError.message }, 403);
    return json({ ok: true, action, itemId: result });
});

export default {
  fetch(req: Request) {
    if (!isRequiredEdgeRegion(Deno.env.get("SB_REGION"))) return createRegionUnavailableResponse();
    return authenticatedHandler(req);
  },
};
