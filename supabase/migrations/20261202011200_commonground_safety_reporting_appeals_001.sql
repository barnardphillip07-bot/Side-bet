-- CommonGround G8: safety reporting, moderated outcomes and independent appeal path.
create table if not exists public.cg_safety_reports (
 report_id uuid primary key default gen_random_uuid(),
 reporter_id uuid not null references auth.users(id) on delete restrict,
 target_entry_id uuid references public.cg_entries(entry_id) on delete set null,
 target_user_id uuid references auth.users(id) on delete set null,
 category text not null check(category in ('harassment','privacy','misinformation','unsafe_content','impersonation','other')),
 description text not null check(length(trim(description)) between 10 and 2000),
 status text not null default 'submitted' check(status in ('submitted','triaged','resolved','dismissed')),
 public_resolution text,
 assigned_to uuid references auth.users(id) on delete restrict,
 resolved_by uuid references auth.users(id) on delete restrict,
 created_at timestamptz not null default now(),
 resolved_at timestamptz,
 check(target_entry_id is not null or target_user_id is not null)
);
create index if not exists cg_safety_reports_reporter_idx on public.cg_safety_reports(reporter_id,created_at desc);
create index if not exists cg_safety_reports_status_idx on public.cg_safety_reports(status,created_at);
alter table public.cg_safety_reports enable row level security;
create table if not exists public.cg_moderation_actions (
 action_id uuid primary key default gen_random_uuid(),
 report_id uuid not null references public.cg_safety_reports(report_id) on delete restrict,
 moderator_id uuid not null references auth.users(id) on delete restrict,
 action text not null check(action in ('triage','request_information','content_restricted','warning_issued','resolved','dismissed','appeal_reviewed')),
 internal_notes text not null check(length(trim(internal_notes)) between 5 and 2000),
 created_at timestamptz not null default now()
);
create index if not exists cg_moderation_actions_report_idx on public.cg_moderation_actions(report_id,created_at);
alter table public.cg_moderation_actions enable row level security;
create table if not exists public.cg_safety_appeals (
 appeal_id uuid primary key default gen_random_uuid(),
 report_id uuid not null references public.cg_safety_reports(report_id) on delete restrict,
 appellant_id uuid not null references auth.users(id) on delete restrict,
 grounds text not null check(length(trim(grounds)) between 10 and 2000),
 status text not null default 'submitted' check(status in ('submitted','upheld','varied','rejected')),
 decision text,
 decided_by uuid references auth.users(id) on delete restrict,
 created_at timestamptz not null default now(),
 decided_at timestamptz
);
create index if not exists cg_safety_appeals_report_idx on public.cg_safety_appeals(report_id,created_at);
alter table public.cg_safety_appeals enable row level security;
create policy "reporter and moderators read safety reports" on public.cg_safety_reports for select to authenticated using(reporter_id=(select auth.uid()) or private.cg_current_role() in ('admin','educator','verifier_c5po'));
create policy "active users submit safety reports" on public.cg_safety_reports for insert to authenticated with check(reporter_id=(select auth.uid()) and status='submitted' and exists(select 1 from public.cg_profiles p where p.user_id=(select auth.uid()) and p.status='active'));
create policy "moderators update safety reports" on public.cg_safety_reports for update to authenticated using(private.cg_current_role() in ('admin','educator') and status in ('submitted','triaged')) with check(private.cg_current_role() in ('admin','educator') and resolved_by=(select auth.uid()) and status in ('triaged','resolved','dismissed'));
grant select,insert on public.cg_safety_reports to authenticated;
grant update(status,public_resolution,assigned_to,resolved_by,resolved_at) on public.cg_safety_reports to authenticated;
revoke delete on public.cg_safety_reports from anon,authenticated;
create policy "moderators read moderation actions" on public.cg_moderation_actions for select to authenticated using(private.cg_current_role() in ('admin','educator','verifier_c5po'));
create policy "moderators record moderation actions" on public.cg_moderation_actions for insert to authenticated with check(moderator_id=(select auth.uid()) and private.cg_current_role() in ('admin','educator') and exists(select 1 from public.cg_safety_reports r where r.report_id=cg_moderation_actions.report_id));
grant select,insert on public.cg_moderation_actions to authenticated;
revoke update,delete on public.cg_moderation_actions from anon,authenticated;
create policy "appellants and moderators read appeals" on public.cg_safety_appeals for select to authenticated using(appellant_id=(select auth.uid()) or private.cg_current_role() in ('admin','educator','verifier_c5po'));
create policy "reporter may appeal a completed outcome" on public.cg_safety_appeals for insert to authenticated with check(appellant_id=(select auth.uid()) and status='submitted' and exists(select 1 from public.cg_safety_reports r where r.report_id=cg_safety_appeals.report_id and r.reporter_id=(select auth.uid()) and r.status in ('resolved','dismissed')));
create policy "independent moderator decides appeal" on public.cg_safety_appeals for update to authenticated using(status='submitted' and private.cg_current_role() in ('admin','educator')) with check(status in ('upheld','varied','rejected') and decided_by=(select auth.uid()) and private.cg_current_role() in ('admin','educator') and exists(select 1 from public.cg_safety_reports r where r.report_id=cg_safety_appeals.report_id and r.resolved_by is distinct from (select auth.uid())));
grant select,insert on public.cg_safety_appeals to authenticated;
grant update(status,decision,decided_by,decided_at) on public.cg_safety_appeals to authenticated;
revoke delete on public.cg_safety_appeals from anon,authenticated;
create or replace function private.cg_audit_safety_row() returns trigger language plpgsql security definer set search_path='' as $$
declare v_actor uuid:=auth.uid(); v_role text:=coalesce(private.cg_current_role()::text,'system'); v_id uuid;
begin
 if tg_op='DELETE' then v_id:=(to_jsonb(old)->>tg_argv[0])::uuid; else v_id:=(to_jsonb(new)->>tg_argv[0])::uuid; end if;
 perform private.cg_append_audit(v_actor,v_role,tg_table_name||'_'||lower(tg_op),tg_table_name,v_id,'CommonGround safety and appeal workflow event',jsonb_build_object('operation',tg_op));
 if tg_op='DELETE' then return old; else return new; end if;
end; $$;
revoke all on function private.cg_audit_safety_row() from public,anon,authenticated,service_role;
create trigger cg_safety_reports_audit after insert or update or delete on public.cg_safety_reports for each row execute function private.cg_audit_safety_row('report_id');
create trigger cg_moderation_actions_audit after insert on public.cg_moderation_actions for each row execute function private.cg_audit_safety_row('action_id');
create trigger cg_safety_appeals_audit after insert or update on public.cg_safety_appeals for each row execute function private.cg_audit_safety_row('appeal_id');
