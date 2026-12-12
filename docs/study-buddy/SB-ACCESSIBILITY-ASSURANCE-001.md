# Study Buddy Accessibility Assurance — WCAG 2.2 AA

**Document ID:** SB-ACCESSIBILITY-ASSURANCE-001  
**Revision:** 0.1  
**Status:** ENGINEERING ASSURANCE PLAN — PARTIALLY IMPLEMENTED; NOT A CONFORMANCE CLAIM  
**Candidate:** PR #89, branch `study-buddy/multi-subject-ia-001`  
**Audience:** School-age, university and adult/lifelong learners  
**Release state:** HOLD pending automated, manual and independent review

## 1. Objective and authority

Make the Study Buddy experience usable with keyboard, screen readers, magnification, reflow, high-contrast settings and reduced-motion preferences. Target WCAG 2.2 Level AA across the complete user journey, not merely the home screen.

The Australian Human Rights Commission identifies WCAG 2.2 as the latest WCAG version and recommends Level AA as a minimum for digital products and services. WCAG conformance applies to all pages in a process; automated checks alone cannot establish it.

Reference standards:
- W3C WCAG 2.2: https://www.w3.org/TR/WCAG22/
- WCAG 2.2 Quick Reference: https://www.w3.org/WAI/WCAG22/quickref/
- Australian Human Rights Commission, digital accessibility standards: https://humanrights.gov.au/resource-hub/by-resource-type/guidelines-and-standards/guides-and-standards-disability-rights/chapter-3-standards-and-guidelines-digital-accessibility
- Australian ICT standard AS EN 301 549:2024 is broader than web-only WCAG; evaluate its applicability for any non-web delivery.

## 2. Scope

Assess every user-facing state, including:
- learner-first multi-subject hub and context selector;
- all four existing lessons: Newton's second law, linear equations, density and cantilever resonance;
- question entry, feedback, guided steps, derivation practice and completion;
- optional reflection;
- local checkpoint opt-in, resume and clear;
- export approval and download;
- published-knowledge search, authentication states, result list and empty/error states;
- responsive and browser-specific rendering.

## 3. Implemented in the current candidate (CI verified; not a conformance claim)

- Skip-to-main-content link as the first keyboard stop, targeting a focusable main landmark.
- A consistent high-contrast `:focus-visible` outline for links and controls.
- Reduced-motion preference support, including removal of non-essential transitions.
- Forced-colors fallback for focus indicators and key UI controls.
- Browser tests for skip-link operation, focus outline presence, visible control accessible names and one primary h1.
- Existing native fieldset/radio controls and live status messages retained.

The exact PR #89 head `9cd05f3152554e7cfe41f971175ce013b11cb8d8` completed the Study Buddy browser POC workflow successfully. The suite runs against a local static server and covers the listed UI behaviours; it does not exercise the deployed authenticated CommonGround journey. These changes improve the baseline; they do not prove WCAG conformance.

## 4. Required WCAG 2.2 AA checks

| Criterion | Required verification |
|---|---|
| 1.1.1 Non-text Content | Every meaningful image/icon has an equivalent text alternative; decorative content is ignored by assistive technology |
| 1.3.1 Info and Relationships | Headings, labels, fieldsets, lists, tables and regions expose correct relationships |
| 1.3.2 Meaningful Sequence | Screen-reader reading order matches the intended learning sequence |
| 1.3.4 Orientation | Portrait and landscape both work unless a specific orientation is essential |
| 1.4.3 Contrast (Minimum) | Text contrast at least 4.5:1 for normal text and 3:1 for large text |
| 1.4.4 Resize Text | Text can be resized to 200% without loss of content or functionality |
| 1.4.10 Reflow | At 320 CSS px width, ordinary content has no two-dimensional scrolling or loss of information/functionality |
| 1.4.11 Non-text Contrast | UI boundaries, focus indicators and meaningful graphical objects meet 3:1 contrast against adjacent colours |
| 1.4.12 Text Spacing | Increased line, paragraph, letter and word spacing does not clip or hide content |
| 1.4.13 Content on Hover or Focus | Any hover/focus content is dismissible, hoverable and persistent as required |
| 2.1.1 Keyboard | All functionality works without a pointer |
| 2.1.2 No Keyboard Trap | Focus can move away from every component |
| 2.4.3 Focus Order | Focus order preserves meaning and operability |
| 2.4.7 Focus Visible | Keyboard focus is visibly identifiable |
| 2.4.11 Focus Not Obscured (Minimum) | Focused components are not entirely hidden by author-created content |
| 2.5.8 Target Size (Minimum) | Pointer targets are at least 24 by 24 CSS px or meet a documented exception |
| 3.1.1 Language of Page | Correct document language is declared; language changes in content are marked where needed |
| 3.2.3 Consistent Navigation | Repeated navigation appears in a consistent relative order |
| 3.3.1 Error Identification | Errors are identified in text, not colour alone |
| 3.3.2 Labels or Instructions | Inputs have programmatic labels and understandable instructions |
| 4.1.2 Name, Role, Value | Custom controls expose correct name, role, value and state |
| 4.1.3 Status Messages | Dynamic status/results are announced without requiring focus movement |

