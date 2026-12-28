# DingoOS Study Buddy — working POC app

A self-contained browser app for a short, repeatable learning journey.

## Browser preview status

**No verified live browser URL is currently available.** The previously supplied ADC proxy address is incomplete in the retained conversation, and the Supabase Edge Function route is not a browser host: Supabase rewrites HTML responses from Edge Functions to `text/plain`.

The existing GitHub Pages preview workflow is preserved and now builds this PR branch's existing `apps/` assets. GitHub Pages is not yet enabled for this repository, so the deployment is blocked before artifact upload. After Pages is enabled with **Settings → Pages → Build and deployment → Source: GitHub Actions**, the owner can run **Actions → Publish DingoOS education POC preview** on this branch. The deployment job will report the actual page URL; no URL needs to be guessed.

This is the existing Study Buddy learner UI, not a replacement for the ChatGPT-hosted DINGOOS · C3PO conversational interface or its mode-selection/continuity contract. That C3PO interface remains in its existing ChatGPT execution context. This static preview build deliberately omits the cloud-persistence enablement flag; learner progress saving stays disabled.

Use synthetic learning inputs only. This preview is not approved for real learner personal data or general youth deployment. Canonical C4PO runtime binding and Knowledge Snowflake durable session binding are not established by this browser UI.


## Run locally

Requires Node.js 22+ and Python 3.10+. From the repository root:

~~~bash
node --test apps/study-buddy/app.test.js apps/study-buddy/solver.test.js apps/study-buddy/knowledge.test.js
python -m pip install -r requirements-test.txt
python -m playwright install chromium
python -m unittest discover -s apps/study-buddy -p 'test_*.py' -v
~~~

To use the app without running tests, start a local static server:

~~~bash
python3 -m http.server 8000
~~~

Open http://localhost:8000/apps/study-buddy/.

## Local recovered Knowledge Snowflake source mode

For private development, the existing loopback-only archive reader can serve Study Buddy and provide read-only source retrieval directly from the recovered v0.11.0 snapshot.

From the repository root, use the archive and extracted source paths already held locally:

~~~bash
python3 services/encyclopaedia/local_read_server.py \\
  --archive /path/to/dingoos_knowledge_snowflake_v0.11.0.zip \\
  --snowflake-source /path/to/extracted/dingoos_knowledge_snowflake_v0.11.0/src \\
  --apps apps
~~~

Open:

~~~text
http://127.0.0.1:8765/study-buddy/?knowledge_source=local-snowflake
~~~

This explicit mode uses same-origin loopback endpoints, verifies the archive SHA-256, audit chain, dependency integrity and storage scan before searching, and displays exact object/version IDs, provenance and payload SHA-256. It reads only unprotected catalogued records. Orphan blobs remain preserved but are not indexed or adopted.

The mode uses a temporary extracted copy and a read-only HTTP API. It does not write to the archive, the working Snowflake store, Supabase or CommonGround. It does not infer publication, correctness, proof or experimental validation from a record's presence. The default Study Buddy route is unchanged and continues to search the RLS-filtered published Supabase projection.

This is a single-device development/research path only, not a multi-user or production runtime. Do not enter learner personal data during this stage.

## Included

