-- Private, append-only Study Buddy progress for authenticated CommonGround learners.
-- Source-only migration: applying it requires a separate release approval.
create table if not exists public.cg_study_buddy_sessions (
  session_id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete restrict,
  lesson_id text not null check (lesson_id in ('newton','algebra','density')),
  explanation_level text not null check (explanation_level in ('beginner','intermediate','advanced')),
  results jsonb not null check (jsonb_typeof(results) = 'array' and jsonb_array_length(results) = 2),
  first_try_correct smallint not null check (first_try_correct between 0 and 2),
  eventually_correct smallint not null check (eventually_correct between 0 and 2),
  question_count smallint not null default 2 check (question_count = 2),
  created_at timestamptz not null default now(),
  constraint cg_study_buddy_counts_consistent check (first_try_correct <= eventually_correct)
);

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
    )
  );

create policy cg_study_buddy_owner_insert
  on public.cg_study_buddy_sessions for insert to authenticated
  with check (
    user_id = (select auth.uid())
    and exists (
      select 1 from public.cg_profiles p
      where p.user_id = (select auth.uid()) and p.status = 'active'
        and p.role in ('participant','educator','admin')
    )
  );

-- No UPDATE, DELETE, public access, mentor access, or service-role shortcut is granted.
