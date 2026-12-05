-- PostgreSQL 17 integration test for the Study Buddy progress migration.
-- Runs only in an ephemeral GitHub Actions database; never targets Supabase production.
\set ON_ERROR_STOP on
BEGIN;

CREATE ROLE anon NOLOGIN;
CREATE ROLE authenticated NOLOGIN;
CREATE SCHEMA auth;
CREATE TABLE auth.users (id uuid PRIMARY KEY);
CREATE TYPE public.cg_role AS ENUM ('admin', 'educator', 'participant', 'verifier_c5po');
CREATE TABLE public.cg_profiles (
  user_id uuid PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  role public.cg_role NOT NULL DEFAULT 'participant',
  status text NOT NULL DEFAULT 'pending',
  consent_accepted_at timestamptz,
  consent_version text
);
ALTER TABLE public.cg_profiles ENABLE ROW LEVEL SECURITY;
CREATE FUNCTION auth.uid() RETURNS uuid
LANGUAGE sql STABLE
AS $$ SELECT nullif(current_setting('request.jwt.claim.sub', true), '')::uuid $$;
GRANT USAGE ON SCHEMA auth, public TO authenticated, anon;
GRANT EXECUTE ON FUNCTION auth.uid() TO authenticated;
GRANT SELECT ON public.cg_profiles TO authenticated;
CREATE POLICY cg_profiles_self_read ON public.cg_profiles
  FOR SELECT TO authenticated USING (user_id = (SELECT auth.uid()));

INSERT INTO auth.users (id) VALUES
  ('11111111-1111-4111-8111-111111111111'),
  ('22222222-2222-4222-8222-222222222222'),
  ('33333333-3333-4333-8333-333333333333');
INSERT INTO public.cg_profiles (user_id, role, status, consent_accepted_at, consent_version) VALUES
  ('11111111-1111-4111-8111-111111111111', 'participant', 'active', now(), 'CG-CONSENT-001'),
  ('22222222-2222-4222-8222-222222222222', 'participant', 'active', now(), 'CG-CONSENT-001'),
  ('33333333-3333-4333-8333-333333333333', 'educator', 'active', now(), 'CG-CONSENT-001');

\ir ../supabase/migrations/20261205120000_commonground_study_buddy_progress_001.sql

DO $$
BEGIN
  IF has_table_privilege('authenticated', 'public.cg_study_buddy_sessions', 'UPDATE') THEN
    RAISE EXCEPTION 'authenticated unexpectedly has UPDATE privilege';
  END IF;
  IF has_table_privilege('authenticated', 'public.cg_study_buddy_sessions', 'DELETE') THEN
    RAISE EXCEPTION 'authenticated unexpectedly has DELETE privilege';
  END IF;
  IF has_table_privilege('anon', 'public.cg_study_buddy_sessions', 'SELECT') THEN
    RAISE EXCEPTION 'anon unexpectedly has SELECT privilege';
  END IF;
END $$;

-- Learner A can insert and read their own row.
SET LOCAL ROLE authenticated;
SELECT set_config('request.jwt.claim.sub', '11111111-1111-4111-8111-111111111111', true);
INSERT INTO public.cg_study_buddy_sessions
  (user_id, consent_version, lesson_id, explanation_level, results,
   first_try_correct, eventually_correct, question_count)
VALUES
  ('11111111-1111-4111-8111-111111111111', 'CG-CONSENT-001', 'algebra', 'beginner',
   '[{"question_kind":"diagnostic","first_attempt_correct":true,"eventually_correct":true,"attempts":1,"hint_used":false,"resolution":"CORRECT_ANSWER"},{"question_kind":"practice","first_attempt_correct":false,"eventually_correct":true,"attempts":2,"hint_used":true,"resolution":"CORRECT_ANSWER"}]'::jsonb,
   1, 2, 2);
