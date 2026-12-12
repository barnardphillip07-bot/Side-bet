"""Append-once persistence of Supabase assurance envelopes to Knowledge Snowflake.
Supabase is a temporary delivery outbox only. The exact staged bytes are written
as a PROPOSED object; this module never verifies external references or authorises release.
"""
from __future__ import annotations
import hashlib, json, re, uuid
from dataclasses import dataclass
from typing import Any, Mapping, Protocol, Sequence
_SHA256=re.compile(r"^[0-9a-f]{64}$")
_CRITERIA={"g1_orphan_identity_and_digest_unchanged","g1_canonical_rows_and_audit_prefix_unchanged","g1_exactly_one_successful_read_event","discovery_exact_pointer_and_payload_hash","discovery_deterministic_replay","writer_unauthorised_and_consent_negative_controls","study_buddy_no_mastery_overclaim","c4po_c5po_independent_boundary","taap_private_access_negative_controls","synthetic_invitation_journey","clean_ci_archive_backed_replay","human_release_approval"}
_EVIDENCE_CLASSES={"TEST_EVIDENCE","IMPLEMENTATION_ARTIFACT","OBSERVED","REPRODUCED","INDEPENDENT_VERIFICATION","OWNER_DECISION"}
class AssurancePayloadError(ValueError):
    def __init__(self,message:str,code:str="unsupported_report_schema"):
        super().__init__(message); self.code=code; self.retryable=False
class SnowflakeWriteAPI(Protocol):
    policy_enforcer: Any
    def metadata(self,object_id:str,version:int|None=None,*,principal:str="local-system")->Any: ...
    def get(self,object_id:str,version:int|None=None,*,principal:str="local-system")->bytes: ...
    def put(self,data:bytes,*,kind:str,classification:str="DERIVED",object_id:str|None=None,media_type:str="application/octet-stream",provenance:dict[str,Any]|None=None,dependencies:Sequence[dict[str,Any]|str]=(),protected:bool=False,principal:str="local-system")->Any: ...
@dataclass(frozen=True)
class AssuranceWriteReceipt:
    object_id:str
    version:int
    content_sha256:str
    classification:str
    created:bool
def _canonical_json(value:Any)->str:
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False)
def _sha256(data:bytes)->str:return hashlib.sha256(data).hexdigest()
def _required_uuid(value:Any,field:str)->str:
    if not isinstance(value,str):raise AssurancePayloadError(f"{field} must be a UUID")
    try:return str(uuid.UUID(value))
    except (ValueError,TypeError,AttributeError) as exc:raise AssurancePayloadError(f"{field} must be a UUID") from exc
