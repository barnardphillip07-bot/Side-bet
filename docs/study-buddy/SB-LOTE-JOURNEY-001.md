# Study Buddy English & LOTE — Text-Only Learner Journey

**Document ID:** SB-LOTE-JOURNEY-001  
**Revision:** 0.1  
**Status:** PROPOSED DESIGN — NOT IMPLEMENTED, NOT CURRICULUM-VALIDATED, NOT APPROVED FOR LEARNER DATA  
**Parent specification:** `SB-LOTE-SPEC-001 Rev 0.1`  
**Scope:** One illustrative English-language journey demonstrating the intended sequence from sentence mining to delayed transfer. This is a design fixture, not a live lesson or validated teaching resource.

## 1. Design objective

Demonstrate a learner-controlled, text-only sequence:

**Sentence mining → syntax and meaning → register/context comparison → active retrieval → delayed transfer → learner reflection.**

The journey must preserve the learner's original attempt, explain suggestions, allow rejection or revision, and distinguish observed exercise performance from proficiency or mastery.

## 2. Course configuration required before content is served

A real course must declare:

- target language: English;
- locale/variety: learner-selectable and explicit (the example below uses Australian English workplace context);
- source language: optional and learner-declared;
- learner-stated goal and challenge level;
- task audience, purpose and communication channel;
- applicable curriculum/framework and version, if claimed;
- source identity, licence/permission, attribution and exact text version;
- accessibility and modality choices.

No locale, proficiency, age or identity may be inferred from the learner-context selector.

## 3. Illustrative journey

### Step 0 — Learner goal

Prompt: “I want to make a clear, polite request in a workplace email.”

The learner can edit the goal or choose a different communication context. This goal is a session instruction, not a learner profile.

### Step 1 — Sentence mining

Illustrative sentence:

> “Could you send me the report by Friday?”

Declared context: Australian English; workplace email; request to a colleague.

The interface shows:
- the complete sentence and its context;
- the intended communicative function (a request with a deadline);
- source and licence metadata when a real source is used;
- a learner-controlled action to inspect, save for review or dismiss the example.

This example is authored for specification purposes. A production course must use a rights-cleared, provenance-recorded source or label the sentence as an authored teaching example.

### Step 2 — Syntax and meaning

Offer an explanation in inspectable parts:

| Segment | Function | Plain-language explanation |
|---|---|---|
| Could | Modal auxiliary | Softens the request; it is not a statement of past time here |
| you | Subject | Identifies the person being asked |
| send | Main verb | Names the requested action |
| me | Indirect object | Identifies who receives the report |
| the report | Direct object | Identifies what is to be sent |
| by Friday | Time/deadline phrase | Sets the requested deadline |

The learner can open each explanation, ask for a simpler or more technical explanation, and compare the whole sentence with the segmented view. If a language-specific analysis is uncertain, return `REVIEW_REQUIRED`; do not invent a grammar rule.

### Step 3 — Register and context alternatives

Show alternatives as context-sensitive choices, not universal corrections:

| Alternative | Possible effect | Context note |
|---|---|---|
| “Please send me the report by Friday.” | More direct | May suit an established workflow or a clear instruction |
| “Could you send me the report by Friday?” | Polite, conventional request | Often suitable for a colleague |
| “Would you be able to send me the report by Friday?” | More deferential or tentative | May suit a request where the recipient's capacity is uncertain |

Ask: “Who is the recipient, and how much formality is appropriate?” If the context is unknown, explain that more than one option may be reasonable.

### Step 4 — Active retrieval

Hide the example and ask the learner to:
1. explain the request's purpose in their own words;
2. reconstruct a request with the same structure;
3. choose a register for a supplied audience and explain the choice.

Feedback must identify the relevant feature and show a reasoned example. It must not silently replace the learner's text or treat a dialect variant as wrong without a declared basis.

A future retrieval engine may schedule another attempt using documented, deterministic rules. The schedule, due-item selection and pause/edit/remove controls must be testable. No particular interval is asserted by this design document.

### Step 5 — Delayed transfer

At a later, separately scheduled session, present a different task:

> “Ask a project teammate to share the updated schedule before the planning meeting.”

Do not repeat the original sentence or reveal the model response before the learner attempts the task. Evaluate only the declared target features: clear request, recipient/action, deadline or timing where relevant, and context-appropriate register.

Report bounded evidence, for example: “The learner included the requested action and timing in this task.” Do not infer general English proficiency, fluency or mastery from this one response.

### Step 6 — Reflection and learner control

Ask:
- “Which wording best fits your intended audience?”
- “What changed between the original and transfer task?”
- “Would you like to keep, revise or dismiss this learning item?”

The learner controls whether an item is retained. A real implementation must state where it is stored, for how long, how to access/export/delete it, and whether any educator can see it. This specification authorises no retention or collection.

## 4. Text-only interaction contract

- No microphone, audio capture, speech recognition or pronunciation scoring.
- No hidden persistence, cloud save or analytics event containing prompts, attempts or sentence text.
- No automatic proficiency level or age inference.
- No silent rewriting or automatic acceptance of model-generated corrections.
- No ungrounded curriculum, dictionary or source attribution.
- Ambiguous, dialect-sensitive or low-confidence cases return multiple plausible options or `REVIEW_REQUIRED`.
- Human review is offered only if a real, staffed and accountable service exists.

## 5. Acceptance tests for a future prototype

| ID | Test | Pass condition |
|---|---|---|
| LJ-01 | Source provenance | Every non-authored example displays exact source/version and licence/permission status; missing provenance blocks publication |
| LJ-02 | Context preservation | The sentence remains visible with its audience, purpose and locale/variety |
| LJ-03 | Syntax explanation | Each segment maps to an explicit explanation; unsupported analyses return `REVIEW_REQUIRED` |
| LJ-04 | Register alternatives | At least two plausible alternatives can be compared with context notes; no single option is labelled universally correct |
| LJ-05 | Learner agency | Learner can edit, reject, dismiss and inspect the original attempt |
| LJ-06 | Retrieval determinism | Given the same attempts and schedule configuration, due-item selection is reproducible |
| LJ-07 | Delayed transfer | Transfer prompt differs materially from the practice sentence and is not revealed before the attempt |
| LJ-08 | Claim calibration | Reports describe observed task evidence only and do not claim fluency or mastery |
| LJ-09 | Privacy | No audio, learner text analytics or persistence occurs unless separately approved and disclosed |
| LJ-10 | Accessibility | Keyboard, screen-reader, reflow/zoom, contrast and non-audio alternatives pass automated and human review |

## 6. Status and next gate

- Design journey: documented.
- Runtime: **NOT IMPLEMENTED**.
- Source/curriculum validation: **NOT COMPLETED**.
- Language-specialist review: **NOT COMPLETED**.
- Privacy, youth-safeguarding and accessibility approval: **NOT COMPLETED**.
- Learner-data collection or pilot: **NOT AUTHORISED**.

Next gate is L0 design validation under `SB-LOTE-SPEC-001`: specialist review, learner/educator research plan, source/licensing register, curriculum mapping and privacy/accessibility threat assessment. Only after that gate may an isolated text-only synthetic-fixture prototype be scoped.
