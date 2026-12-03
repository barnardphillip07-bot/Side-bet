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
    real_qualified = abs(alpha.real) <= real_tolerance
    return MathResult(
        "D2_CURRENT", "PASS" if real_qualified else "BLOCKED", "SIM",
        {
            "gradient_channel": gradient,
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
    terms = [float(p) * math.exp(beta * float(c)) * float(dx) for p, c, dx in zip(p0, coherence, w)]
    score = sum(terms)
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
    Fext: float, i_into: float, tolerance: float = 1e-9,
) -> MathResult:
    """SW-ZPE-01 single-mode reciprocal model and energy-identity residual.

    m*xddot+c*xdot+k*x-theta*v=Fext
    i_into=C0*vdot+theta*xdot+Gp*v
    E=.5*m*xdot^2+.5*k*x^2+.5*C0*v^2
    Fext*xdot+v*i_into = dE/dt+c*xdot^2+Gp*v^2
    """
    vals = [m,c,k,theta,C0,Gp,x,xdot,xddot,v,vdot,Fext,i_into,tolerance]
    if not _finite(vals) or m <= 0 or k <= 0 or C0 <= 0 or c < 0 or Gp < 0 or tolerance <= 0:
        return MathResult("SPICE_RECIPROCAL_ENERGY", "BLOCKED", "UNV", {}, ("invalid/non-finite parameters; require m,k,C0>0 and c,Gp>=0",))
    mech = m*xddot + c*xdot + k*x - theta*v - Fext
    elec = C0*vdot + theta*xdot + Gp*v - i_into
    stored = 0.5*m*xdot**2 + 0.5*k*x**2 + 0.5*C0*v**2
    dE = m*xdot*xddot + k*x*xdot + C0*v*vdot
    input_power = Fext*xdot + v*i_into
    dissipation = c*xdot**2 + Gp*v**2
    energy_residual = input_power - dE - dissipation
    scale = max(abs(input_power), abs(dE), abs(dissipation), 1.0)
    passed = max(abs(mech), abs(elec), abs(energy_residual)) <= tolerance * scale
    return MathResult(
        "SPICE_RECIPROCAL_ENERGY", "PASS" if passed else "FAIL", "SIM",
        {"mechanical_equation_residual": mech, "electrical_equation_residual": elec,
         "stored_energy_j": stored, "dE_dt_w": dE, "input_power_w": input_power,
         "dissipation_w": dissipation, "energy_identity_residual_w": energy_residual,
         "relative_scale": scale, "tolerance": tolerance},
        ("algebraic/numerical state check only; actual LTspice/ngspice execution requires raw simulator output and versioned netlist",
         "physical calibration of modal parameters and signed theta remains separate"),
    )


def evidence_manifest(results: Sequence[MathResult], *, source_hashes: dict[str, str]) -> dict:
    """Create deterministic content-addressed evidence; no timestamps or implicit PASS."""
    payload = {
        "schema": "DINGOOS-MATH-EVIDENCE-001",
        "source_hashes": dict(sorted(source_hashes.items())),
        "results": [asdict(r) for r in results],
        "promotion_eligible": bool(results) and all(r.status == "PASS" for r in results),
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    payload["manifest_sha256"] = hashlib.sha256(canonical).hexdigest()
    return payload
