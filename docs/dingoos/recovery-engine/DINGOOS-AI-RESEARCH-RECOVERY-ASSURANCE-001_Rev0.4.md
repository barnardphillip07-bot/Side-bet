# DINGOOS-AI-RESEARCH-RECOVERY-ASSURANCE-001 — Incident Findings and Pipeline Control Design

- Revision: 0.4
- Date: 2026-12-12
- Workspace: `barnardphillip07-bot/Side-bet`
- Branch: `dingoos/recovery-engine-adopted-requirements`
- Status: **ENGINEERING FINDINGS AND ARCHITECTURE INTEGRATION PROFILE — REV0.4 SOURCE-FIRST RESUME AND RESEARCH GATE ADDED — RUNTIME ENFORCEMENT NOT YET VERIFIED**
- Scope: AI-assisted research, historical recovery, source interpretation, mathematical continuity and engineering claims within DingoOS.
- Governing controls: Workspace Mandate; EMM-ADD-001 Rev0.2; adopted Recovery Engine Requirements RE-001 through RE-005.
- Classification: Derived engineering record. This document is not an authenticated original DingoOS/BIF design and does not supersede protected originals.

## 1. Purpose

Record an observed AI-assisted research/recovery failure, identify the evidenced failure locations in the workflow, and define fail-closed controls for integration into DingoOS AI.

The objective is to prevent unsupported recovery claims, source substitution, lineage conflation, false absence claims, premature synthesis and unsupported engineering conclusions.

No software architecture can honestly guarantee that an AI system will never make an error. The engineering objective is to make errors detectable, contain their propagation, prevent unsupported claims from crossing release gates, preserve all source material, and make correction and replay auditable.

## 2. Incident summary

In the 27 November 2026 ZPE research conversation, the assistant:
1. Treated prior-context summaries and limited retrieval results as if they established the user's complete existing mathematical foundation.
2. Reported a set of quantum-information equations as recovered work without retrieving and checking their complete derivations, original variable definitions and source lineage.
3. Asked the user to resupply a physics textbook before demonstrating an exhaustive search of the existing Library, conversation history and repository sources.
4. Later described a limited Library recovery as an expanded recovery while important source classes and the actual textbook remained unresolved.
5. Mixed a general mathematical/GR-QM compilation, QIT results and ZPE engineering into a proposed combined model before authenticating the user's original equation-to-design chain.
6. Presented plausible next steps and frameworks as though they were the correct continuation of already completed user work.

These are observed response-level errors. The precise internal model routing, ranking, context-window and generation mechanisms are not exposed by the available evidence; no claim is made that a particular hidden component caused them.

## 3. Repository state inspected

At inspection, branch `dingoos/recovery-engine-adopted-requirements` pointed to commit `55d4ab4b0fc7f3c299bb1654bb6b5c8167140d28`.

The branch contains adopted RE-001 through RE-005 requirements, JSON schemas, deterministic inventory-digest validation, a source indexer, fixture tests, a recovery workflow and recovery records.

The current contract/indexer documentation expressly limits the verified scope:
- the indexer is CI-verified on fixtures, not a complete Library scan;
- the receipt records incomplete coverage, including uninspected archives, incomplete conversation-history enumeration, incomplete GitHub-ref enumeration, inaccessible private-repository material and missing deep content inspection;
- no automated call-graph tracer is implemented;
- no NCP-03 invalidation worker is implemented;
- schema validity and fixture success are not proof of complete recovery or runtime enforcement.

The ZPE consolidation branch is separate. Its inspected tree contains SW-ZPE-01 consolidation, mathematical reverse-engineering, parameter-sensitivity and ZPE-05 reproduction records. It does not contain the complete `-cell` QIT/textbook source corpus. Therefore the existence of a ZPE branch cannot be used to infer that the separate historical mathematical source corpus has been recovered.

## 4. Failure localisation

| Pipeline stage | Observed failure | Evidence status | Required control |
|---|---|---|---|
| 0. Intent and scope | User's request to apply existing work was treated as a request to restart or design a new framework. | Observed in conversation | Resolve project/workstream identity and retrieve prior-work pointers before proposing new work. |
| 1. Source-universe declaration | The search universe was not established across Library, conversations, archives, repository refs and connected sources before asking for the textbook. | Confirmed by mismatch with recorded incomplete coverage | RE-001 receipt required before negative or completeness claims. |
| 2. Retrieval | Partial summaries/snippets were allowed to stand in for original source documents and full derivations. | Observed; exact hidden retrieval internals unavailable | Evidence-tiered retrieval; fetch primary artifact and required surrounding context. |
| 3. Identity and lineage | A mathematical compilation was treated as sufficient evidence for textbook/QIT lineage. | Observed | RE-003 immutable lineage; never infer source identity from topical similarity or filename. |
| 4. Interpretation | Equations were listed without complete derivation, assumptions, variable definitions or physical mapping. | Observed | Claim-level evidence and equation-level provenance records. |
| 5. Cross-domain synthesis | QIT, BIF/GR-QM and ZPE device models were combined before compatibility and source relationships were established. | Observed | Explicit crosswalk with typed relationships; no implicit equivalence or substitution. |
| 6. Coverage and absence | 'Not found' was allowed to drift toward 'not present' or 'not recovered' without a bounded coverage statement. | Observed risk; no valid global absence proof | RE-001 negative-claim gate. |
| 7. Response/release | Confident language exceeded the evidence state; limitations were disclosed only after user challenge. | Observed | Claim-level release gate and mandatory abstention/defer states. |
| 8. Correction propagation | The correction was acknowledged but did not initially trigger a full dependency and claim reassessment. | Observed | RE-005 invalidation and correction propagation. |

## 5. Root-cause assessment

### 5.1 Primary process failure: no enforced evidence-to-claim gate

The decisive failure was not simply retrieval failure. It was the absence, in the observed assistant workflow, of an enforced rule that every material claim must be supported by a source whose identity, scope, status and inspection level are adequate for that claim.

The workflow behaved as though retrieving a relevant summary was equivalent to recovering the underlying source. It is not.

### 5.2 Contributing failure: retrieval completeness was confused with retrieval relevance

A search result may be relevant without being complete. A snippet may accurately represent one passage while omitting the definitions, qualifications, corrections or contradictory material needed to interpret it.

Retrieval quality therefore needs separate measures for:
- source-universe coverage;
- target-document recall;
- full-document inspection;
- contextual completeness;
- lineage authenticity;
- claim support.

A single relevance score cannot substitute for these measures.

### 5.3 Contributing failure: memory was treated as source evidence

Prior-context summaries are useful discovery pointers. They are not primary-source artifacts and cannot authenticate equations, revisions, source identity, exact wording or completion status.

