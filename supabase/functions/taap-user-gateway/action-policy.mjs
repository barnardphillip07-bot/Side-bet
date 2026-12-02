export const ALLOWED_TAAP_ACTIONS = new Set([
  "submit", "approve", "verify", "publish", "soft_delete", "restore",
  "suspend_ai", "resume_ai", "audit_verify", "invite",
]);

export function isAllowedTaapAction(action) {
  return ALLOWED_TAAP_ACTIONS.has(String(action ?? ""));
}
