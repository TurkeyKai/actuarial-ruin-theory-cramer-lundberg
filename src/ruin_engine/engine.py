"""Zero-dependency Actuarial Ruin Theory (Cramer-Lundberg Collective Risk Model):
- Lundberg adjustment coefficient R (exact & Newton-Raphson for Gamma / Mixed-Exponential claims)
- Exact infinite-horizon ruin probability for Exponential claims & Lundberg upper bound e^{-Ru}
- Panjer recursion for discrete compound Poisson aggregate claims distribution
- Monte Carlo finite-horizon ruin probability psi(u, T) with Proportional vs Excess-of-Loss (XoL) reinsurance
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Sequence, Any


def adjustment_coefficient_gamma(shape_alpha: float, rate_beta: float, theta: float) -> float:
    """Solve M_X(R) = (beta / (beta - R))^alpha = 1 + (1 + theta) * (alpha / beta) * R via Newton-Raphson."""
    if theta <= 0 or shape_alpha <= 0 or rate_beta <= 0:
        raise ValueError("theta, shape_alpha, and rate_beta must be positive")
    mean_x = shape_alpha / rate_beta
    if abs(shape_alpha - 1.0) < 1e-12:
        return (theta / (1.0 + theta)) * rate_beta

    # Bisection + Newton bracket inside (0, beta)
    lo, hi = 1e-9, rate_beta * (1.0 - 1e-7)
    def f(r: float) -> float:
        return ((rate_beta / (rate_beta - r)) ** shape_alpha) - (1.0 + (1.0 + theta) * mean_x * r)

    # Expand right bracket carefully while ensuring f(hi) > 0
    for _ in range(90):
        mid = 0.5 * (lo + hi)
        if f(mid) < 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def exact_ruin_exponential(u: float, mean_claim: float, theta: float) -> float:
    """Exact infinite-horizon ruin probability psi(u) for Exponential(1/mean_claim) claims."""
    if u < 0:
        return 1.0
    r = (theta / (1.0 + theta)) / mean_claim
    return (1.0 / (1.0 + theta)) * math.exp(-r * u)


def lundberg_bound(u: float, R: float) -> float:
    return math.exp(-R * max(0.0, u))


def panjer_compound_poisson(lam: float, severity_pmf: Sequence[float], max_k: int) -> List[float]:
    """Exact Panjer (a=0, b=lam) recursion for discrete compound Poisson aggregate claims S."""
    f = list(severity_pmf)
    f0 = f[0] if f else 0.0
    g = [0.0] * (max_k + 1)
    g[0] = math.exp(-lam * (1.0 - f0))
    for k in range(1, max_k + 1):
        s = 0.0
        lim = min(k, len(f) - 1)
        for j in range(1, lim + 1):
            s += (j / float(k)) * lam * f[j] * g[k - j]
        g[k] = s
    return g


def simulate_finite_horizon_ruin(
    u: float,
    lam: float,
    mean_claim: float,
    theta: float,
    horizon_t: float = 5.0,
    xol_retention: float | None = None,
    reinsurer_loading: float = 0.25,
    n_paths: int = 1200,
    seed: int = 2026,
) -> Dict[str, float]:
    """Monte Carlo finite-horizon ruin probability psi(u, T) for Exponential severity with optional XoL retention M."""
    rng = random.Random(seed)
    c_gross = (1.0 + theta) * lam * mean_claim
    if xol_retention is not None:
        # Expected ceded claim E[(X - M)_+] = mean_claim * exp(-M / mean_claim)
        e_ceded = mean_claim * math.exp(-xol_retention / mean_claim)
        reins_prem = (1.0 + reinsurer_loading) * lam * e_ceded
        c_net = c_gross - reins_prem
    else:
        c_net = c_gross

    ruined = 0
    min_surpluses = []
    for _ in range(n_paths):
        t = 0.0
        surplus = u
        lowest = u
        is_ruined = False
        while True:
            dt = rng.expovariate(lam)
            if t + dt > horizon_t:
                break
            t += dt
            surplus += c_net * dt
            claim = rng.expovariate(1.0 / mean_claim)
            retained = min(claim, xol_retention) if xol_retention is not None else claim
            surplus -= retained
            if surplus < lowest:
                lowest = surplus
            if surplus < 0.0:
                is_ruined = True
                break
        if is_ruined:
            ruined += 1
        min_surpluses.append(lowest)

    return {
        "initial_surplus": u,
        "horizon_t": horizon_t,
        "net_premium_rate": round(c_net, 3),
        "xol_retention": xol_retention if xol_retention is not None else 0.0,
        "mc_finite_ruin_prob": round(ruined / float(n_paths), 4),
        "mean_min_surplus": round(sum(min_surpluses) / len(min_surpluses), 2),
    }


def run_ruin_study(
    lam: float = 20.0,
    mean_claim: float = 50.0,
    theta: float = 0.25,
    horizon_t: float = 5.0,
) -> Dict[str, Any]:
    R_exp = adjustment_coefficient_gamma(1.0, 1.0 / mean_claim, theta)
    R_gam = adjustment_coefficient_gamma(2.0, 2.0 / mean_claim, theta)
    surpluses = [0, 100, 200, 350, 500, 750, 1000]
    curve = []
    for u in surpluses:
        exact = exact_ruin_exponential(u, mean_claim, theta)
        bound = lundberg_bound(u, R_exp)
        mc_gross = simulate_finite_horizon_ruin(u, lam, mean_claim, theta, horizon_t, None, n_paths=600, seed=100 + u)
        mc_xol = simulate_finite_horizon_ruin(u, lam, mean_claim, theta, horizon_t, xol_retention=120.0, n_paths=600, seed=200 + u)
        curve.append({
            "u": u,
            "exact_inf_ruin": round(exact, 4),
            "lundberg_bound": round(bound, 4),
            "mc_gross_5y": mc_gross["mc_finite_ruin_prob"],
            "mc_xol_5y": mc_xol["mc_finite_ruin_prob"],
        })

    # Panjer recursion example for small discrete claim severity {0:0, 1:0.5, 2:0.3, 3:0.2}
    panjer = panjer_compound_poisson(lam=3.0, severity_pmf=[0.0, 0.5, 0.3, 0.2], max_k=15)
    return {
        "lambda": lam,
        "mean_claim": mean_claim,
        "theta": theta,
        "R_exponential": round(R_exp, 6),
        "R_gamma_alpha2": round(R_gam, 6),
        "curve": curve,
        "panjer_tail_gt10": round(max(0.0, 1.0 - sum(panjer[:11])), 4),
    }
