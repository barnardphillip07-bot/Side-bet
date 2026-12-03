-- Live CommonGround application data layer: offers, requests, bilateral exchanges and moderated notes.
create table public.cg_entries (
  entry_id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete restrict,
  owner_alias text not null check(length(trim(owner_alias)) between 1 and 32),
  kind text not null check(kind in ('offer','request')),
  topic text not null check(length(trim(topic)) between 1 and 60),
  detail text not null check(length(trim(detail)) between 1 and 500),
  status text not null default 'active' check(status in ('active','withdrawn')),
  created_at timestamptz not null default now(), withdrawn_at timestamptz
);
create index cg_entries_topic_kind_idx on public.cg_entries(lower(trim(topic)),kind) where status='active';
create index cg_entries_owner_idx on public.cg_entries(owner_id,created_at desc);
alter table public.cg_entries enable row level security;
create policy "active cohort members read active entries" on public.cg_entries
for select to authenticated using (
 status='active' and exists(select 1 from public.cg_profiles p where p.user_id=(select auth.uid()) and p.status='active')
);
create policy "active cohort members create own entries" on public.cg_entries
for insert to authenticated with check (
 owner_id=(select auth.uid()) and exists(select 1 from public.cg_profiles p where p.user_id=(select auth.uid())
 and p.status='active' and p.role in ('admin','educator','participant'))
);
grant select,insert on public.cg_entries to authenticated;
revoke update,delete on public.cg_entries from anon,authenticated;

create table public.cg_exchanges (
 exchange_id uuid primary key default gen_random_uuid(),
 offer_id uuid not null references public.cg_entries(entry_id) on delete restrict,
 request_id uuid not null references public.cg_entries(entry_id) on delete restrict,
 offer_owner_id uuid not null references auth.users(id) on delete restrict,
 request_owner_id uuid not null references auth.users(id) on delete restrict,
 proposed_by uuid not null references auth.users(id) on delete restrict,
 accepted_by uuid references auth.users(id) on delete restrict,
 status text not null default 'proposed' check(status in ('proposed','accepted','cancelled')),
 created_at timestamptz not null default now(), accepted_at timestamptz,
 check(offer_owner_id<>request_owner_id),
 check(proposed_by in (offer_owner_id,request_owner_id)),
 check((status='accepted')=(accepted_by is not null)),
 unique(offer_id,request_id)
);
alter table public.cg_exchanges enable row level security;
create policy "exchange participants and educators read" on public.cg_exchanges
for select to authenticated using (
 offer_owner_id=(select auth.uid()) or request_owner_id=(select auth.uid())
 or private.cg_current_role() in ('admin','educator','verifier_c5po')
);
grant select on public.cg_exchanges to authenticated;
revoke insert,update,delete on public.cg_exchanges from anon,authenticated;

create table public.cg_learning_notes (
 note_id uuid primary key default gen_random_uuid(),
 exchange_id uuid not null references public.cg_exchanges(exchange_id) on delete restrict,
 contributor_id uuid not null references auth.users(id) on delete restrict,
 topic text not null check(length(trim(topic)) between 1 and 60),
 content text not null check(length(trim(content)) between 1 and 1000),
 status text not null default 'submitted' check(status in ('submitted','published','withdrawn')),
 created_at timestamptz not null default now(), published_at timestamptz
);
create index cg_notes_topic_idx on public.cg_learning_notes(lower(trim(topic))) where status='published';
alter table public.cg_learning_notes enable row level security;
create policy "note contributor and exchange participants read" on public.cg_learning_notes
for select to authenticated using (
 contributor_id=(select auth.uid())
 or exists(select 1 from public.cg_exchanges e where e.exchange_id=cg_learning_notes.exchange_id
 and (e.offer_owner_id=(select auth.uid()) or e.request_owner_id=(select auth.uid())))
 or (status='published' and exists(select 1 from public.cg_profiles p where p.user_id=(select auth.uid()) and p.status='active'))
 or private.cg_current_role() in ('admin','educator','verifier_c5po')
);
create policy "exchange participant creates own note" on public.cg_learning_notes
for insert to authenticated with check (
 contributor_id=(select auth.uid()) and status='submitted'
 and exists(select 1 from public.cg_profiles p where p.user_id=(select auth.uid()) and p.status='active')
 and exists(select 1 from public.cg_exchanges e where e.exchange_id=cg_learning_notes.exchange_id and e.status='accepted'
 and (e.offer_owner_id=(select auth.uid()) or e.request_owner_id=(select auth.uid())))
);
grant select,insert on public.cg_learning_notes to authenticated;
revoke update,delete on public.cg_learning_notes from anon,authenticated;

create or replace function private.cg_audit_row_change()
returns trigger language plpgsql security definer set search_path=''
as $$
declare v_actor uuid:=auth.uid(); v_role text:=coalesce(private.cg_current_role()::text,'system'); v_id uuid;
begin
 if tg_op='DELETE' then v_id:=(to_jsonb(old)->>tg_argv[0])::uuid;
 else v_id:=(to_jsonb(new)->>tg_argv[0])::uuid; end if;
 perform private.cg_append_audit(v_actor,v_role,tg_table_name||'_'||lower(tg_op),
   tg_table_name,v_id,'Database row change',jsonb_build_object('operation',tg_op));
 if tg_op='DELETE' then return old; else return new; end if;
