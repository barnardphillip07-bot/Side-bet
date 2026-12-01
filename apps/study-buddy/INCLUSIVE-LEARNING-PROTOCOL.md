# Study Buddy Inclusive Learning Protocol
**Artifact:** SB-INCLUSIVE-LEARNING-001  
**Status:** PROPOSED / NOT YET INDEPENDENTLY REVIEWED  
**Applies to:** SB-POC-01 and subsequent Study Buddy learning workflows  
**Governance:** Accessibility is a core system requirement; this protocol does not diagnose, treat or replace an individual education plan or professional advice.

## 1. Purpose and non-negotiable principles

Study Buddy must support children with diverse learning, communication, sensory, motor and cognitive access needs, including (but not limited to) dyslexia, dyscalculia, ADHD, autism, language-processing differences, intellectual disability, low vision, hearing differences and motor disabilities.

- Adapt presentation, pacing, interaction and response modality to the learner; do not lower intellectual expectations by default.
- Never infer a diagnosis from behaviour, response time, spelling, errors or usage patterns.
- Do not assume a diagnosis predicts an individual learner's preferences. Offer adjustable supports and let the learner, with appropriate adult support, choose.
- Distinguish access barriers from the knowledge or skill being assessed.
- Preserve learner dignity, agency, privacy, safety and the right to pause or stop.
- No engagement, compliance, speed or streak metric may substitute for demonstrated learning.
- Accessibility accommodations must not secretly reveal answers or invalidate the construct being assessed.

## 2. Dyslexia-friendly reading and writing support

Provide optional, independently adjustable controls:
- Read-aloud / text-to-speech with pause, replay, speed and sentence-level navigation.
- Speech-to-text where available, with an editable transcript and clear indication that transcription can be wrong.
- Adjustable text size, line spacing, paragraph spacing, line length, margins and contrast; avoid fully justified text.
- A choice of clear typefaces and a dyslexia-oriented font option, without claiming any font is universally therapeutic or improves every learner's reading.
- Visually uncluttered pages, short paragraphs, clear headings, consistent placement of controls and one main instruction at a time.
- Highlight current sentence or step during optional read-aloud; do not use distracting simultaneous highlighting.
- Plain-language wording, explicit vocabulary definitions and examples before unfamiliar terminology.
- No spelling, punctuation or reading-speed penalty in a mathematics/science assessment unless literacy is explicitly part of the learning objective.

Audio must pronounce mathematical notation unambiguously. Provide a pauseable linear reading order and a text equivalent for every essential visual.

## 3. Neurodivergent and cognitive-access options

### Autism and communication differences
- Predictable page structure, stable controls and an explicit preview of task stages.
- Literal, concrete instructions; avoid idioms, sarcasm, ambiguous praise and hidden social expectations.
- Optional visual schedules, worked examples and explicit start / pause / finish states.
- No forced eye contact, social-performance scoring, surprise animation, autoplay audio or flashing effects.
- Allow written, typed, selected, symbol-supported or other supported communication formats.
- Offer advance notice of transitions and allow additional processing time.

### ADHD and executive-function support
- Break multi-stage work into visible, manageable steps with progress that describes the task, not the child's worth.
- Optional reminders, focus mode, short practice blocks and user-controlled timers; never impose countdowns by default.
- Allow pause, resume and movement breaks without loss of progress or punitive streak resets.
- Keep instructions and relevant working information visible; reduce unnecessary navigation and competing prompts.
- Do not equate time-on-task, stillness or rapid response with comprehension.

### Dyscalculia and mathematical access
- Offer concrete-to-visual-to-symbolic representations: manipulatives or descriptions, number lines, arrays, diagrams, then equations.
- Permit adjustable spacing and alignment for multi-line calculations.
- Make place value, signs, fractions, units and operation symbols visually distinct without relying on colour alone.
- Offer worked examples and step grouping, then fade supports only when evidence supports doing so.
- Assess the target mathematical concept separately from avoidable visual-spatial or transcription barriers.

### Sensory, motor, visual and hearing access
- User-controlled contrast, brightness-compatible themes, reduced motion and optional sound.
- No essential information conveyed by colour, sound or animation alone.
- Full keyboard operation, visible focus, screen-reader labels, logical reading order and generous target sizes.
- Captions and transcripts for audio/video; text alternatives for diagrams and visual tasks.
- Support zoom/reflow and avoid time-limited interactions unless time is genuinely part of the skill being assessed.
- Where input method is not the target skill, offer accessible alternatives to drag, handwriting or fine-motor actions.

## 4. Assessment integrity: access versus construct

Before each assessment, the lesson author must state:
1. The precise learning construct being measured.
2. Which access accommodations are permitted without changing that construct.
3. Which accommodations would change the construct and therefore require an alternative assessment or separate score.
4. The evidence required to conclude that the learner demonstrated the target skill.

