import math
import unittest
from ruin_engine.engine import (
    adjustment_coefficient_gamma,
    exact_ruin_exponential,
    lundberg_bound,
    panjer_compound_poisson,
    run_ruin_study,
    simulate_finite_horizon_ruin,
)
from ruin_engine.report import render_html_report


class TestRuinEngine(unittest.TestCase):
    def test_exact_exponential_adjustment_coefficient(self):
        r = adjustment_coefficient_gamma(1.0, 0.02, 0.25)
        self.assertAlmostEqual(r, (0.25 / 1.25) * 0.02, places=8)

    def test_gamma_less_dispersed_gives_larger_R(self):
        r_exp = adjustment_coefficient_gamma(1.0, 1.0 / 50.0, 0.25)
        r_gam = adjustment_coefficient_gamma(2.0, 2.0 / 50.0, 0.25)
        self.assertGreater(r_gam, r_exp)

    def test_exact_ruin_strictly_below_lundberg_bound(self):
        r = adjustment_coefficient_gamma(1.0, 1.0 / 50.0, 0.25)
        for u in (0.0, 150.0, 400.0):
            self.assertLess(exact_ruin_exponential(u, 50.0, 0.25), lundberg_bound(u, r))

    def test_exact_ruin_at_zero_surplus(self):
        self.assertAlmostEqual(exact_ruin_exponential(0.0, 50.0, 0.25), 1.0 / 1.25, places=8)

    def test_panjer_probabilities_sum_near_one_and_match_mean(self):
        pmf = [0.0, 0.5, 0.3, 0.2]
        g = panjer_compound_poisson(lam=2.0, severity_pmf=pmf, max_k=35)
        self.assertAlmostEqual(sum(g), 1.0, places=5)
        expected_s = sum(k * p for k, p in enumerate(g))
        self.assertAlmostEqual(expected_s, 2.0 * (1 * 0.5 + 2 * 0.3 + 3 * 0.2), places=3)

    def test_mc_finite_ruin_decreases_with_surplus(self):
        r_lo = simulate_finite_horizon_ruin(50.0, 15.0, 50.0, 0.25, horizon_t=4.0, n_paths=500, seed=1)
        r_hi = simulate_finite_horizon_ruin(600.0, 15.0, 50.0, 0.25, horizon_t=4.0, n_paths=500, seed=1)
        self.assertGreater(r_lo["mc_finite_ruin_prob"], r_hi["mc_finite_ruin_prob"])

    def test_invalid_theta_raises(self):
        with self.assertRaises(ValueError):
            adjustment_coefficient_gamma(1.0, 0.02, -0.1)

    def test_html_report_generation(self):
        res = run_ruin_study()
        html = render_html_report(res)
        self.assertIn("<svg", html)
        self.assertIn("Lundberg", html)


if __name__ == "__main__":
    unittest.main()
