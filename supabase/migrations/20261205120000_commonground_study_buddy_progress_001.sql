-- Private, append-only Study Buddy progress for authenticated CommonGround learners.
-- Source-only migration: applying it requires a separate release approval.
create table if not exists public.cg_study_buddy_sessions (
  session_id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  consent_version text not null check (length(btrim(consent_version)) between 1 and 80),
  lesson_id text not null check (lesson_id in ('newton','algebra','density','resonance')),
  explanation_level text not null check (explanation_level in ('beginner','intermediate','advanced')),
  results jsonb not null check (jsonb_typeof(results) = 'array' and jsonb_array_length(results) = 2),
  first_try_correct smallint not null check (first_try_correct between 0 and 2),
  eventually_correct smallint not null check (eventually_correct between 0 and 2),
  question_count smallint not null default 2 check (question_count = 2),
  created_at timestamptz not null default now(),
  constraint cg_study_buddy_counts_consistent check (
    first_try_correct <= eventually_correct
    and first_try_correct = (case when (results->0->>'first_attempt_correct')::boolean then 1 else 0 end)
      + (case when (results->1->>'first_attempt_correct')::boolean then 1 else 0 end)
    and eventually_correct = (case when (results->0->>'eventually_correct')::boolean then 1 else 0 end)
      + (case when (results->1->>'eventually_correct')::boolean then 1 else 0 end)
  ),
  constraint cg_study_buddy_diagnostic_shape check (
    results->0 ?& array['question_kind','first_attempt_correct','eventually_correct','attempts','hint_used','resolution']
    and (results->0) - array['question_kind','first_attempt_correct','eventually_correct','attempts','hint_used','resolution'] = '{}'::jsonb
    and results->0->>'question_kind' = 'diagnostic'
    and jsonb_typeof(results->0->'first_attempt_correct') = 'boolean'
    and jsonb_typeof(results->0->'eventually_correct') = 'boolean'
    and jsonb_typeof(results->0->'attempts') = 'number'
    and (results->0->>'attempts')::numeric = trunc((results->0->>'attempts')::numeric)
    and (results->0->>'attempts')::integer between 1 and 100
    and jsonb_typeof(results->0->'hint_used') = 'boolean'
    and results->0->>'resolution' in ('CORRECT_ANSWER','WORKED_SOLUTION_SHOWN')
    and (results->0->>'first_attempt_correct' <> 'true' or results->0->>'eventually_correct' = 'true')
    and ((results->0->>'resolution' = 'CORRECT_ANSWER') = (results->0->>'eventually_correct' = 'true'))
  ),
  constraint cg_study_buddy_practice_shape check (
    results->1 ?& array['question_kind','first_attempt_correct','eventually_correct','attempts','hint_used','resolution']
    and (results->1) - array['question_kind','first_attempt_correct','eventually_correct','attempts','hint_used','resolution'] = '{}'::jsonb
    and results->1->>'question_kind' = 'practice'
    and jsonb_typeof(results->1->'first_attempt_correct') = 'boolean'
    and jsonb_typeof(results->1->'eventually_correct') = 'boolean'
    and jsonb_typeof(results->1->'attempts') = 'number'
    and (results->1->>'attempts')::numeric = trunc((results->1->>'attempts')::numeric)
    and (results->1->>'attempts')::integer between 1 and 100
    and jsonb_typeof(results->1->'hint_used') = 'boolean'
    and results->1->>'resolution' in ('CORRECT_ANSWER','WORKED_SOLUTION_SHOWN')
    and (results->1->>'first_attempt_correct' <> 'true' or results->1->>'eventually_correct' = 'true')
    and ((results->1->>'resolution' = 'CORRECT_ANSWER') = (results->1->>'eventually_correct' = 'true'))
  )
);
create index if not exists cg_study_buddy_sessions_owner_created_idx
  on public.cg_study_buddy_sessions(user_id, created_at desc);

alter table public.cg_study_buddy_sessions enable row level security;
revoke all on public.cg_study_buddy_sessions from public, anon, authenticated;
grant select, insert on public.cg_study_buddy_sessions to authenticated;

create policy cg_study_buddy_owner_read
  on public.cg_study_buddy_sessions for select to authenticated
  using (
    user_id = (select auth.uid())
    and exists (
      select 1 from public.cg_profiles p
      where p.user_id = (select auth.uid()) and p.status = 'active'
        and p.consent_accepted_at is not null
        and nullif(btrim(p.consent_version), '') is not null
        and p.consent_version = cg_study_buddy_sessions.consent_version
        and p.role = 'participant'
    )
  );

create policy cg_study_buddy_owner_insert
  on public.cg_study_buddy_sessions for insert to authenticated
  with check (
    user_id = (select auth.uid())
    and exists (
      select 1 from public.cg_profiles p
      where p.user_id = (select auth.uid()) and p.status = 'active'
        and p.consent_accepted_at is not null
        and nullif(btrim(p.consent_version), '') is not null
        and p.consent_version = cg_study_buddy_sessions.consent_version
        and p.role = 'participant'
    )
  );

-- Learners have no direct UPDATE or DELETE grant or policy. Account deletion cascades
-- to erase linked progress; consent withdrawal/retention operations require a governed
-- administrative process and must be defined before real-student use.