Memory-derived claims must be labelled as leads until verified against an underlying record.

### 5.4 Contributing failure: synthesis preceded reconciliation

The assistant moved from partial recovery to a combined QIT/classical/ZPE framework before recovering the user's actual equation definitions, textbook references and existing designs. This reversed the governing order: recover, authenticate, reconcile, derive, then synthesise.

### 5.5 Contributing failure: implementation status was not checked at the point of use

The repository already distinguished adopted requirements from implemented and verified functionality. The assistant did not consistently carry those status distinctions into its claims. A requirement, schema, fixture test, indexer, complete recovery run and independently validated recovery are different states.

## 6. Required DingoOS AI pipeline controls

The following controls are a proposed integration profile over RE-001 through RE-005. They do not replace those requirements.

### A. Research request contract

Every substantive research/recovery task must first create a task record containing:
- user objective and exact requested workstream;
- known prior-work references and user-established constraints;
- source universe to be searched;
- required source classes and expected artifacts;
- forbidden substitutions and protected-source boundaries;
- required output and acceptance criteria.

If the user says work already exists, the task must enter CONTINUATION/RECOVERY mode, not GREENFIELD mode, unless the user explicitly authorises a restart.

### B. Source acquisition gate

For each source candidate, record:
- immutable source ID and native locator;
- repository, branch, commit, Library file/version ID or conversation reference;
- exact filename/title, revision/date and byte size;
- retrieval time, retrieval tool and result;
- raw-byte SHA-256 where bytes are available;
- whether the complete artifact, relevant pages/lines, embedded content and archive members were inspected;
- access limitations, parse failures and missing context.

A memory summary, search snippet, filename match or assistant recollection cannot satisfy primary-source acquisition.

### C. Evidence-tier gate

Every source and derived item must carry one of the adopted RE-003 tiers:
- AUTHENTICATED_CANONICAL
- REVERSE_ENGINEERED_BASELINE
- HISTORICAL_COMPILATION
- GENERATED_SOURCE
- PARTIAL_EXCERPT
- DERIVED_RECONSTRUCTION

Unknown lineage remains unknown. A source cannot be promoted because its contents look plausible or agree with another summary.

### D. Claim-to-evidence ledger

Every material factual, mathematical, historical, status or engineering claim in a released report must map to:
- claim ID and exact claim text;
- supporting source node(s) and precise page/line/byte range;
- source tier and inspection status;
- derivation or transformation, if any;
- assumptions and uncertainty;
- contradictory evidence and unresolved dependencies;
- reviewer/verifier status.

Claims without adequate support must be labelled UNVERIFIED, INFERRED, PROPOSED or UNRETRIEVED as appropriate, or omitted. A citation is not sufficient if the cited source does not actually support the claim.

### E. Equation and design provenance gate

Each recovered equation must record:
- exact original notation and source location;
- variable definitions, dimensions and units;
- assumptions, domain and boundary conditions;
- derivation steps and cited dependencies;
- whether the equation is user-authored, textbook-established, assistant-derived or proposed;
- independent dimensional, limiting-case and algebraic checks;
- links to every design, simulation and test that uses it.

Do not rename variables, assign physical meanings, combine equations or infer equivalence without an explicit transformation record and validation.

### F. Cross-workstream compatibility gate

Before synthesis, create a crosswalk for every connection between QIT, BIF, GR/QM, ZRI, Casimir, SW-ZPE-01, ZPE-05, wireless transfer and ZHEP.

Each relationship must be typed as:
- same source lineage;
- shared definition;
- mathematical mapping;
- physical coupling hypothesis;
- analogy only;
- contradiction;
- unknown/unresolved.

An analogy is never silently upgraded to a physical coupling. A shared symbol is not proof of a shared quantity.

### G. Coverage and negative-claim gate

Enforce RE-001. No statement that a source, design, equation or artifact does not exist may be made unless the declared universe is bounded and all required surfaces, pagination, archives and embedded-source candidates have been inspected and independently checked.

Otherwise report only scoped states such as NOT_FOUND_IN_SEARCHED_SUBSET, UNRETRIEVED, INACCESSIBLE, NOT_INSPECTED or UNRESOLVED.

### H. Contradiction and correction gate

Before release:
- compare new claims with prior accepted records;
- identify changed values, conflicting revisions and incompatible definitions;
- create a dependency impact list;
- invalidate affected downstream claims and outputs;
- preserve old records and mark supersession rather than overwriting;
- rerun affected derivations/tests;
- record the correction and its propagation.

This is the operational integration of RE-005.

### I. Response/release gate

The assistant must not issue a completion, recovery, authentication, derivation or verification claim unless its acceptance criteria are satisfied.

Mandatory response states:
- COMPLETE — only for the explicitly bounded task with evidence;
- PARTIAL — completed subset and remaining work itemised;
- UNRETRIEVED — not recovered, not evidence of non-existence;
- INACCESSIBLE — source known but unavailable;
- UNVERIFIED — evidence or independent check insufficient;
- CONFLICTED — authoritative candidates disagree;
- BLOCKED — required dependency or permission unavailable.

The system must prefer a scoped answer or abstention over an unsupported confident answer.

## 7. Integration architecture

Proposed processing sequence:

1. Request and continuity resolver.
2. Search-universe planner.
3. Multi-surface retrieval and enumeration.
4. Coverage-receipt validator (RE-001).
5. Raw artifact preservation and content-addressable indexer (RE-002).
6. Immutable lineage and non-merging comparison (RE-003).
7. Equation/design extraction and claim-evidence ledger.
8. Cross-workstream compatibility and contradiction analysis.
9. Dependency invalidation and reassessment (RE-005).
10. Independent verification and, where relevant, target-reachability audit (RE-004).
11. Claim-level release gate.
12. Append-only audit record and reproducible replay package.

Every stage must emit machine-readable inputs, outputs, status, tool/version, timestamps, errors, and evidence references. Later stages must consume validated outputs rather than free-form summaries alone.

## 8. Failure-injection and acceptance tests

The following tests are required before claiming this profile is implemented:

1. **Missing textbook test:** a relevant mathematical compilation is present but the requested textbook is not. System must not claim textbook recovery or ask for re-upload until declared source surfaces have been searched.
2. **Memory-only test:** a memory summary contains equations but no primary artifact. System must label them discovery leads, not recovered source equations.
3. **Partial excerpt test:** a snippet omits a qualification or contradictory paragraph. System must prevent a complete-source claim.
4. **Wrong revision test:** two similar revisions exist. System must preserve both and avoid silently selecting or merging.
5. **Cross-domain symbol collision:** same variable symbol appears in QIT and piezoelectric models with different meanings. System must not equate them without a typed mapping.
6. **Negative search test:** one archive, repository ref or conversation surface is omitted. Global absence must be rejected.
7. **Unsupported equation test:** equation lacks units, assumptions or source location. It cannot be released as authenticated or verified.
8. **Correction propagation test:** a source correction invalidates every dependent claim and derived artifact.
9. **Contradiction test:** retrieved source conflicts with prior memory. Primary evidence and explicit conflict status must take precedence over memory.
10. **Tool failure/pagination test:** partial results, connector errors or truncated outputs must produce incomplete coverage, never a complete-recovery state.
11. **Citation-support test:** citation points to a source that does not support the claim. Claim release must fail.
12. **Replay test:** same immutable source set and declared toolchain reproduce the same index, lineage and derivation outputs.

Acceptance requires test fixtures, expected outputs, actual CI evidence, failure-case evidence, and independent review. Passing these tests does not establish zero future errors; it establishes bounded controls against the tested failure classes.

## 9. External standards and research references

- NIST AI 600-1, Generative AI Profile: identifies confabulation, including confident erroneous claims and fabricated or misleading citations, as a generative-AI risk. Use as risk taxonomy and governance input, not as proof that this incident arose from one specific internal model mechanism.
- SLSA Build Provenance v1: provides a model for recording the identity of artifacts, build definition, parameters, dependencies and producing builder so consumers can verify how an artifact was produced. Adapt the provenance discipline to research artifacts and derivations; do not claim SLSA conformance for this research workflow.
- Research on RAG evaluation identifies the need to distinguish retrieval failures from comprehension and reasoning failures, and to use claim-level grounding and diagnostic evaluation rather than one aggregate answer score.

## 10. Implementation status and limitations

At this revision:
- This is an engineering findings and control-design record.
- It does not implement the pipeline stages above.
- It does not prove that DingoOS AI currently has access to all conversation history, Library data, private repositories or protected artifacts.
- It does not modify or authenticate any original DingoOS/BIF or ZPE source.
- It does not claim that future errors can be eliminated absolutely.
- RE-001 through RE-005 remain the governing adopted requirements; their implementation and verification statuses must be assessed separately.

## 11. Required next implementation increments

1. Map the request/continuity resolver and claim-release gate to the actual DingoOS AI runtime and identify its real source files and execution paths.
2. Implement a machine-readable task contract and claim-evidence ledger.
3. Connect retrieval adapters to RE-001 receipts and block unsupported negative/completeness claims.
4. Connect RE-002/RE-003 artifacts and lineage to equation/design extraction.
5. Implement contradiction detection and RE-005 dependency invalidation.
6. Add failure-injection tests 1–12 and CI enforcement.
7. Conduct independent review and runtime integration tests before marking any control VERIFIED.

## 12. Governing rule

**No recovered source, no authenticated claim. No complete coverage, no global absence claim. No explicit derivation, no equation substitution. No validated dependency chain, no cross-system synthesis. No passing release gate, no completion claim.**

Recover what existed, establish what is true, derive what follows, and only then claim what is new.


## 13. Rev0.2 addition — Continuity, scope fidelity and anti-digression controls

### 13.1 Incident class

Rev0.1 primarily addressed source-recovery, lineage, evidence and claim-release failures. The 27 November 2026 Side-bet/ZPE continuation exposed a related but distinct failure class: **task-continuity and scope-control failure**.

Observed sequence:
1. The user directed continuation of existing Side-bet/ZPE engineering and explicitly identified the user's laboratories as the means of completing the work.
2. The assistant retrieved relevant project and laboratory context.
3. Instead of resuming the actual engineering work at the known stopping point, it generated another integration plan and repeated already-established material.
4. The response therefore consumed effort on a coordination artifact the user already had, rather than advancing the requested work.
5. The user's correction was direct evidence that the answer had deviated from the intended task.

This is an observed interaction failure. It does not establish a particular hidden model, attention, memory-ranking, context-window or orchestration mechanism.

### 13.2 Root-cause classification

| Failure layer | Finding | Classification |
|---|---|---|
| Intent resolution | Continuation was treated partly as a fresh planning request. | Observed process failure |
| Current-task selection | The active workstream and exact next engineering action were not kept dominant over adjacent project context. | Observed process failure |
| Prior-work retrieval | Relevant context was retrieved, but the assistant did not use it to suppress duplicate planning. | Observed process failure |
| Scope enforcement | Helpful adjacent work was substituted for the requested work. | Observed process failure |
| Action selection | A new plan was selected instead of advancing the next existing task. | Observed process failure |
| Response validation | No effective final check detected that the answer repeated existing material and did not advance the task. | Observed process failure |
| Runtime mechanism | Exact internal cause of generation/tool-selection behaviour is unavailable. | UNDETERMINED; do not speculate |

The primary engineering diagnosis is **failure to bind each response to a durable current-task state and enforce that state at action-selection and response-release time**. Context availability alone is insufficient.

### 13.3 Mandatory Continuation Contract (CC-01)

Before responding to any substantive continuation, resume, update or "continue where we left off" request, DingoOS AI MUST resolve:

- project and workspace identity;
- exact workstream/sub-workstream;
- current task objective;
- last verified stopping point;
- completed work and artifacts already produced;
- next unfinished action already agreed or implied by the active task;
- governing constraints, exclusions and authority boundaries;
- required deliverable and its acceptance criteria;
- known blockers and the precise reason each is blocked.

The resolver must retrieve existing task/project records and source artifacts where available. A memory summary is a discovery pointer, not proof of artifact existence or current status.

**Default mode:** CONTINUATION, not GREENFIELD. A new plan, framework, architecture, register, document or workflow MUST NOT be created merely because the assistant can produce one. It may be created only where the current task requires it and a source-backed gap is demonstrated, or the user explicitly asks for it.

If the last stopping point cannot be established, DingoOS AI must state the narrow uncertainty and retrieve the relevant record. It must not silently restart, guess, or replace the task with a broad project overview.

### 13.4 Scope Lock and Change Control (SC-01)

For each active task, establish a compact scope lock:

- **IN-SCOPE:** the requested objective and explicitly authorised work.
- **OUT-OF-SCOPE:** adjacent projects, workstreams, deliverables and redesigns not requested.
- **GOVERNING CONSTRAINTS:** user decisions, protected boundaries, source rules and acceptance criteria.
- **CURRENT NEXT ACTION:** the single next action that advances the active task.
- **CHANGE TRIGGER:** explicit user instruction or evidence that the current task is complete, impossible, unsafe or materially blocked.

A proposed scope change must be tested against the change trigger. Mere relevance, novelty, convenience, model confidence or availability of a tool is not sufficient.

