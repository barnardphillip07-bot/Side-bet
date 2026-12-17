# Study Buddy PR #81 / #89 Reconciliation Candidate

**Record:** SB-PR81-PR89-RECON-001  
**Revision:** 0.1  
**Status:** CANDIDATE PREPARED — NOT MERGED, NOT DEPLOYED, NOT ACCEPTED  
**Repository:** `barnardphillip07-bot/Side-bet`  
**Candidate branch:** `study-buddy/pr81-pr89-reconciliation-candidate-001`  
**Candidate base:** PR #109 corrected head `b6f44616edcb85ed7e3148c85e8ec441677cb1c6`  
**Preservation rule:** the PR #109 learner interface is the canonical integration base for this candidate. The learner HTML, learner application JS, development-pathway content, solver, CommonGround source and Edge bundles are not replaced by earlier branch versions.

## 1. Commit graph and ancestry

All three streams share merge base `c620542285e04389a7a0ca3e6f1ed2356aa3f460`.

- PR #81: 9 commits ahead of the merge base, 0 behind; head `661c7ec1de578a490a88539cf04bba589ef56e95`.
- PR #89: 81 commits ahead of the merge base, 0 behind; head `8b42726293108d40b12c739aa06ee439c4f40b91`.
- PR #109: 29 commits ahead of PR #89, 0 behind; original inspected head `75ccd05a7355f61ac7504d03af564b2d535e8254`. The preserved branch subsequently received the workflow safety correction `b6f44616edcb85ed7e3148c85e8ec441677cb1c6`.

PR #109 is a descendant of PR #89. PR #81 is a separate, divergent nine-commit stream. The correct integration direction is therefore to preserve PR #109 and reconcile only the unique PR #81 acceptance-control intent, not to merge #81 or replay #89's 81 commits over #109.

## 2. PR #81 divergent commits — all 9 inspected

- `3f3d3aaaddba6a6915db3fe3509083add4ef8d6d` — ci(study-buddy): run authenticated acceptance with existing fixtures
- `47a72e77bb82f35d94d130603397b4f634bc4472` — ci(study-buddy): clarify blocked credential summary
- `02331db8659b45f9686d183bd7ebeb6c927f2b50` — ci(study-buddy): discover authenticated test once and fix manifest
- `3150ae3aa6ac2e536849d32cc4020de310a5644d` — ci(study-buddy): pass existing test credentials only to authenticated browser suite
- `04ffda81f53c12c4dd2e6ec61a48750c0cf0ef86` — test(study-buddy): add existing-account authenticated acceptance harness
- `172023ccf3c376f6da94c2c717accdc439ec182a` — ci(study-buddy): make authenticated acceptance gate outcome explicit
- `efcf2ce8e709efd4134f847d9bd5311d4f8543f9` — ci(study-buddy): fix blocked acceptance YAML scalar
- `a5a29ff76d14e261ee08266693b42d0b3d05dbe9` — ci(study-buddy): isolate live acceptance to its owning workflow
- `661c7ec1de578a490a88539cf04bba589ef56e95` — ci(study-buddy): serialize authenticated acceptance runs

**Commit-level result:** all nine commits touch only the authenticated workflow or the new authenticated browser harness. They introduce the six-existing-account credential preflight, status reporting, test discovery/manifest coverage, and a concurrency group. The final #81 workflow sets `STUDY_BUDDY_AUTHENTICATED_ACCEPTANCE: "1"` for the normal browser test invocation. The #81 test harness checks the six secrets but does not itself require the explicit opt-in environment flag. It is therefore unsafe to import verbatim into the preserved candidate.

## 3. PR #89 divergent commits — all 81 inspected

