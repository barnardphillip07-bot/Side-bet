-- Study Buddy acceptance: expose only the profile read required by the learner app.
-- RLS continues to restrict authenticated SELECT to auth.uid() = user_id.
-- Browser clients must never create, mutate, delete, truncate or alter profile rows.
REVOKE ALL PRIVILEGES ON TABLE public.cg_profiles FROM anon, authenticated;
GRANT SELECT ON TABLE public.cg_profiles TO authenticated;
