# DINGOOS-MODEL-CREDIBILITY-001 — Model credibility and VVUQ dossier

**Revision:** 0.1.0  
**Status:** IMPLEMENTED IN FEATURE BRANCH / CI VERIFIED ON EXACT HEAD / INDEPENDENT REVIEW PENDING  
**Parent integration:** [#93 DingoOS Platform Capability Integration](https://github.com/barnardphillip07-bot/Side-bet/issues/93)  
**Architecture parent:** [#91 Integrated Engineering Intelligence](https://github.com/barnardphillip07-bot/Side-bet/issues/91)  
**Existing controls extended:** POC-STD-001 G2/G4/G5/G8; EIS-002 verification-gate contract; O6 generalisation gate where statistically relevant.  
**Scope:** Additive engineering-model dossier and fail-closed status validator. No new evidence ledger, database, workflow engine or replacement acceptance gate.

## 1. Purpose

Provide one structured record for the credibility of a computational or analytical engineering model, including:

- model identity, source lineage and intended use;
- operating domain, assumptions and prohibited uses;
- software/numerical verification;
- calibration and its data;
- empirical validation and its referent data/domain;
- aleatory, epistemic, measurement, numerical and model-form uncertainty;
- sensitivity and convergence;
- independent review and use disposition.

The record complements existing EIS verification gates. A verification gate records an individual check/run; this dossier assembles the model's evidence and states the permitted use. Gate IDs and source references remain linked to their existing authoritative records. Accepted evidence is to be stored in Knowledge Snowflake under existing object/version and approval rules.

## 2. Standards and method crosswalk

This is an internal engineering method informed by relevant public standards. It is **not** a declaration of compliance, certification, NASA endorsement or ASME accreditation.

| Reference | Use in DingoOS | Applicability boundary |
|---|---|---|
| NASA-STD-7009B (2024), Standard for Models and Simulations | General M&S lifecycle, credibility assessment, acceptance criteria, data pedigree, verification, validation, uncertainty and results communication | Tailor requirements to model risk and intended decision; no claim of NASA compliance |
| NASA-HDBK-7009B (2026), implementation guide | Practical guidance for model development/use, credibility products, validation domain, sensitivity and uncertainty | Guidance, not a substitute for discipline-specific methods or project authority |
| ASME VVUQ 1-2022 | Shared V&V/UQ terminology | Terminology reference; not a complete discipline-specific verification method |
| ASME V&V 10 / V&V 20 / VVUQ 20.1 / V&V 40 | Candidate discipline-specific methods where model type and use match | Applicability must be justified; do not apply solid-mechanics, CFD/heat-transfer or medical-device standards to unrelated models by label alone |

The NASA framework emphasises intended use, model capability and results credibility, data pedigree, the domain of validation versus the domain of operation, and communicating uncertainty. ASME publishes discipline-specific VVUQ standards; selection must follow the actual model and decision.

## 3. Evidence distinctions

These are separate questions and must not be collapsed:

1. **Code/software verification:** Was the implementation built correctly against its specified computational model?
2. **Numerical verification:** Are discretisation, solver, implementation and numerical errors understood sufficiently for the intended use?
3. **Calibration:** Were parameters adjusted against a designated calibration referent?
4. **Empirical validation:** Does the model represent the real-world system adequately for the intended use, within a stated validation domain?
5. **Uncertainty quantification:** Are relevant sources of uncertainty identified, quantified or explicitly marked unquantified/not applicable, and propagated where appropriate?
6. **Independent review:** Has a suitably competent reviewer without author conflict examined the evidence?
7. **Use disposition:** What decisions, if any, may rely on the model?

A successful unit test is not empirical validation. Agreement between two equations derived from the same assumptions is not physical validation. A simulation is not an observation. A calibration dataset must not silently be reused as independent validation data; if partitions come from one parent dataset, their disjointness must be evidenced in a split manifest.

## 4. Fail-closed disposition states

- `UNASSESSED`: no credibility claim.
- `VERIFICATION_ONLY`: computational/software checks pass; no calibration or empirical-validation claim.
- `CALIBRATED`: verification and calibration pass and independent review accepts the calibration evidence; this is not automatically validated.
- `VALIDATED_WITHIN_DOMAIN`: verification, empirical validation, uncertainty treatment, sensitivity/convergence disposition and independent review meet the declared criteria. Use is restricted to the evidenced validation domain.
- `RESTRICTED`: limited use with explicit conditions and prohibited decisions.
- `REJECTED`: a required gate fails or independent review rejects the model.

The validator enforces cross-field consistency. It never promotes a record automatically. Human authority remains responsible for acceptance and release. A high-risk or safety-critical model requires a risk-proportionate assurance plan and competent domain-specific review; a generic JSON schema is not sufficient.

## 5. WLC-001 reference dossier

Example: `examples/dingoos/WLC-001-MODEL-CREDIBILITY-RECORD-Rev0.1.json`.

The WLC-001 workload is a frozen, deterministic mass-spring-damper software benchmark. Its harness is a `DERIVED_RECONSTRUCTION` of a historical compilation, not an authenticated original implementation.

The dossier deliberately records:

- exact frozen inputs: mass 5 kg, stiffness 500 N/m, damping 0.05 N·s/m, 2 s duration, 1 ms time step, 1 m initial displacement and zero initial velocity;
- analytical damped-frequency reference and separately implemented characteristic-root cross-check;
- source-faithful explicit-Euler/zero-crossing test result;
- no calibration dataset;
- no empirical or physical validation;
- numerical, epistemic and model-form uncertainty not quantified;
- no sensitivity or time-step convergence study;
- independent model-credibility review not run;
- disposition limited to fixed-input software regression and architecture-comparison workload use.

Therefore its current disposition is **VERIFICATION_ONLY**, not calibrated or validated. It cannot support hardware design, safety-critical decisions, zero-point-energy claims or extrapolation beyond the frozen benchmark point.

## 6. Implementation

- Schema: `schemas/dingoos/model-credibility-record.schema.json` (JSON Schema Draft 2020-12).
- Validator: `src/dingoos_eis/model_credibility.py`.
- Tests: `tests/dingoos_eis/test_model_credibility.py`.
- Example dossier: `examples/dingoos/WLC-001-MODEL-CREDIBILITY-RECORD-Rev0.1.json`.
- CI: extends the existing EIS-002 workflow and re-runs the WLC-001 reference tests.

The validator checks schema structure and cross-field state rules: parameter bounds, complete uncertainty component inventory, validation evidence class, calibration/validation data separation, independent reviewer identity/conflict/competence, and conditions for higher credibility dispositions.

It does **not** calculate confidence intervals, propagate uncertainties, perform sensitivity/convergence studies, authenticate evidence references, inspect physical instruments, or determine whether a model is scientifically true. Those require domain-specific tools, data and independent review.

## 7. Next required integration

Use the same dossier for one existing physical engineering model only after source/parameter reconciliation:

1. Select an approved model (candidate: SW-ZPE-01 electromechanical model).
2. Link the exact canonical equations, parameter provenance and model version.
3. Connect native solver outputs (e.g. ngspice) through the existing EIS verification-gate envelope.
4. Add numerical verification and solver convergence evidence.
5. Add calibrated instrument metadata, raw measurement hashes, calibration certificates and uncertainty budgets.
6. Define an independent validation dataset and validation domain.
7. Quantify parameter, measurement, numerical and model-form uncertainty as appropriate.
8. Obtain independent Mathematician Coherence Oversight and domain review before any upgrade of disposition.

No physical model is upgraded by the WLC-001 example or by this schema alone.

## 8. References

- NASA-STD-7009B (2024): https://standards.nasa.gov/standard/NASA/NASA-STD-7009
- NASA-HDBK-7009B (2026): https://standards.nasa.gov/standard/nasa/nasa-hdbk-7009
- ASME VVUQ standards catalogue: https://www.asme.org/codes-standards/publications-information/verification-validation-uncertainty
- ASME VVUQ standards resource hub: https://www.asme.org/codes-standards/vvuq-standards
