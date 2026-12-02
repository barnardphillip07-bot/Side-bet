// Browser-only CommonGround auth adapter. Publishable key is intended for public clients.
// Production builds should bundle/pin this dependency rather than rely on a runtime CDN import.
const SUPABASE_URL = "https://aoddewfkyzpmljxhzzca.supabase.co";
const SUPABASE_PUBLISHABLE_KEY = "sb_publishable_ioMC45eGNEUEMxDc6XQSuQ_cLQxBr8k";
let clientPromise;

export function getSupabase() {
  if (!clientPromise) {
    clientPromise = import("https://esm.sh/@supabase/supabase-js@2.120.0")
      .then(({ createClient }) => createClient(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, {
        auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true },
      }));
  }
  return clientPromise;
}

export async function invokeTAAP(payload) {
  const client = await getSupabase();
  const { data: { session }, error: sessionError } = await client.auth.getSession();
  if (sessionError || !session) throw new Error("A verified sign-in session is required.");
  const { data, error } = await client.functions.invoke("taap-user-gateway", { body: payload });
  if (error) {
    const response = error.context;
    let detail = error.message;
    if (response && typeof response.json === "function") {
      try { const value = await response.json(); detail = value.detail || value.error || detail; } catch { /* retain generic message */ }
    }
    throw new Error(String(detail));
  }
  return data;
}
