export const ALLOWED_TAAP_ACTIONS = new Set([
  "submit", "approve", "verify", "publish", "soft_delete", "restore",
  "suspend_ai", "resume_ai", "audit_verify", "invite",
]);

export function isAllowedTaapAction(action) {
  return ALLOWED_TAAP_ACTIONS.has(String(action ?? ""));
}

export function canInvite(role, assignedRole, aal2) {
  if (role === "admin") return aal2 === true && ["educator", "participant"].includes(assignedRole);
  if (role === "educator") return assignedRole === "participant";
  return false;
}
