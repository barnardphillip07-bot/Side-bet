-- GOV-RULE-001 / TAAP least-privilege hardening.
-- These SECURITY DEFINER routines are trigger-only entry points. PostgreSQL
-- trigger execution does not require callers to hold EXECUTE on the trigger
-- function; no client role should be able to invoke them directly.
REVOKE EXECUTE ON FUNCTION private.cg_guard_source_linked_knowledge_publish()
  FROM PUBLIC, anon, authenticated, service_role;

REVOKE EXECUTE ON FUNCTION private.cg_handle_new_auth_user()
  FROM PUBLIC, anon, authenticated, service_role;

REVOKE EXECUTE ON FUNCTION private.cg_preserve_emergent_authorship_origin()
  FROM PUBLIC, anon, authenticated, service_role;

REVOKE EXECUTE ON FUNCTION private.cg_set_emergent_approval_metadata()
  FROM PUBLIC, anon, authenticated, service_role;