The exact applicability and exceptions must be assessed against the final rendered product and the W3C normative text.

## 5. Automated test plan

Run on the exact candidate commit:
1. Python Playwright Chromium suite for visible control names, landmark/headings, skip-link focus, keyboard sequence, no horizontal overflow and no browser exceptions.
2. A maintained accessibility scanner (for example axe-core) in a separate CI step after dependency provenance, licence and version are reviewed; do not load an unpinned CDN script in CI.
3. Contrast checks against rendered computed colours, including normal, hover, focus, disabled and error states.
4. Reflow at 320 CSS px, text spacing override and layout at 200% text resize.
5. Verify reduced-motion and forced-colors media preferences are applied.
6. Repeat checks on every dynamic state and after local recovery.

Automated results are a screening layer. A zero-violation scan does not establish full WCAG conformance.

## 5A. Initial CSS palette contrast screen

A preliminary contrast calculation against the current authored CSS token pairs gives:
- Body text `#172538` on page background `#f4f7fb`: **14.39:1**.
- Tag text `#2457a6` on pale tag background `#eaf1fb`: **6.18:1**.
- White button text on primary blue `#2457a6`: **7.03:1**.
- Disabled-button text `#536174` on `#e8edf3`: **5.36:1**.
- Skip-link border/focus colour `#0b3d91` on white: **10.04:1**.

Browser tests now calculate these rendered CSS pairs and check the WCAG text/focus thresholds. These are selected-state checks only. They do not cover every text/background combination, gradients, hover/active/error states, user overrides, images, chart graphics or all focus contexts; a full rendered-state audit remains open.

## 6. Manual assistive-technology matrix — NOT RUN

| Environment | Required journey |
|---|---|
| Windows 11 + current Chrome + NVDA | Keyboard-only and full lesson, errors, live status, local recovery, export |
| Windows 11 + current Firefox + NVDA | Repeat core journey and semantic checks |
| macOS + Safari + VoiceOver | Full lesson, form labels, radio group, dynamic feedback and download |
| iPhone Safari + VoiceOver | Home hub, all lesson routes, portrait/landscape, input and status |
| Android Chrome + TalkBack | Home hub, lesson flow, focus order and status |
| Browser zoom 200% | Real browser zoom, not a simulated viewport or device-pixel-ratio setting |
| Browser zoom 400% | Reflow at 320 CSS px, no lost controls/content |
| High contrast / forced colours | Focus, buttons, badges, selected and disabled states |
| Reduced motion | No essential information or control depends on motion |

Record device/OS/browser/AT versions, tester, date, exact commit, steps, expected/actual result, screen recording or equivalent evidence (with no learner personal data), defect ID and retest.

## 7. Acceptance gates

- [ ] All automated accessibility checks pass on the exact release SHA.
- [ ] 200% real browser zoom passes.
- [ ] 400% zoom / 320 CSS px reflow passes.
- [ ] Text-spacing and orientation tests pass.
- [ ] NVDA/Chrome and VoiceOver/Safari journeys pass.
- [ ] iOS Safari/VoiceOver and Android/TalkBack journeys pass.
- [ ] Colour contrast and non-text contrast are measured and recorded.
- [ ] No critical or high-severity accessibility defects remain.
- [ ] Independent accessibility specialist review completed.
- [ ] Human testers with relevant lived experience have reviewed the actual interface.
- [ ] Accessibility statement and known limitations are accurate and published before public release.

## 8. Current disposition

- Skip navigation, focus styling, reduced-motion and forced-colors support: IMPLEMENTED IN CANDIDATE; exact prior candidate CI PASS.
- Browser tests for basic names/focus/skip link, keyboard paths and selected contrast states: IMPLEMENTED; exact candidate Playwright CI PASS. These tests use a local static server, not the deployed authenticated environment.
- Separate live authenticated Chromium suite: IMPLEMENTED in PR #89; not yet executed because its existing-account credential secrets are not available in this run.
- Authenticated CommonGround sign-in, cloud-save browser journey and cross-account browser checks: a separate live Chromium suite is implemented; execution BLOCKED until six existing synthetic-account credentials are configured as GitHub Actions secrets.
- Real browser zoom, full screen-reader journeys, complete contrast audit, text-spacing, orientation and independent review: NOT RUN.
- WCAG 2.2 AA conformance: NOT ESTABLISHED.
- Public release: NOT AUTHORISED.