def _validate_report(run:Mapping[str,Any]):
    run_id=_required_uuid(run.get("run_id"),"run_id"); actor_id=_required_uuid(run.get("actor_id"),"actor_id")
    actor_role=run.get("actor_role")
    if actor_role not in {"admin","educator"}:raise AssurancePayloadError("actor_role must be admin or educator")
    report_text=run.get("report_text"); supplied_hash=run.get("report_sha256")
    if not isinstance(report_text,str) or len(report_text.encode("utf-8"))>524288:raise AssurancePayloadError("exact staged report bytes are missing or exceed the outbox limit")
    report_bytes=report_text.encode("utf-8")
    if not isinstance(supplied_hash,str) or not _SHA256.fullmatch(supplied_hash) or _sha256(report_bytes)!=supplied_hash:raise AssurancePayloadError("SHA-256 does not match the exact staged report bytes","payload_hash_mismatch")
    try:report=json.loads(report_text)
    except (json.JSONDecodeError,UnicodeError) as exc:raise AssurancePayloadError("staged assurance report is not valid JSON") from exc
    if not isinstance(report,dict):raise AssurancePayloadError("staged assurance report must be a JSON object")
    protocol=run.get("protocol",report.get("protocol")); evaluator=run.get("evaluator_version",report.get("evaluator_version"))
    evaluation=run.get("evaluation_status",report.get("evaluation_status")); evidence=run.get("evidence_status",report.get("evidence_status"))
    release=run.get("release_approval",report.get("release_approval"))
    if protocol!="DINGOOS-FALSIFICATION-001":raise AssurancePayloadError("unsupported assurance protocol")
    if evaluator!="0.2.0":raise AssurancePayloadError("unsupported assurance evaluator version")
    if evaluation not in {"PASS","FAIL","BLOCKED"}:raise AssurancePayloadError("invalid evaluation status")
    if evidence!="UNVERIFIED" or release is not False:raise AssurancePayloadError("unsupported evidence promotion")
    required={"schema":"DINGOOS-ASSURANCE-RUN-001","protocol":protocol,"evaluator_version":evaluator,"evaluation_status":evaluation,"evidence_status":"UNVERIFIED","evidence_origin":"OPERATOR_SUPPLIED","source_refs_status":"DECLARED_NOT_AUTHENTICATED","release_approval":False}
    for key,expected in required.items():
        if report.get(key)!=expected:raise AssurancePayloadError(f"report {key} does not match the outbox contract")
    if report.get("schema_status","PROPOSED_UNADOPTED")!="PROPOSED_UNADOPTED":raise AssurancePayloadError("unadopted assurance schema cannot be promoted")
    if report.get("canonical_evidence_mapping","UNRETRIEVED")!="UNRETRIEVED":raise AssurancePayloadError("canonical evidence mapping cannot be invented")
    actor=report.get("actor")
    if not isinstance(actor,dict) or actor.get("id")!=actor_id or actor.get("role")!=actor_role:raise AssurancePayloadError("report actor does not match the authenticated outbox actor")
    criteria=report.get("criteria")
    if not isinstance(criteria,list) or len(criteria)!=len(_CRITERIA):raise AssurancePayloadError("report must contain the complete assurance criterion set")
    seen=set()
    for item in criteria:
        if not isinstance(item,dict):raise AssurancePayloadError("criterion entries must be JSON objects")
        cid=item.get("id")
        if cid not in _CRITERIA or cid in seen:raise AssurancePayloadError("criterion IDs must be known and unique")
        seen.add(cid)
        if item.get("status") not in {"PASS","FAIL","BLOCKED"}:raise AssurancePayloadError("criterion status is invalid")
    if seen!=_CRITERIA:raise AssurancePayloadError("report is missing an assurance criterion")
    if next(x for x in criteria if x["id"]=="human_release_approval").get("status")!="BLOCKED":raise AssurancePayloadError("human release approval must remain BLOCKED")
    metrics=report.get("metrics"); refs=report.get("source_refs")
    if not isinstance(metrics,dict) or not isinstance(refs,list) or len(refs)>200:raise AssurancePayloadError("metrics must be an object and source_refs an array of at most 200 items")
    counts={}
    for ref in refs:
        if not isinstance(ref,dict):raise AssurancePayloadError("each source reference must be an object")
        cid=ref.get("criterion_id")
        if cid not in _CRITERIA:raise AssurancePayloadError("source reference has an unknown criterion ID")
        if not isinstance(ref.get("source_ref"),str) or not 1<=len(ref["source_ref"])<=2048:raise AssurancePayloadError("source reference must contain 1..2048 characters")
        if not isinstance(ref.get("captured_at"),str) or not ref["captured_at"].strip():raise AssurancePayloadError("source reference captured_at is required")
        if not isinstance(ref.get("artifact_sha256"),str) or not _SHA256.fullmatch(ref["artifact_sha256"]):raise AssurancePayloadError("source reference requires a lowercase SHA-256 digest")
        if ref.get("evidence_class") not in _EVIDENCE_CLASSES:raise AssurancePayloadError("source reference evidence_class is unsupported")
        counts[cid]=counts.get(cid,0)+1
    if set(metrics)-_CRITERIA:
        raise AssurancePayloadError("metrics contain an unknown criterion ID")
    expected_statuses={}
    for cid in _CRITERIA:
        raw=metrics.get(cid)
        ratio=None
        status="BLOCKED"
        if raw is not None:
            if isinstance(raw,dict):
                if set(raw)!={"passed","total"} or type(raw.get("passed")) is not int or type(raw.get("total")) is not int or raw["total"]<=0 or raw["passed"]<0 or raw["passed"]>raw["total"]:
                    status="FAIL"
                else:
                    ratio=raw["passed"]/raw["total"]
            elif isinstance(raw,(int,float)) and not isinstance(raw,bool):
                ratio=float(raw)
            else:
                status="FAIL"
            if ratio is not None:
                if ratio<0 or ratio>1:status="FAIL"
                elif cid=="human_release_approval":status="BLOCKED"
                elif ratio<1:status="FAIL"
                elif counts.get(cid,0)==0:status="BLOCKED"
                else:status="PASS"
        expected_statuses[cid]=(status,ratio)
    for item in criteria:
        cid=item["id"]
        if item.get("source_refs_count")!=counts.get(cid,0):
            raise AssurancePayloadError("criterion evidence-reference count does not match exact report references")
        expected_status,expected_ratio=expected_statuses[cid]
        if item.get("status")!=expected_status:
            raise AssurancePayloadError("criterion status does not match its metric and evidence references")
        actual_ratio=item.get("ratio")
        if expected_ratio is None:
            if actual_ratio is not None:raise AssurancePayloadError("criterion ratio does not match its supplied metric")
        elif not isinstance(actual_ratio,(int,float)) or isinstance(actual_ratio,bool) or abs(float(actual_ratio)-expected_ratio)>1e-12:
            raise AssurancePayloadError("criterion ratio does not match its supplied metric")
    overall="FAIL" if any(x[0]=="FAIL" for x in expected_statuses.values()) else ("BLOCKED" if any(x[0]=="BLOCKED" for x in expected_statuses.values()) else "PASS")
    if report.get("evaluation_status")!=overall:
        raise AssurancePayloadError("overall evaluation status does not match the criterion metrics")
    return run_id,report_bytes,report,actor_id,actor_role
