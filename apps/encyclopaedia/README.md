# DingoOS Encyclopaedia — Deterministic Search MVP

## Purpose

This is the first user-facing discovery layer over the DingoOS Knowledge Snowflake. `public.cg_knowledge_items` is an access-controlled TAAP discovery projection only; it is not the canonical DingoOS store. Canonical results must carry an exact Snowflake object ID and version. The generated `search_document` vector and GIN index are rebuildable.

## Search behaviour

- PostgreSQL `websearch_to_tsquery('simple', ...)` provides deterministic term, phrase and operator parsing over the local discovery projection.
- Title terms carry greater weight than body terms.
- Results are ranked with `ts_rank_cd`, with stable date and UUID tie-breaks.
- Results are paginated (20 per page in the UI; server cap 50); query length is capped at 200 characters and offset at 5,000.
- Empty search returns the newest eligible published records.
- Only non-deleted, `published`, `public` or `community` knowledge is eligible.
- The `cg_encyclopaedia_search_snowflake` RPC is `SECURITY INVOKER`; existing row-level security still determines what a caller may read. It returns only published records with exact Snowflake object/version pointers.
- Each result shows its TAAP projection UUID, TAAP projection version, exact Snowflake object ID/version, provenance origin, classification and content SHA-256.

## Run the canonical Encyclopaedia projection

Serve the repository's `apps` directory over HTTP:

```bash
cd apps
python3 -m http.server 8000
```

Then open `http://localhost:8000/encyclopaedia/`. This page queries `cg_encyclopaedia_search_snowflake` and returns only published TAAP projection rows pinned to exact Snowflake object/version references. It currently returns zero results because no projection rows have been ingested.

The page uses the existing CommonGround browser Supabase client and its publishable key. No secret or service-role key is present in this application.

## Run the recovered local archive browser

The recovered archive browser is a separate, loopback-only research view. It reads a temporary copy of the actual v0.11.0 object-store database and blobs. It is not a public publication endpoint.

```bash
unzip -q /path/to/dingoos_knowledge_snowflake_v0.11.0.zip -d /tmp/dingoos-ks
python services/encyclopaedia/local_read_server.py \\
  --archive /path/to/dingoos_knowledge_snowflake_v0.11.0.zip \\
  --snowflake-source /tmp/dingoos-ks/dingoos_knowledge_snowflake_v0.11.0/src \\
  --apps apps
```

Open `http://127.0.0.1:8765/encyclopaedia/local-archive.html`. The server refuses non-loopback bind addresses. Each record retains its source classification, provenance, exact object/version and content SHA-256. It does not promote records to published knowledge.

The archive contains 21 catalogued object versions and 21 unreferenced blobs. The local browser preserves the unreferenced blobs, does not index or adopt them, and displays the storage-scan warning. Normal `get()` reads append access events to the temporary extracted copy's audit chain; the original ZIP is not modified.

## Current limitations

- The connected project currently has no knowledge items or Snowflake-linked projections, so the live UI correctly shows an empty canonical collection until a governed object is written to Snowflake and indexed.
- This is keyword/full-text search, not semantic/vector search.
- Search results show both the TAAP projection identifier and the exact Knowledge Snowflake object/version pointer.
- The authenticated Snowflake writer and automated projection rebuild are not yet implemented. Dictionary term resolution, source dependency traversal, C4PO synthesis and C5PO verification views are also outstanding.
- A successful search RPC does not itself prove the correctness of a knowledge item or confer scientific status.

## Tests

```bash
cd apps/encyclopaedia
node --test search-contract.test.js
node --check app.js
node --check search-contract.js
node --check local-archive.js
cd ../..
python -m unittest discover -s services/encyclopaedia -p 'test_local_read_server.py' -v
python -m py_compile services/encyclopaedia/local_read_server.py services/encyclopaedia/verify_snowflake_bridge.py
```

For the archive-backed read-only bridge check, run `services/encyclopaedia/verify_snowflake_bridge.py` with the recovered archive path and its extracted `src` directory. The harness extracts the object-store data to a temporary copy and never writes to the source ZIP.
