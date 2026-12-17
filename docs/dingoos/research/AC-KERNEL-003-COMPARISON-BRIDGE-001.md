# AC-KERNEL-003 — comparison bridge and provenance boundary

**Record:** DINGOOS-AC-COMPARISON-BRIDGE-001  
**Referenced kernel:** AC-KERNEL-003 Rev 0.1.0  
**Status:** Source-linked research record; comparison adapter NOT IMPLEMENTED  
**Repository boundary:** This document is an additive public-safe record in Side-bet. It does not replace, relocate, modify or authenticate the owner's existing AC-KERNEL-003 repository or protected canonical DingoOS source.

## 1. Purpose

Make the existing four-equation DingoOS research kernel visible to the provenance-gated model-comparison work without reconstructing its equations, changing its implementation, or implying physical validation. The catalogue entry is deliberately non-executable until the exact repository/source revision, formalism, physical observables and adapter are independently reviewed.

## 2. Owner-supplied equations — exact recorded forms

### A — Ambient Coherence

\[
\Psi_{\rm AC}(\mathbf r,t)=
\sum_n A_n e^{i(\mathbf k_n\cdot\mathbf r-\omega_nt+\phi_n)}
\mathcal C(\Delta\phi)
\]

\[
\mathcal C(\Delta\phi)=
\frac{1}{N^2}
\left|\sum_j e^{i\phi_j}\right|^2
\]

### B — DingoOS resource/information current

\[
\mathbf J_{\rm Dingo}=
-\sigma_{\rm res}\nabla\mu+
\alpha(\Psi_{\rm AC}^{*}\nabla\Psi_{\rm AC}
-\Psi_{\rm AC}\nabla\Psi_{\rm AC}^{*})
\]

### C — Probability Weaving

\[
\mathcal S(A\leftrightarrow B)=
\int_\Omega P_0(\mathbf x,t)
e^{\beta\mathcal C_{\rm local}}
\,d\mathbf x\,dt
\]

### D — Thermodynamic Circulation

\[
\frac{dV_{\rm sys}}{dt}=
\eta_{\rm circ}
\sum_{\langle i,j\rangle}
\mathcal C_{ij}(E_i+E_j)
-
\Gamma_{\rm hoard}
\sum_i
\left(\frac{\partial E_i}{\partial t}\right)_{\rm isolated}
\]

These forms are transcribed from the recovered AC-KERNEL-003 Rev 0.1.0 README record. They are owner-supplied equations in that record; this does not authenticate them as the unretrieved protected original BIF source.

## 3. Existing implementation and evidence boundary

The referenced AC-KERNEL-003 implementation record identifies:

- `ambient_coherence.py`: coherence index and coherence-weighted field.
- `dingo_current.py`: gradient and complex phase channels retained separately.
- `probability_weaving.py`: unnormalised candidate scores; candidate normalisation is a separate operation.
- `thermodynamic_circulation.py`: energy-valued ledger convention for dimensional bookkeeping.
- `units.py`: conditional dimensional contracts.
- Seeded experiment runner, CSV/JSON outputs and SHA-256 manifest.
- README-reported local result: 11/11 tests and two identical reproducibility runs.

These are reported software artefacts and results in the recovered project documentation. The source bundle, raw test transcript, result files and manifest bytes have not been independently re-fetched from the owner's repository in this PR. Do not represent these documentation statements as fresh CI or independent reproduction.

## 4. Existing mathematical result for Equation B

For a scalar complex field \(\Psi_{\rm AC}=\rho e^{i\theta}\):

\[
\Psi_{\rm AC}^{*}\nabla\Psi_{\rm AC}
-
\Psi_{\rm AC}\nabla\Psi_{\rm AC}^{*}
=2i\rho^2\nabla\theta
\]

The bracket is purely imaginary. A real-valued phase contribution under the ordinary real-current interpretation requires a purely imaginary \(\alpha\), subject to compatible units and a defined transported quantity. This is a conditional algebraic result, not a calibrated physical current.

The existing phase-current resolution specifies E-B1 through E-B5: identity/grid convergence; complex-alpha sweep; dimensional calibration; continuity/balance test; and null/confound tests. Their execution status must be checked against exact run artefacts before being marked performed.

## 5. Explicit unresolved assumptions

- A: physical identity/unit of \(\Psi_{\rm AC}\), phase-index relation, meaning of \(\Delta\phi\), field dynamics and multidimensional domain.
- B: transported quantity, potential \(\mu\), field unit, calibrated \(\alpha\), conductivity/resource coefficient, continuity equation and boundary conditions.
- C: definition/normalisation of \(P_0\), integration measure/domain, local coherence, \(\beta\), and the observable predicted by the score.
- D: meaning/unit of \(V_{\rm sys}\), physical meaning of \(E_i\), graph/edge-counting convention, coefficient calibration, isolation semantics, first-law and entropy balances.
- Across A-D: no calibrated empirical dataset or independent physical validation is asserted by the prototype software tests.

## 6. Comparison-engine treatment

The comparison catalogue registers AC-KERNEL-003 as a DERIVED implementation based on owner-supplied equations, not as ORIGINAL authenticated BIF. It remains non-executable because:
- the exact source repository and immutable source hashes are not yet bound in this accessible workspace;
- physical observables and a common outcome space are not yet defined;
- the equations do not yet provide a complete, calibrated predictive model for the consciousness/quantum-measurement outcomes in the comparison engine;
- no independently reviewed AC adapter exists.

Do not compare A-D against a theory on a shared score merely because their terminology overlaps. Each comparison must name the same observable, outcome space, protocol and prediction horizon. Phenomenal experience, conscious access/report, neural correlates, quantum measurement outcomes and spacetime ontology remain distinct explananda.

## 7. Non-actions and authority

No original AC-KERNEL-003 file, protected BIF source, canonical private DingoOS repository, Supabase schema, production data or deployment is changed by this bridge. No scientific adapter, physical claim, source authentication or independent verification is conferred.
