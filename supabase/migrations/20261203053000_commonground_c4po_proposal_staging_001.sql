-- C4PO proposals enter the CommonGround emergent workflow as PROPOSED only.
-- The canonical Knowledge Snowflake remains read-only from this gateway.

CREATE OR REPLACE FUNCTION private.cg_audit_emergent_version()
RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO ''
AS $function$
DECLARE
  v_actor_id uuid;
  v_actor_role text;
BEGIN
  IF NEW.provenance = 'ai_proposal' THEN
    v_actor_id := NULL;
    v_actor_role := 'ai_c4po';
  ELSE
    v_actor_id := auth.uid();
    v_actor_role := coalesce(private.cg_current_role()::text, 'system');
  END IF;

  PERFORM private.cg_append_audit(
    v_actor_id,
    v_actor_role,
    'EMERGENT_VERSION_CREATED',
    'cg_emergent_versions',
    NEW.version_id,
    NEW.change_note,
    jsonb_build_object(
      'contribution_id', NEW.contribution_id,
      'version', NEW.version_number,
      'provenance', NEW.provenance,
      'sha256', NEW.content_sha256,
      'c4po_brief_sha256', NEW.c4po_brief_sha256,
      'contributor_id', NEW.contributor_id
    )
  );
  RETURN NEW;
END;
$function$;

CREATE OR REPLACE FUNCTION public.cg_create_c4po_emergent_proposal(
  p_owner_id uuid,
  p_title text,
  p_type text,
  p_content text,
  p_c4po_brief_json text,
  p_c4po_brief_sha256 text,
  p_reason text
)
RETURNS uuid
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO ''
AS $function$
DECLARE
  v_owner_role public.cg_role;
  v_contribution_id uuid;
  v_content_sha256 text;
  v_brief_sha256 text;
  v_brief jsonb;
BEGIN
  SELECT p.role
    INTO v_owner_role
    FROM public.cg_profiles p
   WHERE p.user_id = p_owner_id
     AND p.status = 'active'
     AND p.role IN ('admin','educator','participant');

  IF p_owner_id IS NULL OR v_owner_role IS NULL THEN
    RAISE EXCEPTION 'TAAP: active human owner required for C4PO proposal';
  END IF;

  IF length(trim(coalesce(p_title,''))) NOT BETWEEN 3 AND 100
     OR p_type IS NULL
     OR p_type NOT IN ('idea','question','discovery','experiment','design')
     OR length(trim(coalesce(p_content,''))) NOT BETWEEN 10 AND 4000
     OR length(trim(coalesce(p_reason,''))) NOT BETWEEN 5 AND 500
     OR p_c4po_brief_json IS NULL
     OR octet_length(p_c4po_brief_json) > 100000
     OR p_c4po_brief_sha256 IS NULL
     OR p_c4po_brief_sha256 !~ '^[0-9a-f]{64}$' THEN
    RAISE EXCEPTION 'TAAP: proposal fields or C4PO brief are invalid';
  END IF;

  BEGIN
    v_brief := p_c4po_brief_json::jsonb;
  EXCEPTION WHEN others THEN
    RAISE EXCEPTION 'TAAP: C4PO brief must be valid JSON';
  END;

  v_content_sha256 := encode(
    extensions.digest(convert_to(trim(p_content),'UTF8'),'sha256'),'hex'
  );
  v_brief_sha256 := encode(
    extensions.digest(convert_to(p_c4po_brief_json,'UTF8'),'sha256'),'hex'
  );

  IF v_brief_sha256 IS DISTINCT FROM p_c4po_brief_sha256
     OR jsonb_typeof(v_brief) IS DISTINCT FROM 'object'
     OR v_brief->>'schema' IS DISTINCT FROM 'DINGOOS-C4PO-PROPOSAL-001'
     OR v_brief->>'origin' IS DISTINCT FROM 'ai_proposal'
     OR v_brief->>'status' IS DISTINCT FROM 'proposed'
     OR v_brief->>'owner_id' IS DISTINCT FROM p_owner_id::text
     OR v_brief->>'title' IS DISTINCT FROM trim(p_title)
     OR v_brief->>'contribution_type' IS DISTINCT FROM p_type
     OR v_brief->>'content_sha256' IS DISTINCT FROM v_content_sha256 THEN
    RAISE EXCEPTION 'TAAP: C4PO brief binding or digest is invalid';
  END IF;

  INSERT INTO public.cg_emergent_contributions(
    creator_id, title, contribution_type, status
  )
  VALUES (
    p_owner_id, trim(p_title), p_type, 'proposed'
  )
  RETURNING contribution_id INTO v_contribution_id;

  INSERT INTO public.cg_emergent_versions(
    contribution_id, version_number, contributor_id, content, change_note,
    provenance, content_sha256, c4po_brief_sha256, c4po_brief_json
  )
  VALUES (
    v_contribution_id, 1, p_owner_id, trim(p_content),
    'C4PO proposal; awaiting human development and review',
    'ai_proposal', v_content_sha256, p_c4po_brief_sha256, p_c4po_brief_json
  );

  PERFORM private.cg_append_audit(
    NULL,
    'ai_c4po',
    'C4PO_PROPOSAL_CREATED',
    'cg_emergent_contributions',
    v_contribution_id,
    trim(p_reason),
    jsonb_build_object(
      'owner_id', p_owner_id,
      'owner_role', v_owner_role::text,
      'status', 'proposed',
      'provenance', 'ai_proposal',
      'version', 1,
      'content_sha256', v_content_sha256,
      'c4po_brief_sha256', p_c4po_brief_sha256
    )
  );

  RETURN v_contribution_id;
