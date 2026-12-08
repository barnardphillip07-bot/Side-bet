# Study Buddy English & LOTE Pathway Specification

**Document ID:** SB-LOTE-SPEC-001  
**Revision:** 0.1  
**Status:** PROPOSED SPECIFICATION — NOT IMPLEMENTED, NOT CURRICULUM-VALIDATED, NOT APPROVED FOR LEARNER DATA  
**Parent UI increment:** `study-buddy/multi-subject-ia-001`  
**Relationship to existing POC:** Additive future pathway; does not replace or modify the four existing lesson modules.

## 1. Purpose and scope

Define a specialist language-learning pathway within the broader Study Buddy platform for English and Languages Other Than English (LOTE). It is intended to serve school-age learners, university students and adult/lifelong learners through age- and context-appropriate instructional pathways.

This specification is a design target, not evidence that language teaching, speech recognition, pronunciation scoring, spaced scheduling or curriculum mapping is currently implemented.

## 2. Shared platform contract

The pathway reuses the common Study Buddy shell and its governed capabilities:

- learner-controlled goals, navigation and pace;
- accessible responsive lesson presentation;
- explicit explanation, practice, feedback and reflection stages;
- transparent evidence and uncertainty labels;
- progress controls and clear retention disclosures;
- optional teacher/mentor involvement only where a real, staffed workflow exists;
- no unsupported mastery, fluency or proficiency claims.

The learner-context choice (school, university, adult/lifelong) is a presentation and instructional-scaffolding preference only. It must not be treated as age verification, identity, enrolment or consent.

## 3. Language-specific configuration

Each course or learning sequence must declare:

- target language and (where relevant) source language;
- locale, dialect/variety, script and orthographic conventions;
- learner's stated proficiency or starting goal, without inferring it from age;
- communicative task and context (e.g. classroom explanation, workplace email, everyday conversation);
- applicable curriculum or proficiency framework and its version;
- source/licensing and provenance for texts, audio, examples and sentence-mining material;
- accessibility needs and available modalities;
- any optional audio processing and its separate consent/retention policy.

Do not assume a single universal grammar, register or pronunciation model. When a response depends on dialect, social context, audience or pragmatic nuance, present alternatives and explain the distinction.

## 4. Core learning capabilities

### 4.1 Contextual vocabulary and sentence mining

Learners collect or select useful words and sentence patterns from authorised texts and examples. Each item should retain context, meaning, usage, source attribution and licence status. Avoid decontextualised word lists as the only learning mode.

Acceptance: a learner can inspect the sentence context, understand why an item is useful, save or dismiss it under an explicit local/session policy, and retrieve its source attribution.

### 4.2 Active retrieval and spaced review

Use learner attempts to schedule later retrieval opportunities. A review interval is a pedagogical scheduling aid, not a measure of intelligence or mastery. Learners can pause, edit or remove items and understand what is stored.

Acceptance: deterministic scheduling rules are documented and tested; due-item selection is reproducible; missed reviews do not shame, penalise or reset the learner.

### 4.3 Syntax, morphology and grammar coaching

Break a sentence into relevant structures (e.g. word order, phrase roles, agreement, tense/aspect, inflection and clause relationships) appropriate to the target language. Explain the reasoning step by step and offer a corrected alternative.

Acceptance: every diagnostic identifies the specific rule or pattern being applied, gives a comprehensible explanation and allows revision. Unsupported constructions return REVIEW_REQUIRED rather than a fabricated rule.

### 4.4 Register, pragmatics and discourse

Explain how wording changes with audience, purpose, formality, politeness, genre and context. Offer alternatives with reasons; do not treat one register as universally correct.

Acceptance: ambiguous cases provide multiple plausible alternatives and context questions instead of a binary right/wrong verdict.

### 4.5 Listening and pronunciation

An optional pathway may provide audio examples, listening discrimination and pronunciation practice. Speech capture, voice processing and any derived voice features require separate, explicit consent and a clear retention/deletion policy. No audio should be recorded or transmitted by default.

Pronunciation feedback must state the limits of the model and account for dialect and accent variation. Accent conformity is not a learning objective unless the learner explicitly chooses a particular pronunciation target.

Acceptance: audio is off until enabled; consent can be withdrawn; no voice recording is placed in general product analytics; unsupported or low-confidence evaluations are marked inconclusive.

### 4.6 Writing, comprehension and conversation

Provide structured reading/listening comprehension, guided writing, revision and role-appropriate conversation practice. Feedback should distinguish grammar, clarity, cohesion, register and factual content. Preserve learner agency: suggestions are explainable and editable, not silently substituted.

Acceptance: the learner sees the original attempt and proposed revision within the declared retention boundary; feedback identifies why changes are suggested; the learner can reject suggestions.

### 4.7 Context-shift and delayed transfer

Revisit a learned structure in a different text, audience or communicative task after an interval. Report observed task performance only; do not infer broad fluency from a small number of exercises.

Acceptance: transfer tasks are distinct from practice items; the report states sample size, task conditions and limitations.

## 5. Instructional adaptation