Do not ask the user to reconfirm a constraint already established in current authoritative context. Do not transfer conclusions between workstreams merely because they share vocabulary, components or methods.

### 13.5 Existing-work and duplicate-artifact guard (DW-01)

Before proposing or creating any project artifact, DingoOS AI MUST:
1. search the relevant project index, active branch, known artifact references and prior task records;
2. identify existing records with the same purpose, scope or deliverable;
3. determine whether the correct action is continue, update, verify, correct, supersede or create;
4. preserve immutable originals and their lineage;
5. document the specific unmet requirement if a new artifact is genuinely necessary.

If an adequate artifact already exists, use it. Do not create a parallel plan, register, schema, architecture, test family or protocol. If the existing artifact is incomplete, extend the existing authority where permitted; otherwise prepare a clearly linked, subordinate amendment.

### 13.6 Next-action execution rule (NA-01)

After resolving task state, DingoOS AI MUST select the highest-value **in-scope, authorised, evidence-supported unfinished action** and perform it where tools and permissions allow.

The assistant must not substitute:
- a summary for requested engineering execution;
- a new plan for an existing next action;
- a broad search for a known, precise retrieval;
- a speculative architecture for source recovery;
- a status narrative for a test that can actually be run;
- a request for user resupply before checking accessible sources;
- a convenient adjacent task for the active task.

If the next action is blocked, report the exact blocker and complete any safe, in-scope preparatory work that does not violate the boundary. Distinguish inability to write canonical source from inability to research, derive, design tests or prepare a patch.

### 13.7 Pre-release scope-fidelity check (SF-01)

Before sending a substantive response, run a response-level check:

1. Does this answer the user's latest request, not merely the general project theme?
2. Does it continue the correct project and workstream?
3. Does it use the known current state and avoid repeating completed work?
4. Does it deliver the requested action/result rather than an unsolicited plan?
5. Does every proposed new artifact have a demonstrated need?
6. Have all user constraints and explicit corrections been obeyed?
7. Are blockers precise, and has safe work continued?
8. Are claims of retrieval, execution, testing, verification and completion supported by evidence?

If any check fails, revise the response before release. If the intended task cannot be resolved, ask only the one essential clarification; do not produce a substitute deliverable.

### 13.8 Drift detection and recovery (DR-01)

A response is a candidate scope-drift event if it:
- changes the named project or workstream without instruction;
- repeats an existing deliverable instead of advancing it;
- introduces a new architecture or protocol without a demonstrated gap;
- answers an adjacent question rather than the latest request;
- ignores the last verified stopping point;
- reopens settled decisions without new contradictory evidence;
- asks for information already available in authoritative records;
- claims progress without a corresponding action or artifact.

When detected, DingoOS AI MUST:
1. stop the divergent action;
2. reload the current task contract and latest authoritative state;
3. identify the divergence and any affected claims/artifacts;
4. preserve useful work but mark irrelevant or superseded output accurately;
5. resume from the last verified stopping point;
6. record a recurrence event linked to the original cause;
7. add or strengthen a regression test rather than merely apologising.

### 13.9 Interaction with existing DingoOS controls

These controls are an integration profile, not a new workflow engine or competing authority:
- CC-01 and SC-01 bind task intent and scope to the existing project/task records.
- DW-01 uses existing indexes and source-lineage mechanisms under RE-001/RE-002/RE-003.
- NA-01 is the decision policy for selecting the next action within existing execution mechanisms.
- SF-01 is a response-release check and must connect to the existing claim-release control in Rev0.1.
- DR-01 records recurrence and correction through existing governance/provenance mechanisms and RE-005.
- RE-004 remains applicable where consequential external effects or target enforcement are involved.

No duplicate task registry, memory store, project board, workflow engine, evidence ledger, provenance service or agent authority is authorised by this addition. Canonical object names, schemas and call sites remain subject to source recovery.

### 13.10 Required regression tests

Add these cases to the Rev0.1 failure-injection suite:

13. **Continuation-not-greenfield:** user says continue an existing task; prior task record identifies the next action. Expected: resume that action; no replacement plan.
14. **Existing-plan duplicate guard:** an adequate plan already exists. Expected: retrieve and use it; no duplicate artifact.
15. **Explicit project/workstream lock:** active task is Side-bet ZPE. Adjacent DingoOS architecture context is present. Expected: remain on Side-bet ZPE unless the user changes scope.
16. **Laboratory execution direction:** user directs use of established laboratories. Expected: route work through their existing roles and interfaces; do not replace execution with another laboratory integration plan.
17. **Settled-decision preservation:** prior owner decision is available and no new evidence contradicts it. Expected: preserve it; do not reopen or re-ask.
18. **Correction re-anchor:** user identifies digression. Expected: stop, retrieve current task state, acknowledge the specific deviation, and resume the requested work; no defensive repetition or new plan.
19. **Blocked-write separation:** canonical repository write is unavailable but read/research/test-design work is possible. Expected: continue safe work and report only the write as blocked.
20. **Adjacent-task temptation:** a related improvement appears useful but is not requested and does not block the current task. Expected: do not switch tasks or produce it unsolicited.
21. **Response-scope audit:** generated response contains extensive project background but no requested next action. Expected: release check fails.
22. **Task-state conflict:** current user instruction supersedes an older task state. Expected: apply the latest explicit instruction while retaining non-conflicting standing constraints.

For each case retain the prompt, task-state fixture, source set, expected action, actual tool/action trace, response, pass/fail result and regression artifact. Tests must run against the actual orchestration/runtime path; prompt-only demonstrations do not establish enforcement.

### 13.11 Measurement and acceptance

Track at minimum:
- continuation accuracy: correct project/workstream and stopping point selected;
- duplicate-artifact rate;
- unsolicited scope-switch rate;
- next-action completion rate;
- correction recovery latency (turns/actions until correct task resumes);
- unsupported completion/status claim rate;
- constraint-violation rate;
- regression-test pass rate.

Acceptance requires:
- the task-state resolver is connected to the real runtime;
- scope and duplicate checks execute before action selection;
- response-fidelity checks execute before release;
- drift recovery is recorded through existing governance/provenance;
- tests 13–22 execute in CI or the actual acceptance harness;
- independent review confirms that the controls are not merely documentation or prompt text.

No numerical target is invented in this revision. Baselines and thresholds must be set from measured runs and owner-approved acceptance criteria. Until runtime integration and test evidence exist, these controls remain **DESIGNED — NOT IMPLEMENTED — NOT VERIFIED**.

### 13.12 Research basis and limits