end;
$$;
revoke all on function private.cg_audit_row_change() from public,anon,authenticated,service_role;
create trigger cg_entries_audit after insert or update or delete on public.cg_entries
for each row execute function private.cg_audit_row_change('entry_id');
create trigger cg_notes_audit after insert or update or delete on public.cg_learning_notes
for each row execute function private.cg_audit_row_change('note_id');
create trigger cg_exchanges_audit after insert or update or delete on public.cg_exchanges
for each row execute function private.cg_audit_row_change('exchange_id');

create or replace function public.cg_propose_exchange(p_offer_id uuid,p_request_id uuid)
returns uuid language plpgsql security definer set search_path=''
as $$
declare v_uid uuid:=auth.uid(); v_offer public.cg_entries%rowtype; v_request public.cg_entries%rowtype; v_id uuid;
begin
 if v_uid is null or not exists(select 1 from public.cg_profiles p where p.user_id=v_uid and p.status='active') then raise exception 'TAAP: active signed-in cohort member required'; end if;
 select * into v_offer from public.cg_entries where entry_id=p_offer_id and kind='offer' and status='active';
 select * into v_request from public.cg_entries where entry_id=p_request_id and kind='request' and status='active';
 if v_offer.entry_id is null or v_request.entry_id is null then raise exception 'TAAP: active offer and request required'; end if;
 if v_offer.owner_id=v_request.owner_id then raise exception 'TAAP: participants cannot match their own entry'; end if;
 if lower(trim(v_offer.topic))<>lower(trim(v_request.topic)) then raise exception 'TAAP: exact topic match required'; end if;
 if v_uid not in (v_offer.owner_id,v_request.owner_id) then raise exception 'TAAP: only a matching participant can propose this exchange'; end if;
 insert into public.cg_exchanges(offer_id,request_id,offer_owner_id,request_owner_id,proposed_by)
 values(v_offer.entry_id,v_request.entry_id,v_offer.owner_id,v_request.owner_id,v_uid)
 on conflict(offer_id,request_id) do nothing returning exchange_id into v_id;
 if v_id is null then select exchange_id into v_id from public.cg_exchanges where offer_id=p_offer_id and request_id=p_request_id; end if;
 return v_id;
end;
$$;
revoke all on function public.cg_propose_exchange(uuid,uuid) from public,anon;
grant execute on function public.cg_propose_exchange(uuid,uuid) to authenticated;

create or replace function public.cg_confirm_exchange(p_exchange_id uuid)
returns uuid language plpgsql security definer set search_path=''
as $$
declare v_uid uuid:=auth.uid(); v_exchange public.cg_exchanges%rowtype;
begin
 if v_uid is null or not exists(select 1 from public.cg_profiles p where p.user_id=v_uid and p.status='active') then raise exception 'TAAP: active signed-in cohort member required'; end if;
 select * into v_exchange from public.cg_exchanges where exchange_id=p_exchange_id for update;
 if not found or v_exchange.status<>'proposed' then raise exception 'TAAP: exchange is not awaiting confirmation'; end if;
 if v_uid=v_exchange.proposed_by or v_uid not in (v_exchange.offer_owner_id,v_exchange.request_owner_id) then raise exception 'TAAP: the other participant must confirm'; end if;
 update public.cg_exchanges set status='accepted',accepted_by=v_uid,accepted_at=now() where exchange_id=p_exchange_id;
 return p_exchange_id;
end;
$$;
revoke all on function public.cg_confirm_exchange(uuid) from public,anon;
grant execute on function public.cg_confirm_exchange(uuid) to authenticated;

create or replace function public.cg_withdraw_entry(p_entry_id uuid)
returns boolean language plpgsql security definer set search_path=''
as $$
declare v_uid uuid:=auth.uid(); v_entry public.cg_entries%rowtype;
begin
 select * into v_entry from public.cg_entries where entry_id=p_entry_id for update;
 if not found or v_entry.owner_id<>v_uid then raise exception 'TAAP: only the owner can withdraw this entry'; end if;
 if v_entry.status='withdrawn' then return true; end if;
 update public.cg_entries set status='withdrawn',withdrawn_at=now() where entry_id=p_entry_id;
 return true;
end;
$$;
revoke all on function public.cg_withdraw_entry(uuid) from public,anon;
grant execute on function public.cg_withdraw_entry(uuid) to authenticated;

create or replace function public.cg_publish_learning_note(p_note_id uuid)
returns uuid language plpgsql security definer set search_path=''
as $$
declare v_uid uuid:=auth.uid(); v_role public.cg_role;
begin
 select role into v_role from public.cg_profiles where user_id=v_uid and status='active';
 if v_role not in ('admin','educator') then raise exception 'TAAP: educator moderation permission required'; end if;
 update public.cg_learning_notes set status='published',published_at=now() where note_id=p_note_id and status='submitted';
 if not found then raise exception 'TAAP: submitted note not found'; end if;
 return p_note_id;
end;
$$;
revoke all on function public.cg_publish_learning_note(uuid) from public,anon;
grant execute on function public.cg_publish_learning_note(uuid) to authenticated;

create or replace function private.cg_log_note_publish()
returns trigger language plpgsql security definer set search_path=''
as $$
begin
 if new.status is distinct from old.status then
  perform private.cg_append_audit(auth.uid(),coalesce(private.cg_current_role()::text,'system'),
   'LEARNING_NOTE_STATUS_CHANGED','cg_learning_notes',new.note_id,'Educator moderation state transition',
   jsonb_build_object('from',old.status,'to',new.status));
 end if;
 return new;
end;
$$;
revoke all on function private.cg_log_note_publish() from public,anon,authenticated,service_role;
create trigger cg_note_status_audit before update on public.cg_learning_notes
for each row execute function private.cg_log_note_publish();
