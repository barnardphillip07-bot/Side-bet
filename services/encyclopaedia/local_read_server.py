#!/usr/bin/env python3
"""Loopback-only, read-only browser for a recovered Knowledge Snowflake archive.

The server extracts the archive's existing object-store data into a temporary
working copy. Reads use KnowledgeObjectStore.get(), which appends read-access
events to that copy's audit chain. No object/version writes or orphan repairs
are performed. The original ZIP is never modified.
"""
from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import mimetypes
import shutil
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit
from zipfile import ZipFile


STORE_PREFIX = "dingoos_knowledge_snowflake_v0.11.0/dingoos-integrated-data/knowledge-object-store/"


def extract_store_copy(archive: Path, destination: Path) -> Path:
    destination.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive) as zipped:
        for info in zipped.infolist():
            if not info.filename.startswith(STORE_PREFIX):
                continue
            relative = info.filename[len(STORE_PREFIX):]
            if not relative:
                continue
            target = (destination / relative).resolve()
            if destination.resolve() not in target.parents and target != destination.resolve():
                raise ValueError(f"Unsafe archive member path: {info.filename}")
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(zipped.read(info.filename))
    if not (destination / "snowflake.sqlite3").is_file():
        raise FileNotFoundError("The v0.11.0 archive does not contain its object-store database")
    return destination


def _payload_text(payload: bytes) -> tuple[object, str, str]:
    decoded = payload.decode("utf-8", errors="replace")
    try:
        value = json.loads(decoded)
    except json.JSONDecodeError:
        return decoded, "", decoded[:360]
    if isinstance(value, dict):
        title = str(value.get("title") or value.get("name") or value.get("label") or "")
        preview = str(value.get("summary") or value.get("description") or value.get("body") or decoded)
    else:
        title = ""
        preview = decoded
    return value, title, preview[:360]


def _matches_query(text: str, query: str) -> bool:
    terms = [term.casefold() for term in query.split() if term.strip()]
    haystack = text.casefold()
    return all(term in haystack for term in terms)


class ArchiveApplication:
    def __init__(self, archive: Path, snowflake_source: Path, apps: Path):
        self.archive = archive.resolve()
        self.apps = apps.resolve()
        self._temp = tempfile.TemporaryDirectory(prefix="dingoos-snowflake-local-")
        repo_root = Path(__file__).resolve().parents[2]
        sys.path.insert(0, str(repo_root))
        sys.path.insert(0, str(snowflake_source.resolve()))
        from dingoos_ai_math.object_store import KnowledgeObjectStore
        from services.encyclopaedia.snowflake_encyclopaedia_bridge import ReadOnlySnowflakeBridge
        self.archive_sha256 = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        store_root = extract_store_copy(self.archive, Path(self._temp.name) / "store")
        self.store = KnowledgeObjectStore(store_root)
        self.bridge = ReadOnlySnowflakeBridge(
            self.store, self.archive.read_bytes(), principal="local-system"
        )

    def close(self):
        self._temp.cleanup()

    def health(self):
        integrity = self.bridge.integrity_report()
        scan = self.store.scan_storage()
        return {
            "status": "ok",
            "mode": "LOCAL_READ_ONLY_ARCHIVE_COPY",
            "archive_sha256": self.archive_sha256,
            "catalogued_objects": len(self.bridge.list_entries()),
            "audit_chain": integrity["audit_chain"],
            "dependency_integrity": integrity["dependency_integrity"],
            "storage_scan": {
                "passed": scan["passed"],
                "missing_blobs": len(scan["missing_blobs"]),
                "orphan_blobs": len(scan["orphan_blobs"]),
                "corrupt_blobs": len(scan["corrupt_blobs"]),
                "unsafe_paths": len(scan["unsafe_paths"]),
            },
            "note": "Reads append audit events to the temporary copy. The source ZIP and original object-store files are unchanged.",
        }

    def search(self, query: str, *, offset: int = 0, limit: int = 20):
        from services.encyclopaedia.discovery import search_entries

        if not isinstance(offset, int) or isinstance(offset, bool) or offset < 0:
            raise ValueError("offset must be a non-negative integer")
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 100:
            raise ValueError("limit must be between 1 and 100")

        entries = []
        for meta in self.bridge.list_entries():
            if not meta.get("protected"):
                entries.append(self.bridge.read_entry(meta["object_id"], int(meta["version"])))

        hits = search_entries(entries, query, limit=max(len(entries), 1))
        page = hits[offset:offset + limit]
        return {
            "results": [{
                "object_id": h.pointer.object_id, "version": h.pointer.version,
                "kind": h.kind, "classification": h.classification,
                "plaintext_sha256": h.pointer.sha256, "title": h.title,
                "preview": h.snippet, "score": h.score,
                "match_reasons": list(h.reasons), "provenance": h.provenance,
                "dependencies": list(h.dependencies)
            } for h in page],
            "query": query, "offset": offset, "limit": limit,
            "total": len(hits), "has_more": offset + limit < len(hits)
        }

    def read_entry(self, object_id: str, version: int):
        meta = self.store.metadata(object_id, version, principal="local-system")
        if meta is None:
            raise KeyError(object_id)
        if meta.get("protected"):
            raise PermissionError("Protected objects are not available in this browser")
        entry = self.bridge.read_entry(object_id, version)
        value, title, preview = _payload_text(entry.payload)
        return {
            "object_id": entry.object_id,
            "version": entry.version,
            "kind": entry.kind,
            "classification": entry.classification,
            "plaintext_sha256": entry.plaintext_sha256,
            "provenance": entry.provenance,
            "dependencies": list(entry.dependencies),
            "payload": value,
        }


