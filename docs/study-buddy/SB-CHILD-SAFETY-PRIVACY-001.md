# Study Buddy Child Safety, Privacy and Safeguarding Assurance

**Document ID:** SB-CHILD-SAFETY-PRIVACY-001  
**Revision:** 0.1  
**Status:** PRELIMINARY PRODUCT RISK ASSESSMENT — NOT LEGAL ADVICE; NOT AN INDEPENDENT SAFEGUARDING REVIEW  
**Candidate:** PR #89, branch `study-buddy/multi-subject-ia-001`  
**Product scope:** Universal learner-centred platform, including school-age learners  
**Release state:** HOLD for child-facing deployment or learner-data pilot

## 1. Executive disposition

Treat Study Buddy as a service likely to be accessed by children for design and privacy assurance unless a documented, evidence-based scope assessment establishes otherwise. The school-age pathway is explicit product intent; the UI context selector is not age assurance and must not be used to infer a learner's age.

No child-facing public launch, school deployment, production learner-data pilot, new analytics, new contact feature or production cloud progress persistence is authorised by this document. The isolated acceptance project uses synthetic test identities and does not authorise real learner-data processing.

The immediate design direction is privacy-first and child-safe by default, with universal protections preferred where they avoid unnecessary age collection. Any future age-assurance method requires a separate necessity, proportionality and privacy assessment.

## 2. Australian regulatory research snapshot — 8 December 2026

### 2.1 Privacy Act and Children’s Online Privacy Code

The Privacy Act 1988 (Cth), including section 26GC inserted by the Privacy and Other Legislation Amendment Act 2024, requires the OAIC to develop and register the Children’s Online Privacy Code by 10 December 2026.

The OAIC Privacy Commissioner’s 4 December 2026 update says registration is expected on 10 December 2026 and announces a 12-month implementation period. Therefore, as at this document's date, do not represent the final instrument as already registered or its commencement date as established. Verify the registered instrument, commencement clause, scope guidance and implementation roadmap after publication.

Official sources:
- OAIC Commissioner update, 4 December 2026: https://www.oaic.gov.au/news/blog/counting-down-to-the-childrens-code-what-we-heard%2C-and-what-changed
- OAIC final-Code explainer, 4 December 2026: https://www.oaic.gov.au/privacy/privacy-for-kids/privacy-childrens-online-privacy-code-2026
- Privacy Act 1988, section 26GC: https://www.legislation.gov.au/C2004A03712/latest/text
- OAIC Children’s Online Privacy Code page: https://www.oaic.gov.au/privacy/privacy-registers/privacy-codes/childrens-online-privacy-code

The OAIC's final-Code explainer states, among other changes:
- children's personal information must be handled consistently with the child's best interests as a primary consideration;
- the final Code retains parental/carer permission for specified higher-risk handling and child-friendly transparency where applicable;
- the draft's proposed two-step child-assent-then-parent-consent process was removed;
- services likely to be accessed by children must determine whether users are children or apply the Code's protections to everyone; anonymity and pseudonymity are specifically recognised.

Do not implement requirements from the exposure draft as if they survived into the final instrument. Confirm exact operative clauses and exemptions against the registered instrument and OAIC guidance.

### 2.2 eSafety Basic Online Safety Expectations

The eSafety Commissioner's February 2026 regulatory guidance identifies reasonable steps that can include:
- proactive minimisation of unlawful or harmful material and activity;
- making the best interests of the child a primary consideration for services likely to be accessed by children;
- robust default privacy and safety settings for children's services;
- risk and impact assessments throughout design, development, deployment and post-deployment;
- controls that give end-users choice and autonomy;
- complaint/reporting processes, trained staff, and safety systems proportionate to the service.

The risk assessment should examine **content, contact and conduct** harms, including the effects on younger users and affected communities. Applicability and any entity-specific obligations require competent legal review.

Official sources:
- eSafety Basic Online Safety Expectations: https://www.esafety.gov.au/industry/basic-online-safety-expectations
- eSafety Regulatory Guidance, February 2026: https://www.esafety.gov.au/sites/default/files/2026-02/Basic-Online-Safety-Expectations-regulatory-guidance-February-2026.pdf

