-- Deterministic Encyclopaedia discovery projection over existing TAAP knowledge.
-- No second ledger and no duplicate content table: source rows remain cg_knowledge_items.
alter table public.cg_knowledge_items
  add column if not exists search_document tsvector
  generated always as (
    setweight(to_tsvector('simple', coalesce(title,'')), 'A') ||
    setweight(to_tsvector('simple', coalesce(body,'')), 'B')
  ) stored;

create index if not exists cg_knowledge_items_search_document_gin
  on public.cg_knowledge_items using gin(search_document);

create or replace function public.cg_encyclopaedia_search(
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
  relevance real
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
         else ts_rank_cd(k.search_document,input.tsq) end as relevance
  from public.cg_knowledge_items k
  cross join input
  where k.deleted_at is null
    and k.status = 'published'
    and k.classification in ('public'::public.cg_classification,'community'::public.cg_classification)
    and (input.tsq is null or k.search_document @@ input.tsq)
  order by
    case when input.tsq is null then 0::real
         else ts_rank_cd(k.search_document,input.tsq) end desc,
    k.created_at desc,
    k.item_id
  limit (select lim from input)
  offset (select off from input);
$function$;

revoke all on function public.cg_encyclopaedia_search(text,integer,integer)
  from public,anon,authenticated,service_role;
grant execute on function public.cg_encyclopaedia_search(text,integer,integer)
  to anon,authenticated;

comment on function public.cg_encyclopaedia_search(text,integer,integer)
  is 'Deterministic full-text discovery projection. SECURITY INVOKER; all visibility remains governed by cg_knowledge_items RLS. Returns published public/community records only.';