def make_handler(app: ArchiveApplication):
    class Handler(BaseHTTPRequestHandler):
        server_version = "DingoOS-Local-Archive/1.0"

        def _headers(self, content_type: str, length: int):
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(length))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()

        def _json(self, value, status=200):
            body = json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            parsed = urlsplit(self.path)
            if parsed.path == "/api/health":
                return self._json(app.health())
            if parsed.path == "/api/search":
                params = parse_qs(parsed.query)
                query = params.get("q", [""])[0][:200]
                try:
                    offset = int(params.get("offset", ["0"])[0])
                    limit = int(params.get("limit", ["20"])[0])
                    if offset < 0 or not 1 <= limit <= 100:
                        raise ValueError("pagination bounds are invalid")
                    return self._json(app.search(query, offset=offset, limit=limit))
                except (ValueError, TypeError):
                    return self._json({"error": "invalid_pagination"}, 400)
            if parsed.path == "/api/entry":
                params = parse_qs(parsed.query)
                object_id = params.get("object_id", [""])[0]
                version_raw = params.get("version", [""])[0]
                if not object_id or not version_raw.isdigit():
                    return self._json({"error": "object_id_and_positive_version_required"}, 400)
                try:
                    return self._json(app.read_entry(object_id, int(version_raw)))
                except KeyError:
                    return self._json({"error": "not_found"}, 404)
                except PermissionError:
                    return self._json({"error": "protected_object_not_available"}, 403)

            relative = "index.html" if parsed.path == "/" else unquote(parsed.path).lstrip("/")
            target = (app.apps / relative).resolve()
            if app.apps not in target.parents and target != app.apps:
                return self._json({"error": "invalid_path"}, 400)
            if not target.is_file():
                return self._json({"error": "not_found"}, 404)
            content = target.read_bytes()
            content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            if content_type.startswith("text/") or content_type in ("application/javascript", "application/json"):
                content_type += "; charset=utf-8"
            self._headers(content_type, len(content))
            self.wfile.write(content)

        def do_POST(self):
            return self._json({"error": "read_only_service"}, 405)

        def log_message(self, format, *args):
            # Avoid writing archive payloads or query strings into terminal logs.
            return

    return Handler


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--snowflake-source", required=True, type=Path)
    parser.add_argument("--apps", type=Path, default=Path("apps"))
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    if not args.archive.is_file():
        parser.error("archive file does not exist")
    if not ipaddress.ip_address(args.host).is_loopback:
        parser.error("the archive browser must bind to a loopback address only")
    if not args.apps.is_dir():
        parser.error("--apps must point to the repository apps directory")

    app = ArchiveApplication(args.archive, args.snowflake_source, args.apps)
    server = ThreadingHTTPServer((args.host, args.port), make_handler(app))
    print(f"DingoOS local read-only archive browser: http://{args.host}:{args.port}/encyclopaedia/local-archive.html")
    print(json.dumps(app.health(), indent=2))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        app.close()


if __name__ == "__main__":
    main()
