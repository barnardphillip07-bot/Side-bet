"""Lease-based Supabase assurance outbox worker. Server-side only."""
from __future__ import annotations
from pathlib import Path
from typing import Any, Mapping
from .snowflake_assurance_writer import AssurancePayloadError, write_assurance_run
class SupabaseAssuranceRPC:
    """Adapter for the existing cg_assurance_* RPC contract; inject a service-role client."""
    def __init__(self,client:Any):self.client=client
    def _call(self,name:str,params:dict[str,Any]|None=None):
        response=self.client.rpc(name,params or {}).execute()
        error=getattr(response,"error",None)
        if error:raise RuntimeError(f"Supabase assurance RPC {name} failed") from error
        return getattr(response,"data",None)
    def claim_next(self,worker_id:str,lease_seconds:int=120):
        data=self._call("cg_assurance_claim_next",{"p_worker_id":worker_id,"p_lease_seconds":lease_seconds})
        if data is None:return None
        if not isinstance(data,dict):raise RuntimeError("Supabase assurance claim returned an invalid payload")
        return data
    def complete(self,run_id:str,lease_token:str,receipt:Mapping[str,Any]):
        return self._call("cg_assurance_complete",{"p_run_id":run_id,"p_lease_token":lease_token,"p_canonical_object_id":receipt["object_id"],"p_canonical_version":receipt["version"],"p_canonical_content_sha256":receipt["content_sha256"]})
    def fail(self,run_id:str,lease_token:str,error_code:str,retryable:bool):
        return self._call("cg_assurance_fail",{"p_run_id":run_id,"p_lease_token":lease_token,"p_error_code":error_code,"p_retryable":retryable})
class AssuranceOutboxWorker:
    def __init__(self,rpc:Any,store:Any,*,project_id:str,principal:str,worker_id:str,lease_seconds:int=120):
        if not isinstance(worker_id,str) or not worker_id.strip() or len(worker_id)>100:raise ValueError("worker_id must contain 1..100 characters")
        if not isinstance(lease_seconds,int) or isinstance(lease_seconds,bool) or not 30<=lease_seconds<=900:raise ValueError("lease_seconds must be between 30 and 900")
        self.rpc=rpc;self.store=store;self.project_id=project_id;self.principal=principal;self.worker_id=worker_id;self.lease_seconds=lease_seconds
    @staticmethod
    def _failure(exc:Exception):
        if isinstance(exc,AssurancePayloadError):return exc.code,exc.retryable
        if isinstance(exc,(ConnectionError,TimeoutError)):return "snowflake_unavailable",True
        if isinstance(exc,(FileNotFoundError,ImportError,ModuleNotFoundError)):return "snowflake_source_missing",False
        return "writer_error",True
    def process_one(self):
        job=self.rpc.claim_next(self.worker_id,lease_seconds=self.lease_seconds)
        if job is None:return {"status":"idle"}
        if not isinstance(job,Mapping):return {"status":"claim_invalid"}
        run_id=str(job.get("run_id",""));token=str(job.get("lease_token",""))
        if not run_id or not token:return {"status":"claim_invalid"}
        try:
            receipt=write_assurance_run(self.store,job,supabase_project_id=self.project_id,principal=self.principal)
            payload={"object_id":receipt.object_id,"version":receipt.version,"content_sha256":receipt.content_sha256,"classification":receipt.classification}
            ack=self.rpc.complete(run_id,token,payload)
            return {"status":"canonical_written_proposed","canonical_object_id":receipt.object_id,"canonical_version":receipt.version,"canonical_content_sha256":receipt.content_sha256,"created":receipt.created,"acknowledgement":ack}
        except Exception as exc:
            code,retryable=self._failure(exc)
            try:failure=self.rpc.fail(run_id,token,code,retryable)
            except Exception:return {"status":"acknowledgement_uncertain","error_code":code}
            return {"status":"retryable" if retryable else "blocked","error_code":code,"failure_acknowledgement":failure}


def build_worker_with_existing_store(
    supabase_client: Any,
    *,
    store_root: str | Path,
    project_id: str,
    principal: str,
    worker_id: str,
    lease_seconds: int = 120,
) -> AssuranceOutboxWorker:
    """Bind only to the existing Knowledge Snowflake v0.11.0 store.

    Refuses to create a database or substitute an empty store. The supplied
    directory must already contain the canonical active store database. The
    immutable recovered source archive must be retained separately.
    """
    root = Path(store_root).expanduser().resolve()
    if not root.is_dir() or not (root / "snowflake.sqlite3").is_file():
        raise FileNotFoundError(
            "Existing Knowledge Snowflake store root with snowflake.sqlite3 is required; "
            "the assurance worker will not create or initialise a replacement store"
        )
    try:
        from services.encyclopaedia.snowflake_store_runtime import ClosingKnowledgeObjectStore
        store = ClosingKnowledgeObjectStore(root)
    except Exception as exc:
        raise RuntimeError(
            "Recovered Knowledge Snowflake v0.11.0 source package/runtime is unavailable"
        ) from exc
    if not callable(getattr(store, "policy_enforcer", None)):
        raise RuntimeError("Canonical Knowledge Snowflake policy enforcer is unavailable")
    return AssuranceOutboxWorker(
        SupabaseAssuranceRPC(supabase_client), store, project_id=project_id,
        principal=principal, worker_id=worker_id, lease_seconds=lease_seconds,
    )
