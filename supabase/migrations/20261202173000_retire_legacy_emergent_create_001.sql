-- Retire the legacy contribution-creation RPC so all new human originals
-- include the exact C4PO handoff snapshot and server-verified digest.
revoke all on function public.cg_create_emergent_contribution(text,text,text)
  from public, anon, authenticated;
comment on function public.cg_create_emergent_contribution(text,text,text)
  is 'Retired for new writes. Use cg_create_emergent_contribution_with_brief with exact C4PO JSON and SHA-256.';
