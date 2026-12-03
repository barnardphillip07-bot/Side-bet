import hashlib
import json
import unittest
from dataclasses import dataclass

from services.encyclopaedia.discovery import (
    dependency_lineage, resolve_dictionary_term, search_entries,
)


@dataclass(frozen=True)
class Entry:
    object_id: str
    version: int
    kind: str
    classification: str
    payload: bytes
    provenance: dict
    dependencies: tuple
    plaintext_sha256: str = ""

    def __post_init__(self):
        object.__setattr__(self, "plaintext_sha256", hashlib.sha256(self.payload).hexdigest())

    def json_payload(self):
        return json.loads(self.payload.decode("utf-8"))


def entry(object_id, payload, *, kind="ENCYCLOPAEDIA_ENTRY", version=1, deps=()):
    return Entry(object_id, version, kind, "DERIVED", json.dumps(payload).encode(),
                 {"source": "test-fixture"}, deps)


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.source = entry("physics-001", {"title": "Newton's Second Law",
            "body": "Net force causes acceleration. Acceleration equals force divided by mass.",
            "topic": "mechanics"})
        self.derived = entry("lesson-002", {"title": "Force and motion lesson",
            "body": "Newton's second law connects net force, mass and acceleration."},
            deps=({"object_id": "physics-001", "version": 1},))
        self.dictionary = entry("term-003", {"term": "Ambient Coherence",
            "definition": "A proposed DingoOS term requiring source-level definition and evidence.",
            "aliases": ["AC"]}, kind="DICTIONARY_TERM")

    def test_exact_title_ranks_above_body_match(self):
        hits = search_entries([self.derived, self.source], "Newton's Second Law")
        self.assertEqual(hits[0].pointer.object_id, "physics-001")
        self.assertIn("exact-title-phrase:+100", hits[0].reasons)

    def test_kind_and_classification_filters(self):
        hits = search_entries([self.source, self.dictionary], "ambient coherence",
                              kind="DICTIONARY_TERM", classification="DERIVED")
        self.assertEqual([h.pointer.object_id for h in hits], ["term-003"])

    def test_exact_version_and_digest_are_returned(self):
        hit = search_entries([self.source], "net force")[0]
        self.assertEqual(hit.pointer.version, 1)
        self.assertEqual(hit.pointer.sha256, self.source.plaintext_sha256)

    def test_dictionary_canonical_and_alias_resolution(self):
        canonical = resolve_dictionary_term([self.dictionary], "Ambient Coherence")
        alias = resolve_dictionary_term([self.dictionary], "AC")
        self.assertEqual(canonical.match_type, "canonical")
        self.assertEqual(alias.canonical_term, "Ambient Coherence")
        self.assertEqual(alias.match_type, "alias")

    def test_dictionary_does_not_invent_unknown_term(self):
        self.assertIsNone(resolve_dictionary_term([self.dictionary], "quantum resonance"))

    def test_transitive_dependency_lineage(self):
        hits = dependency_lineage([self.source, self.derived], "lesson-002", 1)
        self.assertEqual([(x.object_id, x.version) for x in hits], [("physics-001", 1)])

    def test_plain_text_contribution_payload_is_searchable(self):
        raw = b"Synthetic community contribution with traceable evidence."
        text_entry = Entry(
            "cg-contribution-004", 1, "COMMONGROUND_CONTRIBUTION",
            "PROPOSED", raw, {"origin": "COMMONGROUND_HUMAN_CONTRIBUTION", "title": "Synthetic community contribution"}, (),
        )
        hits = search_entries([text_entry], "community contribution", classification="PROPOSED")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].pointer.object_id, "cg-contribution-004")
        self.assertEqual(hits[0].pointer.sha256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(hits[0].classification, "PROPOSED")
        self.assertEqual(hits[0].title, "Synthetic community contribution")

    def test_non_object_json_payload_remains_searchable(self):
        raw = json.dumps(["phase-locking", "coherence"]).encode("utf-8")
        item = Entry("list-payload-005", 1, "ARCHIVE_NOTE", "DERIVED", raw, {}, ())
        hits = search_entries([item], "phase-locking")
        self.assertEqual([hit.pointer.object_id for hit in hits], ["list-payload-005"])


    def test_forged_payload_digest_is_rejected_before_search(self):
        forged = Entry(
            "forged-006", 1, "ENCYCLOPAEDIA_ENTRY", "DERIVED",
            b'{"title":"Forged source","body":"net force"}',
            {"source": "synthetic-fixture"}, (),
        )
        object.__setattr__(forged, "plaintext_sha256", "0" * 64)
        with self.assertRaisesRegex(ValueError, "payload SHA-256"):
            search_entries([forged], "net force")

    def test_empty_query_returns_no_results(self):
        self.assertEqual(search_entries([self.source], "  "), [])

    def test_invalid_exact_version_fails_closed(self):
        with self.assertRaises(KeyError):
            dependency_lineage([self.source], "missing", 1)


if __name__ == "__main__":
    unittest.main()