### 2.3 Online Safety Amendment (Digital Duty of Care) Act 2026

The `Online Safety Amendment (Digital Duty of Care) Act 2026` (No. 117, 2026) received Royal Assent on 2 December 2026. Its commencement table provides:
- Schedule 1 commenced on 3 December 2026.
- Schedules 2 and 3, including the new Digital Duty of Care framework in Schedule 2, commence on 2 December 2027.

Accordingly, as at 8 December 2026, the Act is enacted, but the new Schedule 2 Digital Duty of Care provisions are not yet in force. Build the controls and evidence process ahead of commencement; do not misstate them as already operative.

The enacted Schedule 2 is directly relevant to the Study Buddy design:
- Section 25C describes a safe online environment as protecting people in Australia from seriously harmful material/conduct and children from material/conduct harmful to children and harms associated with design features.
- Section 25D includes categories such as child sexual exploitation/abuse, grooming, sexual violence, non-consensual fake nudes/intimate images, extreme violence, explicit threats of physical violence, gender-based violence, menacing/harassing conduct likely to cause serious harm, encouragement of suicide/self-harm, terrorism-related material and violent extremism.
- Section 25E identifies child-harm categories including pornography, disordered eating encouragement, hostility towards women/gender equality, glorification of crime or dangerous stunts, abuse/harassment/bullying, and simulated emotional intimacy that fosters a child's dependence in place of human relationships.
- Section 25F excludes specified material, including material for educational, scientific, medical, academic or historical research, literary/artistic/educational purposes (subject to the statutory conditions), public health/safety, harm reduction and public interest. Moderation must respect these exclusions and must not collapse legitimate educational, historical, journalistic or critical discussion into harmful endorsement.
- Section 26 requires appropriate and effective measures to mitigate risks identified in assessments, taking account of risk, privacy and proportionality.
- Section 27 requires written service risk assessments identifying foreseeable risks, material/conduct, design features (including those that could result in addictive behaviour), affected persons, likelihood/severity, mitigations, expected effectiveness and review. The enacted text requires review at least annually and before significant changes, and retention for at least six years, once the provisions commence.
- Sections 27A–27BA provide for user empowerment tools if prescribed; any required tools must be accessible, easy to use, prominent, functional and ongoing.
- Section 27D provides age-assurance/access-control requirements where there is a reasonably foreseeable risk that a child could access or be exposed to pornographic material, subject to its statutory conditions and exceptions. Do not introduce age assurance without first establishing whether this trigger applies and assessing privacy impacts.

Official primary source:
- Federal Register of Legislation, Act No. 117, 2026: https://www.legislation.gov.au/C2026A00117/asmade
- Commencement table and operative provisions: https://www.legislation.gov.au/C2026A00117/asmade/2026-12-02/text/original/epub/OEBPS/document_1/document_1.html

### 2.4 Accessibility and human rights

The Australian Human Rights Commission recommends WCAG 2.2 Level AA as a minimum accessibility target. Child safety and accessibility must be assessed together; safety controls must not block assistive technology or exclude learners with disability.

See `SB-ACCESSIBILITY-ASSURANCE-001`.

## 3. Live product and data-flow inventory — retrieved, not inferred

The following inventory was reconciled against Side-bet PR #89 source and the isolated Supabase acceptance project on 12 December 2026. The acceptance project is separate from production and uses synthetic test identities only. Authenticated browser acceptance and independent review remain open.

