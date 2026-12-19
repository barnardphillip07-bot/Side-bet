// Browser-only CommonGround auth adapter. Publishable key is intended for public clients.
// Production builds should bundle/pin this dependency rather than rely on a runtime CDN import.
// Optional build-time runtime override for isolated acceptance environments.
// Production defaults remain unchanged; never enable cloud persistence without an explicit
// environment config and learner approval.
const COMMON_GROUND_CONFIG = globalThis.COMMONGROUND_SUPABASE_CONFIG || {};
const runtimeMeta = typeof document !== "undefined" ? document.querySelector('meta[name="commonground-supabase-url"]') : null;
const runtimeKeyMeta = typeof document !== "undefined" ? document.querySelector('meta[name="commonground-supabase-publishable-key"]') : null;
const SUPABASE_URL = COMMON_GROUND_CONFIG.url || runtimeMeta?.content || "https://aoddewfkyzpmljxhzzca.supabase.co";
const SUPABASE_PUBLISHABLE_KEY = COMMON_GROUND_CONFIG.publishableKey || runtimeKeyMeta?.content || "sb_publishable_ioMC45eGNEUEMxDc6XQSuQ_cLQxBr8k";
let clientPromise;
let functionRegion = "ap-southeast-2";

export function getSupabase() {
  if (!clientPromise) {
    clientPromise = import("https://esm.sh/@supabase/supabase-js@2.120.0")
      .then(({ createClient, FunctionRegion }) => {
        functionRegion = FunctionRegion?.ApSoutheast2 || "ap-southeast-2";
        return createClient(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, {
          auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true },
        });
      });
  }
  return clientPromise;
}

export async function invokeTAAP(payload) {
  const client = await getSupabase();
  const { data: { session }, error: sessionError } = await client.auth.getSession();
  if (sessionError || !session) throw new Error("A verified sign-in session is required.");
  const { data, error, response } = await client.functions.invoke("taap-user-gateway", { body: payload, region: functionRegion });
  if (error) {
    const response = error.context;
    let detail = error.message;
    if (response && typeof response.json === "function") {
      try { const value = await response.json(); detail = value.detail || value.error || detail; } catch { /* retain generic message */ }
    }
    throw new Error(String(detail));
  }
  const observedRegion = response?.headers?.get?.("x-sb-edge-region");
  if (observedRegion && observedRegion !== functionRegion) {
    throw new Error("TAAP request was not served by the Sydney region.");
  }
  return data;
}
