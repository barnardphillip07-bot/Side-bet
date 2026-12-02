# DingoOS CommonGround + Encyclopaedia — Continuous Gap Register 001

**Assessment date:** 2026-12-02  
**Workspace:** `barnardphillip07-bot/Side-bet`  
**Branch:** `commonground/taap-foundation-001`  
**Pull request:** #51 (draft; not merged)  
**Supabase project:** `aoddewfkyzpmljxhzzca`

## 1. Assessment rules

This register is the working engineering control for the current education-first DingoOS POC. It is updated as gaps are discovered and fixed.

- Preserve original DingoOS/BIF source material byte-for-byte. Do not silently rewrite originals.
- Keep original, established, reconstructed, proposed, simulated, observed and independently verified material distinct.
- C4PO may prepare analysis and structured handoffs; it does not approve or certify its own output.
- C5PO verification is a separately authorised role and evidence record; human approval and publication are separate gates.
- The existing TAAP knowledge tables remain the canonical application records. Search vectors are rebuildable projections, not another ledger.
- Every patch must be linked to a migration/commit, exercised by a targeted test, and followed by regression and security review.
- A green automated check is evidence for that check only; it is not proof of production readiness.

## 2. Current implementation assessment

| Area | Current state | Evidence / limitation |
|---|---|---|
| CommonGround education workflow | Implemented prototype | Authenticated invitation model, offers/requests, matching, bilateral exchange, notes and emergent development are in the branch |
| Authentication | Implemented, not operationally bootstrapped | Supabase Auth uses invited accounts; project currently has no real cohort or active profiles |
| Snowflake writer adapter | Implemented, not deployed | Strict append-only writer emits PROPOSED objects only; requires trusted JWT/profile verification, current C5PO evidence, human approval, approved privacy consent and rights basis. No live write endpoint is enabled. |
| Invitation gateway | Source patch prepared | Found and fixed an allowlist omission that made the invitation branch unreachable; patch is in the draft branch, not deployed to the live Edge Function |
| Emergent version integrity | Implemented | Exact C4PO brief JSON and digest are stored; server independently recomputes SHA-256; content versions are pinned |
| C5PO evidence | Implemented | Evidence is bound to exact version/content digest; active independent verifier is required |
| Human approval | Implemented | Educator/admin approval requires current passing C5PO evidence |
| Canonical TAAP staging | Implemented in database | Human-approved and C5PO-verified content can be staged into the existing knowledge-item tables as `verified`; it is not yet published |
| Publication gate | Implemented in database | Source-linked item publication is blocked unless exact source version remains approved and active independent C5PO evidence matches |
| Authorship provenance | Hardened | Source-linked records are labelled `human_original` as authorship provenance, with `is_orig_dingoos_principle=false`; C5PO verification remains separate |
| Encyclopaedia search | Implemented, fail-closed | PostgreSQL full-text search, stable pagination and RLS; returns only published TAAP projection rows pinned to an exact Snowflake object ID/version. Current result count is zero, correctly. |
| Encyclopaedia source of truth | Partial | Knowledge Snowflake v0.11.0 recovered and verified; scratch read-only bridge contract passes. No live archive-backed store binding or projection rebuild is deployed. |
| Dictionary integration | Not implemented | Controlled terms, aliases, ontology links and ambiguity resolution remain outstanding |
| C4PO runtime | Not implemented | Stored C4PO handoff is a design brief snapshot, not a live autonomous C4PO execution |
| C5PO runtime | Not implemented | Human-assigned verifier workflow exists; automated independent verification engine does not |
| Knowledge Snowflake canonical bridge | Not implemented | No canonical Snowflake write or verified archive-backed Encyclopaedia bridge yet |
| Study Buddy | Isolated prototype | Current browser/lesson demo is not yet authenticated to canonical Snowflake or C4PO |
| Deployment | Blocked on repository setting | Pages API returned `Resource not accessible by integration` when attempting enablement. Workflow is manual-only; repository owner must set Settings → Pages → Build and deployment → Source: GitHub Actions, then run the preview workflow. No URL is claimed. |
| Privacy/safeguarding | Blocked for live cohort | Privacy notice remains draft; no learner cohort may be invited until organisational review and approval |
| Operational bootstrap | Blocked | No active admin profile, MFA test, real invitation delivery or end-to-end role test yet |

## 3. Patches made in this assessment

### P-001 — Encyclopaedia deterministic search
- Added a generated `tsvector` projection and GIN index to the existing `cg_knowledge_items` table.
- Added `cg_encyclopaedia_search` as a `SECURITY INVOKER` function.
- Search only considers non-deleted, published public/community items; underlying RLS remains authoritative.
- Added a browser search page, stable pagination contract, unit tests and documentation.
- No second content table or ledger created.