| Feature / flow | Observed behaviour | Data boundary / unresolved risk |
|---|---|---|
| Learner context selector | School / University / Adult-lifelong; page-session JavaScript state | Not age verification; no profile or identity field is created by this selector |
| Four authored lessons | Deterministic lesson content and answer checking | No live AI tutor or open chat is claimed |
| Published-knowledge search | The UI requires an active CommonGround session and active participant profile with recorded consent version; calls `cg_encyclopaedia_search_snowflake` RPC with a query truncated to 200 characters. The UI now warns learners to use topic words only and not enter personal/private information | Search text is transmitted to the Supabase service. Retention/logging and child-specific notice have not been independently assessed |
| Local checkpoint | Optional, off by default; browser localStorage | Stores bounded lesson/session metadata and outcome flags, not typed free text or entered answer text. Data remains accessible to anyone with access to that browser profile until cleared; no expiry/TTL is established |
| Local recovery consent | Separate localStorage preference key | Disabling removes the local checkpoint and preference |
| Optional reflection | Text stays in the current page; is cleared at finish; excluded from local checkpoint/export and not sent to CommonGround | Browser/session memory only; do not enter sensitive personal disclosures |
| JSON export | Explicit approval required; bounded lesson identifier, level and answer outcomes | File is downloaded to the user's device; user controls the file thereafter |
| Cloud progress save | Enabled only in the isolated acceptance deployment; requires an authenticated CommonGround session, active participant profile, current recorded consent and a separate explicit approval after lesson completion | Writes a bounded lesson/outcome record to `cg_study_buddy_sessions`; RLS permits owner-only SELECT/INSERT. One synthetic resonance session exists. Retention/deletion, live browser replay and independent privacy review remain open; production is not enabled |
| Human mentor request | Button is disabled and explicitly says no assigned mentor or request workflow exists | No operational human escalation is available in this POC |
| Analytics | No GA4 query or analytics instrumentation was used in this assurance pass | Supermetrics GA4 source is NOT_AUTHENTICATED; no analytics data was accessed |

### Published-knowledge search — read-only policy/function inspection

The current database definitions were inspected without reading learner rows:
- `public.cg_knowledge_items`, `public.cg_knowledge_versions` and `public.cg_profiles` have RLS enabled.
- The authenticated client checks for a signed-in user, an active `cg_profiles` row with role `participant`, and a recorded consent timestamp/version before the app issues the search RPC.
- `cg_encyclopaedia_search_snowflake(p_query, p_limit, p_offset)` is a SQL `STABLE` function with `SECURITY DEFINER = false` and an empty search_path. It truncates query input to 200 characters internally, caps result limit at 50 and offset at 5,000, and filters to non-deleted, published `public` or `community` knowledge with non-null Knowledge Snowflake object ID/version pointers.
- The function has execute grants for `anon` and `authenticated`. The app itself requires authentication before invoking it; however, anonymous callers can invoke the RPC and table RLS restricts anonymous reads to `public` published knowledge. Authenticated table policy allows active-profile users to read permitted records; the RPC itself still restricts output to public/community published records. Do not describe the frontend login gate as a backend-only access boundary.
- This inspection verifies policy definitions and function code at the time of review; it does not prove absence of log retention, backups, API gateway telemetry or downstream processor access. Those remain to be assessed.

### Supabase isolated acceptance checkpoint — 12 December 2026

Connected project: `study-buddy-acceptance`, ref `kvonywoqyaylqsfpscfj`, region `ap-southeast-2`, PostgreSQL 17.12, status `ACTIVE_HEALTHY`. This is the isolated acceptance environment, not production.

- Migration ledger contains the two acceptance migrations and the additional `tighten_cg_profiles_client_grants_001` security migration (version `20261212004555`).
- Four synthetic Auth identities exist; three have profiles (two active participants and one active educator). One synthetic resonance progress row exists. This inventory records no email addresses, credentials or learner personal data.
- `public.cg_profiles` has RLS enabled with self-read only. The new migration revokes all browser-client privileges from `anon` and `authenticated`, then grants `SELECT` only to `authenticated`. Effective privilege checks confirm: anonymous SELECT/INSERT denied; authenticated SELECT allowed; authenticated INSERT/UPDATE/DELETE/TRUNCATE denied.
- `public.cg_study_buddy_sessions` has RLS enabled with owner SELECT/INSERT policies requiring the current authenticated user, an active participant profile and exact current consent version. The authenticated role has SELECT/INSERT only; no UPDATE/DELETE grant is present.
- Rollback-only database tests using existing synthetic identities passed: participant owner INSERT and read-back; second participant cannot read that row; educator INSERT is denied; withdrawing the consent timestamp hides the existing row. Each test transaction was rolled back, leaving fixture data unchanged.
- The earlier one-shot acceptance runner recorded live Auth/PostgREST checks for learner A, learner B and educator, including save/read, cross-learner denial and educator denial. The runner is now retired (HTTP 410) and must not be used to create more accounts.
- The deployed isolated `commonground-app` Edge Function is version 5. Its environment-specific runtime adaptation normalises byte-for-byte to the PR #89 repository candidate; the acceptance URL/key injection remains isolated to that deployment.
- The existing Study Buddy browser POC suite starts a local static HTTP server and does not exercise live CommonGround Auth or cloud save. A separate authenticated Chromium suite and workflow have now been added to PR #89. It reuses the three existing synthetic accounts and is intentionally blocked until the six account credentials are configured as GitHub Actions secrets; no credentials were available to this execution. Therefore the live authenticated browser replay remains NOT VERIFIED.
- Supabase still reports `auth_leaked_password_protection` disabled. The project is recorded as Free plan; Supabase documentation states leaked-password protection is available on Pro and above. No plan upgrade or billing change was authorised or performed. Treat this as a plan-gated security exception, not as a resolved control.
- No production migration, grant, Auth setting, Edge Function, learner data or deployment was changed.

