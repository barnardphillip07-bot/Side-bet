# DINGOOS-SYSMLV2-ADAPTER-001 — Read-only SysML v2 API import and evidence bridge

**Revision:** 0.1.0  
**Status:** Draft implementation pilot; not production-integrated  
**Parent:** [#93 DINGOOS-PLATFORM-CAPABILITY-INTEGRATION-001](https://github.com/barnardphillip07-bot/Side-bet/issues/93)  
**Toolchain:** SysML v2 API 1.0.0 REST/JSON binding  
**Adapter:** `src/dingoos_toolchain/sysmlv2.py`  
**Tests:** `tests/dingoos_toolchain/test_sysmlv2.py`

## 1. Purpose

Provide a replaceable, read-only adapter connecting DingoOS engineering work to existing SysML v2 model repositories. It reads project, branch, commit, element and relationship resources from a configured SysML v2 API endpoint, preserves exact response bytes through SHA-256 receipts, and maps bounded import checks into the existing EIS-002 verification-gate envelope.

This is a model-based systems engineering interoperability adapter. It does not replace DingoOS requirements, architecture, Knowledge Snowflake, EIS verification, Product Design Studio, or any source-of-truth service.

## 2. Standards and implementation baseline

The adapter targets the formally adopted SysML v2 / KerML 1.0 specifications and the formal SysML v2 API and Services 1.0.0 REST/HTTP binding. The OpenAPI source used to define the REST resource paths is:

- Repository: [Systems-Modeling/SysML-v2-API-Java-Client](https://github.com/Systems-Modeling/SysML-v2-API-Java-Client)
- File: `api/openapi.yaml`
- Source blob SHA-1: `2781cac1750bfdc2bc7c0c7ed503144a1494656b`
- API version declared by the OpenAPI document: `1.0.0`

The SysML v2 release repository published its `2026-10` pilot installation release on 9 December 2026. Its release notes state that the pilot API and Services implementation remains unchanged from the `2025-04` API release, while the 2026-10 release contains preliminary Beta 2 SysML 2.1 / API 1.1 specification updates pending completion of the relevant formalisation process. DingoOS therefore pins its adapter contract to the formal API 1.0.0 surface rather than silently adopting a preliminary API 1.1 shape.

References:
- OMG SysML: https://www.omg.org/sysml/
- Formal SysML v2 specifications: https://sysml.org/sysml-v2/specs/
- SysML v2 API OpenAPI source: https://github.com/Systems-Modeling/SysML-v2-API-Java-Client/blob/master/api/openapi.yaml
- 2026-10 pilot release: https://github.com/Systems-Modeling/SysML-v2-Release/releases/tag/2026-10
- API and Services pilot implementation: https://github.com/Systems-Modeling/SysML-v2-API-Services

## 3. Supported read-only resources

The client exposes a deliberately limited subset of documented API 1.0 resources:

| DingoOS operation | SysML v2 resource |
|---|---|
| List projects | `GET /projects` |
| List project branches | `GET /projects/{projectId}/branches` |
| List project commits | `GET /projects/{projectId}/commits` |
| List model elements in a commit | `GET /projects/{projectId}/commits/{commitId}/elements` |
| List relationships for a model element | `GET /projects/{projectId}/commits/{commitId}/elements/{elementId}/relationships` |

Pagination uses the API's explicit `page[size]` and `page[after]` query parameters. Each call returns one page only. A page filled to its requested size is marked as potentially incomplete; the caller must fetch and reconcile additional pages before declaring a complete project or model snapshot.

The adapter has no POST, PUT, PATCH or DELETE methods. It cannot create projects, branches, commits, queries or model elements; it cannot publish or execute a model.

## 4. Security and execution boundaries

- HTTPS is mandatory for remote hosts. Plain HTTP is permitted only for explicit loopback testing.
- The base URL must be supplied by trusted host configuration, never derived from model content or user-controlled input.
- Bearer credentials are optional and must be supplied by the trusted host; do not store them in Git, Knowledge Snowflake content, model elements or telemetry.
- Redirects are refused to prevent requests or credentials being forwarded to a different origin.
- Only fixed API paths are available; identifiers must parse as UUIDs.
- Responses are bounded by a configurable byte limit and accepted only as `application/json` or `application/ld+json`.
- The adapter rejects invalid UTF-8, invalid JSON, non-array collection payloads and non-object collection members.
- OpenTelemetry integration uses the existing DingoOS telemetry policy and attribute allowlist. No payload content, token, local path or raw model content is recorded in spans.
- The adapter is read-only and does not write to Knowledge Snowflake or Supabase. A later trusted host integration must use the existing Knowledge Snowflake API and exact source/version dependencies; no new store or evidence ledger is introduced.

## 5. Evidence mapping

`to_verification_gate()` maps a successful API page read into the existing `schemas/dingoos/verification-gate.schema.json` contract.

The receipt includes:
- exact raw response SHA-256 as the input hash;
- deterministic hash of the page summary as the output hash;
- endpoint, count, cursor and page-completeness metadata represented in the receipt limitations;
- toolchain name and adapter version;
- automated reviewer type and timestamp;
- active trace/span identifiers when the host has configured an OpenTelemetry provider.

A `PASS` means only that the API returned a bounded response with an accepted content type, valid UTF-8 JSON and the expected collection envelope. It does **not** mean the SysML model is syntactically or semantically valid, requirements are complete, the design is correct, a simulation is accurate, or any physical system is validated.

## 6. Acceptance tests

The offline test suite covers:
- GET-only request method and configured bearer-token header;
- project, branch, commit, element and relationship resource paths;
- cursor pagination and page-completeness qualification;
- JSON and JSON-LD content types;
- response SHA-256 and EIS verification-gate schema conformance;
- remote HTTPS and explicit localhost-only HTTP test exception;
- rejection of embedded URL credentials, query strings, fragments, invalid UUIDs and control characters;
- redirect refusal, invalid content types, invalid JSON, non-array payloads, non-object resources and oversized responses.

Tests use injected offline transports. They do not contact a public SysML server, write model data, or require an external SysML deployment.

## 7. Remaining integration work

This pilot is not a complete MBSE digital thread. The following remain separate tasks:
1. Install or connect a licensed/approved SysML v2 modelling workbench and API host in a controlled engineering environment.
2. Agree a canonical DingoOS mapping from SysML requirement, part, interface, verification case and satisfy/trace relationships to existing DingoOS requirements and EIS evidence.
3. Import a small public reference model in a controlled environment and reconcile its projects, commits, elements and relationship pages.
4. Verify pagination across a complete model snapshot and emit per-page receipts plus a deterministic snapshot manifest.
5. Map requirement-to-design-to-verification relationships into the existing requirement/evidence traceability controls.
6. Store approved model snapshots and receipts using the existing Knowledge Snowflake object/version API only after owner-authorised integration.
7. Conduct independent review of the mapping and security controls before any operational use.

**Current disposition:** IMPLEMENTED IN DRAFT BRANCH / OFFLINE TESTS ADDED / CI PENDING / NO EXTERNAL SYSML CONNECTION / NO MODEL WRITES / NO KNOWLEDGE SNOWFLAKE OR SUPABASE WRITES / NOT RELEASED.