- `2387db952d22b9ef9e639eb52d09652ee428212d` — Study Buddy: add multi-subject learner-first home hub
- `2ac93026daa8659afd38d5760604b723f8b40246` — Study Buddy: wire session-local learner context and existing lesson routes
- `9a5e9e4f0978364c06435d70f7a082830546f96b` — Study Buddy: test multi-subject hub and session-local context selector
- `0ed374c8cc5a78c25f13e451852172e9c6b03065` — Study Buddy: specify English and LOTE specialist learning pathway
- `f7ad3ed8207d5f66cfd95d59f12e16fbe0024b8a` — Study Buddy: add semantic keyboard and narrow mobile home checks
- `4e67447673c053563717bcf9c1dabb7ca6b94acf` — Study Buddy: regenerate CommonGround Edge bundle from canonical sources
- `1d5f27d93175c81aca8d95e5abc2d8c051301f17` — Study Buddy: add context-aware learner scaffold
- `2e4981f85e7f5e870e93700866d2b8e4230c372f` — Study Buddy: adapt instructional prompts to learner context
- `7cd85ed363ad3fb9d390878afc0c31a7ea53f71f` — Study Buddy: test context scaffolding and session reset
- `0418d829f7e52bde7b2b2c29a1407a8e6870e42d` — Study Buddy: verify context preference resets on reload
- `8a2422aa91a93f4c3e2f2cda3b04b9aa974a6ab6` — Study Buddy: regenerate CommonGround Edge asset bundle
- `d4d5d2c8e56fe21fddc8946d4459976a0009378f` — Study Buddy: apply selected context when rendering lessons
- `fe2245b9cf0f0ea29e74e65339ed5f42315f48cd` — Study Buddy: refresh Edge bundle after scaffold render fix
- `1c1a75c187f2647fd530936dad227b923ea568f3` — Study Buddy: expand keyboard and 200% reflow proxy tests
- `8e59586475809891eaaab68756374f3f2fb56ab4` — Study Buddy: specify text-only English and LOTE learner journey
- `273b70c9d550e98421b7d548a4b82d551c121563` — Study Buddy: add skip navigation and resilient focus styles
- `df9bed6efd096d51cb77f51357ba3a4b1632e682` — Study Buddy: test skip link and accessible control names
- `539f902b45dee7c9abc9750aac985fd75344ad1e` — Study Buddy: add WCAG 2.2 AA assurance plan
- `808abe89d4e19812bddb7205f6f2d0240d589d6a` — Study Buddy: add Australian child safety and privacy risk assessment
- `6a8e2715b41697cf19e1697dec4ddf7f144a2afd` — Study Buddy: refresh Edge bundle with accessible navigation
- `2bb6a18b6b6d11de7b5a59fb2bb5575afe56f208` — Study Buddy: disclose search query privacy boundary
- `4a23a99263cad2dabbe7dc1b8a9e7a7c92e74e7c` — Study Buddy: test child-friendly search privacy notice
- `da493be5d9fb546c425dec57efaf22aab67d27bf` — Study Buddy: specify preventive youth content and conduct controls
- `7f6c5258ff1580d1c868b15bdf0d486b09995b5a` — Study Buddy: sync privacy notice into Edge bundle
- `cff6f0b8d7dc929dd5b468634720a692205834cf` — Study Buddy: incorporate enacted Australian Digital Duty of Care framework
- `34bb4dcf7d2bcec8607c0755976508c02c2e39ad` — Study Buddy: verify contrast and user display preferences
- `e0fbf4e0e6d42c33001a645395c34f06982bf984` — Study Buddy: record initial contrast measurements and test coverage
- `d76c5b54e76513e60256404ed818be1a4865aa30` — Study Buddy: record RLS and knowledge-search RPC inspection
- `6df37a614ab16498c5e03c9bef205c6664150143` — Study Buddy: fix forced-colours test locator strictness
- `85147fc1a28fec4f7faa678499cd31edef5221f2` — Study Buddy: correct Playwright locator indexing in forced-colours test
- `6e69ee348ca06ecd18aadb3788a05c9a03f1e6ed` — test(study-buddy): allow isolated Supabase runtime config
- `d3297d7c7395ce0e32d4c876d593bd2e0e5076f4` — test(study-buddy): gate cloud persistence by environment config
- `a12c1df0b5e78aaa9576a09eb3af89729379ecd2` — build(study-buddy): sync isolated persistence configuration
- `b659b8ae63561d4c86c82e81f7fda99cd49439d9` — test(study-buddy): clarify disabled cloud-save state
- `1b75c28dff0d35309ef2c41b97204d863d169eea` — test(study-buddy): verify isolated config remains opt-in
- `7712183c975339408d5e77a3e2df993bf58f9b5a` — build(study-buddy): regenerate complete CommonGround Edge assets
- `688b1dc30716eaad4e22274b74b298603fe9c6df` — test(study-buddy): correct runtime config assertions
- `96a266727df8a60ce53489c11cdf20dfd74c69c9` — test(study-buddy): assert isolated config literals directly
- `1fd4be985f4dd674b5d409acef794f068b68d38e` — test(study-buddy): preserve cloud-save status contract
- `5c43e394834531bc7716c70bff9d1c6ef8fd75d9` — build(study-buddy): sync cloud-save status contract
- `5c3c091cd8faf2fa5a693133621ab1a2003b8939` — feat(study-buddy): enable isolated authenticated cloud save state
- `c01d2c9d583bd036d41694da136bf6f13068b77a` — feat(study-buddy): link isolated cloud save to CommonGround sign-in
- `9190b22fbeb3bc186dd4538dca9925736b9c3db9` — test(study-buddy): cover isolated authenticated save readiness
- `0abda116b91bb00842d4e26d819c19bd5b9cc07c` — build(study-buddy): sync isolated authenticated save UI
- `aa19b1ac9379c113266584f6d5803ffd846e7dc3` — build(commonground): regenerate deterministic application bundle
- `6f1c10874c72561f69d7558b51905bc1a6750151` — feat(commonground): support isolated runtime meta configuration
- `af5e2dfec6e1ca7831d1552b1cf2023708673cfe` — feat(study-buddy): enable isolated persistence through runtime metadata
- `b184d916130fbc6c557a475a89c17f24030336e9` — test(study-buddy): verify isolated runtime metadata configuration
- `411dca99cc30e79e330a023c4d6c3a6fbff9696a` — build(commonground): regenerate deterministic runtime metadata bundle
- `9a151b879f9f39d1d4226a972b4c6d3eb6d86098` — fix(study-buddy): guard runtime metadata access outside browser
- `9cd05f3152554e7cfe41f971175ce013b11cb8d8` — build(commonground): regenerate bundle after browser guard fix
- `fefd395791a5e0ab5e54e71a0aa1bb15f8cc40e6` — security(study-buddy): least-privilege profile grants
- `3d4da0c8bc999f09cecc889d7b9398384e71dba4` — docs(study-buddy): reconcile isolated acceptance and privacy data flow
- `3eaf85e36593f60f1b54f77b9e16353254b2b035` — docs(study-buddy): update accessibility evidence status
- `782ad08933a7ea18e06f512264a40f383cf3a61f` — test(study-buddy): add live authenticated browser acceptance
- `965ea805b15d94a5285b12d00bc947b50cd26fed` — ci(study-buddy): add isolated authenticated acceptance workflow
- `16fa4bf01da7220484b2bd4d1661d369dbb74b4d` — ci(study-buddy): include authenticated test harness in provenance manifest
- `12b48bebf2f0fb817acadb08716a6fdc7c65d1c0` — docs(study-buddy): document authenticated acceptance workflow
- `45d7b04f02adc4540ec0b08fbbfa713068d075c3` — docs(study-buddy): record authenticated test harness gate
- `dd7ad51d67607e56bb7c7285bdb114c5075dd94f` — docs(study-buddy): distinguish local and authenticated browser evidence
- `f6ebc201a6a30e1a9274d3f6ca0148c6900f0e09` — ci(study-buddy): align PR workflow with authenticated acceptance gate
- `8016902721f1622209812215658107639c3fe3a4` — docs(study-buddy): reference integrated authenticated CI workflow
- `032cc291eb70b8b9c6c3db24f1a3fa63c8bd8885` — ci(study-buddy): use existing browser workflow for authenticated acceptance
- `04a3c509e5c5918c693610f8c3c1cbdfaa56b2be` — ci(study-buddy): clarify blocked credential summary
- `b8793c8aed596e7207a233141ea56c8b8bab870e` — docs(study-buddy): correct isolated migration status
- `8f1574e1cf54b0a24b28692bbf4412dc318641e9` — test(study-buddy): skip live browser gate until fixture secrets exist
- `b40e3697f22045fe902fd026451baaf5f7b8cf25` — ci(study-buddy): discover authenticated test once and fix manifest
- `eae7cffe1026cc664d1e8d7555470fe50f8f560c` — ci(study-buddy): remove retired duplicate workflow from manifest
- `0e6515ef0738be0e3c577efb6d1780c6ebea8c2c` — ci(study-buddy): pass existing test credentials only to authenticated browser suite
- `96a8e571bcae4cd08206a72953dccdd7f513cec5` — ci(study-buddy): make authenticated acceptance gate outcome explicit
- `def76c83a5dc03a5b9a6a6acd71fd36551e210cd` — ci(study-buddy): fix blocked acceptance YAML scalar
- `aacf3dce4f9a41d216a76ed33fb95f32aa455e71` — test(study-buddy): scope live acceptance to dedicated workflow
- `93f319c8afee8a1c333eea21c2ec0b2f2250fa48` — ci(study-buddy): isolate live acceptance to its owning workflow
- `ea01485428721e02fef6dff20865bb1df5f20dc9` — ci(study-buddy): serialize authenticated acceptance runs
- `e7eeceed23b6f8f2f74a4e21711bd0a9eacd2864` — docs(study-buddy): document single-workflow live acceptance gate
- `9a8bc3faf8a83abe73d7ab28e33c73ab72647059` — feat(study-buddy): add age-banded development pathway activities
- `9690017b5b4566ad8fd41d91230eedf7bc7b289e` — feat(study-buddy): add personal and practical development hub
- `5fb4a73ed56c7af72d2e1a09991fbdb9a839a0f8` — feat(study-buddy): wire session-only development activity flow
- `fb3965aebe328f936d6f860f02ad80bcc14b29a6` — test(study-buddy): cover development pathway contracts
- `f6553ba2890a685fd837dc030b372ee7a7cffde7` — test(study-buddy): verify development pathway learner journey
- `8b42726293108d40b12c739aa06ee439c4f40b91` — docs(study-buddy): describe session-only development pathways

