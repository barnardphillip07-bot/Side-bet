"""Read-only adapter for the formal SysML v2 API 1.0 REST/JSON surface.

This adapter reads projects, branches, commits and model elements. It never
creates, updates, deletes, publishes or executes SysML models. The host must
supply a trusted HTTPS API endpoint and keep bearer credentials outside model
content and user-controlled input.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
import uuid

from .telemetry import attach_execution_context, start_operation

ADAPTER_VERSION = "0.1.0"
SYSML_API_VERSION = "1.0.0"
_ALLOWED_CONTENT_TYPES = {"application/json", "application/ld+json"}


class SysMLV2ApiError(ValueError):
    """The configured SysML v2 API request or response is invalid."""


@dataclass(frozen=True, slots=True)
class SysMLCollection:
    """One exact response page from a SysML v2 API collection endpoint."""

    endpoint: str
    items: tuple[dict[str, Any], ...]
    response_sha256: str
    content_type: str
    page_size: int
    page_after: str | None
    last_page: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "endpoint": self.endpoint,
            "items": [dict(item) for item in self.items],
            "response_sha256": self.response_sha256,
            "content_type": self.content_type,
            "page_size": self.page_size,
            "page_after": self.page_after,
            "last_page": self.last_page,
            "sysml_api_version": SYSML_API_VERSION,
            "adapter_version": ADAPTER_VERSION,
        }


class _NoRedirectHandler(HTTPRedirectHandler):
    """Refuse redirects so credentials and requests cannot leave the trusted host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _uuid(value: str, field: str) -> str:
    if not isinstance(value, str):
        raise SysMLV2ApiError(f"{field} must be a UUID string")
    try:
        return str(uuid.UUID(value))
    except (ValueError, TypeError, AttributeError) as exc:
        raise SysMLV2ApiError(f"{field} must be a UUID string") from exc


def _page_parameters(page_size: int, page_after: str | None) -> dict[str, str | int]:
    if isinstance(page_size, bool) or not isinstance(page_size, int) or not 1 <= page_size <= 1000:
        raise SysMLV2ApiError("page_size must be an integer in [1, 1000]")
    params: dict[str, str | int] = {"page[size]": page_size}
    if page_after is not None:
        if not isinstance(page_after, str) or not page_after or len(page_after) > 512:
            raise SysMLV2ApiError("page_after must be a non-empty cursor of at most 512 characters")
        if any(ord(char) < 32 for char in page_after):
            raise SysMLV2ApiError("page_after must not contain control characters")
        params["page[after]"] = page_after
    return params


