# CommonGround → Knowledge Snowflake writer adapter

## Status

Prototype service adapter implemented, unit-tested and exercised against a temporary copy of the recovered v0.11.0 data root. The integration test created one synthetic PROPOSED object, confirmed an idempotent retry, preserved the 21 orphan blobs and passed audit/dependency checks. It is **not deployed** and does not authenticate callers. It writes only to the existing Knowledge Snowflake object store and only creates PROPOSED objects. It never publishes.

## Required service-boundary checks

The caller must construct ApprovalEvidence only after independently verifying:

- Supabase JWT identity and active profile.
- Current contribution is approved at the exact version.
- Human approver is an active educator/admin; admin approval requires AAL2 and verified MFA.
- C5PO verifier is active, has the verifier_c5po role, is independent of author and approver, and passed the exact content SHA-256 for the exact version.
- Explicit consent to public or community sharing, tied to the currently approved privacy-notice version and timezone-aware consent timestamp.
- Contributor rights/permission basis is explicitly confirmed.
- Any dependencies refer to exact existing Snowflake object/version pairs and are not protected/ORIGINAL sources.

The adapter rechecks all these supplied fields and recomputes the content and C4PO handoff SHA-256 values. A dataclass or principal string is not an authentication credential; a production service must verify identity and role before constructing the evidence object.

## Write semantics

- Stable object ID: CG-<contribution UUID>.
- Kind: COMMONGROUND_CONTRIBUTION.
- Classification: PROPOSED (epistemic classification, not publication status).
- Payload: exact UTF-8 contribution text bytes.
- Provenance: contributor, contribution version, exact C4PO handoff JSON and digest, independent C5PO evidence, human approval, consent, rights basis and exact-version dependencies.
- Dependencies are validated before writing.
- Exact retries are idempotent. A changed contribution/handoff creates a new immutable Snowflake version.
- No ORIGINAL, protected, confidential or private content is accepted by this adapter.
- Publication is a separate human-governed process and is not implemented here.

## Verify against a temporary archive copy

```bash
python services/commonground/verify_snowflake_writer.py \
  --archive /path/to/dingoos_knowledge_snowflake_v0.11.0.zip \
  --snowflake-source /path/to/extracted/dingoos_knowledge_snowflake_v0.11.0/src
```

The harness writes a synthetic test contribution only into a temporary extracted copy. It checks idempotency, immutable version count, audit/dependency integrity and that the original ZIP is unchanged.

## Tests

```bash
python -m unittest discover -s services/commonground -p 'test_*.py' -v
```
