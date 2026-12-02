# DingoOS Encyclopaedia — Deterministic Search MVP

## Purpose

This is the first user-facing discovery layer over the existing TAAP-governed knowledge items. It does not create a second content store. The existing `public.cg_knowledge_items` records remain the source records; the generated `search_document` vector and GIN index are a rebuildable search projection.

## Search behaviour

- PostgreSQL `websearch_to_tsquery('simple', ...)` provides deterministic term, phrase and operator parsing over the local discovery projection.
- Title terms carry greater weight than body terms.
- Results are ranked with `ts_rank_cd`, with stable date and UUID tie-breaks.
- Results are paginated (20 per page in the UI; server cap 50).
- Empty search returns the newest eligible published records.
- Only non-deleted, `published`, `public` or `community` knowledge is eligible.
- The `cg_encyclopaedia_search_snowflake` RPC is `SECURITY INVOKER`; existing row-level security still determines what a caller may read. It returns only published records with exact Snowflake object/version pointers.
- Each result shows its TAAP item UUID, current version number, provenance origin, classification and content SHA-256.

## Run

Serve the repository's `apps` directory over HTTP:

```bash
cd apps
python3 -m http.server 8000
```

Then open `http://localhost:8000/encyclopaedia/`.

The page uses the existing CommonGround browser Supabase client and its publishable key. No secret or service-role key is present in this application.

## Current limitations

- The connected project currently has no knowledge items or Snowflake-linked projections, so the live UI correctly shows an empty canonical collection until a governed object is written to Snowflake and indexed.
- This is keyword/full-text search, not semantic/vector search.
- Search results show both the TAAP projection identifier and the exact Knowledge Snowflake object/version pointer.
- Encyclopaedia ingestion/projection from canonical Snowflake objects, Dictionary term resolution, source dependency traversal, C4PO synthesis and C5PO verification views are later integration gates.
- A successful search RPC does not itself prove the correctness of a knowledge item or confer scientific status.

## Tests

```bash
node --test search-contract.test.js
node --check app.js
node --check search-contract.js
```