- Topic selection (Newton's second law, linear equations and density).
- Personal and practical development activities for boys, girls and a shared/inclusive pathway across the 12–13 and 14–15 cohorts.
- Seven authored capability areas: learning/research, judgement, practical independence, relationships/boundaries, resilience/help-seeking, financial/digital literacy, and leadership/contribution.
- A six-step activity flow (goal, model, practise, demonstrate, reflect and transfer). Pathway framing changes the context, not the shared capability outcomes.
- Development-pathway choices and activity navigation stay in page memory only. No learner response, gender/age profile, score or development progress is recorded, exported or sent to Supabase.
- Three explanation levels, learning objective, concept explanation and worked example.
- Diagnostic question followed by a guided-practice question.
- Unit-aware deterministic numeric checking.
- A restricted exact-rational solver for `a*x + b = c` (or the reversed equality), with exact substitution verification and fail-closed handling of unsupported forms.
- Published-source lookup after solving; if no admissible source is found, no citation is fabricated.
- Incorrect answers remain on the same question; learners can retry or explicitly reveal a worked solution.
- First-attempt outcome is kept separate from eventual correct resolution; viewing a worked solution is never counted as having solved an answer.
- Optional progress JSON export requires explicit approval and includes attempt/feedback outcomes.
- Optional CommonGround progress save requires an authenticated session, an active learner profile and explicit learner approval.
- Saved progress is append-only and private to the learner's own account under RLS; mentor access is deliberately not enabled.
- Node.js unit tests and Chromium browser end-to-end tests.

## Evidence-informed design notes

These sources informed the small set of design choices below; they do not validate this application as a whole.

- Australian Education Research Organisation, [Formative assessment practice guide](https://www.edresearch.edu.au/guides-resources/practice-guides/formative-assessment-practice-guide-full-publication), published 24 February 2021, updated 7 July 2026: clear learning objectives, diagnostic checks, timely and actionable feedback, and using checks to guide the next learning step.
- US Institute of Education Sciences, What Works Clearinghouse, [Organizing Instruction and Study to Improve Student Learning](https://ies.ed.gov/ncee/wwc/PracticeGuide/1), released September 2007: interleave worked examples with problems, use quizzing to re-expose learners to key content, and space learning over time. The current POC includes worked examples and short retrieval checks; it does not yet implement scheduled spaced practice.
- Education Endowment Foundation, [Teacher Feedback to Improve Pupil Learning](https://educationendowmentfoundation.org.uk/education-evidence/guidance-reports/feedback/), published 11 June 2021: feedback should follow good instruction and formative assessment, and should address learning gaps.

## Honest integration boundary

This is a runnable browser POC, not the authenticated canonical DingoOS Study Buddy/C4PO application. The C4PO label describes the intended study-mentor role only; responses are authored and deterministic, not generated by a live model. It does not claim semantic assessment, broad mastery certification, SEARM/CSRE integration or original DingoOS physics implementation.

Lesson answers remain in page memory during the session. An explicitly approved, bounded progress summary can be saved to `cg_study_buddy_sessions` under the authenticated learner's own `auth.uid()` and active CommonGround profile. The table stores only lesson ID, explanation level, two bounded outcome records and aggregate counts; it excludes names, email, free text and entered answers. RLS permits owner-only reads and inserts; no mentor, guardian or operator read policy is granted. A local JSON export remains available. Neither path writes to the canonical Knowledge Snowflake. The progress schema is applied only in the isolated `study-buddy-acceptance` project (acceptance migration ledger entry `20261211134118`); it has not been applied to production. The profile-grant hardening migration `20261212004555_tighten_cg_profiles_client_grants_001` is also applied only to the isolated acceptance project and is source-controlled in this branch. Neither change authorises production learner-data processing.

## Verification boundary

The browser tests exercise the user journey in Chromium: lesson selection, retry feedback, worked-solution path, score semantics, explicit export approval, restart consent reset, invalid input, exact-rational equation solving, unsupported-equation rejection, and a narrow mobile layout check. Passing these tests demonstrates the tested flows only; it is not independent pedagogical review, accessibility certification, security assessment or integrated-system acceptance.


## Authenticated acceptance (isolated synthetic accounts)

The live Chromium acceptance suite is `apps/study-buddy/test_authenticated_browser.py`, run by `.github/workflows/study-buddy-app.yml`.

It reuses the existing isolated synthetic learner A, learner B and educator accounts. It does not create accounts, print credentials or access production. The suite checks real Supabase Auth token issuance, the learner browser session, explicit save approval, owner save/read-back, reload/session persistence, second-learner read denial, cross-user write denial and educator write denial. It reuses an existing matching Newton test row on subsequent runs to avoid duplicate progress records.

Configure these six GitHub Actions repository secrets before the authenticated workflow can run:

- `STUDY_BUDDY_LEARNER_A_EMAIL`
- `STUDY_BUDDY_LEARNER_A_PASSWORD`
- `STUDY_BUDDY_LEARNER_B_EMAIL`
- `STUDY_BUDDY_LEARNER_B_PASSWORD`
- `STUDY_BUDDY_EDUCATOR_EMAIL`
- `STUDY_BUDDY_EDUCATOR_PASSWORD`

Use the existing Auth users whose IDs are recorded in the test file; do not create replacement accounts. The existing `study-buddy-app.yml` workflow sets `STUDY_BUDDY_AUTHENTICATED_ACCEPTANCE=1` and is the only workflow that runs the live authenticated test. The broader CommonGround education preview intentionally skips that test to prevent parallel writes. The workflow reports BLOCKED and makes no authentication attempt if any secret is missing. Never put credentials in source, issue comments, logs or chat. This suite does not replace the separate independent accessibility, privacy, safeguarding or pedagogical reviews.


## Integrated learner pathways (ages 12–15)

The Study Buddy learner workspace includes four existing academic lesson modules (linear equations, Newton's second law, density and a clearly labelled provisional cantilever-resonance model) and three personal-development pathway presentations (boys', girls', and shared/inclusive) across the 12–13 and 14–15 cohorts. Seven capability areas are authored for both cohorts and all three pathway presentations.

Personal-development activities now include a learner response surface for demonstration, reflection and transfer. Demonstration and transfer require a substantive response before the learner can continue. Responses are held in page memory only, are not automatically graded, and are not sent to CommonGround, analytics or advertising. This is a usable interaction loop, not a mastery assessment or approved youth deployment. Academic local recovery and the existing explicitly approved CommonGround progress boundary remain separate.