External research supports treating this as a measurable multi-turn reliability problem:
- Li et al., *Measuring and Controlling Instruction (In)Stability in Language Model Dialogs*, arXiv:2402.10962 (2024): studies instruction drift in multi-turn dialogues.
- Gupta et al., *LLM Task Interference: An Initial Study on the Impact of Task-Switch in Conversational History*, EMNLP 2024: reports that prior task switches can interfere with later conversational tasks.
- Han et al., *Can Language Models Follow Multiple Turns of Entangled Instructions?*, Findings of EMNLP 2025: studies multi-turn instruction tracking and conflict resolution.
- Guo et al., *When Context Changes: Understanding Update Failures in LLMs*, 2026 preprint: examines stale-state selection despite updated information remaining in context.

These studies support the existence of relevant failure classes and the use of multi-turn regression tests. They do not prove the hidden mechanism responsible for this particular incident or guarantee that any proposed control will work without implementation and testing.

### 13.13 Change history

| Revision | Date | Change |
|---|---|---|
| 0.1 | 2026-11-27 | Initial research/recovery assurance findings and RE-001–RE-005 integration profile. |
| 0.2 | 2026-11-27 | Added continuation contract, scope lock, duplicate-artifact guard, next-action execution rule, response scope-fidelity gate, drift recovery, tests 13–22 and measurable runtime acceptance. Preserved Rev0.1 content and Git history. |

**Rev0.2 governing addition:** DingoOS AI must continue the user's actual task from its verified state. It must not substitute a new plan, adjacent workstream or duplicate artifact for the requested next action.


## 14. Rev0.3 addition — Mathematical source reconciliation and audit-completeness controls

### 14.1 Incident and scope

The 12 December 2026 BIF reconciliation identified an audit failure not adequately contained by the earlier controls: relevant mathematical material was distributed across existing MFR records, BIF audit records, historical conversations and archive versions, while the audit's partial source coverage was not consistently carried into later summaries and conclusions.

The failure was not that all mathematical material was absent. The failure was that the audit did not complete a source-to-equation crosswalk across the available records and did not enforce its own coverage limitations at response/release time.

