# DingoOS Encyclopaedia — Deterministic Search MVP

## Purpose

This is the first user-facing discovery layer over the DingoOS Knowledge Snowflake. `public.cg_knowledge_items` is an access-controlled TAAP discovery projection only; it is not the canonical DingoOS store. Canonical results must carry an exact Snowflake object ID and version. The generated `search_document` vector and GIN index are rebuildable.

## Search behaviour

- PostgreSQL `websearch_to_tsquery('simple', ...)` provides deterministic term, phrase and operator parsing over the local discovery projection.
- Title terms carry greater weight than body terms.
- Results are ranked with `ts_rank_cd`, with stable date and UUID tie-breaks.
- Results are paginated (20 per page in the UI; server cap 50).
- Empty search returns the newest eligible published records.
- Only non-deleted, `published`, `public` or `community` knowledge is eligible.
- The `cg_encyclopaedia_search_snowflake` RPC is `SECURITY INVOKER`; existing row-level security still determines what a caller may read. It returns only published records with exact Snowflake object/version pointers.
- Each result shows its TAAP projection UUID, TAAP projection version, exact Snowflake object ID/version, provenance origin, classification and content SHA-256.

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
- The authenticated Snowflake writer and automated projection rebuild are not yet implemented. Dictionary term resolution, source dependency traversal, C4PO synthesis and C5PO verification views are also outstanding.
- A successful search RPC does not itself prove the correctness of a knowledge item or confer scientific status.

## Tests

```bash
node --test search-contract.test.js
node --check app.js
node --check search-contract.js
```
