-- Human approval requires a currently active independent C5PO verifier identity.
create or replace function public.cg_transition_emergent_contribution(
  p_contribution_id uuid,p_status text,p_reason text
) returns text
language plpgsql security definer set search_path to ''
as $function$
declare
  v_uid uuid:=auth.uid();
  v_item public.cg_emergent_contributions%rowtype;
  v_role public.cg_role;
begin
  select role into v_role from public.cg_profiles
   where user_id=v_uid and status='active';
  if v_uid is null or v_role is null then
    raise exception 'TAAP: active signed-in cohort member required';
  end if;
  if p_status not in ('developing','review','approved','archived','proposed')
     or length(trim(coalesce(p_reason,''))) not between 5 and 500 then
    raise exception 'TAAP: invalid transition or reason';
  end if;
  select * into v_item from public.cg_emergent_contributions
   where contribution_id=p_contribution_id for update;
  if not found then raise exception 'TAAP: contribution unavailable'; end if;
  if p_status='approved' then
    if v_role not in ('admin','educator') then
      raise exception 'TAAP: human approval requires educator or administrator';
    end if;
    if not exists(
      select 1
        from public.cg_emergent_verifications v
        join public.cg_profiles verifier
          on verifier.user_id=v.verifier_id
         and verifier.status='active'
         and verifier.role='verifier_c5po'
       where v.contribution_id=p_contribution_id
         and v.verified_version=v_item.current_version
         and v.passed=true
         and v.verifier_id<>v_item.creator_id
    ) then
      raise exception 'TAAP: current version requires passing evidence from a currently active independent C5PO verifier';
    end if;
  end if;
  if p_status='archived' and v_role not in ('admin','educator') and v_item.creator_id<>v_uid then
    raise exception 'TAAP: archive permission denied';
  end if;
  if p_status='review' and v_item.creator_id<>v_uid and v_role not in ('admin','educator') then
    raise exception 'TAAP: only contributor or educator can request review';
  end if;
  if p_status='developing' and v_item.status not in ('proposed','developing','review') then
    raise exception 'TAAP: invalid development transition';
  end if;
  if p_status='proposed' and v_item.status<>'developing' then
    raise exception 'TAAP: only developing work can return to proposal';
  end if;
  update public.cg_emergent_contributions set status=p_status,updated_at=now()
   where contribution_id=p_contribution_id;
  perform private.cg_append_audit(v_uid,v_role::text,'EMERGENT_STATUS_CHANGED',
    'cg_emergent_contributions',p_contribution_id,p_reason,
    jsonb_build_object('from',v_item.status,'to',p_status,'version',v_item.current_version));
  return p_status;
end;
$function$;