DO $$
DECLARE visible_rows integer;
BEGIN
  SELECT count(*) INTO visible_rows FROM public.cg_study_buddy_sessions;
  IF visible_rows <> 1 THEN RAISE EXCEPTION 'learner A should see exactly one own row, got %', visible_rows; END IF;
END $$;

DO $$
BEGIN
  INSERT INTO public.cg_study_buddy_sessions
    (user_id, consent_version, lesson_id, explanation_level, results,
     first_try_correct, eventually_correct, question_count)
  VALUES
    ('11111111-1111-4111-8111-111111111111', 'CG-CONSENT-FORGED', 'algebra', 'beginner',
     '[{"question_kind":"diagnostic","first_attempt_correct":true,"eventually_correct":true,"attempts":1,"hint_used":false,"resolution":"CORRECT_ANSWER"},{"question_kind":"practice","first_attempt_correct":false,"eventually_correct":true,"attempts":2,"hint_used":true,"resolution":"CORRECT_ANSWER"}]'::jsonb,
     1, 2, 2);
  RAISE EXCEPTION 'insert with a non-current consent version unexpectedly succeeded';
EXCEPTION WHEN insufficient_privilege THEN
  NULL;
END $$;

-- Learner B can insert and sees only B's row, not A's.
RESET ROLE;
SET LOCAL ROLE authenticated;
SELECT set_config('request.jwt.claim.sub', '22222222-2222-4222-8222-222222222222', true);
INSERT INTO public.cg_study_buddy_sessions
  (user_id, consent_version, lesson_id, explanation_level, results,
   first_try_correct, eventually_correct, question_count)
VALUES
  ('22222222-2222-4222-8222-222222222222', 'CG-CONSENT-001', 'newton', 'intermediate',
   '[{"question_kind":"diagnostic","first_attempt_correct":false,"eventually_correct":true,"attempts":2,"hint_used":true,"resolution":"CORRECT_ANSWER"},{"question_kind":"practice","first_attempt_correct":true,"eventually_correct":true,"attempts":1,"hint_used":false,"resolution":"CORRECT_ANSWER"}]'::jsonb,
   1, 2, 2);
DO $$
DECLARE visible_rows integer;
BEGIN
  SELECT count(*) INTO visible_rows FROM public.cg_study_buddy_sessions;
  IF visible_rows <> 1 THEN RAISE EXCEPTION 'learner B must not see learner A rows; visible=%', visible_rows; END IF;
END $$;

-- Educators cannot insert and cannot read learner progress.
RESET ROLE;
SET LOCAL ROLE authenticated;
SELECT set_config('request.jwt.claim.sub', '33333333-3333-4333-8333-333333333333', true);
DO $$
BEGIN
  INSERT INTO public.cg_study_buddy_sessions
    (user_id, consent_version, lesson_id, explanation_level, results,
     first_try_correct, eventually_correct, question_count)
  VALUES
    ('33333333-3333-4333-8333-333333333333', 'CG-CONSENT-001', 'density', 'beginner',
     '[{"question_kind":"diagnostic","first_attempt_correct":true,"eventually_correct":true,"attempts":1,"hint_used":false,"resolution":"CORRECT_ANSWER"},{"question_kind":"practice","first_attempt_correct":true,"eventually_correct":true,"attempts":1,"hint_used":false,"resolution":"CORRECT_ANSWER"}]'::jsonb,
     2, 2, 2);
  RAISE EXCEPTION 'educator insert unexpectedly succeeded';
EXCEPTION WHEN insufficient_privilege THEN
  NULL;
END $$;
DO $$
DECLARE visible_rows integer;
BEGIN
  SELECT count(*) INTO visible_rows FROM public.cg_study_buddy_sessions;
  IF visible_rows <> 0 THEN RAISE EXCEPTION 'educator must not read learner progress'; END IF;
END $$;