**Commit-level result:** the 81 commits form the feature stream already inherited by PR #109. They introduce and refine:
- the multi-subject learner-first home hub and session-local learner context;
- contextual scaffolding while retaining the existing academic lessons;
- semantic navigation, focus, keyboard and narrow-screen tests;
- search-query privacy notice and bounded query handling;
- preliminary WCAG and Australian child-safety/privacy assurance records;
- isolated runtime configuration and opt-in cloud-save plumbing, with production cloud persistence explicitly disabled by default;
- a least-privilege profile-grant migration and isolated-acceptance evidence;
- authenticated synthetic-account browser coverage and workflow gating;
- boys', girls' and shared personal/practical development pathways for the 12–13 and 14–15 cohorts;
- the six-stage goal/model/practise/demonstrate/reflect/transfer activity journey.

These commits are preserved through PR #109's ancestry; they are not replayed or re-authored in this candidate.

## 4. PR #89 changed-file inventory

- `.github/workflows/study-buddy-app.yml` (+48/-0)
- `apps/commonground/supabase-client.js` (+8/-2)
- `apps/study-buddy/README.md` (+23/-1)
- `apps/study-buddy/app.js` (+117/-4)
- `apps/study-buddy/app.test.js` (+69/-2)
- `apps/study-buddy/development-pathways.js` (+194/-0)
- `apps/study-buddy/index.html` (+120/-4)
- `apps/study-buddy/test_authenticated_browser.py` (+312/-0)
- `apps/study-buddy/test_browser.py` (+195/-0)
- `docs/study-buddy/SB-ACCESSIBILITY-ASSURANCE-001.md` (+135/-0)
- `docs/study-buddy/SB-CHILD-SAFETY-PRIVACY-001.md` (+237/-0)
- `docs/study-buddy/SB-LOTE-JOURNEY-001.md` (+147/-0)
- `docs/study-buddy/SB-LOTE-SPEC-001.md` (+167/-0)
- `supabase/functions/commonground-app/index.ts` (+1/-1)
- `supabase/migrations/20261212004555_tighten_cg_profiles_client_grants_001.sql` (+5/-0)

