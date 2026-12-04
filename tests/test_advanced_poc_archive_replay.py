"""Regression tests for deterministic Advanced POC discovery replay."""
from __future__ import annotations

import hashlib
import json
import unittest
from dataclasses import dataclass

from services.encyclopaedia.verify_advanced_poc_archive import _replay_discovery


@dataclass(frozen=True)
class FixtureEntry:
    object_id: str
    version: int
    kind: str
    classification: str
    plaintext_sha256: str
    payload: bytes
    provenance: dict
    dependencies: tuple = ()

    def json_payload(self):
        return json.loads(self.payload.decode("utf-8"))


def _entries(count: int) -> list[FixtureEntry]:
    result = []
    for index in range(count):
        payload = json.dumps(
            {"title": "Shared discovery phrase", "body": f"fixture {index}"},
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        result.append(FixtureEntry(
            object_id=f"fixture-{index:03d}",
            version=1,
            kind="TEST_FIXTURE",
            classification="SYNTHETIC",
            plaintext_sha256=hashlib.sha256(payload).hexdigest(),
            payload=payload,
            provenance={},
        ))
    return result


class TestDiscoveryReplay(unittest.TestCase):
    def test_keeps_all_hits_above_default_limit(self):
        entries = _entries(25)
        first, second = _replay_discovery(entries, ["Shared discovery phrase"])
        self.assertEqual(first, second)
        hits = first["Shared discovery phrase"]
        self.assertEqual(len(hits), 25)
        self.assertEqual(
            {(hit["object_id"], hit["version"], hit["sha256"]) for hit in hits},
            {(entry.object_id, entry.version, entry.plaintext_sha256) for entry in entries},
        )

    def test_is_repeatable_for_multiple_queries(self):
        entries = _entries(8)
        first, second = _replay_discovery(entries, ["Shared discovery phrase", "fixture 003"])
        self.assertEqual(first, second)
        self.assertEqual(len(first["Shared discovery phrase"]), 8)
        targeted = first["fixture 003"]
        self.assertEqual(len(targeted), 8)  # token search includes the shared "fixture" token
        self.assertEqual(targeted[0]["object_id"], "fixture-003")
        self.assertGreater(targeted[0]["score"], targeted[1]["score"])