This is a point-in-time isolated-acceptance configuration and rollback-test record, not independent security acceptance or proof of production readiness.

## 4. Initial risk register

| ID | Risk | Current exposure | Required control / release condition |
|---|---|---|---|
| CS-01 | Child personal information is collected or processed without a child-centred purpose and best-interests assessment | Authenticated CommonGround account/profile, search query and bounded Study Buddy progress are technically supported in an isolated synthetic-only acceptance project; no production learner data is authorised | Complete Privacy Impact Assessment and final-Code applicability review; minimise data; document purposes, access, retention, deletion and child-friendly notices; independently review the cloud progress flow before any real learner data |
| CS-02 | Age is inferred from a UI selector or excessive age assurance is introduced | Selector has School/University/Adult options | Keep selector as a presentation preference only; assess universal child protections before any age assurance; never infer age from learning level, language, behaviour or topic |
| CS-03 | Local checkpoint is exposed on a shared device/browser profile | Optional localStorage checkpoint; off by default | Explain shared-profile exposure before opt-in; test clear/disable; assess expiry and browser-profile threat; do not store free text or sensitive information |
| CS-04 | Search query contains sensitive personal information | Query is sent to an authenticated Supabase RPC | Add child-friendly instruction not to enter personal details; minimise query retention; assess service logs, backups, telemetry and processor access |
| CS-05 | Published content is wrong, harmful, age-inappropriate or lacks provenance | Search returns published CommonGround projection | Define content curation, source provenance, suitability review, correction/takedown and a visible report route before child-facing use |
| CS-06 | Adult-to-child contact or grooming risk | No messaging or mentor workflow in current POC | Keep contact features absent; future messaging/mentor features require identity/role assurance, restricted contact, moderation, report/block, trained response and abuse-case testing before implementation |
| CS-07 | Harmful conduct, harassment or peer abuse is not detected or reported | No public learner posting/community function in current Study Buddy POC | Do not introduce public UGC or peer interaction without reporting, moderation, appeals and staffed escalation; verify CommonGround safety workflows independently before relying on them |
| CS-08 | Learner discloses abuse, self-harm or imminent danger and believes a human is monitoring | Reflection is ephemeral; no live support workflow; mentor control is disabled | State limits plainly; do not claim monitoring or emergency response; any future free-text AI interface needs a reviewed disclosure protocol, trained human owner and tested escalation |
| CS-09 | AI authority/dependency is overstated | POC is deterministic and explicitly disclaims live AI tutor | Preserve transparent capability statements; no sentience/emotion claims, manipulative engagement optimisation or false human support |
| CS-10 | Analytics or advertising profiling is introduced without child-centred necessity/permission | GA4 connector not authenticated; no analytics query in this pass | Keep analytics disabled until a purpose-specific approval, PIA, minimisation and child-law assessment; no behavioural advertising or profiling by default |
| CS-11 | Safeguarding controls are inaccessible | Accessibility assurance is incomplete | Complete WCAG 2.2 AA assessment with keyboard, screen-reader, zoom, switch and mobile AT testing |
| CS-12 | Safety features exist in database but are not operationally staffed | CommonGround safety tables exist with RLS; current rows are zero; Study Buddy report/escalation workflow not verified | Verify end-to-end intake, triage, trained staffing, response time, appeal, incident handling and child-sensitive outcomes before relying on them |