### P-002 — Emergent publication lifecycle (corrected boundary)
- Added exact source-contribution/version pointers and approval metadata.
- An earlier TAAP-only staging route was found to risk duplicating canonical Snowflake content.
- The TAAP-only stage/finalise RPCs have now been revoked; no DingoOS canonical publication can occur through that path.
- Publication guard now requires an exact Knowledge Snowflake object ID/version, current approved source version and matching independent C5PO evidence.
- Added lifecycle metadata trigger and foreign-key indexes. Full publication remains blocked until the authenticated Snowflake writer and projection rebuild exist.

### P-003 — Version-write authorisation
- Restricted emergent version append to the contribution owner or active educator/admin.
- Prevents an unrelated active participant from appending content to another person's contribution.
- Preserves version history and exact C4PO handoff snapshots.

### P-004 — Authorship/verification separation
- Database guard ensures source-linked content is recorded as human-authored, not as C5PO-authored.
- `is_orig_dingoos_principle` is forced false for community emergent content.
- C5PO identity/evidence remains in its own verification fields and table.

### P-005 — Invitation gateway allowlist
- Identified that the deployed `taap-user-gateway` source contains an `invite` branch but omitted `invite` from its action allowlist, making that branch unreachable.
- Added a small fail-closed action policy module and regression tests to the draft repository branch.
- **Not deployed** to the live Edge Function. Do not report invitation delivery as operational until the patch is reviewed, tested and deliberately deployed.

### P-006 — CI trigger coverage
- Added Encyclopaedia paths to pull-request CI.
- Added migration and TAAP gateway paths to integrated CI.
- Added gateway action-policy regression test to integrated CI.

### P-007 — Canonical-source boundary correction
- Recovered Knowledge Snowflake v0.11.0 and C4PO adapter archives from the Library; verified exact SHA-256 hashes, ZIP CRC and all 146 internal Snowflake manifest entries.
- Fresh isolated tests: 111 Snowflake, 8 adapter and 5 C4PO reference tests passed.
- Read-only bridge passed against a temporary copy of the archive's actual object-store data root: object `09366fb8-3fa6-4106-badc-0ce687649146@1` was read and hash-verified; object versions remained 21, audit events rose 78→79 as expected, orphan blobs remained 21, audit/dependency checks passed, and the source ZIP was unchanged.
- Identified that Supabase `cg_knowledge_items` is not the Snowflake store. Revoked TAAP-only stage/finalise RPCs and retired the old unpinned search RPC.
- New Encyclopaedia search requires exact Snowflake object/version pointers, is `SECURITY INVOKER`, respects RLS and caps query length at 200 characters, result page size at 50 and offset at 5,000. It correctly returns zero results until the authenticated writer and projection rebuild are implemented.

## 4. Verification observed

- Supabase security advisor: zero findings at the time of this assessment.
- Supabase critical issue query: no critical findings returned.
- Supabase performance advisor: 40 `unused_index` INFO notices; current tables have no real workload and zero rows in the key POC tables. Indexes are retained until workload evidence exists; dropping them now would be premature.
- Supabase RLS policies were inspected for emergent verification, emergent contribution and canonical knowledge tables. The verification read policy limits access to the contribution owner, the verifier or active educator/admin; canonical reads remain RLS governed.
- The canonical search function is invoker-security and has explicit execute grants for anon/authenticated; actual row visibility remains determined by RLS.
- The current project contains zero Auth users, zero profiles, zero emergent contributions, zero C5PO verification rows and zero canonical knowledge items. Therefore no real multi-role journey or published search result has yet been demonstrated.
- The earlier TAAP-only staging/publication RPCs have been disabled. The new Encyclopaedia RPC is RLS-aware and returns only records with exact Snowflake pointers; live result count is zero.
- The first integrated run failed because the gateway-policy test file was missing from that checkout. The source patch and test file were added; the subsequent integrated run passed all steps, including CommonGround tests, Encyclopaedia syntax/search tests, gateway allowlist regression tests, demo-bypass check and draft-privacy release gate.
- CommonGround POC checks, CommonGround browser tests, Study Buddy isolated tests, Study Buddy browser tests and the integrated CommonGround/Encyclopaedia/gateway/local-archive HTTP safety checks all passed. The Pages deployment itself remains blocked by repository settings.
- The live invitation Edge Function is still the pre-patch version until a deliberate deployment is performed.

## 5. Open gaps and release gates