## 5. PR #81 changed-file inventory

- `.github/workflows/study-buddy-app.yml` (+47/-0)
- `apps/study-buddy/test_authenticated_browser.py` (+311/-0)

The overlap is exactly two paths:
1. `.github/workflows/study-buddy-app.yml`
2. `apps/study-buddy/test_authenticated_browser.py`

### 5.1 Workflow reconciliation

- PR #81 and PR #89 both add the same concurrency group: `study-buddy-authenticated-${{ github.ref }}`, with `cancel-in-progress: false`.
- Their authenticated preflight and six secret names are materially the same.
- PR #89 adds `apps/study-buddy/test_authenticated_browser.py` to the SHA-256 manifest; PR #81 does not.
- Both older workflow versions unconditionally set `STUDY_BUDDY_AUTHENTICATED_ACCEPTANCE=1`, so secret availability can cause a write-capable authenticated test to execute on ordinary CI.
- PR #109's corrected workflow preserves the concurrency group and manifest, adds a manual `workflow_dispatch` boolean input defaulting to false, and sets the environment flag to 1 only when the manual dispatch explicitly selects true. Its preflight exits before credential checks when opt-in is absent.
- Selection: keep the PR #109 workflow; do not cherry-pick the PR #81 or PR #89 workflow versions.

