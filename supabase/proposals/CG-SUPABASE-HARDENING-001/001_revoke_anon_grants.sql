-- PROPOSAL ONLY — NOT A MIGRATION.
-- Target: commonground-app-poc (Sydney / ap-southeast-2).
-- Do not execute or move this file into supabase/migrations until review,
-- isolated-project testing, and explicit release authorization are complete.
--
-- Revoke only anon table privileges. Do not alter authenticated, service_role,
-- PUBLIC, schema grants, RLS policies, Auth settings, functions, or data.

begin;

revoke all privileges on table
  public.cg_entries,
  public.cg_exchanges,
  public.cg_knowledge_versions,
  public.cg_learning_notes,
  public.cg_moderation_actions,
  public.cg_safety_appeals,
  public.cg_safety_reports
from anon;

revoke maintain on table public.cg_knowledge_items from anon;

commit;

-- Post-change checks are in verify_effective_privileges.sql.
-- Expected: all eight anon table privileges are false for each of the seven target tables;
-- public.cg_knowledge_items retains anon SELECT only; anon MAINTAIN is revoked.
-- RLS, authenticated/service_role privileges and all existing RLS policies remain unchanged.