## 4A. Youth Protection Layer — ecosystem design requirements

The Youth Protection Layer is an ecosystem-level requirement for any future Study Buddy, CommonGround or DingoOS feature that accepts learner-generated text, uploads, comments, shared resources, conversation or contact. It is not represented as implemented by this POC.

### Preventive content and conduct controls

- Assess user-generated material before publication and assess retrieved/generated material before it is displayed where the feature and risk justify it.
- Identify and route credible threats, targeted harassment, bullying, discriminatory abuse, hate speech, doxxing, impersonation, grooming indicators, exploitation, self-harm content and other unlawful or harmful material/activity for proportionate action.
- Apply contextual rules, not word-list censorship alone. Distinguish targeted abuse and incitement from lawful education, historical analysis, news reporting, counterspeech, quotations, debate and discussion of protected characteristics.
- Define policy categories and thresholds with Australian legal and child-safeguarding specialists. Do not treat every uncomfortable, controversial or merely offensive statement as unlawful.
- Use risk-tiered handling: prevent delivery/publication for clearly high-confidence severe violations; hold ambiguous/high-impact cases for trained human review; allow low-risk educational content where lawful and safe. Preserve reversibility and appeal.
- Provide accessible report, block and complaint controls wherever interpersonal or user-generated features exist. A report control must route to a staffed and accountable service; do not create a cosmetic or unmonitored reporting button.
- Test coordinated harassment, pile-ons, repeated abuse, evasion, code-switching, dialect variation, misspellings, quotations and false-positive scenarios with synthetic fixtures.
- Do not introduce streaks, coercive reminders, infinite-scroll feeds, emotional-exclusivity language or simulated intimacy that encourages children to substitute the AI for human relationships. Review all design features for addictive or dependency-inducing effects.
- Keep an auditable record of policy version, action, reason, reviewer, appeal and outcome while minimising retained content and personal data.
- Never let an AI model be the sole legal adjudicator or final decision-maker for consequential child-safety action. Define human review and emergency escalation ownership.
- Measure false positives, false negatives, time-to-triage, appeal reversals and user safety outcomes. Do not claim proactive prevention is effective without measured evidence.

### Current POC boundary

The inspected Study Buddy POC has no learner-to-learner messaging, public profile, community posting or open AI chat. The published-knowledge search consumes an RLS-filtered published projection; the Study Buddy UI does not currently provide a user report or appeal control for a search result. The CommonGround safety-report/moderation/appeal database tables are not evidence that the Study Buddy learner journey has an operational, staffed workflow. Do not add public UGC, messaging or generative chat until the controls above are implemented and independently verified.

## 5. Current safe product boundary

Until all gates below pass:
- keep Study Buddy's four existing authored lessons and published-knowledge search as the only current instructional capabilities;
- keep local recovery optional and off by default;
- keep reflection ephemeral;
- keep cloud save confined to the isolated synthetic acceptance environment behind authentication, active participant status, current consent and explicit learner approval; keep it disabled in production and for real learner data until the privacy, security and safeguarding gates pass;
- keep mentor request and unimplemented pathways visibly disabled;
- do not add learner chat, public profiles, peer messaging, social sharing, targeted ads, behavioural profiling, geolocation or voice recording;
- do not connect GA4 or other analytics sources;
- do not collect dates of birth or identity documents merely to choose an instructional style;
- use synthetic test accounts and data only for new assurance tests;
- do not represent the current POC as legally compliant, child-safe certified or ready for school deployment.

## 6. Required design and operational controls before a child-facing pilot

### Governance and law
- Obtain a written legal applicability assessment for the operator, service category, likely-child access, Privacy Act status, Code scope/exemptions and commencement.
- Reconcile the registered Code and OAIC guidance immediately after 10 December 2026; update this document with exact section references and implementation deadlines.
- Conduct a Privacy Impact Assessment and child-rights / best-interests impact assessment.
- Name accountable privacy, safeguarding, security and accessibility owners.