| ID | Gap | Priority | Required closure evidence |
|---|---|---:|---|
| G-001 | Admin bootstrap and MFA | Critical | Owner-provisioned admin Auth identity, active profile, AAL2 test and audited bootstrap |
| G-002 | Invitation gateway patch deployment | High | Review helper/import, run tests, deploy deliberately, confirm function version and negative/positive role tests |
| G-003 | Privacy notice and safeguarding | Critical | Organisational approval, versioned notice, retention/deletion schedule, safeguarding and appeals owner/process |
| G-004 | Real multi-role workflow | High | Test owner, participant, educator, independent C5PO and admin accounts through full lifecycle |
| G-005 | End-to-end canonical publication | High | Writer adapter and archive-backed temporary-copy write test pass; bind it to a trusted Supabase JWT/profile service, wait for approved privacy/rights evidence, then test projection rebuild, human release and exact hash/audit replay |
| G-006 | Encyclopaedia public/community semantics | High | Test anonymous public-only visibility and authenticated community visibility with seeded non-sensitive test records |
| G-007 | Knowledge Snowflake archive recovery | Closed for recovered snapshot | Exact v0.11.0 archive recovered; SHA-256 and 146/146 manifest entries pass; 111 Snowflake, 8 adapter and 5 C4PO tests pass; real archive data root read successfully on a temporary copy. Orphan blobs remain preserved. |
| G-008 | Encyclopaedia Snowflake bridge | High | Read-only bridge passes on actual archive data copied to temp; local loopback browser is implemented. Authenticated deployed read service and canonical projection rebuild remain outstanding. |
| G-009 | Dictionary | Medium | Controlled vocabulary, synonyms, term IDs, ambiguity handling and provenance-aware references |
| G-010 | Live C4PO/C5PO services | High | Explicit interfaces, service identity, key custody, isolation, independent evaluation and audit trails |
| G-011 | Study Buddy canonical integration | Medium | Use approved lesson/assessment interfaces and user-consented progress persistence; no test-double presented as live Snowflake |
| G-012 | Deployment and redirect validation | High | Owner enables Pages with Source=GitHub Actions in repository Settings, manually runs the Pages preview workflow, then verifies URL, Supabase redirect allowlist and browser authentication smoke test |
| G-013 | Accessibility and mobile UX | Medium | Keyboard, screen-reader, contrast, focus, responsive and low-bandwidth checks |
| G-014 | Retention, export and deletion | High | Data lifecycle tests, user export, deletion/retention policy and backup implications |
| G-015 | Backup and recovery | High | Documented backup schedule, restore rehearsal and integrity checks |
| G-016 | Independent security review | High | Review RLS, RPC grants, Edge Functions, secrets, dependencies, rate limits, abuse and incident response |
| G-017 | Scientific knowledge integrity | Critical for science corpus | Provenance classification, source evidence, independent mathematical/scientific review and no unsupported promotion to original/verified |

## 6. Next execution order

1. Run the archive-backed bridge and writer verification harnesses against temporary copies; preserve the source archive and orphan blobs.
2. Build the trusted service boundary that verifies Supabase JWT, active profile, AAL2 for admin, approved privacy notice, contributor consent/rights and current C5PO evidence before invoking the writer.
3. Implement a rebuildable TAAP search projection pinned to exact Snowflake object/version; exercise the publication lifecycle with disposable identities and test records.
4. Review and deliberately deploy the invitation gateway patch only after policy and privacy gates are approved.
5. Integrate Dictionary and Study Buddy against the recovered interfaces.
6. Complete admin bootstrap only with an authorised owner identity; complete privacy/safeguarding approvals before learner invitation.
7. Run independent security, accessibility, backup/restore and user-acceptance checks.
8. Keep PR #51 draft until all code-level checks pass. Do not merge or claim production readiness while critical release gates remain open.

## 7. Status vocabulary

- **Implemented** — code exists.
- **Applied** — database migration executed.
- **Tested** — named automated/manual test passed.
- **Verified** — expected behaviour independently inspected with evidence.
- **Deployed** — runtime service or site is live and its deployed version is confirmed.
- **Accepted** — authorised human owner accepts the outcome.
- **Released** — all applicable operational, privacy, security and user-acceptance gates are closed.

These states are not interchangeable.


## Engineering standard update — 2 December 2026

- Adopted `docs/engineering/DINGOOS-ENGINEERING-STANDARD-001.md` as mandatory repository practice for new and amended POC work.
- Added a pull-request template requiring requirement traceability, provenance classification, security/privacy/safety impact review, negative tests, rollback, evidence and explicit PASS/FAIL/BLOCKED decisions.
- Integrated cross-sector governance policy tests into the CommonGround assurance workflow; added the missing governance path filter for pull requests.
- Release descriptions must distinguish implemented, tested, independently verified, deployed, operational and released. The POC remains draft and must not be merged/released by implication.
- CI after these changes: CommonGround integrated checks and browser preview are running; Study Buddy isolated tests and CommonGround unit checks have passed. Do not infer the running jobs' outcomes.