-- A learner cannot insert an outcome containing extra/free-text fields.
RESET ROLE;
SET LOCAL ROLE authenticated;
SELECT set_config('request.jwt.claim.sub', '11111111-1111-4111-8111-111111111111', true);
DO $$
BEGIN
  INSERT INTO public.cg_study_buddy_sessions
    (user_id, consent_version, lesson_id, explanation_level, results,
     first_try_correct, eventually_correct, question_count)
  VALUES
    ('11111111-1111-4111-8111-111111111111', 'CG-CONSENT-001', 'algebra', 'beginner',
     '[{"question_kind":"diagnostic","first_attempt_correct":true,"eventually_correct":true,"attempts":1,"hint_used":false,"resolution":"CORRECT_ANSWER","learner_name":"not permitted"},{"question_kind":"practice","first_attempt_correct":false,"eventually_correct":true,"attempts":2,"hint_used":true,"resolution":"CORRECT_ANSWER"}]'::jsonb,
     1, 2, 2);
  RAISE EXCEPTION 'extra learner data unexpectedly passed the database constraint';
EXCEPTION WHEN check_violation THEN
  NULL;
END $$;

-- Changing the current consent version hides records saved under the older version.
RESET ROLE;
UPDATE public.cg_profiles SET consent_version = 'CG-CONSENT-002'
WHERE user_id = '22222222-2222-4222-8222-222222222222';
SET LOCAL ROLE authenticated;
SELECT set_config('request.jwt.claim.sub', '22222222-2222-4222-8222-222222222222', true);
DO $$
DECLARE visible_rows integer;
BEGIN
  SELECT count(*) INTO visible_rows FROM public.cg_study_buddy_sessions;
  IF visible_rows <> 0 THEN RAISE EXCEPTION 'old consent-version records must not remain visible after consent version changes'; END IF;
END $$;

-- Role, active-status or consent withdrawal immediately removes SELECT visibility.
RESET ROLE;
UPDATE public.cg_profiles SET role = 'educator'
WHERE user_id = '11111111-1111-4111-8111-111111111111';
SET LOCAL ROLE authenticated;
SELECT set_config('request.jwt.claim.sub', '11111111-1111-4111-8111-111111111111', true);
DO $$
DECLARE visible_rows integer;
BEGIN
  SELECT count(*) INTO visible_rows FROM public.cg_study_buddy_sessions;
  IF visible_rows <> 0 THEN RAISE EXCEPTION 'role change must revoke learner read visibility'; END IF;
END $$;
RESET ROLE;
UPDATE public.cg_profiles SET role = 'participant', status = 'suspended'
WHERE user_id = '22222222-2222-4222-8222-222222222222';
SET LOCAL ROLE authenticated;
SELECT set_config('request.jwt.claim.sub', '22222222-2222-4222-8222-222222222222', true);
DO $$
DECLARE visible_rows integer;
BEGIN
  SELECT count(*) INTO visible_rows FROM public.cg_study_buddy_sessions;
  IF visible_rows <> 0 THEN RAISE EXCEPTION 'inactive profile must lose learner read visibility'; END IF;
END $$;
RESET ROLE;
UPDATE public.cg_profiles SET status = 'active', consent_accepted_at = NULL
WHERE user_id = '22222222-2222-4222-8222-222222222222';
SET LOCAL ROLE authenticated;
SELECT set_config('request.jwt.claim.sub', '22222222-2222-4222-8222-222222222222', true);
DO $$
DECLARE visible_rows integer;
BEGIN
  SELECT count(*) INTO visible_rows FROM public.cg_study_buddy_sessions;
  IF visible_rows <> 0 THEN RAISE EXCEPTION 'consent withdrawal must lose learner read visibility'; END IF;
END $$;

-- Account erasure cascades to both profile and learner progress.
RESET ROLE;
DELETE FROM auth.users WHERE id = '22222222-2222-4222-8222-222222222222';
DO $$
BEGIN
  IF EXISTS (SELECT 1 FROM public.cg_study_buddy_sessions WHERE user_id = '22222222-2222-4222-8222-222222222222') THEN
    RAISE EXCEPTION 'account deletion did not erase linked learner progress';
  END IF;
END $$;

ROLLBACK;