END;
$function$;

REVOKE ALL ON FUNCTION public.cg_create_c4po_emergent_proposal(
  uuid,text,text,text,text,text,text
) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.cg_create_c4po_emergent_proposal(
  uuid,text,text,text,text,text,text
) TO service_role;

-- Remove the older ai_propose branch from the general TAAP state-transition RPC.
-- Human submissions and governed approve/verify/publish transitions remain unchanged.
CREATE OR REPLACE FUNCTION public.cg_taap_apply_action(
  p_actor_id uuid,
  p_action text,
  p_item_id uuid DEFAULT NULL::uuid,
  p_owner_id uuid DEFAULT NULL::uuid,
  p_title text DEFAULT NULL::text,
  p_body text DEFAULT NULL::text,
  p_classification public.cg_classification DEFAULT 'community'::public.cg_classification,
  p_is_orig_dingoos_principle boolean DEFAULT false,
  p_reason text DEFAULT NULL::text,
  p_mfa_verified boolean DEFAULT false
)
RETURNS uuid
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path TO ''
AS $function$
DECLARE
  v_role public.cg_role;
  v_item public.cg_knowledge_items%rowtype;
  v_id uuid;
  v_hash text;
BEGIN
  IF p_action IS NULL OR p_action NOT IN (
    'submit','approve','verify','publish','soft_delete','restore',
    'suspend_ai','resume_ai'
  ) THEN
    RAISE EXCEPTION 'TAAP: unsupported action; C4PO proposals use the service-only proposal RPC';
  END IF;

  IF nullif(trim(p_reason),'') IS NULL THEN
    RAISE EXCEPTION 'TAAP: an auditable reason is required';
  END IF;

  IF p_actor_id IS NULL THEN
    RAISE EXCEPTION 'TAAP: authenticated human actor required';
  END IF;

  SELECT p.role INTO v_role
    FROM public.cg_profiles p
   WHERE p.user_id = p_actor_id AND p.status = 'active';

  IF v_role IS NULL THEN
    RAISE EXCEPTION 'TAAP: active authorised profile required';
  END IF;

  IF v_role = 'admin' AND NOT coalesce(p_mfa_verified,false) THEN
    RAISE EXCEPTION 'TAAP: administrator MFA required';
  END IF;

  IF p_action IN ('suspend_ai','resume_ai') THEN
    IF v_role <> 'admin' THEN
      RAISE EXCEPTION 'TAAP: administrator required';
    END IF;
    UPDATE private.cg_governance_state
       SET ai_suspended = (p_action = 'suspend_ai'),
           suspension_reason = CASE
             WHEN p_action = 'suspend_ai' THEN p_reason
             ELSE 'AI resumed by authorised administrator'
           END,
           updated_by = p_actor_id,
           updated_at = now()
     WHERE id = 1;
    PERFORM private.cg_append_audit(
      p_actor_id,v_role::text,upper(p_action),
      'cg_governance_state',NULL,p_reason,'{}'::jsonb
    );
    RETURN NULL;
  END IF;

  IF p_action = 'submit' THEN
    IF v_role NOT IN ('admin','educator','participant') THEN
      RAISE EXCEPTION 'TAAP: human contributor role required';
    END IF;
    IF p_owner_id IS DISTINCT FROM p_actor_id THEN
      RAISE EXCEPTION 'TAAP: submissions must be owned by the submitting user';
    END IF;
    IF nullif(trim(p_title),'') IS NULL OR nullif(trim(p_body),'') IS NULL
       OR length(p_title) > 180 OR length(p_body) > 20000 THEN
      RAISE EXCEPTION 'TAAP: valid title and body required';
    END IF;
    IF coalesce(p_is_orig_dingoos_principle,false) AND v_role <> 'admin' THEN
      RAISE EXCEPTION 'TAAP: only an authorised administrator may classify an original principle';
    END IF;

    v_hash := encode(
      extensions.digest(convert_to(p_title || E'\n' || p_body,'UTF8'),'sha256'),'hex'
    );
    INSERT INTO public.cg_knowledge_items(
      owner_id,created_by,title,body,classification,origin,status,
      is_orig_dingoos_principle,content_sha256
    )
    VALUES(
      p_actor_id,p_actor_id,p_title,p_body,coalesce(p_classification,'community'),
      'human_original','submitted',coalesce(p_is_orig_dingoos_principle,false),v_hash
    )
    RETURNING item_id INTO v_id;

    INSERT INTO public.cg_knowledge_versions(
      item_id,version_num,title,body,origin,status,content_sha256,recorded_by
    )
    VALUES(v_id,1,p_title,p_body,'human_original','submitted',v_hash,p_actor_id);

    PERFORM private.cg_append_audit(
      p_actor_id,v_role::text,'KNOWLEDGE_SUBMITTED','cg_knowledge_items',v_id,
      p_reason,jsonb_build_object('classification',p_classification,'content_sha256',v_hash)
    );
    RETURN v_id;
  END IF;

  SELECT * INTO v_item
    FROM public.cg_knowledge_items k
   WHERE k.item_id = p_item_id
   FOR UPDATE;
  IF NOT FOUND THEN
    RAISE EXCEPTION 'TAAP: knowledge item not found';
  END IF;

  IF p_action = 'approve' THEN
    IF v_role NOT IN ('admin','educator') THEN
      RAISE EXCEPTION 'TAAP: educator or administrator approval required';
    END IF;
    IF v_item.status <> 'submitted' OR v_item.owner_id = p_actor_id THEN
      RAISE EXCEPTION 'TAAP: item must be submitted by another contributor';
    END IF;
    UPDATE public.cg_knowledge_items
       SET status='approved',
           approved_by=p_actor_id,
           origin=CASE
             WHEN origin='ai_proposal' THEN 'human_approved'::public.cg_provenance_origin
             ELSE origin
           END,
           version_num=version_num+1,
           updated_at=now()
     WHERE item_id=p_item_id
     RETURNING * INTO v_item;

  ELSIF p_action = 'verify' THEN
    IF v_role <> 'verifier_c5po' THEN
      RAISE EXCEPTION 'TAAP: independent C5PO verifier role required';
    END IF;
    IF v_item.status <> 'approved' OR v_item.approved_by = p_actor_id
       OR (v_item.created_by IS NOT NULL AND v_item.created_by = p_actor_id) THEN
      RAISE EXCEPTION 'TAAP: independent verification requires a separately approved item';
    END IF;
    UPDATE public.cg_knowledge_items
       SET status='verified', verified_by_c5po=p_actor_id,
           origin='c5po_verified', version_num=version_num+1, updated_at=now()
     WHERE item_id=p_item_id
     RETURNING * INTO v_item;

  ELSIF p_action = 'publish' THEN
    IF v_role NOT IN ('admin','educator') THEN
      RAISE EXCEPTION 'TAAP: educator or administrator publication required';
    END IF;
    IF v_item.status <> 'verified' THEN
      RAISE EXCEPTION 'TAAP: only independently verified items may be published';
    END IF;
    UPDATE public.cg_knowledge_items
       SET status='published', version_num=version_num+1, updated_at=now()
     WHERE item_id=p_item_id
     RETURNING * INTO v_item;

  ELSIF p_action = 'soft_delete' THEN
    IF v_role <> 'admin' AND v_item.owner_id <> p_actor_id THEN
      RAISE EXCEPTION 'TAAP: owner or administrator required';
    END IF;
    IF v_item.deleted_at IS NOT NULL THEN
      RAISE EXCEPTION 'TAAP: item already deleted';
    END IF;
    UPDATE public.cg_knowledge_items
       SET deleted_at=now(), version_num=version_num+1, updated_at=now()
     WHERE item_id=p_item_id
     RETURNING * INTO v_item;

  ELSIF p_action = 'restore' THEN
    IF v_role <> 'admin' AND v_item.owner_id <> p_actor_id THEN
      RAISE EXCEPTION 'TAAP: owner or administrator required';
    END IF;
    IF v_item.deleted_at IS NULL THEN
      RAISE EXCEPTION 'TAAP: item is not deleted';
    END IF;
    UPDATE public.cg_knowledge_items
       SET deleted_at=NULL, version_num=version_num+1, updated_at=now()
     WHERE item_id=p_item_id
     RETURNING * INTO v_item;
  END IF;

  INSERT INTO public.cg_knowledge_versions(
    item_id,version_num,title,body,origin,status,content_sha256,recorded_by
  )
  VALUES(
    v_item.item_id,v_item.version_num,v_item.title,v_item.body,v_item.origin,
    v_item.status,v_item.content_sha256,p_actor_id
  );

  PERFORM private.cg_append_audit(
    p_actor_id,v_role::text,upper(p_action),'cg_knowledge_items',p_item_id,p_reason,
    jsonb_build_object(
      'version_num',v_item.version_num,'origin',v_item.origin,'status',v_item.status
    )
  );
  RETURN p_item_id;
END;
$function$;

COMMENT ON FUNCTION public.cg_create_c4po_emergent_proposal(
  uuid,text,text,text,text,text,text
) IS
'C4PO service-only ingress. Creates an ai_proposal-provenance CommonGround contribution in proposed state; never writes the canonical Knowledge Snowflake.';