### 5.2 Authenticated harness reconciliation

- PR #81's file has 311 lines and its skip condition requires the six secrets only.
- PR #89's file has 312 lines and adds the `STUDY_BUDDY_AUTHENTICATED_ACCEPTANCE == "1"` guard before checking the six secrets.
- PR #109's file is byte-identical to PR #89's version (same blob SHA `25cce55ddd805269e79217470dc45ab261af53f4`).
- Selection: keep the PR #109 / PR #89 harness. Do not import PR #81's weaker test guard.

## 6. PR #109 preservation stream — 29 commits inspected

- `e4c4ba0061e6c6175fc47240e97ed067a31392ea` — feat(study-buddy): add learner responses to development pathways
- `566600082768ee90e8b1155ca90221d96f682278` — test(study-buddy): fix response listener assertion
- `f9ffb6a7dd57505687c4e2b381d305267fc7b094` — test(study-buddy): correct session-memory assertion
- `19e7d4ad45375ae08d3cb4ebd623ca8500dd2687` — test(study-buddy): exercise development demonstration and transfer
- `50f9f9af6b04ee91e8dec944978d049d4735c8a5` — Add development pathways to CommonGround Edge asset manifest
- `83bd90d573dd4206c0ba4ffa3ebb21e8affd6a6b` — Regenerate CommonGround Edge bundle for current Study Buddy learner UI
- `9b0ed1495c1b4cafd38adb5e7cbb9747267f78e8` — Synchronise Study Buddy root alias in CommonGround Edge bundle
- `69091f6947c941b4e440b143f4c1a56b7fc6727b` — Regenerate deterministic CommonGround Edge assets in canonical route order
- `ed55f6f36b30ba2ae718735ca4e292cb00eac8b1` — chore(study-buddy): pin integrated POC edge bundle
- `aad2ec4d7826d38fd8ef33e52536d950aaa12fbc` — chore(study-buddy): record POC route resolver
- `e497e655c945ba2e817eacda1350335d0c983e47` — build(study-buddy): generate source-pinned POC edge bundle
- `728e9d5029e57f3c3f383aa700bd1bec48d7c435` — test(study-buddy): verify deployed POC bundle parity
- `61464737b29a3c325df0efcc93e0037146d6fb46` — fix(study-buddy): correct generated bundle matcher
- `a1a84bc026197d8901164ff7e4f2adc51eb7efaa` — test(study-buddy): add deployed learner journey smoke coverage
- `07d2d54505daf0d8eef7a5075d76ca59a4dfe2b8` — ci(study-buddy): exercise deployed learner app in Chromium
- `665719b91602acce33d841fb760235f3cc6a5c70` — ci(study-buddy): include deployed smoke test in integrity manifest
- `2040a25300821ed54fce84c0ef7cc68d858aadf9` — test(study-buddy): report deployed route rendering diagnostics
- `12e0ffef548e37c4b9d3829ae4978b2618e62aae` — fix(study-buddy): preserve explicit MIME type for static assets
- `430daa30fad5a00370f3f839b9724c270c09d6a1` — fix(study-buddy): sync static asset MIME response
- `77837180f4bf6cf7dfc5dc731b5004b14811f15b` — ci(study-buddy): always report deployed and credential gates
- `35f412fe1d4a50d93665b0eea59cb628cd614b96` — Separate local POC acceptance from optional deployed smoke checks
- `0b19d3b346ac9b0ef38d9c21e08dbdd50eef6758` — Run deployed smoke acceptance only on explicit manual dispatch
- `47184044e079aa8d277adb6b13f94a55abd1c195` — feat(study-buddy): add learner problem intake
- `9fe5cd40c7ddd63cf9207da88752a31627a8699b` — feat(study-buddy): route problem intake through explicit paths
- `2441ef980125be3378f17b41f117172d5f190acc` — test(study-buddy): cover explicit problem intake routing
- `8cca6dbce6f7a9ad79066f0bb1791c3a9749b59b` — Fix Study Buddy privacy notice contract wording
- `287f9e58e5d24100c36acc09fee600e38a38e9c2` — Regenerate CommonGround Edge bundle from canonical application sources
- `07ba6d10e35291a1cf07a5072bc826cac9fd4e96` — Regenerate Study Buddy POC Edge bundle from canonical application sources
- `75ccd05a7355f61ac7504d03af564b2d535e8254` — Regenerate Study Buddy POC route resolver

