-- Correct the authority boundary: Supabase TAAP rows are an application
-- projection, not the DingoOS Knowledge Snowflake canonical object store.
-- Do not expose an Encyclopaedia result as canonical until it is pinned to an
-- exact Snowflake object/version.

alter table public.cg_knowledge_items
  add column if not exists source_snowflake_object_id text,
  add column if not exists source_snowflake_version integer;

alter table public.cg_knowledge_items
  drop constraint if exists cg_knowledge_items_source_snowflake_pointer_check;
alter table public.cg_knowledge_items
  add constraint cg_knowledge_items_source_snowflake_pointer_check
  check (
    (source_snowflake_object_id is null and source_snowflake_version is null)
    or
    (nullif(trim(source_snowflake_object_id),'') is not null
      and source_snowflake_version > 0)
  );

create index if not exists cg_knowledge_items_snowflake_pointer_idx
  on public.cg_knowledge_items(source_snowflake_object_id,source_snowflake_version)
  where source_snowflake_object_id is not null;

comment on table public.cg_knowledge_items is
  'TAAP application catalogue/projection. Not the DingoOS Knowledge Snowflake canonical object store. Canonical DingoOS entries require exact source_snowflake_object_id and source_snowflake_version pointers.';
comment on table public.cg_knowledge_versions is
  'TAAP application projection history. The DingoOS Knowledge Snowflake remains the canonical immutable object/version store.';

-- Disable the earlier TAAP-only staging route. Contributions may be captured,
-- versioned, independently verified and human-approved, but cannot be promoted
-- to a DingoOS canonical entry until an authenticated Snowflake writer exists.
revoke all on function public.cg_stage_emergent_for_publication(uuid)
  from public,anon,authenticated,service_role;
revoke all on function public.cg_finalize_emergent_publication(uuid)
  from public,anon,authenticated,service_role;
revoke all on function private.cg_stage_emergent_for_publication_impl(uuid)
  from public,anon,authenticated,service_role;
revoke all on function private.cg_finalize_emergent_publication_impl(uuid)
  from public,anon,authenticated,service_role;

comment on function public.cg_stage_emergent_for_publication(uuid) is
  'DISABLED: TAAP-only staging is not canonical DingoOS publication. Re-enable only after the authenticated Knowledge Snowflake write adapter stores an exact object/version pointer.';
comment on function public.cg_finalize_emergent_publication(uuid) is
  'DISABLED: DingoOS publication finalisation requires a canonical Knowledge Snowflake object/version and separate human admission gate.';

-- Require an exact Snowflake object/version pointer for every source-linked
-- contribution that attempts to become published.
create or replace function private.cg_guard_source_linked_knowledge_publish()
returns trigger
language plpgsql
security definer
set search_path to ''
as $function$
declare
  v_item public.cg_emergent_contributions%rowtype;
  v_verifier uuid;
begin
  if new.status='published'::public.cg_knowledge_status
     and new.source_contribution_id is not null then
    if new.source_snowflake_object_id is null
       or new.source_snowflake_version is null
       or new.source_snowflake_version <= 0 then
      raise exception 'TAAP: canonical DingoOS publication requires an exact Knowledge Snowflake object/version pointer';
    end if;

    if tg_op='UPDATE' and old.status is not distinct from new.status then
      return new;
    end if;

    if new.deleted_at is not null then
      raise exception 'TAAP: deleted catalogue projections cannot be published';
    end if;

    select * into v_item
      from public.cg_emergent_contributions
     where contribution_id=new.source_contribution_id;
    if not found or v_item.status<>'approved'
       or v_item.current_version is distinct from new.source_contribution_version then
      raise exception 'TAAP: source contribution is no longer approved at this exact version';
    end if;

    select v.verifier_id into v_verifier
      from public.cg_emergent_verifications v
      join public.cg_profiles p on p.user_id=v.verifier_id
     where v.contribution_id=v_item.contribution_id
       and v.verified_version=v_item.current_version
       and v.passed=true
       and v.evidence_sha256=new.content_sha256
       and v.verifier_id<>v_item.creator_id
       and p.status='active'
       and p.role='verifier_c5po'
     order by v.created_at desc
     limit 1;
    if v_verifier is null or new.verified_by_c5po is distinct from v_verifier then
      raise exception 'TAAP: canonical publication requires active independent C5PO evidence for the exact content';
    end if;
  end if;
  return new;
end;
$function$;

drop trigger if exists cg_guard_source_linked_knowledge_publish
  on public.cg_knowledge_items;
create trigger cg_guard_source_linked_knowledge_publish
before insert or update of status on public.cg_knowledge_items
for each row execute function private.cg_guard_source_linked_knowledge_publish();

-- Retire the old TAAP-only search RPC.
revoke all on function public.cg_encyclopaedia_search(text,integer,integer)
  from public,anon,authenticated,service_role;
comment on function public.cg_encyclopaedia_search(text,integer,integer) is
  'RETIRED: searches TAAP-only catalogue rows without canonical Snowflake pointers. Use cg_encyclopaedia_search_snowflake.';

create or replace function public.cg_encyclopaedia_search_snowflake(
  p_query text default null,
  p_limit integer default 20,
  p_offset integer default 0
) returns table(
  item_id uuid,
  title text,
  body text,
  classification text,
  origin text,
  version_num integer,
  content_sha256 text,
  created_at timestamptz,
  relevance real,
  snowflake_object_id text,
  snowflake_object_version integer
)
language sql
stable
security invoker
set search_path to ''
as $function$
  with input as (
    select case
      when nullif(trim(p_query),'') is null then null::tsquery
      else websearch_to_tsquery('simple',trim(p_query))
    end as tsq,
    least(greatest(coalesce(p_limit,20),1),50) as lim,
    greatest(coalesce(p_offset,0),0) as off
  )
  select
    k.item_id,
    k.title,
    k.body,
    k.classification::text,
    k.origin::text,
    k.version_num,
    k.content_sha256,
    k.created_at,
    case when input.tsq is null then 0::real
         else ts_rank_cd(k.search_document,input.tsq) end as relevance,
    k.source_snowflake_object_id,
    k.source_snowflake_version
  from public.cg_knowledge_items k
  cross join input
  where k.deleted_at is null
    and k.status='published'
    and k.classification in ('public'::public.cg_classification,'community'::public.cg_classification)
    and k.source_snowflake_object_id is not null
    and k.source_snowflake_version is not null
    and (input.tsq is null or k.search_document @@ input.tsq)
  order by
    case when input.tsq is null then 0::real
         else ts_rank_cd(k.search_document,input.tsq) end desc,
    k.created_at desc,
    k.item_id
  limit (select lim from input)
  offset (select off from input);
$function$;

revoke all on function public.cg_encyclopaedia_search_snowflake(text,integer,integer)
  from public,anon,authenticated,service_role;
grant execute on function public.cg_encyclopaedia_search_snowflake(text,integer,integer)
  to anon,authenticated;
comment on function public.cg_encyclopaedia_search_snowflake(text,integer,integer) is
  'RLS-aware deterministic Encyclopaedia projection search. Only published records pinned to an exact DingoOS Knowledge Snowflake object/version are returned. SECURITY INVOKER.';