class SysMLV2ReadOnlyClient:
    """Small, read-only client for SysML v2 API 1.0 collection resources.

    HTTPS is required. HTTP is permitted only for loopback test servers when
    allow_http_localhost=True. A redirect is rejected. Only fixed GET routes are
    exposed; callers cannot supply arbitrary URL paths or HTTP methods.
    """

    def __init__(
        self,
        base_url: str,
        *,
        bearer_token: str | None = None,
        timeout_seconds: float = 10.0,
        max_response_bytes: int = 4 * 1024 * 1024,
        allow_http_localhost: bool = False,
        opener=None,
    ) -> None:
        if not isinstance(base_url, str) or not base_url.strip() or len(base_url) > 2048:
            raise SysMLV2ApiError("base_url must be a non-empty URL")
        parsed = urlsplit(base_url.strip())
        if parsed.username is not None or parsed.password is not None:
            raise SysMLV2ApiError("credentials must not be embedded in base_url")
        if parsed.query or parsed.fragment:
            raise SysMLV2ApiError("base_url must not contain a query or fragment")
        if not parsed.hostname:
            raise SysMLV2ApiError("base_url must include a hostname")
        host = parsed.hostname.lower()
        is_loopback = host in {"localhost", "127.0.0.1", "::1"}
        if parsed.scheme != "https" and not (
            parsed.scheme == "http" and is_loopback and allow_http_localhost
        ):
            raise SysMLV2ApiError("SysML v2 API connections require HTTPS")
        if parsed.port is not None and not 1 <= parsed.port <= 65535:
            raise SysMLV2ApiError("base_url has an invalid port")
        if any(part == ".." for part in parsed.path.split("/")):
            raise SysMLV2ApiError("base_url path traversal is not allowed")
        if isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float)) or not 0.1 <= timeout_seconds <= 120:
            raise SysMLV2ApiError("timeout_seconds must be in [0.1, 120]")
        if isinstance(max_response_bytes, bool) or not isinstance(max_response_bytes, int) or not 1 <= max_response_bytes <= 64 * 1024 * 1024:
            raise SysMLV2ApiError("max_response_bytes must be in [1, 67108864]")
        if bearer_token is not None and (
            not isinstance(bearer_token, str)
            or not bearer_token
            or len(bearer_token) > 8192
            or any(ord(char) < 33 or ord(char) > 126 for char in bearer_token)
        ):
            raise SysMLV2ApiError("bearer_token contains invalid header characters")

        self._base_url = base_url.strip().rstrip("/")
        self._base = urlsplit(self._base_url)
        self._bearer_token = bearer_token
        self._timeout = float(timeout_seconds)
        self._max_response_bytes = max_response_bytes
        self._opener = opener or build_opener(_NoRedirectHandler())

    def _build_url(self, route: str, params: Mapping[str, str | int] | None = None) -> str:
        if not route or route.startswith("/") or "://" in route or ".." in route.split("/"):
            raise SysMLV2ApiError("invalid fixed API route")
        url = self._base_url + "/" + route
        if params:
            url += "?" + urlencode(params)
        parsed = urlsplit(url)
        if (
            parsed.scheme != self._base.scheme
            or parsed.hostname != self._base.hostname
            or parsed.port != self._base.port
        ):
            raise SysMLV2ApiError("request URL escaped the configured API origin")
        return url

    def _get_json(self, route: str, params: Mapping[str, str | int] | None = None) -> tuple[Any, bytes, str, str]:
        url = self._build_url(route, params)
        headers = {
            "Accept": "application/json, application/ld+json",
            "User-Agent": f"dingoos-sysmlv2-readonly/{ADAPTER_VERSION}",
        }
        if self._bearer_token:
            headers["Authorization"] = "Bearer " + self._bearer_token
        request = Request(url, headers=headers, method="GET")

        try:
            response = self._opener.open(request, timeout=self._timeout)
        except HTTPError as exc:
            if 300 <= exc.code < 400:
                raise SysMLV2ApiError("redirects from the configured SysML API host are refused") from exc
            raise SysMLV2ApiError(f"SysML v2 API returned HTTP {exc.code}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise SysMLV2ApiError(f"SysML v2 API request failed: {type(exc).__name__}") from exc

        try:
            status = response.getcode()
            if status != 200:
                if status is not None and 300 <= status < 400:
                    raise SysMLV2ApiError("redirects from the configured SysML API host are refused")
                raise SysMLV2ApiError(f"SysML v2 API returned HTTP {status}")
            header_value = response.headers.get("Content-Type", "")
            content_type = header_value.split(";", 1)[0].strip().lower()
            if content_type not in _ALLOWED_CONTENT_TYPES:
                raise SysMLV2ApiError("SysML v2 API response must use application/json or application/ld+json")
            raw = response.read(self._max_response_bytes + 1)
            if len(raw) > self._max_response_bytes:
                raise SysMLV2ApiError("SysML v2 API response exceeds the configured size limit")
        finally:
            close = getattr(response, "close", None)
            if callable(close):
                close()

        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SysMLV2ApiError("SysML v2 API response is not valid UTF-8 JSON") from exc
        digest = hashlib.sha256(raw).hexdigest()
        return payload, raw, content_type, digest

    def _collection(
        self,
        route: str,
        *,
        operation: str,
        page_size: int,
        page_after: str | None = None,
    ) -> SysMLCollection:
        params = _page_parameters(page_size, page_after)
        with start_operation(
            "dingoos.toolchain.sysmlv2.read",
            attributes={
                "dingoos.tool.id": "sysml-v2-api-read-only",
                "dingoos.tool.version": ADAPTER_VERSION,
                "dingoos.operation": operation,
            },
        ) as span:
            payload, _raw, content_type, digest = self._get_json(route, params)
            if not isinstance(payload, list):
                raise SysMLV2ApiError("SysML v2 collection endpoint must return a JSON array")
            if any(not isinstance(item, dict) for item in payload):
                raise SysMLV2ApiError("SysML v2 collection contains a non-object resource")
            span.set_attribute("dingoos.result.status", "PASS")
            return SysMLCollection(
                endpoint=route,
                items=tuple(dict(item) for item in payload),
                response_sha256=digest,
                content_type=content_type,
                page_size=page_size,
                page_after=page_after,
                last_page=len(payload) < page_size,
            )

    def list_projects(self, *, page_size: int = 100, page_after: str | None = None) -> SysMLCollection:
        """Read GET /projects."""
        return self._collection(
            "projects", operation="list-projects", page_size=page_size, page_after=page_after
        )

    def list_branches(
        self, project_id: str, *, page_size: int = 100, page_after: str | None = None
    ) -> SysMLCollection:
        """Read GET /projects/{projectId}/branches."""
        pid = quote(_uuid(project_id, "project_id"), safe="")
        return self._collection(
            f"projects/{pid}/branches",
            operation="list-branches",
            page_size=page_size,
            page_after=page_after,
        )

    def list_commits(
        self, project_id: str, *, page_size: int = 100, page_after: str | None = None
    ) -> SysMLCollection:
        """Read GET /projects/{projectId}/commits."""
        pid = quote(_uuid(project_id, "project_id"), safe="")
        return self._collection(
            f"projects/{pid}/commits",
            operation="list-commits",
            page_size=page_size,
            page_after=page_after,
        )

    def list_elements(
        self,
        project_id: str,
        commit_id: str,
        *,
        page_size: int = 100,
        page_after: str | None = None,
    ) -> SysMLCollection:
        """Read GET /projects/{projectId}/commits/{commitId}/elements."""
        pid = quote(_uuid(project_id, "project_id"), safe="")
        cid = quote(_uuid(commit_id, "commit_id"), safe="")
        return self._collection(
            f"projects/{pid}/commits/{cid}/elements",
            operation="list-elements",
            page_size=page_size,
            page_after=page_after,
        )

    def list_relationships(
        self,
        project_id: str,
        commit_id: str,
        element_id: str,
        *,
        page_size: int = 100,
        page_after: str | None = None,
    ) -> SysMLCollection:
        """Read GET relationships for one related element in a pinned commit."""
        pid = quote(_uuid(project_id, "project_id"), safe="")
        cid = quote(_uuid(commit_id, "commit_id"), safe="")
        eid = quote(_uuid(element_id, "element_id"), safe="")
        return self._collection(
            f"projects/{pid}/commits/{cid}/elements/{eid}/relationships",
            operation="list-element-relationships",
            page_size=page_size,
            page_after=page_after,
        )


def to_verification_gate(
    collection: SysMLCollection,
    *,
    subject_id: str,
    gate_id: str = "SYSMLV2-READONLY-API-PREFLIGHT",
) -> dict[str, Any]:
    """Map a successful API page read to the existing EIS verification-gate envelope.

    PASS means transport, media type, JSON and collection-shape checks passed.
    It does not assert SysML semantic correctness or engineering-model validity.
    """
    if not isinstance(collection, SysMLCollection):
        raise SysMLV2ApiError("collection must be a SysMLCollection")
    if not isinstance(subject_id, str) or not subject_id.strip() or len(subject_id) > 256:
        raise SysMLV2ApiError("subject_id must be a non-empty identifier of at most 256 characters")
    if not isinstance(gate_id, str) or not gate_id.strip() or len(gate_id) > 128:
        raise SysMLV2ApiError("gate_id must be a non-empty identifier of at most 128 characters")

    summary = {
        "endpoint": collection.endpoint,
        "item_count": len(collection.items),
        "response_sha256": collection.response_sha256,
        "page_size": collection.page_size,
        "page_after": collection.page_after,
        "last_page": collection.last_page,
    }
    output_hash = hashlib.sha256(
        json.dumps(summary, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    limitations = [
        "Read-only SysML v2 API resource import; this adapter cannot create, update, delete, publish or execute models.",
        "PASS verifies the API response media type, UTF-8 JSON and collection shape only; it is not SysML textual-syntax or semantic validation.",
        "PASS does not establish requirement completeness, engineering correctness, simulation accuracy, safety or physical validation.",
        "The receipt covers one cursor page only. A full model baseline requires explicit pagination and a reconciled set of page receipts.",
        "The SysML API endpoint and bearer token must be configured by the trusted host, never sourced from model text or user-controlled URLs.",
    ]
    if not collection.last_page:
        limitations.append("The response filled the requested page size; additional pages may exist and were not fetched.")
    with start_operation(
        "dingoos.eis.verification_gate.build",
        attributes={
            "dingoos.tool.id": "sysml-v2-eis-gate-adapter",
            "dingoos.evidence.gate_id": gate_id,
            "dingoos.result.status": "PASS",
        },
    ):
        gate = {
            "gate_id": gate_id,
            "subject_id": subject_id,
            "domain": "engineering",
            "method": "sysml-v2-api-1.0.0-read-only-page-preflight",
            "toolchain": {"name": "SysML v2 API read-only adapter", "version": ADAPTER_VERSION},
            "input_hashes": [collection.response_sha256],
            "output_hashes": [output_hash],
            "result": "PASS",
            "limitations": limitations,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "reviewer_type": "automated",
        }
        return attach_execution_context(gate)