def write_assurance_run(store:SnowflakeWriteAPI,run:Mapping[str,Any],*,supabase_project_id:str,principal:str)->AssuranceWriteReceipt:
    if not isinstance(supabase_project_id,str) or not supabase_project_id.strip():raise AssurancePayloadError("Supabase project ID is required","configuration_missing")
    if not isinstance(principal,str) or not principal.strip():raise AssurancePayloadError("trusted worker principal is required","configuration_missing")
    run_id,report_bytes,report,actor_id,actor_role=_validate_report(run)
    digest=_sha256(report_bytes); object_id=f"ASR-{run_id}"
    provenance={"origin":"DINGOOS_SUPABASE_ASSURANCE_OUTBOX","source_system":"Supabase assurance outbox","supabase_project_id":supabase_project_id,"run_id":run_id,"actor_id":actor_id,"actor_role":actor_role,"protocol":"DINGOOS-FALSIFICATION-001","evaluator_version":"0.2.0","evaluation_status":report["evaluation_status"],"evidence_status":"UNVERIFIED","evidence_origin":"OPERATOR_SUPPLIED","source_refs_status":"DECLARED_NOT_AUTHENTICATED","report_sha256":digest,"independent_verification":"NOT_RUN","release_approval":False,"publication_status":"PROPOSED_NOT_PUBLISHED","canonical_authority":"KNOWLEDGE_SNOWFLAKE","source_refs_are_authenticated":False}
    provenance_json=_canonical_json(provenance); dependencies=[]
    policy=getattr(store,"policy_enforcer",None)
    if not callable(policy):raise AssurancePayloadError("trusted Knowledge Snowflake policy enforcer is unavailable","configuration_missing")
    policy_meta={"object_id":object_id,"kind":"DINGOOS_ASSURANCE_RUN","classification":"PROPOSED","protected":False,"supabase_project_id":supabase_project_id,"report_sha256":digest}
    try:allowed=policy(principal,"write",policy_meta)
    except Exception as exc:raise AssurancePayloadError("trusted Knowledge Snowflake policy check failed","configuration_missing") from exc
    if allowed is not True:raise AssurancePayloadError("trusted Knowledge Snowflake policy denied assurance write","configuration_missing")
    existing=store.metadata(object_id,principal=principal); created=False
    if existing is None:
        receipt=store.put(report_bytes,kind="DINGOOS_ASSURANCE_RUN",classification="PROPOSED",object_id=object_id,media_type="application/json",provenance=provenance,dependencies=dependencies,protected=False,principal=principal)
        if getattr(receipt,"object_id",None)!=object_id:raise AssurancePayloadError("canonical object ID returned by Snowflake does not match the staged run","canonical_receipt_mismatch")
        version=getattr(receipt,"version",None); created=True
    else:
        version=existing.get("version")
        if existing.get("kind")!="DINGOOS_ASSURANCE_RUN" or existing.get("classification")!="PROPOSED" or existing.get("protected") not in (0,False) or existing.get("plaintext_sha256")!=digest or existing.get("provenance_json")!=provenance_json or existing.get("dependencies_json")!="[]":
            raise AssurancePayloadError("immutable assurance object ID already exists with different content or provenance")
    if not isinstance(version,int) or isinstance(version,bool) or version<1:raise AssurancePayloadError("canonical Snowflake version is invalid","canonical_receipt_mismatch")
    meta=store.metadata(object_id,version,principal=principal)
    if meta is None or meta.get("plaintext_sha256")!=digest:raise AssurancePayloadError("canonical Snowflake metadata does not verify the exact staged report","canonical_receipt_mismatch")
    actual=store.get(object_id,version,principal=principal)
    if not isinstance(actual,(bytes,bytearray)) or bytes(actual)!=report_bytes or _sha256(bytes(actual))!=digest:raise AssurancePayloadError("canonical Snowflake read-back does not match exact staged report bytes","canonical_receipt_mismatch")
    return AssuranceWriteReceipt(object_id,version,digest,"PROPOSED",created)
