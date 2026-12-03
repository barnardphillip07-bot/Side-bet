-- Record and revoke undelivered or rescinded invitations.
create or replace function public.cg_taap_revoke_invitation(
  p_inviter_id uuid,p_invite_id uuid,p_reason text,p_mfa_verified boolean
) returns boolean
language plpgsql security definer set search_path = ''
as $$
declare v_role public.cg_role; v_inv private.cg_invitations%rowtype;
begin
  select role into v_role from public.cg_profiles where user_id=p_inviter_id and status='active';
  if v_role not in ('admin','educator') then raise exception 'TAAP: invitation manager role required'; end if;
  if v_role='admin' and not coalesce(p_mfa_verified,false) then raise exception 'TAAP: administrator MFA required'; end if;
  select * into v_inv from private.cg_invitations where invite_id=p_invite_id for update;
  if not found then return false; end if;
  if v_role<>'admin' and v_inv.invited_by<>p_inviter_id then raise exception 'TAAP: educators may revoke only invitations they created'; end if;
  if v_inv.redeemed_at is not null then raise exception 'TAAP: redeemed invitation cannot be revoked'; end if;
  if v_inv.revoked_at is null then
    update private.cg_invitations set revoked_at=now() where invite_id=p_invite_id;
    perform private.cg_append_audit(p_inviter_id,v_role::text,'INVITATION_REVOKED',
      'cg_invitations',p_invite_id,coalesce(nullif(trim(p_reason),''),'Invitation revoked'),'{}'::jsonb);
  end if;
  return true;
end;
$$;
revoke all on function public.cg_taap_revoke_invitation(uuid,uuid,text,boolean) from public,anon,authenticated;
grant execute on function public.cg_taap_revoke_invitation(uuid,uuid,text,boolean) to service_role;