| Dimension | School pathway | University pathway | Adult / lifelong pathway |
|---|---|---|---|
| Scaffolding | Clear worked examples, short steps, age-appropriate language | Greater terminology, disciplinary and academic register | Goal- and context-led explanations |
| Tasks | Classroom, everyday and curriculum-linked tasks | Academic reading, seminar, research and formal writing | Workplace, travel, community and personal goals |
| Feedback | Concrete, supportive, specific; no public ranking | Detailed analysis, citation and genre expectations | Practical alternatives and transfer to real contexts |
| Learner controls | Age-appropriate privacy and safeguarding controls | Full learner agency and transparent data controls | Full learner agency and transparent data controls |

These are defaults for presentation, not assumptions about capability. Learners may choose a different level of challenge. Age-sensitive safeguards must be handled through the approved deployment's lawful processes, not inferred from this selector.

## 6. Language families and modality exceptions

- English: support locale and variety distinctions (e.g. Australian, New Zealand, British, American) where relevant to spelling, vocabulary, pronunciation and register.
- Other spoken/written languages: use language-specific morphology, syntax, script, tokenisation and orthographic rules; validate with qualified language specialists.
- Auslan and other signed languages: design a visual-spatial pathway with sign-language expertise. Do not force a speech-first vocabulary, audio pronunciation or linear sentence model onto signed languages.
- Multilingual learners: allow translanguaging and contrastive explanation where useful; do not treat a learner's home language as an error or deficit.

## 7. Evidence and assessment boundaries

Each language feature must identify its evidence basis: curriculum/source-supported rule, language-specialist-reviewed content, deterministic rule, model-generated suggestion, or unverified proposal. Maintain provenance for examples and source licensing.

Do not equate completion, streaks, time-on-task, clicks or spaced-review recall with proficiency. Report bounded observations such as “correctly revised 4 of 5 target sentences in this exercise,” not “fluent” or “mastered” without a validated assessment framework and sufficient evidence.

Dialect-sensitive, pragmatic, ambiguous and low-confidence cases must be REVIEW_REQUIRED. AI-generated explanations cannot independently certify their own linguistic correctness.

## 8. Privacy, youth protection and accessibility

Before any learner-facing language pilot:

- complete the applicable Australian privacy, child-safety and online-safety review;
- establish age-appropriate notices, lawful authorisation, consent, withdrawal, access and deletion;
- minimise learner data and keep free-text, sentence attempts and audio out of general analytics;
- define retention separately for local session content, saved learning items and optional audio;
- provide human escalation only when a real, staffed and accountable service exists;
- test keyboard operation, screen-reader semantics, contrast, reflow/zoom, captions/transcripts and accessible alternatives to audio;
- validate WCAG 2.2 AA with automated and human review.

No youth pilot, audio collection or production data processing is authorised by this specification.

## 9. Delivery phases and acceptance gates

- **L0 — Design validation:** language specialist review, learner/teacher research plan, source/licensing register, curriculum mapping and privacy/accessibility threat assessment.
- **L1 — Text-only prototype:** vocabulary/sentence context, bounded syntax coaching, register alternatives and learner-controlled revision; synthetic fixtures only.
- **L2 — Retrieval engine:** reproducible scheduling, edit/delete/pause controls, retention disclosures and unit/negative tests.
- **L3 — Listening/speaking option:** only after separate consent, security, accessibility, dialect-bias and retention reviews.
- **L4 — Controlled pilot:** explicit owner approval, appropriate human oversight, predeclared learning outcomes, stop conditions and independent evaluation.
- **L5 — Release review:** curriculum/language-specialist acceptance, privacy/safeguarding review, accessibility review, reproducible test evidence, rollback and operational ownership.

A phase cannot be marked passed by the team that generated the feature alone. Each gate requires traceable evidence and an independent review appropriate to its risk.

## 10. Initial backlog

**P0**
1. Language course configuration schema (language, locale, variety, script, proficiency, task, sources).
2. Sentence/item provenance and licensing contract.
3. Bounded syntax/register explanation contract with REVIEW_REQUIRED outcome.
4. Learner-facing language pathway UI specification and accessible text-only prototype.
5. Synthetic positive/negative test fixtures covering language variation and ambiguous cases.

**P1**
1. Retrieval scheduling engine and learner controls.
2. Comprehension, writing revision and context-shift exercises.
3. Specialist-reviewed language packs and curriculum mapping.

**P2**
1. Optional listening/pronunciation capability with separately gated audio processing.
2. Signed-language visual-spatial learning pathway designed with relevant language experts.
3. Controlled pilot and independently evaluated learning outcomes.

## 11. Explicit non-goals

- No claim that English/LOTE is currently implemented in the Study Buddy POC.
- No automatic age determination, learner profiling or proficiency certification.
- No default audio recording, speech analysis or voice retention.
- No GA4 collection of learner prompts, sentence attempts, answers, audio or sensitive attributes.
- No youth pilot, production deployment, cloud persistence or new learner-data collection.
- No replacement of the existing four Study Buddy lessons.
