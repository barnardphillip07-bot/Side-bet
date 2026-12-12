"""One-shot Supabase assurance outbox worker.

The worker uses the existing Knowledge Snowflake object-store implementation.
It never stores canonical content in Supabase after a successful Snowflake
write. Run only in a trusted environment that mounts the authoritative store.
"""
from __future__ import annotations

import hashlib
import importlib
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import quote

from services.assurance.snowflake_assurance_writer import (
    AssurancePayloadError,
    write_assurance_run,
)


class SupabaseRPCError(RuntimeError):
    def __init__(self, status: int, message: str = ""):
        super().__init__(f"Supabase RPC failed (HTTP {status})")
        self.status = status
        self.message = message[:300]


class SupabaseRPCClient:
    """Minimal server-side PostgREST RPC client; never logs API credentials."""

    def __init__(self, url: str, api_key: str, timeout: int = 20):
        if not url.startswith("https://") or not api_key:
            raise ValueError("HTTPS Supabase URL and server API key are required")
        self.url = url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

    def call(self, function_name: str, payload: dict[str, Any]) -> Any:
        endpoint = f"{self.url}/rest/v1/rpc/{quote(function_name, safe='')}"
        request = urllib.request.Request(
            endpoint,
            data=json.dumps(payload, separators=(",", ":"), allow_nan=False).encode("utf-8"),
            headers={
                "apikey": self.api_key,
                **({"Authorization": "Bearer " + self.api_key} if self.api_key.count(".") == 2 else {}),
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = response.read()
        except urllib.error.HTTPError as exc:
            # Do not include the response body: it may contain source data.
            raise SupabaseRPCError(exc.code) from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise SupabaseRPCError(503) from exc
        try:
            return json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SupabaseRPCError(502, "invalid JSON response") from exc

    def claim_next(self, worker_id: str, lease_seconds: int = 120) -> dict[str, Any] | None:
        result = self.call(
            "cg_assurance_claim_next",
            {"p_worker_id": worker_id, "p_lease_seconds": lease_seconds},
        )
        if result is None:
            return None
        if not isinstance(result, dict):
            raise SupabaseRPCError(502, "invalid claim response")
        return result

    def complete(self, run_id: str, lease_token: str, receipt) -> Any:
        return self.call(
            "cg_assurance_complete",
            {
                "p_run_id": run_id,
                "p_lease_token": lease_token,
                "p_canonical_object_id": receipt.object_id,
                "p_canonical_version": receipt.version,
                "p_canonical_content_sha256": receipt.content_sha256,
            },
        )

    def fail(self, run_id: str, lease_token: str, error_code: str, retryable: bool) -> Any:
        return self.call(
            "cg_assurance_fail",
            {
                "p_run_id": run_id,
                "p_lease_token": lease_token,
                "p_error_code": error_code,
                "p_retryable": retryable,
            },
        )


class AssuranceOutboxWorker:
    def __init__(self, rpc: SupabaseRPCClient, store, *, project_id: str, principal: str, worker_id: str):
        self.rpc = rpc
        self.store = store
        self.project_id = project_id
        self.principal = principal
        self.worker_id = worker_id

    def process_one(self) -> dict[str, Any]:
        job = self.rpc.claim_next(self.worker_id)
        if job is None:
            return {"status": "idle"}

        run_id = str(job.get("run_id", ""))
        lease_token = str(job.get("lease_token", ""))
        if not run_id or not lease_token:
            raise SupabaseRPCError(502, "claim missing lease identity")

        try:
            policy_enforcer = getattr(self.store, "policy_enforcer", None)
            if not callable(policy_enforcer):
                self.rpc.fail(run_id, lease_token, "configuration_missing", retryable=False)
                return {"status": "blocked", "run_id": run_id, "error_code": "configuration_missing"}
            receipt = write_assurance_run(
                self.store,
                job,
                supabase_project_id=self.project_id,
                principal=self.principal,
                policy_enforcer=policy_enforcer,
            )
            self.rpc.complete(run_id, lease_token, receipt)
            return {
                "status": "canonical_written_proposed",
                "run_id": run_id,
                "canonical_object_id": receipt.object_id,
                "canonical_version": receipt.version,
                "content_sha256": receipt.content_sha256,
                "created": receipt.created,
            }
        except AssurancePayloadError as exc:
            self.rpc.fail(run_id, lease_token, exc.code, retryable=False)
            return {"status": "blocked", "run_id": run_id, "error_code": exc.code}
        except Exception:
            # A write may have succeeded before an RPC/ack failure. The stable
            # ASR-<run_id> object ID makes the next attempt an idempotent read-back.
            self.rpc.fail(run_id, lease_token, "writer_error", retryable=True)
            return {"status": "retryable", "run_id": run_id, "error_code": "writer_error"}


def _integrity_passed(value: Any) -> bool:
    if isinstance(value, dict):
        return value.get("passed") is True or value.get("valid") is True
    return False


def _load_existing_canonical_store(factory_spec: str, db_path_value: str, principal: str):
    """Bind an already-existing canonical DB through an injected store factory; never create one here."""
    if ":" not in factory_spec:
        raise RuntimeError("configuration_missing")
    db_path = Path(db_path_value).resolve()
    if not db_path.is_file():
        raise RuntimeError("snowflake_source_missing")
    module_name, factory_name = factory_spec.rsplit(":", 1)
    module = importlib.import_module(module_name)
    factory = getattr(module, factory_name, None)
    if not callable(factory):
        raise RuntimeError("configuration_missing")
    store = factory(db_path)
    if store is None:
        raise RuntimeError("configuration_missing")

    store_db_path = Path(getattr(store, "db_path", "")).resolve()
    blob_root = Path(getattr(store, "blobs", ""))
    if store_db_path != db_path or not db_path.is_file() or not blob_root.is_dir():
        raise RuntimeError("snowflake_source_missing")
    if not callable(getattr(store, "policy_enforcer", None)):
        raise RuntimeError("configuration_missing")

    # Pin the recovered public object-store API; do not silently bind a different store implementation.
    object_store_module = importlib.import_module("dingoos_ai_math.object_store")
    models_module = importlib.import_module("dingoos_ai_math.models")
    expected = {
        Path(object_store_module.__file__).resolve(): "ca3bb07ff1cda9ca0e96b065e1e8b6b1935e7d5c630a4355c965da2d8d6922d8",
        Path(models_module.__file__).resolve(): "ce0a9df7952fa55681633f1f3480684de1e8be9d21856f82bf885f375aa3a157",
    }
    for source_path, expected_hash in expected.items():
        if not source_path.is_file() or hashlib.sha256(source_path.read_bytes()).hexdigest() != expected_hash:
            raise RuntimeError("snowflake_source_missing")

    if not _integrity_passed(store.verify_audit_chain()):
        raise RuntimeError("dependency_unavailable")
    if not _integrity_passed(store.dependency_integrity_report()):
        raise RuntimeError("dependency_unavailable")
    if not store.list_objects(principal=principal):
        raise RuntimeError("dependency_unavailable")
    return store


def main() -> int:
    required = (
        "SUPABASE_URL",
        "SUPABASE_SERVICE_ROLE_KEY",
        "SUPABASE_PROJECT_ID",
        "DINGOOS_KNOWLEDGE_SNOWFLAKE_STORE_FACTORY",
        "DINGOOS_KNOWLEDGE_SNOWFLAKE_DB",
    )
    missing = [name for name in required if not os.environ.get(name)]
    if missing:
        print(json.dumps({"status": "blocked", "error_code": "configuration_missing", "missing": missing}))
        return 2

    principal = os.environ.get("DINGOOS_KNOWLEDGE_SNOWFLAKE_PRINCIPAL", "dingoos-assurance-outbox-worker")
    try:
        store = _load_existing_canonical_store(os.environ["DINGOOS_KNOWLEDGE_SNOWFLAKE_STORE_FACTORY"], os.environ["DINGOOS_KNOWLEDGE_SNOWFLAKE_DB"], principal)
    except Exception as exc:
        code = str(exc) if str(exc) in {
            "configuration_missing", "snowflake_source_missing", "dependency_unavailable"
        } else "configuration_missing"
        print(json.dumps({"status": "blocked", "error_code": code}))
        return 2

    rpc = SupabaseRPCClient(
        os.environ["SUPABASE_URL"],
        os.environ["SUPABASE_SERVICE_ROLE_KEY"],
    )
    worker = AssuranceOutboxWorker(
        rpc,
        store,
        project_id=os.environ["SUPABASE_PROJECT_ID"],
        principal=principal,
        worker_id=os.environ.get("ASSURANCE_WORKER_ID", "assurance-outbox-worker"),
    )
    result = worker.process_one()
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] in {"idle", "canonical_written_proposed", "blocked", "retryable"} else 1

if __name__ == "__main__":
    raise SystemExit(main())
