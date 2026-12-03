# AC-D2-PHASE-CURRENT-VERIFICATION-001 — Mathematical Verification Record

**Revision:** 0.1  
**Date:** 2026-12-03  
**Status:** SOFTWARE / MATHEMATICAL REFERENCE CHECKS PASS; PHYSICAL VALIDATION OPEN  
**Parent:** DINGOOS-SCIENTIFIC-SCRUTINY-001; delivery issue #54; Physics Lab recovery issue #2  
**Equation source class:** RECOVERED WORKING EQUATION — ORIGINAL SOURCE AUTHENTICATION NOT ESTABLISHED

## 1. Purpose and source boundary

This record advances the AC phase-current work from a written resolution into repeatable, independently coded mathematical checks. It does not modify the owner-supplied equation, canonical equation runner, Knowledge Snowflake archive, or protected BIF material.

The recovered working equation is:

\[
\mathbf J_{\rm Dingo}=-\sigma_{\rm res}\nabla\mu+
\alpha(\Psi_{\rm AC}^{*}\nabla\Psi_{\rm AC}-\Psi_{\rm AC}\nabla\Psi_{\rm AC}^{*}).
\]

The equation was recovered from the project Library artifact `dingoos_equation_runner.py` (17,678 bytes; SHA-256 `3caa8273657d37494a9faa73d04151ea3653402e128cc6c35bd914b80d1fa8fc`) and the related AC-KERNEL-003 phase-current resolution record. The runner itself explicitly disclaims complete original-source authentication. Therefore this record labels the formula RECOVERED WORKING EQUATION, not AUTHENTICATED ORIGINAL.

## 2. Mathematical result under stated assumptions

For differentiable scalar complex field \(\Psi=\rho e^{i\theta}\), with real \(\rho\geq0\) and \(\theta\),

\[
\Psi^*\nabla\Psi-\Psi\nabla\Psi^*=2i\rho^2\nabla\theta.
\]

Writing \(\alpha=a+ib\),

\[
\alpha(2i\rho^2\nabla\theta)
=-2b\rho^2\nabla\theta+2ia\rho^2\nabla\theta.
\]

For arbitrary nonzero phase gradient, the phase contribution is real-valued only when \(a=\operatorname{Re}(\alpha)=0\), i.e. \(\alpha=ib\). Then the real phase term is \(-2b\rho^2\nabla\theta\). This is an algebraic condition, not evidence that the physical coefficient is imaginary or calibrated.

## 3. Reproducible verification performed

### A. Recovered equation-runner tests

The recovered standard-library runner was materialized without editing and executed with strict mode:

```bash
python dingoos_equation_runner.py --strict --json results.json
```

- 19 tests run; 19 passed; 0 failed; 0 errors.
- Python 3.13.5; execution in local container.
- Runner SHA-256: `3caa8273657d37494a9faa73d04151ea3653402e128cc6c35bd914b80d1fa8fc`.
- Runner-reported physical validation: NOT PERFORMED.
- Runner-reported independent replication: NOT PERFORMED.
- Runner-reported GR/QM unification: NOT ESTABLISHED.

### B. Separate independent reference implementation

A second implementation, written independently of the recovered runner, is provided as `research/verification/ac_d2_reference_check.py`. Fixed seed: `20261203`. It tests:

1. 10,000 randomized polar-identity cases, including nonzero amplitude gradients.
2. 10,000 alpha real/imaginary decomposition cases.
3. Real-current condition across 10,000 nonzero phase-gradient samples.
4. Amplitude-squared scaling.
5. Phase-gradient reversal.
6. Global phase-rotation invariance across 1,000 cases.
7. Central finite-difference convergence for a nontrivial amplitude/phase field.
8. Zero phase-gradient null condition.
9. Conditional dimensional closure under the mass-flux convention.
10. Demonstration that real demo coefficient \(\alpha=0.2\) leaves a nonzero imaginary component for a generic phase gradient.

Result: **10/10 passed**. Maximum scaled randomized polar-identity error: \(1.262\times10^{-14}\). Maximum alpha-decomposition absolute error: zero at reported precision. Finite-difference errors decrease from \(1.120\times10^{-4}\) to \(4.324\times10^{-7}\) as step size is reduced by 16×, consistent with second-order central differences.

These are computational checks of identities and numerical implementation, not independent scientific replication: the implementation is independently coded, but no external research team has reviewed it.

## 4. Conditional dimensional closure

Only under the explicitly provisional mass-flux interpretation:

- \([\mathbf J]=\mathrm{kg\,m^{-2}\,s^{-1}}\)
- \([\Psi]=U\)
- \([\rho^2\nabla\theta]=U^2\,\mathrm{m^{-1}}\)
- \([\alpha]=\mathrm{kg\,m^{-1}\,s^{-1}}\,U^{-2}\)

Then \([\alpha\rho^2\nabla\theta]=\mathrm{kg\,m^{-2}\,s^{-1}}\), matching the assumed mass-flux dimension. This does not establish that mass is the intended transported quantity. If the intended quantity is energy, charge, particle number, information throughput or another resource, the dimensions must be re-derived from its actual density, potential and balance law.

## 5. What has and has not been established

**Established by this work**
- The polar-form identity follows algebraically for a differentiable scalar complex field.
- The phase term's real/imaginary decomposition is as stated.
- Under the assumed real-valued flux interpretation, a purely imaginary alpha is necessary for a real phase contribution for arbitrary nonzero phase gradient.
- The listed numerical properties pass the stated deterministic and randomized checks.

**Not established**
- Authorship/authenticity of the recovered working equation as a byte-authenticated owner original.
- Physical identity or SI unit of \(\Psi_{\rm AC}\), \(\mu\), or the transported resource.
- Empirical value, sign, stability, or purely imaginary character of alpha.
- Whether the gradient and phase channels represent the same conserved quantity.
- A physical continuity equation, constitutive law, gauge structure, or experimentally measurable phase-current effect.
- Any new physical law, quantum current, non-local transport, energy generation, GR/QM recovery or ZPE effect.

## 6. Experimental gate — not yet run

No instrument or physical data are represented in this record. Before a laboratory test, the Physics Lab must approve:

1. Authenticated equation/source lineage and explicit intended physical interpretation.
2. Operational definition and SI unit of the measured field amplitude \(\Psi\).
3. Measurand and conserved density \(u\), including a justified continuity equation and source terms.
4. Instrumentation, calibration certificates, traceability chain, uncertainty budget, bandwidth, phase accuracy and synchronization.
5. Preregistered constant-phase, zero-amplitude, amplitude-only, phase-reversal, global-phase-rotation and noise-control conditions.
6. Separate measurements or validated inference for gradient and phase channels; do not fit alpha only to the combined output.
7. Raw time-series retention, failed/null runs, analysis code, uncertainty propagation and independent replication.

Until these are satisfied, retain \(\mathbf J_{\rm gradient}\) and \(\mathbf J_{\rm phase}\) as separate diagnostic channels. Do not report a combined physical current.

## 7. Disposition

**MATHEMATICAL IDENTITY:** PASS  
**REFERENCE SOFTWARE TESTS:** PASS (19/19 recovered runner; 10/10 separate reference checks)  
**SOURCE AUTHENTICATION:** OPEN  
**PHYSICAL INTERPRETATION / DIMENSIONAL CALIBRATION:** OPEN  
**LABORATORY VALIDATION:** NOT PERFORMED  
**INDEPENDENT EXTERNAL REVIEW / REPLICATION:** NOT PERFORMED

This record is a bounded research POC result, not a scientific certification or release decision.
