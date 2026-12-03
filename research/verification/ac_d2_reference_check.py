#!/usr/bin/env python3
"""Independent deterministic reference checks for the recovered DingoOS D2 identity.
No project runtime imports; standard library only. These checks are not physical validation.
"""
import cmath, math, random, json, platform, sys
SEED = 20261203
rng = random.Random(SEED)

def direct_bracket(rho, theta, drho, dtheta):
    psi = rho * cmath.exp(1j * theta)
    dpsi = cmath.exp(1j * theta) * (drho + 1j * rho * dtheta)
    return psi.conjugate() * dpsi - psi * dpsi.conjugate()

def analytic_bracket(rho, dtheta):
    return 2j * rho * rho * dtheta

def alpha_components(alpha, q):
    z = alpha * (2j * q)
    return z.real, z.imag

checks = []
def record(name, ok, detail):
    checks.append({"test": name, "status": "PASS" if ok else "FAIL", "detail": detail})

maxerr = 0.0
for _ in range(10000):
    rho = 10 ** rng.uniform(-3, 3)
    theta = rng.uniform(-20, 20)
    drho = rng.uniform(-100, 100)
    dtheta = rng.uniform(-100, 100)
    a = direct_bracket(rho, theta, drho, dtheta)
    b = analytic_bracket(rho, dtheta)
    maxerr = max(maxerr, abs(a-b) / max(1.0, abs(b)))
record("randomized_polar_identity_10000", maxerr < 1e-10, f"max_scaled_error={maxerr:.3e}")

maxerr = 0.0
for _ in range(10000):
    ar, ai, q = rng.uniform(-10, 10), rng.uniform(-10, 10), rng.uniform(-10, 10)
    re, im = alpha_components(complex(ar, ai), q)
    maxerr = max(maxerr, abs(re + 2*ai*q), abs(im - 2*ar*q))
record("alpha_real_imag_decomposition_10000", maxerr < 1e-10, f"max_abs_error={maxerr:.3e}")

violations = 0
for _ in range(10000):
    ar, ai = rng.uniform(-3, 3), rng.uniform(-3, 3)
    q = rng.choice([-1, 1]) * 10 ** rng.uniform(-3, 3)
    _, im = alpha_components(complex(ar, ai), q)
    if (abs(im) < 1e-12) != (abs(ar) < 1e-12):
        violations += 1
record("real_current_condition", violations == 0, f"classifier_violations={violations}")

rho1, rho2, q, b = 0.7, 2.1, 1.37, 0.42
j1, j2 = -2*b*rho1*rho1*q, -2*b*rho2*rho2*q
record("amplitude_squared_scaling", abs(j2/j1-(rho2/rho1)**2) < 1e-12,
       f"ratio={j2/j1:.12g}; expected={(rho2/rho1)**2:.12g}")

q, rho, b = 2.7, 1.3, 0.9
jp, jm = -2*b*rho*rho*q, -2*b*rho*rho*(-q)
record("phase_reversal", abs(jp+jm) < 1e-12, f"J(+q)={jp:.12g}; J(-q)={jm:.12g}")

rho, q, b = 1.1, -0.8, 0.33
maxerr = 0.0
for _ in range(1000):
    theta, chi = rng.uniform(-math.pi, math.pi), rng.uniform(-100, 100)
    psi = rho * cmath.exp(1j*theta)
    grad = 1j*q*psi
    psi2, grad2 = cmath.exp(1j*chi)*psi, cmath.exp(1j*chi)*grad
    val = 1j*b*(psi.conjugate()*grad-psi*grad.conjugate())
    val2 = 1j*b*(psi2.conjugate()*grad2-psi2*grad2.conjugate())
    maxerr = max(maxerr, abs(val-val2))
record("global_phase_rotation_invariance_1000", maxerr < 1e-12, f"max_abs_error={maxerr:.3e}")

def rho_fn(x): return 1.4 + 0.2*math.sin(0.7*x)
def theta_fn(x): return 0.3*x + 0.1*x*x
def psi_at(x): return rho_fn(x)*cmath.exp(1j*theta_fn(x))
x = 0.37
analytic = analytic_bracket(rho_fn(x), 0.3+0.2*x)
errors = []
for h in [1e-1, 5e-2, 2.5e-2, 1.25e-2, 6.25e-3]:
    dp = (psi_at(x+h)-psi_at(x-h))/(2*h)
    psi = psi_at(x)
    numeric = psi.conjugate()*dp-psi*dp.conjugate()
    errors.append(abs(numeric-analytic))
record("central_difference_convergence", errors[-1] < errors[0]/100 and errors[-1] < 1e-5,
       "errors="+",".join(f"{e:.3e}" for e in errors))

null = direct_bracket(1.9, 0.8, -0.7, 0.0)
record("zero_phase_gradient_null", abs(null) < 1e-12, f"bracket={null}")

lhs = {"M": 1, "L": -2, "T": -1}
alpha_dims, q_dims = {"M":1,"L":-1,"T":-1,"U":-2}, {"U":2,"L":-1}
product = {k:v for k in set(alpha_dims)|set(q_dims)
           if (v := alpha_dims.get(k,0)+q_dims.get(k,0)) != 0}
record("conditional_dimensional_closure", product == lhs,
       f"alpha*q dimensions={product}; expected J={lhs}")

_, im = alpha_components(0.2, 1.5)
record("demo_alpha_real_is_not_real_flux", abs(im) > 0,
       f"alpha=0.2 gives imaginary component {im}")

report = {
    "programme": "AC-D2 independent mathematical reference checks",
    "version": "0.1.0", "seed": SEED, "python": platform.python_version(),
    "checks": checks,
    "summary": {
        "run": len(checks),
        "passed": sum(c["status"] == "PASS" for c in checks),
        "failed": sum(c["status"] == "FAIL" for c in checks),
        "physical_validation": "NOT_PERFORMED",
        "independent_implementation": "YES_REFERENCE_CHECK_ONLY",
        "source_authentication": "NOT_ESTABLISHED"
    }
}
print(json.dumps(report, indent=2))
if report["summary"]["failed"]:
    sys.exit(1)