Examples:
- If assessing calculus reasoning, text-to-speech for instructions or speech-to-text for an explanation may be appropriate; the derivative reasoning itself must still be demonstrated.
- If assessing independent reading fluency, read-aloud changes the construct and must not be scored as independent reading fluency.
- If assessing mathematical reasoning, spelling and handwriting should not affect the mathematics score.
- If assessing written composition, speech-to-text may be a valid composition access route but must be recorded as the response mode.

Every result must keep separate fields for:
- target-skill evidence;
- derivation/step correctness;
- response modality and accommodations used;
- access friction or interruption (if voluntarily reported);
- confidence calibration (optional, learner-friendly);
- comprehension status: demonstrated / not yet demonstrated / insufficient evidence.

A correct answer reached through unsupported reasoning is not mastery. A correct explanation delivered through an alternative communication mode is not inferior evidence.

## 5. Personalisation without diagnosis profiling

- Store preferences, not diagnostic labels: e.g. `readAloud=true`, `reducedMotion=true`, `textScale=large`, `stepChunking=on`.
- Do not require a child to disclose a diagnosis to use an accessibility feature.
- Do not infer or generate disability, autism, dyslexia, ADHD or other health labels.
- For any persistent learner settings, require an age-appropriate consent and guardian/educator governance model, clear retention limits, access controls and deletion/export processes before implementation.
- For the current prototype, keep preferences session-local unless explicit approved persistence is designed and reviewed.
- Do not send learner identity, disability information, voice recordings or educational records to external services by default.
- No advertising, behavioural targeting or sale/sharing of learner data.

## 6. Safety and safeguarding

- Study Buddy is an educational support tool, not a diagnostic, therapeutic or clinical system.
- Never tell a child they have a disability or condition.
- Do not shame, threaten, manipulate, pressure or use punitive gamification.
- Provide a clear pause/stop route and a safe way to request adult help.
- Avoid collecting sensitive personal disclosures. If a child volunteers distress or a safeguarding concern, follow a separately reviewed, age-appropriate safeguarding protocol; do not promise confidentiality the product cannot guarantee.
- All child-facing copy, data flows and safeguarding behaviour require specialist review before deployment.

## 7. Acceptance tests and measurable KPIs

A release candidate must demonstrate:

### Functional access checks
- 100% of essential controls operable by keyboard in tested flows.
- 100% of essential instructional content has a screen-reader accessible name/reading order and text alternative where needed.
- 100% of audio/video learning content has captions or transcript.
- Text scaling and reflow do not hide required content or controls at supported zoom levels.
- Reduced-motion mode removes non-essential motion; no flashing content.
- All controls for text size, contrast, audio, pacing and step chunking are independently adjustable and reversible.

### Pedagogical fairness checks
- Zero scoring penalties for spelling, punctuation, reading speed or handwriting when those are not the stated target construct.
- 100% of assessment items declare the target construct and accommodation boundaries.
- Adversarial test suite verifies that accommodations do not silently provide target answers.
- A learner may pause, resume, request another explanation or switch supported response mode without losing earned evidence.
- The same mathematical reasoning rubric is applied across supported response modalities.

### Human validation
- Co-design and usability review with dyslexic learners and adults, neurodivergent learners where appropriate, families, specialist teachers and disability/accessibility practitioners.
- Include diverse ages and support needs; do not claim universal suitability from a small sample.
- Obtain informed guardian consent and child assent for research or testing involving children, with appropriate ethics and safeguarding review.
- Report sample size, context, limitations and observed failure modes. Do not publish a single global accessibility score as proof of inclusion.

## 8. Test scenarios required before acceptance

1. Dyslexic learner uses read-aloud, line spacing and sentence focus; demonstrates mathematical reasoning without spelling penalty.
2. Learner declines audio and uses visual/typed mode; no penalty.
3. Autistic learner previews the task sequence, pauses at a transition and resumes without surprise content or loss.
4. Learner with ADHD uses optional chunking and breaks; no timer pressure or streak penalty.
5. Learner with dyscalculia switches from a number line to symbolic notation; assessor records the mathematical reasoning separately from the chosen representation.
6. Screen-reader user completes the full lesson without inaccessible equations or unlabeled controls.
7. Motor-access user completes the lesson without drag-only or precision-only controls.
8. A deliberately incorrect derivation is not marked correct merely because an accommodation changed the input modality.
9. A correct derivation with spelling/transcription errors is not marked mathematically wrong when the intended mathematical expression is unambiguous and verified.
10. A child declines to provide personal or diagnostic information and still receives the full set of accessible options.

## 9. Governance and release gates

- This protocol is a proposed acceptance contract, not evidence that the existing browser prototype already meets it.
- Accessibility specialist review, child-safeguarding review and learner/family co-design are required before claiming compliance or deployment readiness.
- Keep all test evidence reproducible and versioned.
- No integration with C4PO or Knowledge Snowflake is implied by this document.
- Do not mark SB-POC-01 complete until the inclusive-learning tests and the existing derivation, first-failed-step, transfer, privacy, integration and independent-review gates are satisfied.

**Governing principle:** Every learner deserves access to rigorous learning. We remove unnecessary barriers, preserve the integrity of what is being assessed, and recognise understanding in more than one valid form.
