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

The Library contains the complete `AC-KERNEL-003_Rev0.1.0.zip` archive (33,392 bytes). Its SHA-256 is `6b12c7cb5e870668a8fa98223fe60f3a7e38d52afa1ba3f2dd9b777e4eceefa5`, matching the supplied sidecar. ZIP integrity passed; all 19 payload files listed in the embedded manifest verified. A fresh run of `python -m unittest discover -s tests -v` passed 11/11 tests. Running `run_experiment.py` under Python 3.13.5 / NumPy 2.3.5 regenerated eight data/summary files byte-identically to the archived originals. This is independent reproduction of the Library archive, not a fresh checkout from the owner's GitHub repository or independent scientific review.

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


## 8. Fresh archive reproduction and source-code audit — 17 December 2026

### Reproduction evidence

- Library archive: `AC-KERNEL-003_Rev0.1.0.zip`.
- Archive SHA-256: `6b12c7cb5e870668a8fa98223fe60f3a7e38d52afa1ba3f2dd9b777e4eceefa5`; supplied sidecar matches.
- ZIP integrity: PASS; 25 archive entries.
- Embedded manifest: 19/19 listed files PASS.
- Unit tests: 11/11 PASS on Python 3.13.5 / NumPy 2.3.5.
- Experiment reproduction: eight archived CSV/JSON outputs regenerated byte-identically (8/8).
- The original Library archive was not edited. Extraction and execution occurred in a separate audit workspace.

### Confirmed implementation/documentation discrepancies

1. **Equation B — incorrect sigma unit label in `units.py`.** The dimension vector `SIGMA_RES=(1,-3,1,0,0,0)` is correct for the declared mass-flux convention and corresponds to `kg m^-3 s`. However, the `QuantitySpec` unit string and adjacent source comment state `kg m^-1 s^-2`, which does not match the vector or the derivation. The README's `kg m^-3 s` is consistent. Preserve the source file and record this as a derived correction candidate; do not silently edit Rev 0.1.0.

2. **Equation A — unresolved field amplitude is encoded as dimensionless.** `SPECS` assigns `DIMENSIONLESS` to `A_n and Psi_AC` while describing the unit as application-defined. Since the physical field unit is explicitly unresolved, the zero-dimension vector must not be interpreted as an established physical assignment. A future dimensional checker needs a symbolic/unresolved quantity state or an explicit application-specific field unit.

3. **Equation C — 3-D docstring conflicts with the implemented integration domain.** `weaving_integrals` integrates only the time and one spatial array axis using `dx*dt`, which is a one-dimensional spatial quadrature. Its docstring's `m^-3 s^-1` statement applies to a three-dimensional spatial integral, not this implementation. The README's one-dimensional convention `m^-1 s^-1` is the consistent demonstrator assumption.

4. **Equation B — E-B1 to E-B5 are not all implemented as executed tests.** The archived 11-test suite checks that the phase channel is imaginary for a real placeholder alpha and that constant inputs give zero gradients. It does not directly compare the computed bracket with `2i rho^2 grad(theta)`, report grid convergence, perform the documented complex-alpha sweep, calibrate alpha, test a continuity balance, or cover all listed null/confound cases. A separate audit calculation on a smooth known field at 1,001 grid points gave a finite-difference relative residual of approximately `6.36e-5`; this is an additional numerical spot check, not a convergence study or physical experiment.

5. **Equation D — edge topology is not validated.** The implementation accepts repeated edges, reversed duplicate edges and self-loops. A direct check with energies [1,2], unit coherence and eta=1 returned 3 W for one edge, 6 W for a repeated edge, and 2 W for a self-loop. This may be appropriate only if a multigraph/self-coupling is intended; it is not automatically equivalent to an undirected sum over distinct pairs `<i,j>`. The graph convention must be declared and enforced.

6. **Dimensional checker coverage is narrower than its name may suggest.** The gradient-current and circulation-rate dimensions are computed from exponent vectors. The probability exponent and P0 dimensional statements are returned as fixed Boolean assumptions, not derived from a typed input dimension. Existing tests assert only the gradient-current and circulation-rate closure flags. The report therefore documents conditional contracts, not a complete automatic dimensional proof for every symbol and equation.

### Retained assumptions and no-change decision

- Equation A remains a one-dimensional implementation with a shared phase/mode vector length; the original equation's separate mode index and coherence-population index are not generally resolved by this implementation.
- Equation B's mass-resource interpretation, `mu=J kg^-1`, field amplitude unit and alpha calibration remain conditional/unresolved. Gradient and phase channels remain separate; the demo alpha is not a physical calibration.
- Equation C's P0 normalisation and candidate interpretation remain experiment assumptions; normalised candidate scores remain distinct from calibrated probabilities.
- Equation D remains an energy-valued ledger convention, not a complete first-law or entropy balance.
- No original equation or Rev 0.1.0 source file was modified. Any correction must be separately versioned, tested and reviewed.