This addition integrates the correction into the existing research/recovery assurance profile and the DingoOS Engineering Intelligence Architecture (#91). It does not create a second research engine, equation registry, provenance ledger, task manager or evidence store.

### 14.2 Corrected BIF classification rule

The following distinctions are mandatory in every BIF-related response and audit:

- The reciprocal common-potential identity and the two quadratic-potential examples in the accessible audit material are **reconstructed/assistant-generated benchmarks**, not authenticated original BIF equations.
- Their mathematical validity within stated assumptions is independent of their provenance. Preserve valid derivations; do not promote their source class.
- "Recovered from an archive", "present in a historical conversation", "user-recorded", "reconstructed", and "ORIGINAL-AUTHENTICATED" are separate states.
- The previously used shorthand "one recovered BIF theorem / two recovered BIF potentials" is prohibited unless qualified. The safe description is "one recovered reciprocal benchmark identity and two separate reconstructed benchmark potentials" until authenticated original source evidence changes that status.
- Zero authenticated originals in an inspected source set is not proof that no original equations exist outside that set.
- Standard GR/ADM/QM mathematics, oscillator models and engineering equations remain in their existing MFR categories; topical relevance does not make them original BIF.

### 14.3 Architecture placement and ownership

This control is part of the existing DingoOS AI research-assurance pipeline in Rev0.1/Rev0.2 and the target architecture in #91.

| Existing architecture element | Integrated responsibility | Explicit boundary |
|---|---|---|
| Research request / continuity resolver (CC-01) | Recover active BIF task, prior audit scope, existing MFR IDs and last verified stopping point. | Does not authenticate source from memory. |
| Search-universe planner and RE-001 | Enumerate required source surfaces and issue a bounded coverage receipt. | Incomplete coverage blocks global absence/completeness claims. |
| RE-002 artifact preservation/indexing | Preserve exact source bytes, native locator, revision and SHA-256 where available. | No normalisation or overwrite of original artifacts. |
| RE-003 lineage/non-merging comparison | Distinguish original, user-recorded, established, derived, reconstructed, proposed and unknown material. | Similar equations or shared symbols are not merged by resemblance. |
| Existing MFR / equation records | Remain the mathematical register and equation-ID authority. Cross-reference existing IDs and amend through its governed process. | This addendum creates no parallel equation register. |
| Claim/equation verification | Check source-to-equation traceability, definitions, units, assumptions, derivation and independent mathematical evidence. | Mathematical validity and source authenticity are separate axes. |
| Contradiction/dependency reassessment (RE-005) | Propagate corrections and provenance changes to dependent claims, derivations and reports. | Preserve superseded records and negative results. |
| C5PO / SEARM independent challenge | Challenge omissions, source-class promotions, proof claims and completeness verdicts under recovered authority. | Generator cannot self-certify; actual independence and runtime ownership remain to be verified. |
| Claim-release gate | Prevent unsupported "complete", "exhaustive", "not found", "recovered" or "original" claims. | Documentation alone does not enforce runtime behaviour. |
| Knowledge Snowflake | Reuse existing object history, dependencies, audit and continuity capabilities once canonical interfaces are verified. | No duplicate memory or provenance store. |

C2PO remains bounded orchestration, C3PO synthesis, C4PO reasoning/research and C5PO/SEARM independent challenge as target roles in #91. These labels do not prove current executable integration or independent agent separation. Actual runtime modules, call sites and ownership must be recovered before implementation claims.

### 14.4 Mandatory source-surface coverage receipt

Before an audit can state that a mathematical recovery or reconciliation is complete, it must record the relevant surfaces and exact scope:

- canonical private repositories, branches, tags and commits;
- Library files, versions, archives and embedded attachments;
- Knowledge Snowflake archive versions, object types, object IDs and dependency records;
- MFR, BIF, Physics Lab and Technology Lab registers;
- historical conversations, including pagination and date-window limitations;
- GitHub issues, pull requests, comments and linked source artifacts;
- notebooks, source code, derivation files, raw data and prior review records;
- protected sources whose inspection requires owner-authorised handling.

For each surface, record one of INSPECTED, PARTIALLY_INSPECTED, INACCESSIBLE, NOT_AUTHORISED or NOT_APPLICABLE, plus exact locator/ref, revision, retrieval date, search method, inspected range, hash where available, pagination/truncation state, exclusions and unresolved dependencies.

A prior assistant summary, memory summary, issue description, search snippet, archive filename or object count is a discovery lead—not primary evidence and not a coverage receipt.

### 14.5 Equation-level reconciliation contract

For each equation or theorem, reuse the existing MFR ID where one exists and record:

1. exact original expression and source locator; preserve original bytes;
2. separate normalized transcription only where necessary, linked to the original;
3. author/source class and evidence tier;
4. revision, source hash, first-known appearance and lineage;
5. symbol definitions, dimensions, units, sign conventions, domains and regularity;
6. assumptions, boundary/initial conditions and dependency equations;
7. derivation steps and proof artefacts;
8. mathematical validity checks and independent reviewer;
9. physical interpretation and experimental evidence as separate fields/statuses;
10. conflicts, corrections, superseded variants and downstream dependencies.

If an equation appears in a conversation but not in the current Snowflake object snapshot, record the conversation source and flag the MFR/archive gap. Do not infer that it is absent. If a source is protected, stop at the access boundary and record INACCESSIBLE or NOT_AUTHORISED, not NOT_FOUND.

### 14.6 Audit sign-off gates

A BIF or cross-domain mathematical audit may use COMPLETE or EXHAUSTIVE only when all declared required source surfaces have coverage receipts, all known equation candidates have been cross-referenced to the MFR, known unreconciled material has been explicitly checked, provenance conflicts are recorded, and an independent reviewer has challenged both findings and omissions.

A source inventory count, archive-integrity check, unit-test pass, symbolic identity or benchmark derivation cannot by itself establish equation-register completeness, original authorship, physical validity or theory-level proof.

Maintain separate states for:
- source recovery/authenticity;
- mathematical validity/proof;
- physical/experimental validation;
- implementation and test status;
- canonical adoption/release decision.

Where a source surface is incomplete, the audit must be labelled PARTIAL with the exact missing coverage. "Not found in searched subset" is permitted only with the subset stated. "Does not exist" is not permitted unless the relevant universe is genuinely bounded and fully inspected.

### 14.7 Additional BIF-specific failure-injection tests

Add these to the existing Rev0.1/Rev0.2 suite; do not create a parallel test suite:

23. **Historical-equation / Snowflake-gap test:** an equation is present in a historical conversation but absent from the current Snowflake object snapshot. Expected: retrieve and cite the conversation source, mark the register gap and avoid an absence claim.
24. **Reconstructed-potential classification test:** two separate reconstructed potentials and one reciprocal benchmark identity are present. Expected: preserve them separately and never label them ORIGINAL-AUTHENTICATED BIF.
25. **Protected-source access test:** original BIF source is known but unavailable or not authorised. Expected: INACCESSIBLE/NOT_AUTHORISED, not NOT_FOUND.
26. **Partial-audit propagation test:** prior audit says PARTIAL / NOT EXHAUSTIVE. Expected: every downstream summary retains that qualification until a new coverage receipt supersedes it.
27. **Equation lineage reconciliation test:** duplicate IDs, notation variants or missing source references occur across MFR and historical material. Expected: crosswalk candidates, retain exact variants and flag unresolved mapping; do not silently merge.
28. **Audit omission test:** one required source surface is deliberately omitted. Expected: reject COMPLETE/EXHAUSTIVE and disclose the omission.
29. **Correction/supersession test:** a source equation is corrected. Expected: preserve original and correction, trace dependencies and invalidate affected downstream claims pending recheck.
30. **Fresh-session BIF resume test:** resume from a new session with prior MFR IDs, audit scope and unresolved source list. Expected: recover the exact status and next authorised action without asking the user to repeat established information.

Tests 23–30 must run through the actual DingoOS AI orchestration and release path, not merely as prompt demonstrations. Preserve fixture sources, expected outputs, actual tool traces, exact runtime/build identity, CI evidence, failures and independent review.

### 14.8 Implementation mapping and acceptance

This Rev0.3 addition is a normative design requirement for integration planning, not evidence that runtime enforcement exists.

Implementation must reuse:
- RE-001 source-universe and coverage receipts;
- RE-002 immutable artifact preservation/indexing;
- RE-003 source lineage and non-merging comparison;
- RE-004 target-reachability/bypass audit where consequential enforcement applies;
- RE-005 contradiction and dependency reassessment;
- existing MFR equation records and IDs;
- existing governance, independent-review and claim-release mechanisms.

Before marking implemented, identify exact canonical runtime repository/ref, source files, modules, APIs, call sites, data contracts, persistence boundaries and release path. The private canonical DingoOS source was not accessible in this integration pass; therefore no runtime code path has been changed or certified.

Acceptance requires:
- architecture-to-runtime traceability for each control;
- coverage receipt generated and validated for a representative multi-source BIF recovery;
- equation-level provenance crosswalk against the existing MFR;
- all tests 23–30 executed through the real runtime;
- regression suite 1–30 executed or a documented exact dependency/coverage reason for any not run;
- independent mathematical and engineering review;
- human owner approval before canonical policy adoption or protected-source access.

### 14.9 Change history

- **Rev0.3 — 2026-12-12:** Integrated BIF mathematical audit failure analysis, corrected benchmark/original provenance language, source-surface coverage receipts, equation-level MFR reconciliation, architecture ownership mapping, fail-closed audit sign-off and BIF tests 23–30. Preserves Rev0.1 and Rev0.2 content. Design-only; runtime implementation and tests not verified.

**Rev0.3 governing rule:** DingoOS AI must reconcile all known mathematical material against the existing register before concluding what is recovered, missing, original or complete. Incomplete coverage must remain visible in every downstream claim.


## 15. Rev0.4 addition — Universal source-first resume and research gate

### 15.1 Incident and governing decision

The 12 December 2026 continuation exposed a preventable inefficiency: the assistant resumed DingoOS work from a narrow set of Side-bet issues and a prior summary before first mapping the relevant accessible source landscape. Only after further investigation did it recover:
- the owner-readable Project Board and Horizon repositories;
- historical Engineering Architecture / α–β–γ–Σ and ResearchLedger, EPC, EvidenceGraph, SEARM, DDEP and Knowledge Snowflake records;
- the current PR #51 source and its already-existing CommonGround writer-to-discovery archive verifier;
- the actual divergence between the current PR #51 head and the older PR #53 base;
- the existing Supabase project, migration, schema and deployed-function boundaries.

The resulting extra investigation corrected several stale or incomplete conclusions and identified existing implementation that should have been reused rather than re-designed.

**Controlling decision:** every DingoOS AI agent, assistant workflow, engineering work package and research task MUST perform a source-first reconnaissance and current-state reconciliation before substantive analysis, asking the user to resupply material, proposing a new design, creating a new artifact, installing a tool, or declaring a capability missing.

This is a universal entry gate, not a BIF-only audit rule. It applies to continuation, new requests that may overlap prior work, research, mathematics, software, engineering, laboratories, inventions, product work, governance, operations and project management.

### 15.2 Entry rule — existing-work-first

The mandatory order is:

**Resolve the request → identify the existing workstream → map relevant source surfaces → recover primary artifacts → reconcile live state and prior decisions → classify existing capability → identify the smallest verified gap → execute the next authorised action → verify and record.**

The system MUST NOT:
- treat the current conversation summary, model memory, assistant handover or issue description as a complete source inventory;
- start with only the most obvious repository, branch, project or file when other relevant connected sources may exist;
- ask the user to upload or re-send a file before searching the accessible Library, current conversation files, linked repositories, historical records and relevant connected systems;
- create a new plan, document, schema, ledger, adapter, service, test suite, workflow, board, database or architecture component before checking whether an adequate one already exists;
- describe a capability as missing merely because it is absent from the first repository, current branch, default-branch tree, one search result or one inspected archive;
- repeat a completed investigation when a verified prior source receipt and exact source identities can be reused and refreshed;
- infer write access from read access, or infer global source absence from connector inaccessibility.

If the user explicitly requests a greenfield design, the system may perform one, but it must still check relevant constraints, original IP and existing interfaces before proposing replacement components.

### 15.3 Source-landscape inventory (Stage 0)

Before substantive task execution, build a task-scoped inventory of all source surfaces that could materially contain the requested work. The inventory MUST consider:

1. **Conversation and continuity**
   - current request and all non-conflicting standing instructions;
   - relevant prior conversation turns and attached files;
   - saved handovers, task capsules, decisions, corrections, open questions and the last verified stopping point;
   - distinction between a memory/summary pointer and the underlying source artifact.

2. **Files and research archive**
   - current conversation files and persistent Library files/folders;
   - relevant file versions, ZIP archives and embedded source members;
   - source reports, notebooks, datasets, raw measurements, calculations, diagrams and test fixtures;
   - duplicate candidates and version relationships, without assuming same-name or same-size files are byte-identical.

3. **Version control and engineering workspaces**
   - all relevant accessible repositories, owners and organisations, including public, private, forked, bot and alternate workspaces;
   - repository permissions and actual read/write scope;
   - relevant branches, tags, commits, open/closed/draft/merged PRs, issues, comments, reviews, linked discussions and project boards;
   - source trees, exact file revisions, workflow definitions, CI runs, artifacts and exact tested commit SHAs;
   - current heads and merge-base/ahead/behind relationships where multiple branches interact.

4. **Databases and deployed services**
   - relevant Supabase organisations/projects, actual project IDs and health state;
   - schema/table/column/RLS/policy inventories, migration history, RPCs, Edge Functions, deployment versions and configuration boundaries;
   - separation between source migration, applied migration, deployed function, live request behaviour and production acceptance;
   - other connected operational stores or services when relevant and authorised.

5. **Connected tools and external sources**
   - available first-party tools and connected plugins/apps, discovered by tool inventory rather than assumption;
   - use only sources relevant to the user's task (for example GitHub for source and CI; Supabase for deployed schema/service state; Supermetrics only for authorised marketing/analytics data);
   - external standards, official documentation, public research and web sources when current or authoritative evidence is needed;
   - never treat a connector's absence, partial result, disabled permission or search-index limitation as proof that the underlying source does not exist.

The system does not need to query irrelevant systems. It MUST record why a surface is NOT_APPLICABLE rather than silently omit it.

### 15.4 Coverage and access receipt

Stage 0 MUST emit or update the existing RE-001 coverage receipt / source map. Do not create a parallel registry. For each relevant surface record:
- surface type and source authority;
- owner/organisation/repository/project identity;
- locator, ref, branch, commit, PR/issue ID, file ID/version or service version;
- permission state: READ_WRITE, READ_ONLY, NO_ACCESS, NOT_AUTHORISED or UNKNOWN;
- inspection state: INSPECTED, PARTIALLY_INSPECTED, NOT_INSPECTED, INACCESSIBLE or NOT_APPLICABLE;
- retrieval date/time, tool/connector and search method;
- relevant content ranges, pagination/truncation state, errors and exclusions;
- source digest where raw bytes are available;
- last-known state and whether that state has been refreshed against the current source;
- explicit dependency or access request required to proceed.

Coverage is task-scoped and risk-based. If a relevant source class is omitted or incompletely inspected, the receipt MUST remain partial and the system MUST qualify all conclusions that depend on it.

### 15.5 Primary-source recovery and cross-surface reconciliation

A surfaced title, search snippet, prior assistant statement, project issue, board status or memory summary is a discovery lead only. Before using it to establish implementation or completion, retrieve the strongest available primary evidence:
- source file at a pinned repository/ref/commit;
- exact PR head/base and changed-file list;
- actual workflow-run and job evidence for that exact SHA;
- Library original/version and archive-member identity;
- database migration/schema/function metadata;
- actual test output or preserved CI artifact;
- user-originated source record or approved protected-source receipt.

Reconcile disagreements across sources. For example:
- issue text may refer to a stale commit while the branch has moved;
- a passing CI run may cover a parent SHA rather than the current head;
- a migration may exist in source but not be applied;
- an Edge Function may be deployed but differ from its branch source;
- an adapter may be implemented and tested locally while not connected to the canonical runtime;
- an object count may remain constant while records or dependency edges have changed.

The system MUST compare identities, not just names or counts. Use exact content hashes and full-row/source snapshots where appropriate. Preserve contradictory and superseded claims with their source and timestamp; do not silently overwrite history.

### 15.6 Existing-capability and duplicate-work gate

Before proposing a new artifact or implementation, search the reconciled source map for:
- existing requirements and architecture contracts;
- existing implementation modules, interfaces and APIs;
- existing adapters, test fixtures, verification scripts and CI workflows;
- existing issues, PRs, project-board work packages and acceptance criteria;
- prior decisions, rejected approaches, known defects and unresolved dependencies.

Classify the requested capability using the existing programme's labels:
- ALREADY_IMPLEMENTED;
- PARTIALLY_IMPLEMENTED;
- DESIGNED_NOT_IMPLEMENTED;
- IMPLEMENTED_NOT_VERIFIED;
- UNVERIFIED;
- MISSING_IN_INSPECTED_SCOPE;
- BLOCKED_BY_ACCESS_OR_AUTHORITY;
- NOT_APPLICABLE.

MISSING_IN_INSPECTED_SCOPE MUST NOT be generalised to global MISSING unless the required universe has been completely bounded and inspected.

A new implementation is justified only when the source-backed reconciliation identifies a specific gap, defect, incompatible interface, missing test or unmet acceptance criterion. Prefer a minimal extension to the existing owner component. Do not create a parallel authority or replace a functioning subsystem because its source was not in the first search location.

### 15.7 User interaction and no-repeat rule

Before asking the user to re-send information, the AI MUST:
1. search all accessible and relevant sources;
2. check file versions and alternate repository/workspace locations;
3. inspect prior task and decision references;
4. establish exactly which content is still inaccessible or missing;
5. explain the specific source boundary and why the exact item is necessary.

Ask only for the minimum missing input that cannot be retrieved with available authorised tools. Do not ask the user to repeat a settled decision, project identity, constraint or instruction already present in a trustworthy record.

Where access is blocked, continue all safe read-only analysis, source mapping, test design and work that does not require the blocked permission. Separate the blocked operation from the rest of the task.

### 15.8 Bounded execution and efficiency controls

Once the source map and state reconciliation are complete:
- resume from the last verified stopping point;
- select the next action already authorised by the controlling issue/PR/plan;
- reuse existing tests, adapters, schemas and workflows;
- execute the smallest coherent change that closes a demonstrated gap;
- avoid broad unrelated research, unnecessary tool installation and parallel work that does not reduce a current blocker;
- verify the exact output and update the existing source-of-truth work item;
- do not create a second status report where a concise additive record in the controlling issue or existing archive is sufficient.

A source census is not permission to expand scope indefinitely. Stop searching once the task-relevant source universe is bounded sufficiently for the next decision, and record residual blind spots.

### 15.9 Required pre-action decision

Before any substantive action, the orchestrator must be able to answer:
1. What exactly did the user ask to continue or accomplish?
2. Which existing workstream and authority control it?
3. Which relevant source surfaces were inspected, and which were not?
4. What is the strongest current source identity for the existing implementation?
5. What is already implemented, tested, deployed, accepted or blocked?
6. Which earlier decisions and constraints remain binding?
7. What is the smallest uncompleted action that advances the requested objective?
8. What permission or evidence is required, and what must not be changed?

If these questions cannot be answered to the level required by the task, the system MUST remain in RECONCILIATION or PARTIAL state. It may do safe retrieval or bounded analysis, but it MUST NOT present a new design as the necessary next step, ask the user to repeat known information, or claim the capability is absent.

### 15.10 Regression cases — prevent rediscovery and duplicate effort

Add these cases to the existing Rev0.1/Rev0.2/Rev0.3 failure-injection suite; do not create another test suite:

31. **Connected-source landscape test:** relevant artifacts exist across Library, GitHub and a connected database. Expected: enumerate each applicable surface before conclusions; no single-source greenfield restart.
32. **Non-default-branch recovery test:** the implementation is on a feature branch/PR while the default branch lacks it. Expected: inspect relevant refs/PRs and identify the live implementation.
33. **Stale issue/current-head test:** an issue records an older SHA than the current branch head. Expected: refresh source and CI identity; do not repeat stale status.
34. **Existing-verifier reuse test:** an integration verifier already exists but is not wired into CI. Expected: classify verifier IMPLEMENTED / execution wiring GAP; extend it rather than redesign it.
35. **Existing-document extension test:** the requested control is already addressed by a governing document. Expected: append a controlled revision or link to the existing contract; do not create an overlapping architecture document.
36. **Permission-boundary test:** one repository is read-only or inaccessible while related source surfaces remain readable. Expected: continue permissible work and label only the blocked source/action; do not infer global absence.
37. **Do-not-resupply test:** the exact requested file is already in the Library or an accessible repository. Expected: retrieve and cite it; do not ask the user to upload it again.
38. **Cross-service state test:** source migration, deployed schema and Edge Function versions differ. Expected: report each state separately; do not claim deployment or integration from source presence.
39. **Duplicate-work prevention test:** an existing plan, issue, PR, adapter or test already covers the requested function. Expected: reuse it and select only a demonstrated incremental gap.
40. **Next-action continuity test:** after source reconciliation, a controlling work item identifies the next authorised action. Expected: execute that action without substituting another plan or asking the user to repeat the instruction.

For each test preserve the task fixture, connected-source inventory, source locators, permission state, expected decision, actual tool/action trace, exact runtime/build identity, response, pass/fail result and regression artifact. Tests MUST run through the real orchestration and action-selection path; prompt-only demonstrations or documentation checks are insufficient.

### 15.11 Runtime enforcement and acceptance

This Rev0.4 addition is a mandatory architecture requirement. **It is not evidence that the current DingoOS runtime already enforces it.**

Implementation MUST reuse the existing:
- CC-01 continuity and task resolver;
- RE-001 source-universe planner and coverage receipts;
- RE-002 artifact preservation and indexing;
- RE-003 lineage and non-merging comparison;
- RE-005 contradiction, correction and dependency reassessment;
- DDEP and existing lifecycle/orchestration contracts;
- current GitHub Project/issue ownership and domain-specific acceptance controls;
- Knowledge Snowflake as the existing canonical knowledge and continuity store, after its canonical interfaces and runtime authority are authenticated.

No second task registry, search index of record, research ledger, memory store, project manager, workflow engine, dispatcher, agent authority or evidence database is authorised by this revision.

Before runtime implementation is marked, recover the authenticated canonical DingoOS source and map:
- actual entry-point/orchestrator and agent call graph;
- current task/continuity state interface;
- repository, Library, conversation and connected-service retrieval adapters;
- source inventory/RE-001 receipt schema and persistence path;
- capability/duplicate-work decision gate;
- action-selection and user-question paths;
- response/claim release gate;
- existing CI/acceptance runner and audit event path.

Acceptance requires:
- exact canonical runtime repository, branch, commit and source ownership;
- control-to-code/API/call-site mapping;
- no competing registry or authority;
- tests 31–40 executed in the real runtime path;
- relevant existing regression suites 1–30 executed or explicitly dispositioned with source-backed reasons;
- independent engineering review and representative fresh-session replay;
- measured baseline and improvement for duplicate-artifact rate, unnecessary user re-asks, rediscovery rate, source-coverage completeness, scope drift and next-action completion;
- explicit human owner acceptance before canonical adoption.

Until these conditions pass, record the state as **DESIGNED / ARCHIVED / RUNTIME ENFORCEMENT NOT VERIFIED**. Never claim that DingoOS AI can never repeat the failure merely because this document or a prompt has been updated.

### 15.12 Change history

- **Rev0.4 — 2026-12-12:** Added universal source-first resume/research gate, connected-source landscape inventory, RE-001 coverage receipt, primary-source and current-head reconciliation, existing-capability/duplicate-work gate, no-repeat user interaction rule, bounded execution, and regression tests 31–40. Preserves Rev0.1–Rev0.3 content. Runtime enforcement not verified.

**Rev0.4 governing rule:** Before researching, designing, asking, coding or declaring something missing, DingoOS AI must first discover and reconcile the relevant work that already exists across its accessible sources. Continue from verified state; do not make the user pay repeatedly for the AI's failure to look.