The PR #109 descendant stream adds response-gated demonstration/transfer interactions that remain page-session-only; adds the deployed POC Edge bundle and route resolver; pins deterministic asset generation and bundle parity checks; introduces read-only deployed smoke tests gated to manual dispatch; fixes static-asset MIME response handling in source; adds local problem intake with explicit local-solver versus published-source-search paths; and corrects the privacy notice contract wording.

PR #109 changed-file inventory relative to PR #89:

- `.github/workflows/study-buddy-app.yml` (+21/-3)
- `apps/study-buddy/README.md` (+7/-0)
- `apps/study-buddy/app.js` (+62/-3)
- `apps/study-buddy/app.test.js` (+20/-0)
- `apps/study-buddy/development-pathways.js` (+11/-0)
- `apps/study-buddy/index.html` (+20/-1)
- `apps/study-buddy/test_browser.py` (+38/-3)
- `apps/study-buddy/test_deployed_smoke.py` (+186/-0)
- `scripts/generate_commonground_bundle.py` (+30/-11)
- `supabase/functions/commonground-app/index.ts` (+9/-26)
- `supabase/functions/study-buddy-poc/index.ts` (+14/-0)
- `supabase/functions/study-buddy-poc/route-resolver.js` (+18/-0)

## 7. Candidate implementation

Candidate branch was created from the corrected PR #109 head `b6f44616edcb85ed7e3148c85e8ec441677cb1c6`.

