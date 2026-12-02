"""User-scoped, read-only Supabase Data API adapter for CommonGround handoff."""
from __future__ import annotations

import json
from typing import Any, Callable, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen


class SupabaseReadError(RuntimeError):
    pass


class SupabaseRestReadRepository:
    """Read only CommonGround records using the participant's own access token.

    Never pass a service-role key or an untrusted base URL. RLS remains the
    authorization boundary; this adapter does not elevate privileges.
    """

    def __init__(
        self,
        *,
        supabase_url: str,
        publishable_key: str,
        access_token: str,
        transport: Callable[[str, Mapping[str, str]], bytes] | None = None,
    ) -> None:
        parsed = urlsplit(supabase_url.rstrip("/"))
        if parsed.scheme != "https" or not parsed.hostname or not (
            parsed.hostname == "localhost" or parsed.hostname.endswith(".supabase.co")
        ):
            raise ValueError("Supabase URL must be HTTPS on a supabase.co host")
        if parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError("Supabase URL must not contain credentials or query parameters")
        if not publishable_key or not access_token:
            raise ValueError("publishable key and user access token are required")
        self._base = supabase_url.rstrip("/")
        self._headers = {
            "apikey": publishable_key,
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/json",
        }
        self._transport = transport or self._https_get

    @staticmethod
    def _https_get(url: str, headers: Mapping[str, str]) -> bytes:
        request = Request(url, headers=dict(headers), method="GET")
        try:
            with urlopen(request, timeout=10) as response:
                if response.status != 200:
                    raise SupabaseReadError(f"Supabase read returned HTTP {response.status}")
                return response.read(256_001)
        except HTTPError as exc:
            raise SupabaseReadError(f"Supabase read returned HTTP {exc.code}") from exc
        except URLError as exc:
            raise SupabaseReadError("Supabase read connection failed") from exc

    def _one(self, table: str, filters: Mapping[str, str], select: str) -> dict[str, Any] | None:
        query = {"select": select, **filters}
        url = f"{self._base}/rest/v1/{table}?{urlencode(query)}"
        raw = self._transport(url, self._headers)
        if len(raw) > 256_000:
            raise SupabaseReadError("Supabase response exceeded 256 KB")
        try:
            rows = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SupabaseReadError("Supabase returned invalid JSON") from exc
        if not isinstance(rows, list) or len(rows) > 1:
            raise SupabaseReadError("Supabase read expected zero or one row")
        if not rows:
            return None
        if not isinstance(rows[0], dict):
            raise SupabaseReadError("Supabase row has an invalid shape")
        return rows[0]

    def get_active_profile(self, actor_id: str) -> Mapping[str, Any] | None:
        return self._one(
            "cg_profiles", {"user_id": f"eq.{actor_id}"},
            "user_id,role,status",
        )

    def get_contribution(self, contribution_id: str) -> Mapping[str, Any] | None:
        return self._one(
            "cg_emergent_contributions", {"contribution_id": f"eq.{contribution_id}"},
            "contribution_id,current_version,status",
        )

    def get_contribution_version(
        self, contribution_id: str, version_number: int
    ) -> Mapping[str, Any] | None:
        return self._one(
            "cg_emergent_versions",
            {
                "contribution_id": f"eq.{contribution_id}",
                "version_number": f"eq.{version_number}",
            },
            "contribution_id,version_number,contributor_id,content,content_sha256,c4po_brief_json,c4po_brief_sha256",
        )
