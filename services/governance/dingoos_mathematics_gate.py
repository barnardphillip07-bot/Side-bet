"""DingoOS mathematical acceptance kernels for the integrated POC.

Owner-supplied equations are preserved as written. Functions here evaluate
algebraic/numerical consequences; they do not claim physical validation.
All gates fail closed when inputs or provenance are absent.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
import cmath
import hashlib
import json
import math
from typing import Iterable, Sequence


@dataclass(frozen=True)
class MathResult:
    equation_id: str
    status: str
    evidence_class: str
    values: dict
    limitations: tuple[str, ...] = ()


def _finite(values: Iterable[float]) -> bool:
    return all(math.isfinite(float(v)) for v in values)


def ambient_coherence(phases: Sequence[float]) -> MathResult:
    """D1: C = |sum_j exp(i phi_j)|^2 / N^2."""
    if not phases or not _finite(phases):
        return MathResult("D1_AC", "BLOCKED", "UNV", {}, ("finite non-empty phases required",))
    n = len(phases)
    order = sum(cmath.exp(1j * float(phi)) for phi in phases) / n
    c = abs(order) ** 2
    return MathResult(
        "D1_AC", "PASS" if -1e-12 <= c <= 1.0 + 1e-12 else "FAIL",
        "SIM", {"coherence": c, "order_parameter": [order.real, order.imag], "N": n},
        ("computed phase-ensemble statistic only; not evidence of a physical AC field",),
    )


def dingo_information_current(
    psi: complex, grad_psi: Sequence[complex], grad_mu: Sequence[float],
    sigma_res: float, alpha: complex, *, real_tolerance: float = 1e-12,
) -> MathResult:
    """D2: J=-sigma_res grad(mu)+alpha(Psi*grad(Psi)-Psi grad(Psi*))."""
    if len(grad_psi) == 0 or len(grad_psi) != len(grad_mu):
        return MathResult("D2_CURRENT", "BLOCKED", "UNV", {}, ("matching non-empty gradient vectors required",))
    if not _finite([sigma_res, alpha.real, alpha.imag, psi.real, psi.imag, *grad_mu,
                    *(z.real for z in grad_psi), *(z.imag for z in grad_psi)]):
        return MathResult("D2_CURRENT", "BLOCKED", "UNV", {}, ("all inputs must be finite",))
    bracket = [psi.conjugate() * g - psi * g.conjugate() for g in grad_psi]
    phase = [alpha * z for z in bracket]
    gradient = [-sigma_res * float(g) for g in grad_mu]
    full = [complex(g, 0.0) + p for g, p in zip(gradient, phase)]
    imaginary_residual = max((abs(z.imag) for z in phase), default=0.0)
    # Qualify the evaluated field, not alpha in isolation: a nonzero Re(alpha)
    # contributes no imaginary current when the phase bracket is identically zero.
    real_qualified = imaginary_residual <= real_tolerance
    return MathResult(
        "D2_CURRENT", "PASS" if real_qualified else "BLOCKED", "SIM",
        {
            "gradient_channel": gradient,
            "phase_channel_max_imaginary_residual": imaginary_residual,
            "real_tolerance": real_tolerance,
            "phase_bracket": [[z.real, z.imag] for z in bracket],
            "phase_channel": [[z.real, z.imag] for z in phase],
            "formal_complex_total": [[z.real, z.imag] for z in full],
            "alpha": [alpha.real, alpha.imag],
            "real_current_condition_met": real_qualified,
        },
        ("alpha's physical unit/value and Psi normalization remain uncalibrated",
         "channels must not be combined as a physical flux until same conserved quantity, units, frame, boundary conditions and continuity law are established"),
    )


def probability_weaving(
    p0: Sequence[float], coherence: Sequence[float], beta: float,
    weights: Sequence[float] | None = None,
) -> MathResult:
    """D3: S_a = integral P_0 exp(beta C_local) dx dt (quadrature form)."""
    if not p0 or len(p0) != len(coherence) or not math.isfinite(beta):
        return MathResult("D3_WEAVING", "BLOCKED", "UNV", {}, ("matching non-empty arrays and finite beta required",))
    w = list(weights) if weights is not None else [1.0] * len(p0)
    if len(w) != len(p0) or not _finite([*p0, *coherence, *w]) or any(x < 0 for x in p0) or any(x < 0 for x in w):
        return MathResult("D3_WEAVING", "BLOCKED", "UNV", {}, ("P0 and quadrature weights must be finite, nonnegative and shape-matched",))
    try:
        terms = [float(p) * math.exp(beta * float(c)) * float(dx)
                 for p, c, dx in zip(p0, coherence, w)]
    except OverflowError:
        return MathResult("D3_WEAVING", "BLOCKED", "UNV", {},
                          ("exponential overflow; rescale inputs or use a stable log-domain method",))
    if not _finite(terms):
        return MathResult("D3_WEAVING", "BLOCKED", "UNV", {},
                          ("non-finite quadrature term; stable numerical treatment required",))
    score = sum(terms)
    if not math.isfinite(score):
        return MathResult("D3_WEAVING", "BLOCKED", "UNV", {},
                          ("non-finite accumulated score; stable summation required",))
    return MathResult(
        "D3_WEAVING", "PASS", "SIM",
        {"unnormalized_score": score, "terms": terms, "beta": beta,
         "normalized_comparative_weights": ([x / score for x in terms] if score > 0 else None)},
        ("normalization is a separate finite-candidate comparison; weights are not calibrated empirical probabilities",),
    )


def thermodynamic_circulation(
    edges: Sequence[tuple[int, int, float]], energies: Sequence[float],
    isolated_rates: Sequence[float], eta_circ: float, gamma_hoard: float,
) -> MathResult:
    """D4: dVsys/dt = eta sum_edges Cij(Ei+Ej) - Gamma sum_i dEi/dt|isolated."""
    if not _finite([*energies, *isolated_rates, eta_circ, gamma_hoard,
                    *(c for _, _, c in edges)]):
        return MathResult("D4_CIRCULATION", "BLOCKED", "UNV", {}, ("all values must be finite",))
    if len(isolated_rates) != len(energies) or any(i < 0 or j < 0 or i >= len(energies) or j >= len(energies) for i, j, _ in edges):
        return MathResult("D4_CIRCULATION", "BLOCKED", "UNV", {}, ("edge indices and isolated rates must match energy vector",))
    gain = eta_circ * sum(c * (energies[i] + energies[j]) for i, j, c in edges)
    penalty = gamma_hoard * sum(isolated_rates)
    return MathResult(
        "D4_CIRCULATION", "PASS", "SIM",
        {"coupled_term": gain, "isolated_resource_penalty": penalty, "dV_sys_dt": gain - penalty},
        ("V_sys is a systemic-value rate proxy unless units and a physical balance law are independently established; not proof of energy creation",),
    )


def spice_reciprocal_piezo_balance(
    *, m: float, c: float, k: float, theta: float, C0: float, Gp: float,
    x: float, xdot: float, xddot: float, v: float, vdot: float,
    Fext: float, i_into: float, theta_electrical: float | None = None,
    tolerance: float = 1e-9,
) -> MathResult:
    """Evaluate the SW-ZPE-01 reciprocal single-mode constitutive model.

    Preserved equations and sign convention:
      m*xddot + c*xdot + k*x - theta*v = Fext
      q = C0*v + theta*x
      i_into = C0*vdot + theta_electrical*xdot + Gp*v
      E = .5*m*xdot**2 + .5*k*x**2 + .5*C0*v**2
      Fext*xdot + v*i_into = dE/dt + c*xdot**2 + Gp*v**2

    The separately reported constitutive enthalpy diagnostic is
      H = .5*k*x**2 - theta*x*v - .5*C0*v**2.

    theta_electrical defaults to theta for backward compatibility. Supplying
    it separately allows the verifier to detect one-sided reciprocity faults.
    This is a numerical state/identity check, not an LTspice/ngspice execution.
    """
    theta_e = theta if theta_electrical is None else theta_electrical
    vals = [m, c, k, theta, theta_e, C0, Gp, x, xdot, xddot, v, vdot,
            Fext, i_into, tolerance]
    if (not _finite(vals) or m <= 0 or k <= 0 or C0 <= 0
            or c < 0 or Gp < 0 or tolerance <= 0):
        return MathResult(
            "SPICE_RECIPROCAL_ENERGY", "BLOCKED", "UNV", {},
            ("invalid/non-finite parameters; require m,k,C0>0 and c,Gp>=0",),
        )

    mech_inertial = m * xddot
    mech_damping = c * xdot
    mech_stiffness = k * x
    mech_coupling = theta * v
    mech = mech_inertial + mech_damping + mech_stiffness - mech_coupling - Fext

    capacitive_current = C0 * vdot
    reciprocal_current = theta_e * xdot
    leakage_current = Gp * v
    elec = capacitive_current + reciprocal_current + leakage_current - i_into

    charge = C0 * v + theta * x
    stored = 0.5 * m * xdot**2 + 0.5 * k * x**2 + 0.5 * C0 * v**2
    enthalpy = 0.5 * k * x**2 - theta * x * v - 0.5 * C0 * v**2
    dE = m * xdot * xddot + k * x * xdot + C0 * v * vdot
    input_power = Fext * xdot + v * i_into
    dissipation = c * xdot**2 + Gp * v**2
    energy_residual = input_power - dE - dissipation
    reciprocity_residual = theta_e - theta

    # Relative tolerances are scaled to the actual force/current/power levels.
    # A 1.0 floor would make nW-scale energy checks far too permissive.
    force_scale = max(abs(mech_inertial), abs(mech_damping), abs(mech_stiffness),
                      abs(mech_coupling), abs(Fext), 1e-30)
    current_scale = max(abs(capacitive_current), abs(reciprocal_current),
                        abs(leakage_current), abs(i_into), 1e-30)
    power_scale = max(abs(input_power), abs(dE), abs(dissipation), 1e-30)
    theta_scale = max(abs(theta), abs(theta_e), 1e-30)
    relative_residuals = {
        "mechanical": abs(mech) / force_scale,
        "electrical": abs(elec) / current_scale,
        "energy": abs(energy_residual) / power_scale,
        "reciprocity": abs(reciprocity_residual) / theta_scale,
    }
    passed = max(relative_residuals.values()) <= tolerance

    return MathResult(
        "SPICE_RECIPROCAL_ENERGY", "PASS" if passed else "FAIL", "SIM",
        {
            "mechanical_equation_residual_n": mech,
            "electrical_equation_residual_a": elec,
            "reciprocity_theta_residual_n_per_v": reciprocity_residual,
            "charge_c": charge,
            "stored_energy_j": stored,
            "constitutive_enthalpy_j": enthalpy,
            "dE_dt_w": dE,
            "input_power_w": input_power,
            "dissipation_w": dissipation,
            "energy_identity_residual_w": energy_residual,
            "relative_residuals": relative_residuals,
            "relative_tolerance": tolerance,
            "leakage_conductance_s": Gp,
            "equivalent_leakage_resistance_ohm": (1.0 / Gp if Gp > 0 else None),
            "theta_mechanical_n_per_v": theta,
            "theta_electrical_c_per_m": theta_e,
        },
        (
            "algebraic state/identity check only; actual LTspice/ngspice execution requires raw simulator output and a versioned netlist",
            "physical calibration of modal parameters, C0, leakage and signed theta remains separate",
            "constitutive enthalpy is reported separately from positive stored energy and is not substituted into the power identity",
        ),
    )

def evidence_manifest(
    results: Sequence[MathResult], *, source_hashes: dict[str, str],
    equation_source_sha256: str | None = None,
) -> dict:
    """Bind simulation results to code/input hashes without promoting SIM to physical evidence."""
    hashes = dict(sorted(source_hashes.items()))
    if not hashes or any(
        not isinstance(value, str) or len(value) != 64
        or any(ch not in "0123456789abcdef" for ch in value)
        for value in hashes.values()
    ):
        raise ValueError("every source hash must be a lowercase SHA-256 digest")
    if equation_source_sha256 is not None and (
        len(equation_source_sha256) != 64
        or any(ch not in "0123456789abcdef" for ch in equation_source_sha256)
    ):
        raise ValueError("equation_source_sha256 must be a lowercase SHA-256 digest")
    computational_checks_pass = bool(results) and all(
        r.status == "PASS" and r.evidence_class == "SIM" for r in results
    )
    payload = {
        "schema": "DINGOOS-MATH-EVIDENCE-001",
        "source_hashes": hashes,
        "owner_equation_source": {
            "status": "HASHED_UNVERIFIED" if equation_source_sha256 else "UNRETRIEVED",
            "sha256": equation_source_sha256,
        },
        "results": [asdict(r) for r in results],
        "computational_checks_pass": computational_checks_pass,
        # SIM-only checks can never authorize physical/scientific promotion.
        "promotion_eligible": False,
        "promotion_blocker": "SIM evidence is not physical validation; a source digest does not authenticate authorship or chain of custody.",
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    payload["manifest_sha256"] = hashlib.sha256(canonical).hexdigest()
    return payload