One additive regression test was committed to `apps/study-buddy/app.test.js` to assert:
- authenticated workflow dispatch defaults false;
- the authenticated flag is set only for explicit manual opt-in;
- no unconditional `STUDY_BUDDY_AUTHENTICATED_ACCEPTANCE: "1"` remains;
- the workflow concurrency guard remains;
- deployed smoke tests are manual-dispatch-only;
- the Python authenticated test harness independently requires the opt-in flag and all six existing synthetic-account secrets.

No learner-interface file, lesson, pathway content, CommonGround source, Supabase migration, function deployment, data row, secret or protected `-cell` resource was changed.

## 8. Acceptance and merge boundary

This is a conflict-free source-level candidate, not an accepted release:
- PR #109 exact-head CI passed before this additive regression test.
- Candidate-specific CI must pass after this commit.
- Authenticated persistence remains blocked until explicit owner-authorised manual opt-in and existing synthetic-account credentials are available.
- Deployed smoke tests remain separate and read-only.
- No merge, PR retarget, deployment, production write, Supabase migration, or protected `-cell` modification has occurred.
- Candidate must remain draft/unmerged pending candidate CI, independent review and owner acceptance.

**Disposition:** PR #89 feature work is inherited; PR #81 acceptance intent is reconciled through the safer PR #109 workflow and harness; no source conflict remains to be merged. Candidate-specific verification is outstanding.


## 9. Candidate verification history — 18 December 2026

- Candidate branch was created from the corrected PR #109 learner baseline `b6f44616edcb85ed7e3148c85e8ec441677cb1c6`. The learner-facing HTML, JavaScript, pathway content, solver and Edge bundles were preserved.
- A candidate-only workflow push trigger and a static regression test were added. The regression test asserts that authenticated acceptance stays opt-in, defaults false, retains concurrency protection, and requires the six synthetic-account secrets before any authenticated browser acceptance.
- The earlier candidate head `b5f1e1cafd78bfe6c9544874a93e22a29c693b18` passed the corrected test and browser suite; the reconciliation report was subsequently advanced to candidate head `337e8991f3e9db94482f01c1a83d2888c97995b2`.
- On exact head `337e8991f3e9db94482f01c1a83d2888c97995b2`, all three pull-request workflows completed SUCCESS:
  - CommonGround integrated MVP checks: run `50113247779`.
  - CommonGround education MVP preview: run `50113247697`.
  - Study Buddy browser POC tests: run `50113247663`.
- The Study Buddy run executed 34 deterministic/static Node tests with 34 passed and 0 failed; generated CommonGround/Study Buddy Edge bundles matched their canonical application sources; the Python browser suite ran 36 tests and completed `OK (skipped=4)`; the SHA-256 integrity-manifest steps completed successfully.
- The four Python skips were deliberate: the authenticated cross-role save/reload test was not opted into and the six existing synthetic-account secrets were unavailable; three deployed smoke tests were skipped because no deployment URL was supplied. The authenticated workflow flag remained `0`; no authenticated test login or learner progress write was attempted.
- An additional branch-push invocation of the browser workflow (run `50113236769`) remained at Chromium installation while the three exact-head PR workflows had completed. It is a duplicate trigger, not a failed test. The next report-only commit will cause exact-head CI to run again and must be verified at its new SHA.
- The candidate remains a draft and unmerged. Authenticated save/reload, deployed smoke testing, independent review and owner acceptance remain open; CI success does not constitute live learner acceptance or release approval.

## 10. Candidate file boundary

Relative to PR #109 corrected head, the candidate changes exactly three paths:
- `.github/workflows/study-buddy-app.yml`: one branch name added to the push-trigger list solely for candidate-branch verification.
- `apps/study-buddy/app.test.js`: one static contract regression test; no runtime learner code changed.
- `docs/study-buddy/SB-PR81-PR89-RECON-001.md`: reconciliation evidence.

No learner-facing `index.html`, `app.js`, `development-pathways.js`, lesson source, solver, generated Edge bundle, Supabase migration, function deployment, production data, secret or protected `-cell` file changed.
