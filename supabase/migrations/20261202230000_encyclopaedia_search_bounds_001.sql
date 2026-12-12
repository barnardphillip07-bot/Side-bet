-- Bound public full-text search inputs to prevent pathological query/offset work.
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
      else websearch_to_tsquery('simple',left(trim(p_query),200))
    end as tsq,
    least(greatest(coalesce(p_limit,20),1),50) as lim,
    least(greatest(coalesce(p_offset,0),0),5000) as off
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

comment on function public.cg_encyclopaedia_search_snowflake(text,integer,integer) is
  'RLS-aware deterministic Encyclopaedia projection search. Only published records pinned to exact DingoOS Knowledge Snowflake object/version are returned. Query is capped at 200 characters and offset at 5000. SECURITY INVOKER.';