### Product and privacy
- Maintain a data inventory and purpose register for every field, event, query, local-storage key, export and processor.
- Provide age-appropriate privacy explanations; default to minimum necessary data and no optional tracking.
- Define retention/deletion, correction, access, export, withdrawal, account closure and device-clear journeys.
- Explain local-device exposure before enabling recovery.
- Establish processor/subprocessor, hosting-region, log retention, access and incident arrangements.
- Do not reuse learner data for advertising, model training or unrelated product optimisation without a separate lawful basis and approval.

### Content, contact and conduct
- Review age suitability, accuracy, provenance, bias and harmful content in all published material.
- Establish child-appropriate reporting, blocking and complaint pathways if any user-generated or interpersonal feature is introduced.
- Keep adult-to-child direct contact unavailable by default; any future mentor contact must be permission-controlled, auditable and staffed.
- Create a safeguarding disclosure and escalation protocol with trained human ownership; do not imply a real-time response where none exists.
- Test adversarial, harassment, impersonation, sexual exploitation, self-harm, hate and prompt-injection scenarios with synthetic fixtures and specialist oversight.

### Human accountability
- Document who receives reports, how they are triaged, response time expectations, escalation thresholds, evidence handling, appeals and incident review.
- Provide a transparent statement of what the service can and cannot monitor.
- No AI component self-certifies child safety or legal compliance.

## 7. Acceptance gates — mandatory before pilot/release

- [ ] Final Privacy (Children’s Online Privacy) Code 2026 instrument and commencement verified from the Federal Register after registration.
- [ ] Digital Duty of Care Act Schedule 2 commencement and any subsequent eSafety instruments/guidelines checked; written risk-assessment process, annual/significant-change review and six-year retention controls prepared for 2 December 2027 if applicable.
- [ ] Legal applicability assessment signed by competent Australian privacy/online-safety counsel.
- [ ] Data-flow map and Privacy Impact Assessment independently reviewed.
- [ ] Best-interests and child-rights impact assessment completed with child-welfare expertise.
- [ ] Content/contact/conduct risk assessment completed with eSafety Safety by Design approach.
- [ ] Child-friendly privacy notices and purpose-specific controls reviewed with children/young people and carers using an ethical process.
- [ ] Data minimisation, retention, access, correction, export, deletion and withdrawal tested.
- [ ] Local-storage exposure and shared-device controls tested.
- [ ] Security/RLS, processor, log and incident controls independently assessed.
- [ ] Operational report, moderation, safeguarding and appeal workflow staffed and tested end-to-end.
- [ ] Accessibility assurance gates in `SB-ACCESSIBILITY-ASSURANCE-001` passed.
- [ ] Curriculum and language-specialist review completed for the English/LOTE pathway.
- [ ] Human owner records approval for the specific audience, jurisdiction, feature set and data processing.
- [ ] Release candidate replayed independently on a clean checkout.

## 8. Current disposition

- Product feature inventory: RETRIEVED FROM CURRENT SIDE-BET SOURCE; cloud-save implementation and isolated runtime configuration inspected.
- Supabase isolated acceptance: RLS and least-privilege profile grants verified; owner INSERT/read-back, second-user denial, educator denial and consent-withdrawal visibility checks passed in rollback-only database tests. Security migration applied and source committed to PR #89 branch.
- Authenticated browser journey: harness and workflow committed to PR #89; execution BLOCKED pending six existing synthetic-account GitHub Actions secrets. No credentials were printed or copied into source.
- Supabase leaked-password protection: OPEN / PLAN-GATED (Free plan; Pro or above required per current Supabase documentation); no plan upgrade performed.
- Supermetrics GA4: NOT_AUTHENTICATED; no analytics query performed.
- Child safety risk assessment: PRELIMINARY; independent review NOT_RUN.
- Privacy/legal applicability: NOT DETERMINED.
- Operational safeguarding response: NOT VERIFIED.
- Child-facing pilot or school deployment: NOT AUTHORISED.
- Overall Study Buddy POC: NOT ACCEPTED / HOLD.
