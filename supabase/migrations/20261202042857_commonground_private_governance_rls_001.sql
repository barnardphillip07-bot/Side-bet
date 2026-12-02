-- Defence-in-depth: private governance records must never be directly exposed
-- through PostgREST roles. SECURITY DEFINER TAAP RPCs remain the sole controlled
-- access path; these RPCs are owned by postgres and retain their intended execution.
ALTER TABLE private.cg_audit_head ENABLE ROW LEVEL SECURITY;
ALTER TABLE private.cg_audit_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE private.cg_governance_state ENABLE ROW LEVEL SECURITY;
ALTER TABLE private.cg_invitations ENABLE ROW LEVEL SECURITY;
ALTER TABLE private.cg_privacy_consents ENABLE ROW LEVEL SECURITY;
